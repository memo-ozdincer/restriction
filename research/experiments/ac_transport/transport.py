"""Independent free-group replay and fixed parental/automorphism dataset."""
import ast, gzip, hashlib, itertools, json, random
from pathlib import Path

L=24
LETTERS=(-2,-1,1,2)
def inv(w): return tuple(-x for x in w[::-1])
def red(w):
    s=[]
    for x in w:
        if s and s[-1]==-x: s.pop()
        else: s.append(x)
    return tuple(s)
def cyc(w):
    w=red(w)
    while len(w)>1 and w[0]==-w[-1]: w=w[1:-1]
    return w
def rot(w,k):
    if not w: return w
    k%=len(w); return w[k:]+w[:k]
def minrot(w): return min(rot(w,k) for k in range(max(1,len(w))))
def native_rotation(w):
    """Scalar mirror of the pinned masked Booth routine, including padding.
    This is NOT mathematical minrot; use canonical only for overlap checks.
    """
    if not w:return w
    n=len(w); seq=(w+(0,)*(L-n))*2
    f=[-1]*(2*L);k=0
    for i in range(1,2*L):
        j=f[i-k-1]
        while j!=-1:
            ijk=k+j+1
            if i<n and ijk<n and seq[i]==seq[ijk]:break
            if ijk>=n or seq[i]<seq[min(ijk,2*L-1)]:k=i-j-1
            j=f[j]
        neq=seq[i]!=seq[k] or i>=n or k>=n
        f[i-k]=-1 if j==-1 and neq else j+1
        if j==-1 and neq and (seq[i]<seq[k] or k>=n):k=i
    return rot(w,k)
def canonical(p): return tuple(sorted(min(minrot(cyc(w)),minrot(inv(cyc(w)))) for w in p))
def unpack(x): return tuple(tuple(int(i) for i in x[j*L:(j+1)*L] if i) for j in range(2))
def pad(p): return [i for w in p for i in w+(0,)*(L-len(w))]
def flatlen(p): return sum(map(len,p))
def trivial(p): return sorted(abs(w[0]) for w in p if len(w)==1)==[1,2]
def decode(z):
    k1=z//(4*L)+1; q=z%(4*L); i=q%4//2; j=q%2
    return i,j,k1,(q//4)*(-1)**j-j
def encode(i,j,k1,k2):
    return (((k1-1)*L+(k2+j)*(-1)**j)*4)+(2*i+j)
def step(p,z):
    i,j,k1,k2=decode(z)
    a=rot(p[0],k1); b=rot(inv(p[1]) if j else p[1],k2)
    c=red(a+b)
    if len(c)>L:return p
    c=cyc(c)
    if c==a:return p
    c=native_rotation(c)
    out=list(p);out[i]=c
    return tuple(out)

def primitive(p,op):
    kind,i,*rest=op; out=list(p)
    if kind=="inv":out[i]=inv(p[i])
    elif kind=="mul":out[i]=red(p[i]+p[1-i])
    elif kind=="conj":
        x=rest[0];out[i]=red((x,)+p[i]+(-x,))
    else:raise ValueError(op)
    return tuple(out)

def expand(p,z):
    """Uncapped elementary witness. Each conjugation by one signed letter."""
    target=step(p,z)
    if target==p:return p,[]
    i,j,k1,k2=decode(z)
    q=p; ops=[]; pre=[[],[]]
    def apply(op):
        nonlocal q
        q=primitive(q,op);ops.append(op)
    if j:
        op=("inv",1);apply(op);pre[1].append(op)
    for k,shift in enumerate((k1,k2)):
        for _ in range(shift%len(q[k])):
            op=("conj",k,-q[k][0]);apply(op);pre[k].append(op)
    if i==0:apply(("mul",0))
    else:
        apply(("inv",0));apply(("inv",1))
        apply(("mul",1));apply(("inv",1));apply(("inv",0))
    while len(q[i])>1 and q[i][0]==-q[i][-1]:
        apply(("conj",i,-q[i][0]))
    for _ in range(len(q[i])):
        if q[i]==target[i]:break
        apply(("conj",i,-q[i][0]))
    for op in reversed(pre[1-i]):
        undo=op if op[0]=="inv" else ("conj",op[1],-op[2])
        apply(undo)
    assert q==target,(p,z,q,target)
    return q,ops

def replay(p,path):
    out=[];maxlen=flatlen(p)
    for z in path:
        p,ops=expand(p,z);out.extend(ops);maxlen=max(maxlen,flatlen(p))
    return p,out,maxlen

def nielsen(w,op):
    x,y,sign=op
    def image(a):
        if a==x:return (x,sign*y)
        if a==-x:return (-sign*y,-x)
        return (a,)
    return red(tuple(i for a in w for i in image(a)))
def transform(w,seq):
    for op in seq:w=nielsen(w,op)
    return w

def elementary_transport(p,path,seq):
    """Transport parent expanded proof through generator automorphism then undo image basis."""
    goal,ops,_=replay(p,path);assert trivial(goal)
    q=tuple(transform(w,seq) for w in p);initial=q; out=[]
    def apply(op):
        nonlocal q
        q=primitive(q,op);out.append(op)
    # Cyclic reduction of initial words is a conjugation. Instead record
    # inverse canonicalization from native image root to the raw image.
    prefix=[]
    for i in range(2):
        while len(q[i])>1 and q[i][0]==-q[i][-1]:
            op=("conj",i,-q[i][0]); q=primitive(q,op);prefix.append(op)
        # retain orientation/order; rotate to min for native inputs
        for _ in range(len(q[i])):
            if q[i]==minrot(q[i]):break
            op=("conj",i,-q[i][0]);q=primitive(q,op);prefix.append(op)
    root=q
    for op in reversed(prefix):apply(("conj",op[1],-op[2]))
    assert q==initial
    for op in ops:
        if op[0]=="conj":
            for letter in reversed(transform((op[2],),seq)):apply(("conj",op[1],letter))
        else:apply(op)
    assert q==tuple(transform(w,seq) for w in goal)
    # Recover positive generator images, keeping relator ordering.
    idx={abs(w[0]):i for i,w in enumerate(goal)}
    for i,w in enumerate(goal):
        if w[0]<0:apply(("inv",i))
    # The outer automorphisms remain applied to both relators; undo the
    # innermost (first applied to original generators) Nielsen operation.
    for x,y,sign in seq:
        i,j=idx[x],idx[y]
        if sign==1:apply(("inv",j))
        apply(("mul",i))
        if sign==1:apply(("inv",j))
    assert trivial(q),(p,seq,q)
    return root,out

def replay_primitive(p,ops):
    mx=flatlen(p)
    for op in ops:
        p=primitive(p,op);mx=max(mx,flatlen(p))
    assert trivial(p)
    return mx

def mk_record(label,root,ops,**meta):
    return dict(label=label,root=root,primitive_witness=ops,
                root_len=flatlen(root),witness_len=len(ops),
                witness_peak=replay_primitive(root,ops),**meta)

def panel(upstream,solve_data,output):
    rng=random.Random(20261128)
    data=Path(upstream)/"data"
    parents=[unpack(ast.literal_eval(s)) for s in (data/"1190MS.txt").open()]
    roots=[unpack(ast.literal_eval(s)) for s in (data/"AC19_extended.txt").open()]
    assert parents[:634]==roots[:634]
    inds=[i for i in range(634) if solve_data["solved_idx"][i]]
    inds.sort(key=lambda i:solve_data["path_lengths"][i])
    chosen=[]
    for q in range(4):
        pool=inds[len(inds)*q//4:len(inds)*(q+1)//4]
        chosen.extend(rng.sample(pool,8))
    seen={canonical(p) for p in roots}
    with gzip.open(data/"AC1M.txt.gz","rt") as f:
        for line in f:seen.add(canonical(unpack(tuple(map(int,line.strip()[1:-1].split(","))))))
    records=[]; refusals={}
    for i in chosen:
        p=roots[i]; path=[int(x) for x in solve_data["best_paths"][i][:solve_data["path_lengths"][i]]]
        goal,ops,_=replay(p,path);assert trivial(goal)
        records.append(mk_record("parent",p,ops,parent=i,parent_s_len=len(path),native_witness=path))
        # relator inversion and cyclic shift; independent conjugation reversal
        control=(inv(p[1]),rot(p[0],1))
        # relator swap treated as reorder, construct transported ops by swapping
        q=control; ops2=[]
        op=("inv",0);ops2.append(op);q=primitive(q,op)
        if len(q[1])>1:
            op=("conj",1,q[1][-1]);ops2.append(op);q=primitive(q,op)
        assert q==(p[1],p[0])
        ops2.extend((op[0],1-op[1],*op[2:]) for op in ops)
        records.append(mk_record("symmetry",control,ops2,parent=i,parent_s_len=len(path)))
        allops=[(x,3-x,s) for x in (1,2) for s in (-1,1)]
        seqs=[seq for d in (1,2,3) for seq in itertools.product(allops,repeat=d)]
        rng.shuffle(seqs); hits=0
        for seq in seqs:
            image=tuple(cyc(transform(w,seq)) for w in p)
            key=canonical(image)
            reason=("cap" if max(map(len,image))>L else
                    "length" if abs(flatlen(image)-flatlen(p))>4 else
                    "seen" if key in seen else None)
            if reason:
                refusals[reason]=refusals.get(reason,0)+1;continue
            image,iw=elementary_transport(p,path,seq)
            assert canonical(image)==key
            records.append(mk_record("image",image,iw,parent=i,parent_s_len=len(path),automorphism=seq))
            seen.add(key);hits+=1
            if hits==3:break
        # Controls selected without learner evaluation from unselected known roots.
        controls=[j for j in inds if j not in chosen and j!=i]
        j=min(controls,key=lambda j:(abs(flatlen(roots[j])-flatlen(p))+abs(int(solve_data["path_lengths"][j])-len(path)), abs(flatlen(roots[j])-flatlen(p)),j))
        cp=roots[j];cpath=[int(x) for x in solve_data["best_paths"][j][:solve_data["path_lengths"][j]]]
        cgoal,cops,_=replay(cp,cpath);assert trivial(cgoal)
        records.append(mk_record("unrelated",cp,cops,parent=i,source=j,parent_s_len=len(path),native_witness=cpath))
    d=dict(seed=20261128,parents=chosen,records=records,refusals=refusals)
    Path(output).write_text(json.dumps(d,separators=(",",":")))
    return d

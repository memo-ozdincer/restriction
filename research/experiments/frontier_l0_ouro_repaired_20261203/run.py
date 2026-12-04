import argparse,collections,hashlib,json,pathlib,platform,random,time
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
DEMO_A='Find the result of the arithmetic expression, then change it as directed.\n2 + 1 = ?\nAdd 1 to that result.\nFinal answer: 4\n5 - 1 = ?\nSubtract 2 from that result.\nFinal answer: 2\n'
DEMO_B='Compute the following unfinished calculation. Use its result for the next instruction.\n1 + 2 = 3\n6 - 2 = 4\n'
DEMO_C='>>> a = 2\n>>> b = a\n>>> print(b + 2)\n4\n>>> b = 3\n>>> a = b\n>>> a = 5\n>>> print(a + 1)\n6\n'
def arithmetic(seed,n,depth):
 r=random.Random(seed); out=[]; seen=set()
 while len(out)<n:
  m=r.randrange(2,8); o=r.choice([v for v in range(2,8) if v!=m]); hs=[]
  for target in (m,m,o):
   while True:
    a=r.randrange(2,8); ds=[r.choice([-1,1]) for _ in range(depth-1)]; vals=[a+sum(ds[:i]) for i in range(depth)]; d=target-vals[-1]
    if min(vals)<0 or max(vals)>9 or d not in [-2,-1,1,2]:continue
    e=str(a)+''.join(f' {"+" if v>0 else "-"} {abs(v)}' for v in ds+[d]);
    if e not in hs:break
   hs.append(e)
  if tuple(hs) in seen:continue
  seen.add(tuple(hs)); out.append(dict(mid=[m,m,o],histories=hs,depth=depth))
 return out
def copies(seed,n,depth):
 r=random.Random(seed); out=[]; seen=set()
 while len(out)<n:
  m=r.randrange(2,8);o=r.choice([v for v in range(2,8) if v!=m]); hs=[]
  for target in (m,m,o):
   while True:
    init={k:r.randrange(2,8) for k in 'xyz'}; cur=init.copy(); lines=[f'{k} = {v}' for k,v in init.items()]
    for i in range(depth):
     dst,src=r.sample('xyz',2); cur[dst]=cur[src];lines.append(f'{dst} = {src}')
    e=''.join(f'>>> {line}\n' for line in lines)
    if cur['x']==target and e not in hs and e not in seen:break
   hs.append(e)
  if tuple(hs) in seen:continue
  seen.add(tuple(hs));out.append(dict(mid=[m,m,o],histories=hs,depth=depth))
 return out
def render(kind,history,delta):
 if kind=='A':
  p=DEMO_A+history+' ='; s=' ?\n'+('Add +1 to' if delta==1 else 'Add -1 to')+' that result.\nFinal answer:'
 elif kind=='B':
  p=DEMO_B+history+' =';s='\nAdd '+('+1' if delta==1 else '-1')+' to the result of the unfinished calculation above.\nFinal answer:'
 else:
  p=DEMO_C+history+'>>> print(x)\n';s='>>> print(x '+('+' if delta==1 else '-')+' 1)\n'
 return p,s
def make(tok):
 out={}; orig=pathlib.Path('old_histories.json'); excluded=set(json.loads(orig.read_text())) if orig.exists() else set()
 for kind,seed in [('A',48121),('B',48131),('C',48141)]:
  out[kind]=[]
  for i,depth in enumerate([2,8]):
   # Exclusion only of identical complete rendered primary histories, not component subexpressions.
   fams=(copies if kind=='C' else arithmetic)(seed+i,128 if kind=='A' else 32,depth)
   if kind=='A':
    # Old family bank exclusion by full history tuple; no scoring or model output consulted.
    fams=[f for f in fams if '|'.join(f['histories']) not in excluded][:32]
    assert len(fams)==32,'old family collision; structural unqualified'
   for f in fams:
    ps=[];ids=[];gold=[]
    for hist,m in zip(f['histories'],f['mid']):
     for delta in [1,-1]:
      p,s=render(kind,hist,delta);a=tok.encode(p,add_special_tokens=False); b=tok.encode(p+s,add_special_tokens=False)
      assert b[:len(a)]==a,(kind,a,b)
      ps.append(a);ids.append(b);gold.append(m+delta)
    assert len(set(map(len,ps)))==1 and len(set(map(len,ids)))==1,(kind,list(map(len,ps)),list(map(len,ids)))
    f.update(prefix_ids=ps,ids=ids,gold=gold,marker=len(ps[0])-1)
   out[kind].append(dict(depth=depth,families=fams))
 return out

def native_correct(r):return r['exact']
def score(tok,logits,gold):
 x=logits.float(); top=int(x.argmax()); text=tok.decode([top]); p=float(x.softmax(-1)[top]); gids=set(a[0] for a in [tok.encode(str(gold),add_special_tokens=False),tok.encode(' '+str(gold),add_special_tokens=False)] if len(a)==1 and tok.decode(a).strip()==str(gold));return dict(id=top,text=text,p=p,gold_p=float(x.softmax(-1)[list(gids)].sum()),exact=text.strip()==str(gold),semantic=text.strip() in list('0123456789'))

def run(args):
 started=time.time();tok=AutoTokenizer.from_pretrained(args.model,trust_remote_code=True);bank=make(tok)
 if args.preflight:
  pathlib.Path(args.out).write_text(json.dumps(bank,indent=2));print({k:[(p['depth'],len(p['families']),len(p['families'][0]['ids'][0]),p['families'][0]['marker']) for p in v] for k,v in bank.items()});return
 mod=AutoModelForCausalLM.from_pretrained(args.model,trust_remote_code=True,torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval();mod.requires_grad_(False)
 emb=mod.get_input_embeddings().weight;work=collections.Counter(); parity={}
 def fwd(ids,mask,last,marker,patch=None):
  calls=0
  def hook(m,inp,out):
   nonlocal calls
   age=calls;calls+=1
   if age==1 and patch is not None:
    out=out.clone();out[:,marker,:]=patch
   return out
  h=mod.model.norm.register_forward_hook(hook)
  try:_,states,gates=mod.model(input_ids=ids,attention_mask=mask,use_cache=False)
  finally:h.remove()
  assert calls==4
  ix=torch.arange(len(ids),device='cuda');return mod.lm_head(states[-1][ix,last]).float(),[s[:,marker,:] for s in states]
 def generate(seqs,gold,marker,patch=None,mode='native'):
  cur=[list(s) for s in seqs]; rec=[dict(gold=g,tokens=[],steps=[]) for g in gold]; live=list(range(len(cur))); z=None; marker_logits=None
  for k in range(4):
   if not live:break
   l=[cur[j] for j in live];lens=torch.tensor([len(s) for s in l],device='cuda');ids=torch.zeros((len(l),int(lens.max())),dtype=torch.long,device='cuda')
   for i,s in enumerate(l):ids[i,:len(s)]=torch.tensor(s,device='cuda')
   mask=(torch.arange(ids.shape[1],device='cuda')[None,:]<lens[:,None]); pp=None if patch is None else patch[live];log,states=fwd(ids,mask,lens-1,marker,pp);work[mode]+=int(ids.numel()*96)
   if k==0 and mode.startswith('native_') and mode not in parity:
    right=torch.nn.functional.pad(ids,(0,1),value=0); rm=torch.nn.functional.pad(mask,(0,1),value=False); st=mod(input_ids=right,attention_mask=rm,use_cache=False).logits; st=st[torch.arange(len(right),device='cuda'),lens-1].float(); manual,_=fwd(right,rm,lens-1,marker); parity[mode]={'stock_manual_max_abs':float((st-manual).abs().max()),'stock_argmax_equal':bool(torch.equal(st.argmax(-1),manual.argmax(-1))),'padded_unpadded_argmax_equal':bool(torch.equal(manual.argmax(-1),log.argmax(-1))),'padded_unpadded_max_abs':float((manual-log).abs().max())}; assert parity[mode]['stock_argmax_equal'] and parity[mode]['padded_unpadded_argmax_equal'];work['stock_parity']+=int(right.numel()*96*2)
   if k==0:
    z=states; marker_logits=[mod.lm_head(v).float() for v in states]
   nxt=[]
   for i,j in enumerate(live):
    sc=score(tok,log[i],gold[j]);r=rec[j];r['steps'].append(sc);r['tokens'].append(sc['id']);cur[j].append(sc['id']);txt=tok.decode(r['tokens']);r['text']=txt
    if txt.strip() or sc['id']==tok.eos_token_id or k==3:
     r['exact']=txt.strip()==str(gold[j]);r['semantic']=txt.strip() in list('0123456789');r['stop']='content' if txt.strip() else 'bound/eos';r['first_exact']=r['steps'][0]['exact']
    else:nxt.append(j)
   live=nxt
  return rec,z,marker_logits
 def family_eval(kind,p):
  cache=[]; rs=[]
  for fam in p['families']:
   n,z,ls=generate(fam['ids'],fam['gold'],fam['marker'],mode='native_'+kind); rec=dict(**fam,native=n)
   if kind!='A':
    mids=[m for m in fam['mid'] for _ in [0,1]];q,zp,lsp=generate(fam['prefix_ids'],mids,fam['marker'],mode='prefix_'+kind); rec.update(prefix=q,marker_preds=[[score(tok,x,m) for x,m in zip(l,mids)] for l in ls],causal_max=[float((a-b).abs().max()) for a,b in zip(z,zp)],suffix_invariant_max=[float((a[::2]-a[1::2]).abs().max()) for a in z]);cache.append((z[1],ls[1]))
   rs.append(rec)
  acc=sum(r['exact'] for q in rs for r in q['native'])/(6*len(rs));out=dict(depth=p['depth'],accuracy=acc,rows=rs)
  if kind!='A':
   out['prefix_accuracy']=sum(r['exact'] for q in rs for r in q['prefix'])/(6*len(rs));out['prefix_pair_discrimination']=sum(q['prefix'][0]['exact'] and q['prefix'][4]['exact'] for q in rs)/len(rs);out['same_slot_final_digit_coverage']=sum(r['semantic'] for q in rs for r in q['marker_preds'][-1])/(6*len(rs));out['causal_max']=max(max(q['causal_max']+q['suffix_invariant_max']) for q in rs)
  print(kind,p['depth'],{k:v for k,v in out.items() if k!='rows'},flush=True);return out,cache
 output=dict(pinned_model=args.model,torch=torch.__version__,gpu=torch.cuda.get_device_name(),panels={},work={});cache={}
 def save():output['work']=dict(work);output['parity']=parity;output['elapsed']=time.time()-started;output['peak_gpu']=torch.cuda.max_memory_allocated();pathlib.Path(args.out).write_text(json.dumps(output,indent=2))
 def qual(kind):return all(p['accuracy']>=.8 for p in output['panels'][kind])
 def sem(kind):return qual(kind) and all(p['prefix_accuracy']>=.8 and p['prefix_pair_discrimination']>=.8 and p['causal_max']<=.05 for p in output['panels'][kind])
 with torch.inference_mode():
  for kind in ['A','B','C']:
   if kind=='C' and qual('A') and sem('B'):break
   result=[]; ca=[]
   for p in bank[kind]:r,c=family_eval(kind,p);result.append(r);ca.append(c)
   output['panels'][kind]=result;cache[kind]=ca;save()
  target='B' if sem('B') else ('C' if 'C' in output['panels'] and sem('C') else None);output['qualified_target']=target;save()
  if target is None:return
  gen=torch.Generator(device='cuda').manual_seed(48199)
  def normed(x,z):return (x.float()*z.float().norm(dim=-1,keepdim=True)/x.float().norm(dim=-1,keepdim=True).clamp_min(1e-12)).to(z.dtype)
  diff_idx=[4,5,4,5,0,1];same_idx=[2,3,0,1,4,5]
  for p,ca in zip(output['panels'][target],cache[target]):
   for r,(z,l) in zip(p['rows'],ca):
    other=z[diff_idx];diff=other.float()-z.float();rand=torch.randn(z.shape,device='cuda',generator=gen);rand=normed(rand,diff);random_patch=(z.float()+rand.float()).to(z.dtype); arms={'noop':z,'same':z[same_idx],'same_norm':normed(z[same_idx],z),'different':other,'different_norm':normed(other,z),'random':random_patch,'random_norm':normed(random_patch,z)};r['counterfactual_gold']=[r['gold'][i] for i in diff_idx];r['arms']={}
    for k,v in arms.items(): rr,_,_=generate(r['ids'],r['gold'],r['marker'],patch=v,mode='swap_'+k);r['arms'][k]=rr
    assert [x['tokens'] for x in r['arms']['noop']]==[x['tokens'] for x in r['native']]
   eligible=[(r,i) for r in p['rows'] for i in [0,1,4,5] if r['native'][i]['exact']]; cf=lambda arm:sum(r['arms'][arm][i]['text'].strip()==str(r['counterfactual_gold'][i]) for r,i in eligible)/max(1,len(eligible));p['causal_scores']={k:cf(k) for k in ['noop','different','different_norm','random','random_norm']};p['causal_eligible']=len(eligible); same_eligible=[(r,i) for r in p['rows'] for i in [0,1,2,3] if r['native'][i]['exact']]; p['same_factual_scores']={k:sum(r['arms'][k][i]['exact'] for r,i in same_eligible)/max(1,len(same_eligible)) for k in ['noop','same','same_norm','random','random_norm']};p['same_eligible']=len(same_eligible);p['causal_pass']=bool(eligible and p['causal_scores']['different']-max(p['causal_scores']['noop'],p['causal_scores']['random'])>=.2);save()
   # Only causal-qualified panels and actual marker-semantic coverage are eligible for L0c.
   if p['causal_pass'] and p['same_slot_final_digit_coverage']>=.8:
    for r,(z,l) in zip(p['rows'],ca):
     hard=emb[l.argmax(-1)];soft=(l.softmax(-1)@emb.float()).to(z.dtype)
     for k,v in [('hard_norm',normed(hard,z)),('soft_norm',normed(soft,z))]:rr,_,_=generate(r['ids'],r['gold'],r['marker'],patch=v,mode=k);r['arms'][k]=rr
    save()
  output['causal_qualified']=any(p['causal_pass'] for p in output['panels'][target]);save()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--model',required=True);p.add_argument('--out',required=True);p.add_argument('--preflight',action='store_true');run(p.parse_args())

import re,html,hashlib,json,math,itertools,sys,urllib.request,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
base=Path(__file__).resolve().parent
url='https://aeb.win.tue.nl/codes/'
def panel(text):
    tables={}
    for m in re.finditer(r'<h3>[^<]*?(?:[Vv]alues|[Bb]ounds)[^<]*?A\(n,(\d+),(\d+)\)[^<]*</h3>(.*?)</table>',text,re.S):
        d,w=map(int,m.groups()[:2]);cells={}
        ar=[]
        for rr in re.findall(r'<tr[^>]*>(.*?)</tr>',m[3],re.S|re.I):
            raw=re.findall(r'<td[^>]*>(.*?)</td>',rr,re.S|re.I)
            plain=[re.sub(r'<[^>]*>','',re.sub(r'<sup>.*?</sup>','',c,flags=re.S)).strip() for c in raw]
            if not raw or not any(plain):continue
            if ar:
                if len(ar)!=len(raw):ar=[];continue
                for n,v,entry in zip(ar,plain,raw):
                    lo=re.match(r'^(\d+)',v)
                    if not lo:continue
                    link=re.search(r'href="(cwc/[^"]+)"',entry)
                    high=re.search(r'-(\d+)',v)
                    cells[n]=(int(lo[1]),int(high[1]) if high else None,link[1] if link else None)
                ar=[]
            elif all(v.isdigit() for v in plain):
                nums=[int(v) for v in plain]
                if nums==list(range(nums[0],nums[0]+len(nums))):ar=nums
        if cells:tables[(d,w)]=cells
    rows=[]
    for (d,w),cells in tables.items():
        for n,(size,h,link) in cells.items():
            if n-1 not in cells or not link or not (29<=n<=63) or size>600:continue
            tar,hi,_=cells[n-1]
            if hi is None or hi<=tar:continue
            deficit=tar+1-(size-size*w//n)
            if deficit>10:continue
            rows.append(dict(n=n,d=d,w=w,source=size,target=tar,upper=hi,deficit=deficit,path=link))
    rows.sort(key=lambda s:(s['deficit'],s['source'],s['n'],s['d'],s['w']))
    res=rows[:16];extra=[r for r in rows if (r['n'],r['d'],r['w'])==(32,8,6)]
    for r in extra:
        if r not in res:res.append(r)
    return res
def get(row):
    path=base/'shortening_sources'/Path(row['path']).name
    if not path.is_file():
        try:
            with urllib.request.urlopen(url+row['path'],timeout=12) as r:path.write_bytes(r.read())
        except OSError as e:return None,str(e)
    return path.read_bytes(),None
def decode(data,n,w,size):
    t=data.decode(errors='replace').strip();lines=t.splitlines()
    if lines[0].strip().upper()=='$BASE=16': return [int(s,16) for s in lines[1:] if s.strip()]
    binary=[int(line[::-1],2) for line in lines if re.fullmatch(r'[01]{'+str(n)+'}',line)]
    if binary:
        if not lines[0].startswith('$'):return binary
        gens=[]
        if lines[0].startswith('$EXEC cycle'):
            lens=list(map(int,lines[0].split()[2:])) or [n]
            if len(lens)==1 and n%lens[0]==0:lens*=n//lens[0]
            if sum(lens)!=n:return []
            perm=[];offset=0
            for k in lens:
                perm.extend(offset+(j+1)%k for j in range(k));offset+=k
            gens.append(perm)
        elif lines[0].startswith('$EXEC orbit'):
            for line in lines[1:]:
                if '..' in line:break
                perm=list(range(n))
                for block in re.findall(r'\(([^)]*)\)',line):
                    cyc=list(map(int,block.split(',')))
                    for i,j in zip(cyc,cyc[1:]+cyc[:1]):perm[i]=j
                gens.append(perm)
        else:return []
        reached=set(binary);stack=list(reached)
        while stack and len(reached)<=size:
            word=stack.pop()
            for perm in gens:
                new=sum(1<<perm[i] for i in range(n) if word>>i&1)
                if new not in reached:reached.add(new);stack.append(new)
        return sorted(reached)
    # Explicit coordinate lists, sometimes with an initial size metadata line.
    blocks=[]
    for l in lines:
        if re.fullmatch(r'[\s\d,;{}\[\]().]+',l):
            t=[int(i) for i in re.findall(r'\d+',l)]
            if len(t)==w:blocks.append(t)
    if len(blocks)==size:
        offset=0 if min(min(b) for b in blocks)==0 else 1
        return [sum(1<<(p-offset) for p in b) for b in blocks]
    return []
if __name__=='__main__':
    txt=Path('/tmp/rrl-consequence-Andw.html').read_bytes();rows=panel(txt.decode('latin1'));(base/'shortening_sources').mkdir(exist_ok=True)
    with ThreadPoolExecutor(12) as pool:files=list(pool.map(get,rows))
    print('total',len(rows),flush=True)
    for r,(buf,err) in zip(rows,files):
        if not buf:r['skip']=err;continue
        r['sha256']=hashlib.sha256(buf).hexdigest()
        c=decode(buf,r['n'],r['w'],r['source'])
        if len(c)!=r['source'] and buf.startswith(b'$EXEC orbit'):
            lines=buf.decode().splitlines()
            opposite='\n'.join(l[::-1] if len(l)==r['n'] and set(l)<=set('01') else l for l in lines)
            c=decode(opposite.encode(),r['n'],r['w'],r['source'])
            r['generator_coordinate_order']='reversed relative to text'
        if len(c)!=r['source']:
            r['skip']='unsupported source representation';print(r['path'],repr(buf[:80]));continue
        r['words']=c
    (base/'shorten_panel.json').write_text(json.dumps(dict(table_sha256=hashlib.sha256(txt).hexdigest(),rows=rows)))

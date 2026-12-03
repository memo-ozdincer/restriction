import gzip,json,subprocess,time
from pathlib import Path
from portfolio import exact
D=Path(__file__).resolve().parent
SRC=D.parent/'alphacnot_deep_20261203/larger'
def main():
    gold=json.load(gzip.open(SRC/'8-raw.json.gz'))['gold']
    candidates=json.load(gzip.open(D/'portfolio_rows.json.gz'))
    old=[candidates[i*50:i*50+50] for i in range(100)]
    fresh=json.load(gzip.open(D/'fresh.json.gz'))
    groups=[('gold',gold,old),('fresh',fresh['gold'],fresh['cells']['50']['rows'])]
    payload=[];annotations=[]
    for name,gs,panel in groups:
        for i,row in enumerate(panel):
            for j,r in enumerate(row):
                if not r.get('solved',r.get('status')=='solved'):continue
                seq=r['seq']
                payload.append(' '.join(map(str,[8,41817+i*50+j,len(seq),*seq])))
                annotations.append((name,i,j,gs[i]))
    start=time.monotonic()
    proc=subprocess.run(['/tmp/consequence-windows5'],input='\n'.join(payload)+'\n',text=True,capture_output=True,check=True)
    elapsed=time.monotonic()-start
    rows=[];it=iter(proc.stdout.splitlines())
    for name,i,j,gs in annotations:
        record=dict(panel=name,root=i,proposal=j)
        for arm in ('retime','contiguous','random'):
            z=json.loads(next(it));exact(gs,z['seq'])
            record[arm]={k:z[k] for k in ('seq','us','probes')}
        rows.append(record)
    outputs={}
    for name,_,_ in groups:
        panel=[[] for _ in range(100)]
        for row in rows:
            if row['panel']==name:panel[row['root']].append(row)
        for K in (4,8,16,50):
            for arm in ('retime','contiguous','random'):
                lens=[min(len(r[arm]['seq']) for r in rr if r['proposal']<K) for rr in panel]
                outputs[f'{name}-{K}-{arm}']=dict(lengths=lens,mean=sum(lens)/100)
    print(elapsed,{k:v['mean'] for k,v in outputs.items()},flush=True)
    with gzip.GzipFile(D/'five.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(rows=rows,seconds=elapsed,outputs=outputs),separators=(',',':')).encode())
if __name__=='__main__':main()

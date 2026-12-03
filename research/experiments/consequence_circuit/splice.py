import gzip,json,subprocess
from pathlib import Path
from portfolio import exact

D=Path(__file__).resolve().parent
def main():
    archived=json.load(gzip.open(D/'portfolio_rows.json.gz'))
    benchmark=json.load(gzip.open(D.parent/'alphacnot_deep_20261203/larger/8-raw.json.gz'))['gold']
    fresh=json.load(gzip.open(D/'fresh.json.gz'))
    panels=[('gold',benchmark,[archived[i*50:i*50+50] for i in range(100)]),('fresh',fresh['gold'],fresh['cells']['50']['rows'])]
    result=[]
    for name,gold,group in panels:
        for K in [16,50]:
            for inp in ['seq','retime']:
                for cap in [0,4096]:
                    payload=[]
                    for row in group:
                        words=[]
                        for a in row[:K]:
                            ok=a.get('solved',a.get('status')=='solved')
                            s=(a['seq'] if inp=='seq' else a[inp]['seq']) if ok else []
                            words.append(' '.join(map(str,[len(s),*s])))
                        payload.append(f'{K} {cap} '+' '.join(words))
                    proc=subprocess.run(['/tmp/consequence-splice'],input='\n'.join(payload)+'\n',text=True,capture_output=True,check=True)
                    roots=list(map(json.loads,proc.stdout.splitlines())); win=0; saved=0
                    for i,(rr,g,row) in enumerate(zip(roots,gold,group)):
                        path=[a for a,j in rr['route']]; exact(g,path); rr['seq']=path
                        orig=min(len(a['seq'] if inp=='seq' else a[inp]['seq']) for a in row[:K] if a.get('solved',a.get('status')=='solved'))
                        rr['saved']=orig-len(path);assert rr['saved']>=0
                        win+=rr['saved']>0;saved+=rr['saved']
                    result.append(dict(name=name,K=K,input=inp,cap=cap,roots=roots))
                    print(name,K,inp,cap,win,saved,sum(len(r['seq']) for r in roots),sum(r['us'] for r in roots)/1e6,flush=True)
    with gzip.GzipFile(D/'splice.json.gz','wb',mtime=0) as f:f.write(json.dumps(result,separators=(',',':')).encode())
if __name__=='__main__':main()

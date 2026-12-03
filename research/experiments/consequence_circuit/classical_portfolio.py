import gzip,json,subprocess
from portfolio import D,src,exact
def main():
    pmh=json.load(gzip.open(src/'8-pmh_raw.json.gz'))
    gold=json.load(gzip.open(src/'8-raw.json.gz'))['gold']
    payload=[]
    for i,row in enumerate(pmh):
        for j,r in enumerate(row[1:]):
            q=[8*c+t for c,t in r['sequence']];payload.append(' '.join(map(str,[8,41817+i*50+j,len(q),*q])))
    p=subprocess.run(['/tmp/consequence-windows5','--retime-server'],input='\n'.join(payload)+'\n',text=True,capture_output=True,check=True)
    lines=iter(p.stdout.splitlines());assert next(lines)=='READY';rows=[]
    for i in range(100):
        rr=[]
        for j in range(50):
            x=json.loads(next(lines));exact(gold[i],x['seq']);rr.append(x['seq'])
        rows.append(rr)
    print({k:sum(min(map(len,r[:k])) for r in rows)/100 for k in [4,8,16,50]})
    with gzip.GzipFile(D/'pmh5.json.gz','wb',mtime=0) as f:f.write(json.dumps(rows,separators=(',',':')).encode())
if __name__=='__main__':main()

from parity import *
class Compiler:
    def __init__(self):
        source=E/'consequence_circuit/windows.cpp'
        self.exe=Path('/tmp/paper1-parity-windows5')
        t=time.monotonic();subprocess.run(['c++','-std=c++17','-O3','-DLOCAL_WIDTH=5',str(source),'-o',str(self.exe)],check=True);self.build=time.monotonic()-t
        t=time.monotonic();self.proc=subprocess.Popen([str(self.exe),'--retime-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        assert self.proc.stdout.readline().strip()=='READY';self.startup=time.monotonic()-t
    def call(self,seq,seed):
        self.proc.stdin.write(' '.join(map(str,[8,seed,len(seq),*seq]))+'\n');self.proc.stdin.flush()
        r=json.loads(self.proc.stdout.readline())['seq'];assert len(r)<=len(seq);return r
    def chunk(self,gates,n):
        wires=sorted({x for a in gates for x in divmod(a,n)})
        if len(wires)<2:return []
        code=[8*wires.index(a//n)+wires.index(a%n) for a in gates];ans=self.call(code,1)
        if any(a//8>=len(wires) or a%8>=len(wires) for a in ans):return gates
        return [n*wires[a//8]+wires[a%8] for a in ans]
    def sweep(self,seq,n):
        out,chunk,used=[],[],set()
        for a in seq:
            new=set(divmod(a,n))
            if len(used|new)>8:out.extend(self.chunk(chunk,n));chunk,used=[],set()
            chunk.append(a);used|=new
        out.extend(self.chunk(chunk,n));return out
    def compile(self,seq,n,seed):
        if n==8:return self.call(seq,seed)
        while True:
            start=len(seq);seq=self.sweep(seq,n);seq=self.sweep(seq[::-1],n)[::-1]
            assert len(seq)<=start
            if len(seq)==start:return seq

def main():
    ap=argparse.ArgumentParser();ap.add_argument('methods',nargs='+');args=ap.parse_args();c=Compiler()
    for m in args.methods:
        data=read(H/f'{m}.json.gz');t0=time.monotonic()
        for panel in data['panels']:
            n=panel['n'];t0=time.monotonic()
            for i,r in enumerate(panel['rows']):
                x=np.array(r['root']['matrix'],np.uint8)
                for j,item in enumerate([r['default'],*r['frames']]):
                    if 'best' not in item:continue
                    path=item['best']['seq'];verify(x,path);t=time.monotonic()
                    comp=c.compile(path,n,41817+50*i+max(j-1,0));verify(x,comp)
                    item['compiled']=comp;item['compile_seconds']=time.monotonic()-t
            panel['compile_wall']=time.monotonic()-t0
            print(m,panel['name'],round(panel['compile_wall'],2),flush=True)
        data.update(compiler_build_seconds=c.build,compiler_startup_seconds=c.startup)
        with gzip.GzipFile(H/f'{m}_compiled.json.gz','wb',mtime=0) as f:f.write(json.dumps(data,separators=(',',':')).encode())
    c.proc.stdin.close();assert c.proc.wait()==0
if __name__=='__main__':main()

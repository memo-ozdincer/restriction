"""Mechanically adapt archived rewrite machinery, preserving all old hash tokens."""
from pathlib import Path
import sys,subprocess,json,hashlib
P=Path(__file__).resolve().parent;SRC=P.parent.parent/'alchemy_compression'/'run.cpp'
N=int(sys.argv[1]);assert N in (5,6,8);line=len(sys.argv)>2 and sys.argv[2]=='line';tag=str(N)+('_line' if line else '')
s=SRC.read_text().replace('N=4,G=12','N='+str(N)+',G='+('2*(N-1)' if line else 'N*(N-1)')).replace('int offset[4]={0,1,13,157};','int offset[4]={0,1,1+G,1+G+G*G};')
a=s.index('uint64_t permutation(');b=s.index('void init()',a)
s=s[:a]+'''uint64_t matrix(const Word &w){
    std::array<unsigned,N> row{};for(int i=0;i<N;i++)row[i]=1u<<i;
    for(int g:w)row[dst[g]]^=row[src[g]];
    uint64_t out=0;for(int i=0;i<N;i++)out|=uint64_t(row[i])<<(i*N);return out;
}
uint64_t permutation(const Word&w){return matrix(w);}
'''+s[b:]
s=s.replace('int labels[4]={-1,-1,-1,-1},n=0;','int labels[N],n=0; Hash(){std::fill(labels,labels+N,-1);}')
s=s.replace('num(labels[s]*4+labels[d]);','int a=labels[s],b=labels[d];num(a<4&&b<4?a*4+b:100+a*N+b);')
s=s.replace('int main(int argc,char**argv){','int archived_main(int argc,char**argv){')
if line:s=s.replace('if(s!=d){src[g]=s;dst[g]=d;g++;}', 'if(std::abs(s-d)==1){src[g]=s;dst[g]=d;g++;}')
# New harness included exactly, all native action and scoring code above unchanged except listed adaptations.
s+=(P/'wider_harness.cpp').read_text()
f=Path('/tmp')/f'cnot_wider_{tag}.cpp';f.write_text(s);print('adapted_source_sha256',hashlib.sha256(s.encode()).hexdigest(),flush=True)
subprocess.run(['clang++','-O3','-std=c++17',str(f),'-o',str(f.with_suffix(''))],check=True)
subprocess.run([str(f.with_suffix('')),'/tmp/cnot_discovery_weights.txt',str(P/f'wider{tag}_raw.jsonl')],check=True)

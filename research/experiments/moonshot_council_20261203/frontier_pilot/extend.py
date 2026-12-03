"""Reproduce the pre-submission 64-board singles-stall 6x6 diagnostic extension."""
import argparse,json,random,time
from pathlib import Path
from data import sample_bank,solve,singles,valid

def main():
 p=argparse.ArgumentParser();p.add_argument('bank');a=p.parse_args();path=Path(a.bank);j=json.loads(path.read_text())
 assert 'hold6_stall' not in j['data']
 seen={tuple(g) for k,t in j['data'].items() if t['n']==6 for g in t['boards']};rng=random.Random(84040);b=[];attempt=0
 while len(b)<64:
  arr=sample_bank(rng,6,2,3,512,[22,23,24,25,26],seen);attempt+=512
  b.extend(g for g in arr if not valid(singles(g,6,2,3)[0],g,6,2,3))
 b=b[:64];j['data']['hold6_stall']=dict(n=6,br=2,bc=3,boards=b,generated_attempts=attempt)
 rec=[]
 for g in b:
  st=time.monotonic();ans,calls=solve(g,6,2,3,2);dt=time.monotonic()-st;ss,rounds=singles(g,6,2,3)
  assert len(ans)==1 and valid(ans[0],g,6,2,3) and not valid(ss,g,6,2,3)
  rec.append(dict(singles_valid=False,singles_rounds=rounds,search_calls=calls,seconds=dt,blanks=g.count(0)))
 j['classical']['hold6_stall']=rec;path.write_text(json.dumps(j,separators=(',',':'))+'\n')
if __name__=='__main__':main()

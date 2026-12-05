from run import *
import tempfile
def main():
 d=json.load(gzip.open(P/'results.json.gz','rt'));audit=json.loads((P/'audit.json').read_text()) if (P/'audit.json').exists() else []
 done={(x['name'],x['id']) for x in audit}
 for rec in d['records']:
  name=rec['name'];src=SRC/rec['input_path'];assert digest(src)==rec['source_sha'];w=json.load(gzip.open(P/(name+'-witnesses.json.gz'),'rt'))
  with tempfile.TemporaryDirectory(prefix='p1abc-audit-') as tmp:
   seen=set()
   for j,v in w.items():
    p=pathlib.Path(tmp)/'candidate.blif';p.write_text(v);r=rec['candidates'][int(j)]
    assert digest(p)==r['final_sha']
    if tuple(r['final']) in seen:continue
    seen.add(tuple(r['final']))
    if (name,int(j)) in done:continue
    st,out,dt=invoke('cec -s '+str(src)+' '+str(p),timeout=10) # SAT-only check, independent of original FRAIG reduction
    # Large transformed equivalence can timeout under SAT-only; retain unknown separately.
    ok=st==0 and 'Networks are equivalent' in out
    audit.append(dict(name=name,id=int(j),passed=ok,seconds=dt,log=out))
    (P/'audit.json').write_text(json.dumps(audit))
 print('SAT-only independent rechecks',sum(x['passed'] for x in audit),'/',len(audit))
if __name__=='__main__':main()

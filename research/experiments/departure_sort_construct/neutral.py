import json,subprocess,gzip
from pathlib import Path
from reduce import pack
from adjudicate import read, data, go, counterexample, execute
here=Path(__file__).resolve().parent

def screen(tag,name,mode):
    cmd=['/tmp/rrl-construction-swaps'] + (['neutral'] if mode else [])
    with (here/f'{tag}.in').open('rb') as f:
        output=subprocess.check_output(cmd,stdin=f)
    with gzip.open(here/f'{name}.edits.gz','wb') as f:f.write(output)
    return output.decode().splitlines()

def run(n):
    tag=str(n);ow=f'{n}neutral'
    _,net,_=read(tag);gates=[(t,e) for t,l in enumerate(net) for e in l]
    seen={pack(n,[e for _,e in gates])}; found=[]; neutral=[];extra=[]; initial=0; passed_static=0
    for line in screen(tag,ow,True):
        left,right=line.split(':');i,j,count,*_=map(int,left.split());initial+=count
        for spec in right.split():
            passed_static+=1
            t,a,b=map(int,spec.split(','));ot,e=gates[i]
            mod=[l.copy() for l in net];mod[ot].remove(e);mod[t].append([a,b])
            fail=next((x for x in extra if execute(x,mod)!=((1<<x.bit_count())-1)<<(n-x.bit_count())),None)
            if fail is not None:continue
            fail=counterexample(n,mod)
            if fail is not None:extra.append(fail);continue
            neutral.append([i,t,a,b])
            canonical=pack(n,[e for l in mod for e in l])
            if canonical in seen:continue
            seen.add(canonical);found.append(dict(edit=[i,t,a,b],network=mod))
    (here/f'{ow}.json').write_text(json.dumps(dict(initial=initial,passed_static=passed_static,neutral=neutral,found=found,extra=extra)))
    print(ow,initial,passed_static,len(neutral),len(found),flush=True)
    for index,model in enumerate(found[:12]):
        run_tag=f'{n}n{index}'
        data(n,model['network'],run_tag);screen(run_tag,run_tag,False)
        if go(run_tag):break

if __name__=='__main__':
    run(28);run(27)

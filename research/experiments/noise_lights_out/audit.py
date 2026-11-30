from pathlib import Path
import json,argparse,statistics as s
import run

def main():
    p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--partial',action='store_true');a=p.parse_args()
    rows=[json.loads(f.read_text()) for f in sorted(Path(a.directory).glob('*.json')) if f.name!='summary.json']
    if not a.partial:
        assert len(rows)==12
        assert {r['config']['seed'] for r in rows}=={42,43,44,45}
        assert {(r['config']['seed'],r['config']['mode']) for r in rows}=={(seed,m) for seed in range(42,46) for m in run.MODES}
    for seed in {r['config']['seed'] for r in rows}:
        sq=[r for r in rows if r['config']['seed']==seed]
        assert len({r['fork_hash'] for r in sq})==1
        for k in ('attempts','ticks_forward','ticks_backward'):
            assert len({r['counts'][k] for r in sq})==1
    out={}
    for mode in sorted({r['config']['mode'] for r in rows}):
        rr=[r for r in rows if r['config']['mode']==mode]
        ev={shape:{t:{k:s.mean(r['eval'][shape][t][k] for r in rr) for k in ('exact','expected_lamps_off','random_baseline')} for t in map(str,run.TICKS)} for shape in rr[0]['eval']}
        out[mode]=ev
        print(mode,{shape:{t:round(v['exact'],5) for t,v in ev[shape].items()} for shape in ev})
    Path(a.directory,'summary.json').write_text(json.dumps(out,indent=2))
    print('paired forks and budget audit complete',len(rows))
if __name__=='__main__':main()

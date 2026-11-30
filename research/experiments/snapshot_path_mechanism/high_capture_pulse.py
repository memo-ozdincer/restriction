"""Read-only pulse timecourse on all high-scoring captured weights."""
import argparse,json
from pathlib import Path
import numpy as np
import audit,corridor

BANK=(88125,64,2,4,6)
TICKS=32
def run(directory,timeline,out):
    table=json.loads(Path(timeline).read_text())['runs']
    S=audit.setup(corridor.bank(*BANK))
    r=np.arange(len(S['x']));true=S['cut'][r,S['correct']];opp=S['cut'][r,1-S['correct']]
    result={'bank':BANK,'selection':'all captures with previous fresh_long18 >=.9','results':{}}
    for name,row in table.items():
        eligible={c['update'] for c in row['captures'] if c['fresh_long18']['exact_mean_success']>=.9}
        if not eligible:continue
        raw=json.loads((Path(directory)/f'{name}.json').read_text())
        for cap in raw['captures']:
            if cap['update'] not in eligible:continue
            P={k:np.asarray(v,dtype='f') for k,v in cap['weights'].items()}
            t=audit.recurrence(P,S,S['x'],18)[-1]
            z=audit.recurrence(P,S,S['xnone'],18)[-1]
            delta=t[r,true]-z[r,true]
            native_pulse=z.copy();native_pulse[r,true]=t[r,true]
            opposite_pulse=z.copy();opposite_pulse[r,opp]=np.clip(z[r,opp]+delta,-1,1)
            cases={'native_pulse':(S['xnone'],native_pulse),'opposite_pulse':(S['xnone'],opposite_pulse),
                'none':(S['xnone'],z),'goal_off_full':(S['xnone'],t),'goal_on_full':(S['x'],t)}
            scores={}
            for key,(obs,h) in cases.items():
                hist=audit.recurrence(P,S,obs,TICKS,h)
                scores[key]=[audit.score(P,S,g)['prob'] for g in hist]
            sep=np.asarray(scores['native_pulse'])-np.asarray(scores['opposite_pulse'])
            metrics={}
            for k,vals in scores.items():
                a=np.asarray(vals)[6:]
                metrics[k]={'max6to32':float(a.max()),'median6to32':float(np.median(a)),'frac_good_6to32':float((a>=.9).mean())}
            metrics['pulse_separation']={'max6to32':float(sep[6:].max()),'median6to32':float(np.median(sep[6:]))}
            key=f'{name}@{cap["update"]}'
            result['results'][key]={'fresh_root18':audit.score(P,S,t),'scores':scores,'metrics':metrics}
            print(key,'off',round(metrics['goal_off_full']['median6to32'],2),'pulse sep',round(metrics['pulse_separation']['max6to32'],2),flush=True)
    Path(out).write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--timeline',default=str(Path(__file__).with_name('timeline.json')));p.add_argument('--out',default=str(Path(__file__).with_name('high_capture_pulse.json')));a=p.parse_args();run(a.directory,a.timeline,a.out)

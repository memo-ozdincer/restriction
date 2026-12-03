"""Independent aggregation of archived logits/terminal outcomes. No torch dependency."""
import json, sys, math, statistics
from pathlib import Path

def panel(data, rows):
    qs=[];ps=[];allok=[];restr=[];overall=[];mass=[]
    for record in data:
        for q,p,l,a,gold,prob in zip(record['q'],record['exit_pdf'],record['logits'],record['full_vocab']['argmax'],record['full_vocab']['gold_id'],record['full_vocab']['full_correct_prob']):
            qs.append(q);ps.append(p);overall.append(sum(x*y for x,y in zip(p,q)))
            allok.append([int(x==gold) for x in a]); ix=len(qs)-1; y=rows[ix]['answer']
            restr.append([int(max(range(10),key=lambda k: score[k])==y) for score in l])
            mass.append([x*y for x,y in zip(p,prob)])
            assert abs(sum(p)-1)<1e-5
            for dd,qq in zip(l,q):
                m=max(dd);actual=math.exp(dd[y]-m)/sum(math.exp(v-m) for v in dd)
                assert abs(actual-qq)<1e-5
    def means(a):return [statistics.mean(x) for x in zip(*a)]
    def pairs(a):return [sum(int(a[i][d] and a[i+1][d]) for i in range(0,len(rows),2) if rows[i]['answer']!=rows[i+1]['answer']) for d in range(4)]
    return dict(n=len(rows),q_mean=means(qs),p_mean=means(ps),joint_Q_mean=statistics.mean(overall),restricted_correct=means(restr),
       full_argmax_correct=means(allok),full_correct_prob_by_depth_joint=means(mass),both_correct_changed_pairs= pairs(restr),
       changed_pairs=sum(rows[i]['answer']!=rows[i+1]['answer'] for i in range(0,len(rows),2)),
       alternate_q_high_low=sum(max(q)>=.75 and min(q)<.3 for q in qs),
       rare_correct_exit=sum(p[d]<.05 and q[d]>=.75 for q,p in zip(qs,ps) for d in range(4)),
       q_d4_lt_3_q_other_ge75=sum(q[-1]<.3 and max(q[:-1])>=.75 for q in qs),
       gate_modes_count=[sum(max(range(4),key=lambda i:p[i])==d for p in ps) for d in range(4)])

def training(a, name):
    occ=[];mixed=0;all_samples=0;depths=[0]*4;reward=0
    for update in a['updates']:
        mixed+=update['mixed_groups'];p0=update['before']['exit_pdf'];q0=update['before']['q'];p1=update['after']['exit_pdf'];q1=update['after']['q']
        for i,(drow,arow,rrow,advrow) in enumerate(zip(update['depth'],update['answers'],update['rewards'],update['adv'])):
            for j,(d,ans,r,adv) in enumerate(zip(drow,arow,rrow,advrow)):
                all_samples+=1;depths[d]+=1;reward+=r
                if r>0 and adv>0:
                    score0=q0[i][d]*(p0[i][d] if name=='joint' else 1)
                    score1=q1[i][d]*(p1[i][d] if name=='joint' else 1)
                    Q0=update['before']['Q'][i] if name=='joint' else q0[i][3]
                    Q1=update['after']['Q'][i] if name=='joint' else q1[i][3]
                    occ.append(dict(t=update['t'],row=i,draw=j,depth=d+1,score0=score0,score1=score1,q0=q0[i][d],q1=q1[i][d],Q0=Q0,Q1=Q1,rare=score0<.05))
    summary=dict(proposals=all_samples,reward_total=reward,mixed_groups=mixed,sampled_depth_count=depths,positive_success_count=len(occ),
      positive_unique_root_count=len({(o['t'],o['row']) for o in occ}),
      score_down=sum(o['score1']<o['score0']-1e-8 for o in occ),
      conditional_q_down=sum(o['q1']<o['q0']-1e-8 for o in occ),
      overall_Q_down=sum(o['Q1']<o['Q0']-1e-8 for o in occ),
      rare_positive_count=sum(o['rare'] for o in occ),
      rare_positive_score_down=sum(o['rare'] and o['score1']<o['score0']-1e-8 for o in occ),
      selected_top_drop=sorted(occ,key=lambda o:o['score1']-o['score0'])[:5])
    if occ:summary['median_score_ratio']=statistics.median(o['score1']/max(o['score0'],1e-30) for o in occ)
    return summary

def main():
    data=json.loads(Path(sys.argv[1]).read_text()); rows=data['data'];out={'metadata':data['metadata']}
    for key,data_key in [('pairs_discovery','discovery'),('heldout','frozen_held'),('ood','frozen_ood')]:
        if data_key in data:out[data_key]=panel(data[data_key],rows[key])
    for name,a in data.get('arms',{}).items():
        out[name]={'training':training(a,name)}
        for key,data_key in [('heldout','held'),('ood','ood')]:
            if data_key in a:out[name][data_key]=panel(a[data_key],rows[key])
        if 'witness' in a:out[name]['witness']=a['witness']
    Path(sys.argv[2]).write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()

from run import *
def summarize(r):
 cs=r['candidates'];valid=[z for z in cs if z['valid']]
 f=pareto([tuple(z['final']) for z in valid]);rows={}
 def cost_gen(q):return sum(z['gen_seconds'] for z in q)
 def cost_final(q):return sum(z.get('finish_seconds',0.)+z.get('cec_seconds',0.) for z in q)
 rank=sorted([z for z in cs if z['raw'] is not None],key=lambda z:(z['raw'][0],z['id']))
 for m,prop,finish_set in [('top4',cs,rank[:4]),('top8',cs,rank[:8]),('all',cs,cs),('fixed',cs[:3],cs[:3])]:
  vs=[z for z in finish_set if z['valid']];p=pareto([tuple(z['final']) for z in vs])
  rows[m]=dict(selected_ids=[z['id'] for z in finish_set],evaluated=len(finish_set),verified=len(vs),recall=(len(f&p)/len(f) if f else None),best=[min(z['final'][i] for z in vs) for i in range(2)] if vs else None,front=sorted(p),generation_seconds=cost_gen(prop),finish_cec_seconds=cost_final(finish_set),total_seconds=cost_gen(prop)+cost_final(finish_set))
 cec_timeout=sum(z.get('cec_log')=='TIMEOUT' for z in cs);cec_undecided=sum('cec_log' in z and not z['valid'] and z['cec_log']!='TIMEOUT' for z in cs)
 return dict(name=r['name'],candidates=len(cs),verified=len(valid),cec_timeout=cec_timeout,cec_other_unknown=cec_undecided,other_fail=sum(not z['valid'] and 'cec_log' not in z for z in cs),arms=rows)
if __name__=='__main__':
 d=json.load(gzip.open(P/'results.json.gz','rt'));r=[summarize(z) for z in d['records']]
 (P/'summary.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))

import json,hashlib,math,statistics,gzip
from pathlib import Path
from collections import defaultdict,Counter
root=Path(__file__).resolve().parents[3]
# root here is research/, repo is parent
repo=root.parent
HERE=Path(__file__).resolve().parent
I=repo/'artifacts/failed-proof-corpora'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def count(r):return int(r['token_count'])
def bad(r):return not r['correct'] and r['failure_class']=='lean_rejected' and not r['timed_out'] and r['verifier_error'] is None
def summary(rs):
 fail=set();seen=set();kept=[];unique=[];dup=[];contr=[];first=None;kfirst=None;rawproofs=Counter()
 for r in rs:
  x=r['proof'];rawproofs[x]+=1;idx=r['candidate_index']
  if first is None and r['correct']:first=idx+1
  if x in fail:
   dup.append(r)
   if r['correct']:contr.append(r)
  else:
   kept.append(r)
   if kfirst is None and r['correct']:kfirst=len(kept)
  if x not in seen:unique.append(r);seen.add(x)
  if bad(r):fail.add(x)
 prior={r['proof'] for r in rs[:64] if bad(r)}
 out=dict(n=len(rs),first=first,kfirst=kfirst,retained=len(kept),duplicate_failed=len(dup),duplicate_failed_tokens=sum(map(count,dup)),total_tokens=sum(map(count,rs)),duplicate_all=len(rs)-len(unique),contr=len(contr),half_duplicate=sum(r['proof'] in prior for r in rs[64:]),half_n=len(rs[64:]),prior_failed_bodies=len(prior))
 for k in [8,16,32,64]:
  base=any(r['correct'] for r in rs[:k])
  y=any(r['correct'] for r in kept[:k]);cens=len(kept)<k and not y
  # Actual raw generations consumed to deliver K accepted or until first correct at <=K; not matched-generation claim.
  end=min(k,len(kept));charge=kept[end-1]['candidate_index']+1 if end else 0
  out[str(k)]=dict(base=base,filtered=y,censored=cens,raw_generations=charge,unique_first_k=len({r['proof'] for r in rs[:k]}))
 if first and kfirst and first>kfirst:
  out['witness']=dict(raw_first_correct_index=first-1,retained_first_correct_index=kfirst-1,prior_duplicates=[r['candidate_index'] for r in dup if r['candidate_index']<first-1],accepted_proposal_id=next(r['proposal_id'] for r in rs if r['candidate_index']==first-1))
 return out
def agg(rows):
 n=len(rows);total=sum(r['n'] for r in rows);tok=sum(r['total_tokens'] for r in rows)
 a=dict(roots=n,proposals=total,failed_duplicate_queries=sum(r['duplicate_failed'] for r in rows),failed_duplicate_tokens=sum(r['duplicate_failed_tokens'] for r in rows),total_tokens=tok,all_duplicate_queries=sum(r['duplicate_all'] for r in rows),contradictions=sum(r['contr'] for r in rows),roots_with_failed_dup=sum(r['duplicate_failed']>0 for r in rows),roots_with_32_failed_dup=sum(r['duplicate_failed']>=32 for r in rows),roots_unsolved128=sum(r['first'] is None for r in rows),duplicate_fail_on_unsolved=sum(r['duplicate_failed'] for r in rows if r['first'] is None),half_repeat=sum(r['half_duplicate'] for r in rows),half_proposals=sum(r['half_n'] for r in rows),half_mass_quantiles=[float(statistics.quantiles([r['half_duplicate']/r['half_n'] for r in rows],n=100,method='inclusive')[i-1]) for i in (25,50,75,90,95)],max_duplicate=max(r['duplicate_failed'] for r in rows))
 a['budgets']={}
 for k in [8,16,32,64]:
  q=[r[str(k)] for r in rows]
  a['budgets'][str(k)]=dict(base=sum(r['base'] for r in q),filter_lower=sum(r['filtered'] for r in q),filter_upper=sum(r['filtered'] or r['censored'] for r in q),censored=sum(r['censored'] for r in q),gains=sum(r['filtered'] and not r['base'] for r in q),losses=sum(r['base'] and not r['filtered'] for r in q),mean_raw_to_k=statistics.mean(r['raw_generations'] for r in q),mean_unique_first_k=statistics.mean(r['unique_first_k'] for r in q))
 return a
def main():
 inv=json.loads((repo/'research/recovery/2026-11-18/evidence-inventory.json').read_text())['files']
 hashes={Path(x['archive_path']).parts[-4]:x['sha256'] for x in inv if '/eval128-' in x['archive_path'] and '/artifacts/proofs/' in x['archive_path']}
 overall={};raw={};proofw={};sources={};keyset=None
 for p in sorted((I/'internal-recovery').rglob('eval128-*/artifacts/proofs/*.jsonl')):
  name=p.parents[2].name;cond=name.split('-')[1];h=sha(p);assert h==hashes[name];sources[str(p.relative_to(repo))]=h
  groups=defaultdict(list)
  with p.open() as f:
   for line in f:
    r=json.loads(line);groups[(r['theorem_name'],r['theorem_statement'],r['context'])].append(r)
  assert len(groups)==467 and sum(map(len,groups.values()))==59904
  if keyset is None:keyset=set(groups)
  else:assert keyset==set(groups)
  rows=[];best=None;bestgain=-1
  for k,rs in sorted(groups.items()):
   rs=rs[:128];rs.sort(key=lambda x:x['candidate_index'])
   assert [r['candidate_index'] for r in rs]==list(range(128));assert len(set(r['environment_hash'] for r in rs))==1
   sm=summary(rs);sm['root']=k[0];rows.append(sm)
   if sm['first'] and sm['kfirst'] and sm['first']-sm['kfirst']>bestgain:
    bestgain=sm['first']-sm['kfirst'];c=rs[sm['first']-1];prev=rs[:sm['first']-1]
    hist=Counter(r['proof'] for r in prev if bad(r));most=hist.most_common(1)
    best=dict(root=k[0],statement=k[1],raw_first=sm['first'],filtered_first=sm['kfirst'],accepted=c['proof'],witness=sm.get('witness'),most_repeated_failed=most[0][0] if most else None,most_repeated_count=most[0][1] if most else 0,raw_bad_indices=[r['candidate_index'] for r in prev if most and r['proof']==most[0][0]],all_prior_rejected=sum(bad(r) for r in prev))
  overall[cond]=agg(rows);raw[cond]=rows;proofw[cond]=best;print(cond,overall[cond],flush=True)
 ext={}
 for x in json.loads((repo/'research/experiments/failed_proof_corpus_20261125/matched-stage-inventory.json').read_text()):
  p=repo/x['path'];h=sha(p);assert h==x['sha256'];sources[x['path']]=h;d=json.load(open(p));rows=[]
  for prob in d['problems']:
   outs=prob['outputs'];ids=[o['sample_id'] for o in outs];assert len(set(ids))==len(ids)
   arr=[o['lean_code'] for o in sorted(outs,key=lambda o:o['sample_id'])];n=len(arr);actual=[a for a in arr if isinstance(a,str)];null=arr.count(None);rows.append(dict(root=prob['name'],n=n,duplicate=n-len(set(arr)),null=null,null_duplicate=max(0,null-1),text_duplicate=len(actual)-len(set(actual)),text_n=len(actual),half_repeat=sum(a in set(arr[:n//2]) for a in arr[n//2:]),half_n=n-n//2))
  ext[d['model_id']]=dict(roots=len(rows),proposals=sum(r['n'] for r in rows),duplicates=sum(r['duplicate'] for r in rows),null=sum(r['null'] for r in rows),null_duplicate=sum(r['null_duplicate'] for r in rows),text_duplicate=sum(r['text_duplicate'] for r in rows),text_n=sum(r['text_n'] for r in rows),roots_duplicate=sum(r['duplicate']>0 for r in rows),max_duplicate=max(r['duplicate'] for r in rows),half_repeat=sum(r['half_repeat'] for r in rows),half_proposals=sum(r['half_n'] for r in rows),raw=rows)
  print(d['model_id'],{k:v for k,v in ext[d['model_id']].items() if k!='raw'},flush=True)
 (HERE/'summary.json').write_text(json.dumps(dict(conditions=overall,external=ext,sources=sources),indent=2,ensure_ascii=False)+'\n')
 with gzip.open(HERE/'root_records.json.gz','wt') as f:json.dump(raw,f,ensure_ascii=False)
 (HERE/'witnesses.json').write_text(json.dumps(proofw,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':main()

import argparse,ast,collections,json,pathlib,random,re,time,hashlib
import torch
from transformers import AutoTokenizer,AutoModelForCausalLM,StoppingCriteria,StoppingCriteriaList
P=pathlib.Path(__file__).parent

def truth(expr):
 assert expr.endswith(' is');t=ast.parse(expr[:-3],mode='eval').body
 def go(n):
  if isinstance(n,ast.Constant) and type(n.value)==bool:return n.value
  if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.Not):return not go(n.operand)
  if isinstance(n,ast.BoolOp) and isinstance(n.op,(ast.And,ast.Or)):
   v=[go(x) for x in n.values];return all(v) if isinstance(n.op,ast.And) else any(v)
  raise ValueError(ast.dump(n))
 return str(go(t))

def bank(tok):
 src=json.loads((P/'official_boolean_expressions.json').read_text())['examples'];demo=(P/'official_cot.txt').read_text().split('-----\n',1)[1].rstrip();end="\nA: Let's think step by step.\n";rng=random.Random(48151);rng.shuffle(src);used=set();out=[];counts=collections.Counter()
 for r in src:
  expr=r['input'];gold=truth(expr);assert gold==r['target'];p=demo+'\n\nQ: '+expr+end;ids=tok.encode(p,add_special_tokens=False)
  options=list(re.finditer(r'\b(?:True|False)\b',expr));rng.shuffle(options)
  for hit in options:
   alt=expr[:hit.start()]+('False' if hit.group()=='True' else 'True')+expr[hit.end():];g2=truth(alt);changed=gold!=g2;key=(changed,gold)
   if counts[key]>=6 or expr in used or alt in used:continue
   p2=demo+'\n\nQ: '+alt+end;ids2=tok.encode(p2,add_special_tokens=False);qend=tok.encode(demo+'\n\nQ: '+expr,add_special_tokens=False)
   if len(ids)!=len(ids2) or ids[:len(qend)]!=qend:continue
   dif=[i for i,(a,b) in enumerate(zip(ids,ids2)) if a!=b]
   if len(dif)!=1 or not dif[0]<len(qend):continue
   out.append(dict(expr=expr,edited=alt,gold=gold,edited_gold=g2,changed=changed,ids=ids,edited_ids=ids2,patch_start=dif[0],patch_stop=len(qend),prompt=p,edited_prompt=p2));counts[key]+=1;used.update([expr,alt]);break
  if len(out)==24:break
 assert len(out)==24,counts
 return out

class End(StoppingCriteria):
 def __init__(self,tok,n):self.tok=tok;self.n=n
 def __call__(self,input_ids,scores,**kw):
  ans=self.tok.batch_decode(input_ids[:,self.n:],skip_special_tokens=False);x=[bool(re.search(r'the answer is (True|False)\.',s)) or any(e in s for e in ['</s>','Q','\n\n']) for s in ans];return torch.tensor(x,device=input_ids.device,dtype=torch.bool)

def read(tok,ids,gold):
 raw_ids=list(ids); ids=ids[:ids.index(tok.eos_token_id)] if tok.eos_token_id in ids else ids; text=tok.decode(ids,skip_special_tokens=False);short=re.split(r'</s>|Q|\n\n',text)[0];m=re.search(r'(?<=the answer is )(.*)(?=.)',short);v=m.group(1) if m else None;return dict(tokens=ids,raw_padded_tokens=raw_ids,text=text,scored_completion=short,pred=v,gold=gold,exact=v==gold)

def run(args):
 st=time.time();tok=AutoTokenizer.from_pretrained(args.model,trust_remote_code=True);rows=bank(tok)
 if args.preflight:pathlib.Path(args.out).write_text(json.dumps(rows,indent=2));print('preflight',len(rows),collections.Counter((r['changed'],r['gold']) for r in rows));return
 m=AutoModelForCausalLM.from_pretrained(args.model,trust_remote_code=True,torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval();m.requires_grad_(False);tok.pad_token=tok.eos_token;torch.manual_seed(48152);work=collections.Counter();parity={}
 def pad(vals):
  n=max(map(len,vals));ids=torch.full((len(vals),n),tok.pad_token_id,dtype=torch.long,device='cuda');mask=torch.zeros_like(ids)
  for j,v in enumerate(vals):ids[j,-len(v):]=torch.tensor(v,device='cuda');mask[j,-len(v):]=1
  return ids,mask
 def get_donors(vals):
  ids,mask=pad(vals);pos=(mask.cumsum(-1)-1).masked_fill(mask==0,1);_,states,_=m.model(input_ids=ids,attention_mask=mask,position_ids=pos,use_cache=False);work['donor']+=int(ids.numel()*96);return states
 def gen(vals,golds,mode,patch=None,age=None,slots=None):
  ids,mask=pad(vals);n=ids.shape[1];calls=0;applied=0
  def hook(mod,inp,o):
   nonlocal calls,applied
   calls+=1
   if patch is not None and calls==age:
    assert o.shape[1]==n;o=o.clone();
    for j,(lo,hi) in enumerate(slots):o[j,lo:hi]=patch[j,lo:hi]
    applied+=1
   return o
  h=m.model.norm.register_forward_hook(hook)
  try:
   out=m.generate(input_ids=ids,attention_mask=mask,do_sample=False,max_new_tokens=512,use_cache=True,pad_token_id=tok.pad_token_id,stopping_criteria=StoppingCriteriaList([End(tok,n)]))
  finally:h.remove()
  if patch is not None:assert applied==1
  genids=out[:,n:].tolist();work[mode]+=int((ids.numel()+len(vals)*max(0,out.shape[1]-n-1))*96)
  return [read(tok,v,g) for v,g in zip(genids,golds)]
 res={'bank':rows,'native':[],'work':{},'parity':{},'device':torch.cuda.get_device_name(),'torch':torch.__version__}
 def save():res['work']=dict(work);res['elapsed']=time.time()-st;res['peak_gpu']=torch.cuda.max_memory_allocated();pathlib.Path(args.out).write_text(json.dumps(res,indent=2))
 with torch.inference_mode():
  # Audit actual stock first-token cache on/off under explicit same positions, not alter generation.
  ids,mask=pad([r['ids'] for r in rows[:2]]);pos=(mask.cumsum(-1)-1).masked_fill(mask==0,1);l=[]
  for c in [False,True]:o=m(input_ids=ids,attention_mask=mask,position_ids=pos,use_cache=c,logits_to_keep=1).logits;l.append(o.float());work['parity']+=int(ids.numel()*96)
  res['parity']={'argmax_equal':bool(torch.equal(l[0].argmax(-1),l[1].argmax(-1))),'max_abs':float((l[0]-l[1]).abs().max())};assert res['parity']['argmax_equal']
  for off in range(0,len(rows),6):
   cur=rows[off:off+6];a=gen([r['ids'] for r in cur],[r['gold'] for r in cur],'original');b=gen([r['edited_ids'] for r in cur],[r['edited_gold'] for r in cur],'edited');res['native'].extend([{'index':off+j,'original':x,'edited':y} for j,(x,y) in enumerate(zip(a,b))]);save();print('native',off+len(cur),flush=True)
  q={};
  for label,inds in [('all',range(24)),('changed',[i for i,r in enumerate(rows) if r['changed']]),('unchanged',[i for i,r in enumerate(rows) if not r['changed']])]:
   ix=list(inds);q[label]={k:sum(res['native'][i][k]['exact'] for i in ix)/len(ix) for k in ['original','edited']};q[label]['both']=sum(res['native'][i]['original']['exact'] and res['native'][i]['edited']['exact'] for i in ix)
  res['qualification']=q;res['qualified']=all(t[k]>=.8 for t in q.values() for k in ['original','edited']) and q['changed']['both']>=8;save();print('qualification',q,flush=True)
  if not res['qualified']:return
  genr=torch.Generator(device='cuda').manual_seed(48153);res['arms']=[]
  for off in range(0,24,6):
   cur=rows[off:off+6];orig=[r['ids'] for r in cur];edit=[r['edited_ids'] for r in cur];g=[r['edited_gold'] for r in cur];n=max(map(len,orig));slots=[(n-len(r['ids'])+r['patch_start'],n-len(r['ids'])+r['patch_stop']) for r in cur];a=get_donors(orig);b=get_donors(edit);old=a[2];new=b[2];norm=lambda x,y:x.float()*y.float().norm(dim=-1,keepdim=True)/x.float().norm(dim=-1,keepdim=True).clamp_min(1e-12);rand=(old.float()+norm(torch.randn(old.shape,device='cuda',generator=genr),new.float()-old.float())).to(old.dtype)
   arms={'noop':(a[2],3),'early':(b[0],1),'late':(b[2],3),'late_norm':(norm(new,old).to(old.dtype),3),'late_random':(rand,3)};rec={'indices':list(range(off,off+6)),'arms':{}}
   for name,(p,age) in arms.items():rec['arms'][name]=gen(orig,g,name,p,age,slots)
   # cached vs cache-off donor h can differ numerically; noop must preserve original actual output to qualify.
   rec['noop_parity']=[r0['tokens']==r1['tokens'] for r0,r1 in zip(rec['arms']['noop'],[res['native'][i]['original'] for i in rec['indices']])];res['arms'].append(rec);save();print('probe',off+len(cur),flush=True)
  save()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--model',required=True);p.add_argument('--out',required=True);p.add_argument('--preflight',action='store_true');run(p.parse_args())

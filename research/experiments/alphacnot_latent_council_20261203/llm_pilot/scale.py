import json,argparse,time,os
from pathlib import Path
import torch,numpy as np
from transformers import AutoModelForCausalLM,AutoTokenizer
from run import install,restore,make_inputs,forward,serialize_logits

def main():
 p=argparse.ArgumentParser();p.add_argument('--previous',required=True);p.add_argument('--replay',required=True);p.add_argument('--out',required=True);args=p.parse_args()
 old=Path(args.previous);j=json.loads((old/'output.json').read_text());a=j['arms']['joint'];rows=j['data']['train'];ledger=json.loads(Path(args.replay).read_text())
 rootpairs=sorted({(e['t'],e['row']) for e in ledger['events']});assert len(rootpairs)==7
 st=time.monotonic();torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False;torch.set_float32_matmul_precision("highest")
 model=AutoModelForCausalLM.from_pretrained(old/'ouro',local_files_only=True,trust_remote_code=True,torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval()
 tok=AutoTokenizer.from_pretrained(old/'ouro',local_files_only=True);digitids=j['metadata']['digits'];mods=install(model)
 tape=torch.load(old/'joint_adapters.pt',map_location='cpu',weights_only=True)
 result=dict(job=os.environ.get('SLURM_JOB_ID'),source_job=j['metadata']['slurm'],rootpairs=rootpairs,tf32=torch.backends.cuda.matmul.allow_tf32,precision=torch.get_float32_matmul_precision(),records=[])
 out=Path(args.out)
 scales=[0,.025,.05,.1,.25,.5,1]
 with torch.inference_mode():
  for dtype in ("bf16","fp32"):
   if dtype=="fp32":model.float()
   for t in sorted({t for t,r in rootpairs}):
    pre=tape["preupdates"][t];post=tape["preupdates"][t+1] if t<3 else tape["final"];inp=make_inputs(tok,rows[t*8:(t+1)*8],digitids)
    for s in scales:
     state=pre if s==0 else post if s==1 else {k:v+s*(post[k]-v) for k,v in pre.items()}
     restore(mods,state);l,lp,extra=forward(model,inp,digitids,True);rec=serialize_logits(l,lp,inp[-1],digitids,extra)
     data=dict(dtype=dtype,t=t,scale=s,scores=rec)
     if dtype=="bf16" and s in (0,1):
      arch=a["updates"][t]["before" if s==0 else "after"]["logits"]
      data["archive_error"]=float(np.max(np.abs(np.array(rec["logits"])-np.array(arch))))
     result["records"].append(data)
    print(dtype,t,flush=True);out.write_text(json.dumps(result,allow_nan=False)+'\n')
 result["seconds"]=time.monotonic()-st;result["peak_cuda_bytes"]=torch.cuda.max_memory_allocated();out.write_text(json.dumps(result,allow_nan=False)+'\n')
if __name__=='__main__':main()

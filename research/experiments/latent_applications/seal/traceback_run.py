import json
from pathlib import Path
import time
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer
from seal import DEMO, COMMENT, forward

def main():
    start=time.time()
    path=Path('/scratch/memoozd/rrl/latent-app-ouro-20261203/ouro')
    tok=AutoTokenizer.from_pretrained(path,local_files_only=True)
    model=AutoModelForCausalLM.from_pretrained(path,trust_remote_code=True,local_files_only=True,
                torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval()
    def enc(s):
        return tok.encode(s,add_special_tokens=False)
    rows=[]
    with torch.inference_mode():
        for r in json.loads(Path('raw.json').read_text())['rows']:
            if r['src']!='x' or r['edit']!=[1,4] or r['add']!=1:
                continue
            for arm in ('native','sealed','omitted'):
                sources=r['programs'] if arm!='omitted' else ['','']
                ids=torch.tensor([enc(DEMO+s+COMMENT+r['question']) for s in sources],device='cuda')
                generated=torch.empty((2,0),device='cuda',dtype=torch.int64)
                for i in range(56):
                    logits=forward(model,torch.cat((ids,generated),dim=1),*r['boundaries'],arm if arm=='sealed' else 'native')
                    generated=torch.cat((generated,logits.argmax(1)[:,None]),dim=1)
                    streams=tok.batch_decode(generated)
                    if all('\n>>>' in s or 'is not defined' in s for s in streams):
                        break
                if arm!='omitted':
                    assert tok.batch_decode(generated[:,:1])==r[arm]
                rows.append(dict(arm=arm,programs=sources,query=r['question'],expected=r['expected'],
                                 tokens=generated.tolist(),continuations=streams))
    Path('continuations.json').write_text(json.dumps(dict(seconds=time.time()-start,rows=rows),indent=2)+'\n')
if __name__=='__main__':
    main()

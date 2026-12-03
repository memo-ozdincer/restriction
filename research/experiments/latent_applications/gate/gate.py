from collections import defaultdict
from pathlib import Path
import hashlib
import json
import os
import platform
import sys
import time

import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer

DEMO=">>> x, y = 3, 1\n>>> print((x - y) % 7)\n2\n>>> x, y = 4, 2\n>>> print((x * y) % 7)\n1\n"

def main():
    start=time.monotonic()
    model_path=Path(sys.argv[1])
    fixture=Path('fixtures.json')
    tok=AutoTokenizer.from_pretrained(model_path,local_files_only=True)
    model=AutoModelForCausalLM.from_pretrained(model_path,trust_remote_code=True,local_files_only=True,
                    torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval()
    digits=[tok.encode(str(i),add_special_tokens=False) for i in range(7)]
    assert all(len(z)==1 for z in digits)
    digits=[z[0] for z in digits]
    rows=[]
    grouped=defaultdict(list)
    for c in json.loads(fixture.read_text())['cases']:
        for r,render in enumerate(c['renderings']):
            for v,program in enumerate(render['programs']):
                header=program.split(' = ',1)[0]
                oracle=header+' = '+', '.join(map(str,c['final_states'][v]))
                for q,expr in enumerate(render['expressions']):
                    for arm,code in [('program',program),('registers',oracle)]:
                        prompt=DEMO+''.join('>>> '+line+'\n' for line in code.splitlines())+'>>> print('+expr+')\n'
                        ids=tok.encode(prompt,add_special_tokens=False)
                        answer=c['labels'][q][v]
                        assert tok.encode(prompt+str(answer),add_special_tokens=False)==ids+[digits[answer]]
                        row=dict(case=c['id'],render=r,version=v,query=q,changed=len(set(c['labels'][q]))==2,
                                 answer=answer,arm=arm,tokens=len(ids))
                        grouped[len(ids)].append((len(rows),ids))
                        rows.append(row)
    torch.manual_seed(2942)
    with torch.inference_mode():
        for group in grouped.values():
            for i in range(0,len(group),8):
                batch=group[i:i+8]
                ids=torch.tensor([tokens for _,tokens in batch],device='cuda')
                logits=model(input_ids=ids,use_cache=False,logits_to_keep=1).logits[:,-1,:].float()
                tops=logits.argmax(1).tolist()
                scores=logits[:,digits].tolist()
                for (idx,_),top,ds in zip(batch,tops,scores):
                    row=rows[idx]
                    row.update(top=tok.decode([top]),correct=top==digits[row['answer']],
                               digit=max(range(7),key=ds.__getitem__),digit_logits=ds)
    data=dict(model='ByteDance/Ouro-1.4B',revision='574fa66cb8bf5abdc979642d01cf2b79b16bfab1',
              gpu=torch.cuda.get_device_name(),torch=torch.__version__,transformers=transformers.__version__,
              job=os.environ.get('SLURM_JOB_ID'),host=platform.node(),seconds=time.monotonic()-start,
              fixture_sha256=hashlib.sha256(fixture.read_bytes()).hexdigest(),
              peak_cuda_allocated=torch.cuda.max_memory_allocated(),rows=rows)
    Path('raw.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
    print('Scored',len(rows),'prompts in',data['seconds'],'s')
if __name__=='__main__':
    main()

import json
from pathlib import Path
import sys
from collections import Counter
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import train

def execute(lines):
    regs={}
    for line in lines:
        var,val=line.split(' = ')
        regs[var]=int(val) if val.isdigit() else regs[val]
    return [regs[k] for k in 'xyz']

def pairs(tokenizer):
    out=[]
    for case in json.loads(Path('test.json').read_text()):
        src=case['programs'][0]
        for site,line in enumerate(src):
            dst,lit=line.split(' = ')
            if not lit.isdigit():continue
            other=src.copy()
            other[site]=f'{dst} = {1+int(lit)%7}'
            states=[execute(p) for p in (src,other)]
            probe=dict(case,programs=[src,other],states=states)
            last=[int(next(z.split(' = ')[1] for z in reversed(p) if z.split(' = ')[1].isdigit())) for p in (src,other)]
            for j in range(3):
                for a in (0,1):
                    ex=[train.pack(tokenizer,probe,v,j,a) for v in (0,1)]
                    out.append((dict(id=case['id'],site=site,initial=site<3,position=len(src)-1-site,var=j,
                                add=a,src_digit=int(lit),gold=[z['answer'] for z in ex],last=[v+a for v in last]),ex))
    return out

def main():
    path=Path('/scratch/memoozd/rrl/latent-workspace-train-20261203')
    bridge=Path('/scratch/memoozd/rrl/latent-workspace-bridge-20261203/continuation')
    tok=AutoTokenizer.from_pretrained(train.MODEL,local_files_only=True)
    m=AutoModelForCausalLM.from_pretrained(train.MODEL,trust_remote_code=True,local_files_only=True,torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval()
    torch.manual_seed(483)
    weights=train.install(m)
    examples=pairs(tok)
    rows=[meta for meta,_ in examples]
    with torch.no_grad():
        for tag,file,vis in [('base',None,'sealed'),('sealed192',path/'sealed-192.pt','sealed'),
                             ('abrupt',bridge/'abrupt-384.pt','sealed'),('sealed384',bridge/'more-sealed-384.pt','sealed'),
                             ('blind384',bridge/'more-sealed-384.pt','blind'),('ordinary',path/'full-192.pt','full')]:
            if file:
                saved=torch.load(file,weights_only=True,map_location='cpu')['adapters']
                for k,v in weights.items():v.copy_(saved[k])
            for i in range(0,len(examples),8):
                pairs_batch=examples[i:i+8]
                lg=train.logits(m,[z for _,p in pairs_batch for z in p],vis)
                if vis=='blind':assert torch.equal(lg[::2],lg[1::2])
                preds=tok.batch_decode(lg.argmax(1).view(-1,1).tolist())
                for k in range(len(pairs_batch)):
                    rows[i+k][tag]=preds[2*k:2*k+2]
            print(tag,flush=True)
    Path('literals/raw.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
if __name__=='__main__':
    main()

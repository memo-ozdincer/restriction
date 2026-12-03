import json
from pathlib import Path
import sys
from collections import defaultdict
import torch
from transformers import AutoTokenizer,AutoModelForCausalLM
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import train

def main():
    tok=AutoTokenizer.from_pretrained(train.MODEL,local_files_only=True)
    m=AutoModelForCausalLM.from_pretrained(train.MODEL,trust_remote_code=True,local_files_only=True,torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval()
    torch.manual_seed(483)
    weights=train.install(m)
    test=json.loads(Path('test.json').read_text())
    pairs=[(c,j,a,[train.pack(tok,c,v,j,a) for v in (0,1)]) for c in test for j in c['changed'] for a in (0,1,2)]
    rows=[]
    with torch.no_grad():
        for ck in ['base','sealed-32','sealed-96','sealed-192','full-192']:
            if ck!='base':
                saved=torch.load(ck+'.pt',weights_only=True,map_location='cpu')['adapters']
                for k,w in weights.items():w.copy_(saved[k])
            for vis in ('sealed','full','blind'):
                for start in range(0,len(pairs),5):
                    batch=pairs[start:start+5]
                    examples=[z for c,j,a,p in batch for z in p]
                    lg=train.logits(m,examples,vis)
                    if vis=='blind':
                        assert torch.equal(lg[::2],lg[1::2]),'source visible in blind challenge'
                    for i,(c,j,a,p) in enumerate(batch):
                        ids=[z['label'] for z in p]
                        l=lg[2*i:2*i+2]
                        aux=l[:,ids].tolist()
                        diff=(aux[0][0]-aux[0][1])-(aux[1][0]-aux[1][1])
                        rows.append(dict(ck=ck,vis=vis,id=c['id'],var=j,add=a,D=diff,answers=[z['answer'] for z in p],
                            logits=aux,top=tok.batch_decode(l.argmax(-1).reshape(-1,1).tolist())))
            print('done',ck,flush=True)
    Path('discrimination/raw.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
if __name__=='__main__':
    main()

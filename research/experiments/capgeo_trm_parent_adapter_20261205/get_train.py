import urllib.request,hashlib,csv,io,json
from pathlib import Path
p=Path(__file__).parent
url='https://huggingface.co/datasets/sapientinc/sudoku-extreme/resolve/58942f96baeb572ca3127e2a9e9c70f330783d6b/train.csv'
req=urllib.request.Request(url,headers={'Range':'bytes=0-2000000'})
with urllib.request.urlopen(req,timeout=30) as f:
 assert f.status==206 and f.headers['Content-Range'].startswith('bytes 0-2000000/')
 blob=f.read();meta={'url':url,'content_range':f.headers['Content-Range'],'raw_prefix_sha256':hashlib.sha256(blob).hexdigest(),'bytes':len(blob)}
assert len(blob)==2000001
# Store only complete rows used for our selected roots; raw prefix digest and reproducible byte range.
txt=blob[:blob.rfind(b'\n')+1].decode('utf-8')
def norm(b):
 m={};return tuple(0 if v==0 else m.setdefault(v,len(m)+1) for v in b)
e=json.loads((p.parents[0]/'capgeo_trm_single_clue_hysteresis_20261204/paired_bank.json').read_text())['rows']
# Original and edited child plus ambiguous parent normalization disjointness at chosen clue;
# compare original roots exactly and normalized digit labels for all selected source puzzles.
for r in e:assert len(r['original'])==81
seen={norm(x) for r in e for x in (r['original'],r['edited'])}
rows=[];indices=[];provenance=[]
for idx,r in enumerate(csv.DictReader(io.StringIO(txt))):
 s=r['question'];t=r['answer']
 if len(s)!=81 or len(t)!=81:continue
 b=[0 if x in '.0' else int(x) for x in s]
 k=norm(b)
 if k in seen:continue
 seen.add(k);rows.append(b);indices.append(idx);provenance.append({'row':idx,'source':r['source'],'question':s,'answer':t})
 if len(rows)==640:break
assert len(rows)==640
for name,sl in [('train',slice(512)),('validation',slice(512,640))]:
 (p/f'{name}_roots.json').write_text(json.dumps({'data':{'public9':{'boards':rows[sl],'indices':indices[sl]}}},separators=(',',':'))+'\n')
meta['source_rows']=provenance;meta['split']='train.csv (first 512 selected train, next 128 validation); no exact test root or same-position digit relabel'
(p/'train_source.json').write_text(json.dumps(meta,separators=(',',':'))+'\n')

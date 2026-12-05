from hashlib import sha256
from pathlib import Path
import json
from codes import decode,sweep

for line in Path('codes.jsonl').read_text().splitlines():
    row=json.loads(line)
    raw=(Path('inputs/codes')/Path(row['path']).name).read_bytes()
    assert sha256(raw).hexdigest()==row['sha256']
    words=decode(raw,row['n'])
    assert len(words)==row['size']
    for k,v in sweep(row['n'],row['d'],row['w'],words).items(): assert row[k]==v
print('Verified all twenty published seeds and neighborhoods.')

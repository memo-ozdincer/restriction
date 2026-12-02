"""Independently check archived generated banks, exact curve arithmetic."""
import hashlib,json
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parents[1]
data=json.loads((p/'source/generated_banks.json').read_text())
for w,base in ((1024,p/'results'),(2048,p/'followup/results')):
    z=data[str(w)]
    raw=np.array([[int(v) for v in row] for row in z['input_bits']],dtype=np.int64)
    y=np.array([[int(v) for v in row] for row in z['target_bits']],dtype=np.int64)
    assert np.array_equal(np.bitwise_xor.accumulate(raw,1),y)
    x=raw.astype('f')[:,None,:]-.5;ids=np.arange(len(x),dtype=np.int64)
    h=hashlib.sha256(x.tobytes()+y.tobytes()+ids.tobytes()).hexdigest()
    print(w,'independently recomputed bank digest',h)
    for m in ('frozen','clean','noise'):
        a=json.loads((base/f'{m}-{w}.json').read_text());assert a['bank_hash']==h
        c=np.array(a['case_correct']);ib=np.array(a['case_incorrect_bits'])
        assert np.array_equal(c,ib==0)
        assert np.array_equal(ib.sum(0),a['incorrect_bits'])
        assert np.array_equal(c.sum(0),a['correct'])
        assert a['peak_correct']==int(c.sum(0).max())
        assert a['peak_tick']==int(c.sum(0).argmax()+1)
        for row,t in zip(c,a['first_persistent']):
            assert t==(None if row[-1]==0 else (int(np.flatnonzero(row==0)[-1]+2) if (row==0).any() else 1))
        if w==2048:
            b=json.loads((p/'results'/f'{m}-1024.json').read_text())
            assert a['weights_hash']==b['weights_hash']
        print(m,'elapsed',a['elapsed'],'persistent',a['first_persistent'],'errors500',ib[:,-1].tolist())

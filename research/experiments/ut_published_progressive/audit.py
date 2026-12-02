"""Audit selected official data banks, all metric arithmetic, and matched controls.

Read only trusted tensor archives from the authors or this experiment;
restricted pickle globals, no dynamic imports or arbitrary class resolution.
"""
import argparse,collections,hashlib,io,json,pickle,zipfile
from pathlib import Path
import numpy as np

def read_pt(p):
    with zipfile.ZipFile(p) as z:
        root=z.namelist()[0].split('/')[0]
        # Old 2021 PyTorch archives predate explicit byteorder metadata.
        if root+'/byteorder' in z.namelist():assert z.read(root+'/byteorder')==b'little'
        class Reader(pickle.Unpickler):
            def find_class(self,mod,name):
                if (mod,name)==('collections','OrderedDict'):return collections.OrderedDict
                if (mod,name)==('torch._utils','_rebuild_tensor_v2'):return rebuild
                if mod=='torch' and name in ('FloatStorage','LongStorage','ByteStorage','DoubleStorage'):return name
                raise ValueError((mod,name))
            def persistent_load(self,ref):
                tag,typ,key,loc,n=ref
                assert tag=='storage' and (loc=='cpu' or loc.startswith('cuda'))
                dtype={'FloatStorage':'<f4','LongStorage':'<i8','ByteStorage':'u1','DoubleStorage':'<f8'}[typ]
                b=np.frombuffer(z.read(root+'/data/'+key),dtype);assert len(b)==n
                return b
        def rebuild(storage,offset,shape,stride,requires_grad,hooks):
            if not shape:return storage[offset].copy()
            return np.lib.stride_tricks.as_strided(storage[offset:],shape=shape,strides=tuple(k*storage.dtype.itemsize for k in stride)).copy()
        return Reader(io.BytesIO(z.read(root+'/data.pkl'))).load()

def digest(w):return hashlib.sha256(b''.join(np.asarray(v).tobytes() for v in w.values())).hexdigest()

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    a=argparse.ArgumentParser();a.add_argument('--results',type=Path,required=True);a.add_argument('--official-checkpoint',type=Path,required=True);a.add_argument('--data',type=Path,required=True);a=a.parse_args()
    cp=read_pt(a.official_checkpoint);initial=digest(cp['net']);assert cp['epoch']==5
    print('verified source epoch and net digest',cp['epoch'],initial)
    records={m:json.loads((a.results/f'train-{m}.json').read_text()) for m in ('clean','noise')}
    for mode,r in records.items():
        assert r['initial_hash']==initial
        assert r['params']==3123600
        assert r['steps']==48 and r['samples']==48*16
        assert r['forward_node_ticks']==sum(16*32*(30+s['n']+s['k']) for s in r['metrics'])
        assert r['backward_node_ticks']==sum(16*32*s['k'] for s in r['metrics'])
        if (p:=a.results/f'train-{mode}.pth').exists():assert digest(read_pt(p))==r['final_hash']
    for k in ('initial_hash','optimizer_hash','lr','steps','samples','forward_node_ticks','backward_node_ticks','stream_hashes'):
        assert records['clean'][k]==records['noise'][k],k
    # Independently validate stored optimizer first hash from official pickle values.
    opt=hashlib.sha256()
    for v in cp['optimizer']['state'].values():
        for k in sorted(v):
            x=v[k]
            if isinstance(x,np.ndarray) or isinstance(x,np.generic):opt.update(x.tobytes())
            else:
                # New PyTorch Adam converts legacy Python integer steps to float32 tensors.
                if k=='step':opt.update(np.float32(x).tobytes())
                else:opt.update(str(x).encode())
    assert opt.hexdigest()==records['clean']['optimizer_hash'],(opt.hexdigest(),records['clean']['optimizer_hash'])
    banks={}
    for w in (32,128,512):
        x=read_pt(a.data/f'{w}_data.pth').astype('f')[:,None,:]-.5
        y=read_pt(a.data/f'{w}_targets.pth').astype('int64')
        assert np.array_equal(np.bitwise_xor.accumulate((x[:,0]>0).astype('int64'),axis=1),y)
        banks[w]=(x,y)
    count=0
    for w in (32,128,512,1024):
        hashes=[];all_ids=[]
        for m in ('frozen','clean','noise'):
            z=json.loads((a.results/f'{m}-{w}.json').read_text());ids=np.array(z['ids'],dtype='int64')
            assert z['weights_hash']==(initial if m=='frozen' else records[m]['final_hash'])
            if w in banks:
                x,y=banks[w]
                xx=x[ids];yy=y[ids]
                assert hashlib.sha256(xx.tobytes()+yy.tobytes()+ids.tobytes()).hexdigest()==z['bank_hash'],(m,w)
            c=np.array(z['case_correct'],dtype='int64');ib=np.array(z['case_incorrect_bits'],dtype='int64')
            assert c.shape==ib.shape==(z['N'],z['horizon'])
            assert np.array_equal(c.sum(0),z['correct']) and np.array_equal(ib.sum(0),z['incorrect_bits'])
            assert np.array_equal(c,ib==0)
            assert z['peak_tick']==int(np.argmax(c.sum(0))+1)
            assert z['peak_correct']==int(c.sum(0).max())
            for row,t in zip(c,z['first_persistent']):
                assert t==(None if row[-1]==0 else (int(np.flatnonzero(row==0)[-1]+2) if (row==0).any() else 1))
            hashes.append(z['bank_hash']);all_ids.append(tuple(z['ids']));count+=1
        assert len(set(hashes))==len(set(all_ids))==1
    print(json.dumps(dict(eval_records=count,matched_stream_hashes=records['clean']['stream_hashes'],
     official_data_labels_verified_rows=sum(len(v[0]) for v in banks.values()),official_banks_verified=9,
     checkpoint_sha256=sha(a.official_checkpoint),optimizer_hash=opt.hexdigest()),indent=2))
if __name__=='__main__':main()

from native import *
r=json.load(open(P/'native.json'))[-1];q=r['witnesses']['1088'][0]
s=2;p,w=load(s);word=np.array([q['word']]);c=np.array([q['carry']]);ob,ss,cs=setup(w,word,c);h=np.zeros_like(ob)
rec=[];out={}
for t in range(1,4097):
    z=h@w['self']+ob;z[:,1:]+=h[:,:-1]@w['near'];g=np.tanh(z)
    if t in (64,128,192,256,280,320,384,448,512,576,640,768,896,1024,1088,1536,2048,4096):
        sg=(g[:,1:]@w['sum']+w['sum_b'][0])*(2*ss-1);cg=(g[:,1:]@w['carry']+w['carry_b'][0])*(2*cs-1)
        row={'tick':t,'wrong_sum':np.where(sg[0]<=0)[0].tolist(),'wrong_carry_positions':np.where(cg[0]<=0)[0].tolist(),'max_residual':float(np.max(np.abs(g-h))),'min_sum_margin':float(sg.min()),'final_carry_margin':float(cg[0,-1])}
        rec.append(row);print(row,flush=True);out['t'+str(t)]=g[0].copy()
    h=g
(P/'trapped.json').write_text(json.dumps({'stream':2,'word':q['word'],'carry':q['carry'],'trace':rec},indent=2)+'\n')
np.savez_compressed(P/'trapped.npz',**out)

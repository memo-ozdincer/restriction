from cert_periodic import *
ctx.prec=1024; w=const();a=[]
for b in panel()[:16]:
    x=enc(b.astype(int).tolist(),w);h=x
    for _ in range(12):h=step(h,x,w)
    a.append([float(v.mid()) for v in read(h,w)])
(P/'singleton_audit.json').write_text(json.dumps(a,indent=2))

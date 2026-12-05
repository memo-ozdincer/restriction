from cert_periodic import *
import certify_base as base
ctx.prec=256
q=json.load(open('tiled-0011.json'))
w=const();x=enc(q['word'],w);out=[]
for phase in (0,1):
    h=[[exact(v) for v in row] for row in q['centers'][phase]]
    J=[];nk=0
    for i in range(len(h)):
        if i==0: a=jac([h[0]],[x[0]],w);row={0:a}
        else: a=jac(h[i-1:i+1],x[i-1:i+1],w);row={i:subblock(a,H,H),i-1:subblock(a,H,0)}
        J.append(row);nk+=base.RELUKINKS
    lo=maxball(sum(A[r,c].abs_lower() for A in row.values() for c in range(H)) for row in J for r in range(H))
    assert nk==0 and lo>1
    out.append({'center_ambiguous_relu_count':nk,'nominal_point_jacobian_induced_inf_norm_lower':str(lo)})
(P/'expansion_audit.json').write_text(json.dumps(out,indent=2))
print(out)

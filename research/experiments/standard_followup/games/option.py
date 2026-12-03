from pair import *

def main(board):
    states,ns,ok,go,d,acts=build(board);estimate=database(board);h=np.asarray([estimate(*s) for s in states]);v=np.where(ok,h[ns],INF+1);best=ok&(v==v.min(1,keepdims=True));p=best/best.sum(1,keepdims=True)
    strict=h[ns]<h[:,None];z=np.ones(len(states));out={}
    vgoal=np.where(best,go[ns].astype(int),-1);mask=best&(vgoal==vgoal.max(1,keepdims=True));out['goal']=root_prob(mask/mask.sum(1,keepdims=True),ns,go)
    for k in range(1,9):
        z=(p*strict*z[ns]).sum(1);z[go]=1
        if k not in (2,4,8):continue
        val=np.where(best,z[ns],-1);mask=best&(np.abs(val-val.max(1,keepdims=True))<=1e-12);policy=mask/mask.sum(1,keepdims=True)
        out[k]=root_prob(policy,ns,go)
    (HERE/f'option_{board[0]}.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main(next(b for b in parse_all() if b[0]==int(sys.argv[1])))

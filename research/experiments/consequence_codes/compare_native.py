from invariant import allroots,solve,base,prepare
import subprocess,time,json
code=allroots()[12]
def bfs(code, executable):
    mobile=set();steps=[];t=time.monotonic()
    while True:
        inside,external=prepare(code,mobile)
        init={code[i] for i in mobile}
        stream=f'{len(inside)} {len(external)}\n'+''.join(f'{w} {int(w in init)}\n' for w in inside)+''.join(f'{w} {b}\n' for w,b in external)
        out=subprocess.check_output([executable],input=stream.encode()).split()
        states,edges,free=map(int,out[:3]);new=list(map(int,out[4:]));assert not free
        steps.append(dict(states=states,edges=edges,release=new,traversal_seconds=float(out[3])))
        if not new:break
        mobile.update(new)
    return dict(seconds=time.monotonic()-t,steps=steps)
if __name__=='__main__':
    a=solve(code);b=bfs(code,'/tmp/rrl-code-native-bfs')
    assert a['status']=='False' and b['steps'][-1]['states']==94016
    (base/'native_comparison.json').write_text(json.dumps(dict(a=a,b=b)))
    print(a['seconds'],b['seconds'])

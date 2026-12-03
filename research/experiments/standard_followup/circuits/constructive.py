"""Elementary independent implementations of highest-set-bit and presence."""
from pathlib import Path
import json
import re
import subprocess
import sys
import tempfile
from epfl import STATS,HERE,sha

def design(style):
    ins=[f'A[{i}]' for i in range(128)]
    outs=[f'P[{i}]' for i in range(7)]+['F']
    lines=['.model top','.inputs '+' '.join(ins),'.outputs '+' '.join(outs),'.names zero']
    index=0
    def node(args,table,out=None):
        nonlocal index
        index+=1
        out=out or f'n{index}'
        lines.append('.names '+' '.join([*args,out]))
        lines.extend(t+' 1' for t in table)
        return out
    if style=='balanced':
        nodes=[(v,[]) for v in ins]
        while len(nodes)>1:
            nex=[]
            for lo,hi in zip(nodes[::2],nodes[1::2]):
                lh,lb=lo
                hh,hb=hi
                values=[node([hh,b,a],['11-','0-1']) for a,b in zip(lb,hb)]
                nex.append((node([lh,hh],['1-','-1']),values+[hh]))
            nodes=nex
        (valid,bits),=nodes
    else:
        bits=['zero']*7
        valid='zero'
        for i,v in enumerate(ins):
            for b in range(7):
                table=['1-','-1'] if i>>b&1 else ['01']
                bits[b]=node([v,bits[b]],table)
            valid=node([v,valid],['1-','-1'])
    for name,x in zip(outs,bits+[valid]):node([x],['1'],name)
    return '\n'.join(lines+['.end',''])

def main():
    base=Path(sys.argv[1]).resolve()
    abc=base/'abc'/'abc'
    root=base/'epfl-benchmarks'/'random_control'/'priority.aig'
    rc=base/'abc'/'abc.rc'
    res=[]
    with tempfile.TemporaryDirectory() as d:
        tmp=Path(d)
        for style in ('original','balanced','serial'):
            source=root
            if style!='original':
                source=tmp/(style+'.blif')
                source.write_text(design(style))
            for compress in (False,True):
                run=[f'source "{rc}"',f'read "{source}"','strash','print_stats']
                if compress:run+=['compress2rs','print_stats']
                run+=['if -K 6 -a','print_stats','write_blif final.blif',f'cec "{root}" final.blif']
                p=subprocess.run([abc,'-s','-c','; '.join(run)],cwd=tmp,check=True,capture_output=True,text=True)
                out=p.stdout+p.stderr
                assert 'Networks are equivalent' in out and 'NOT EQUIVALENT' not in out.upper(),out
                lut=re.search(r'\bnd =\s*(\d+).*?lev =\s*(\d+)',out)
                res.append(dict(style=style,source_sha=sha(source),compress=compress,ands=[list(map(int,m.groups())) for m in STATS.finditer(out)],luts=list(map(int,lut.groups())),cec=True))
    print(json.dumps(res,indent=1))
if __name__=='__main__':
    main()

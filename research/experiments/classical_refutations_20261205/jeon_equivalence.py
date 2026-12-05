"""Find changes of basis between an archived box and a five-bit power map."""
import ast
import json
import sys
from pathlib import Path


def multiply(a,b):
    value=0
    while b:
        if b&1: value ^= a
        b >>= 1
        a <<= 1
        if a&32: a ^= 37
    return value


def power(x,k):
    value=1
    for _ in range(k): value=multiply(value,x)
    return value


def extend(mapping,x,y):
    if x in mapping: return mapping if mapping[x]==y else None
    if y in mapping.values(): return None
    return mapping | {a^x:b^y for a,b in mapping.items()}


def match(box,k):
    values=[power(x,k) for x in range(32)]
    for c in range(32):
        def visit(inputs,mapping):
            if len(inputs)==32: return inputs,mapping
            for v in ([1] if len(inputs)==1 else range(1,32)):
                if v in inputs: continue
                other=[u^v for u in inputs]
                trial=mapping
                for i,u in enumerate(other,len(inputs)):
                    trial=extend(trial,values[u^c]^values[c],box[i]^box[0])
                    if trial is None: break
                if trial is not None:
                    result=visit(inputs+other,trial)
                    if result:return result
        result=visit([0],{0:0})
        if result:
            inputs,mapping=result
            assert all(box[i]==mapping[values[u^c]^values[c]]^box[0] for i,u in enumerate(inputs))
            return dict(offset=c,input_columns=inputs[1:2]+[inputs[1<<j] for j in range(1,5)],
                        output_columns=[mapping[1<<j] for j in range(5)],output_offset=box[0]^mapping[values[c]])


if __name__=='__main__':
    root=Path(sys.argv[1])/'example'
    data=dict(line.split('=') for line in (root/'5bit_Sboxes.txt').read_text().splitlines() if '=' in line)
    for k in (30,3,5):
        for name in (['APN_S0'] if k==30 else ['APN_S3','APN_S4']):
            box=list(map(int,data[name].split(',')))
            witness=match(box,k)
            if witness:
                path,=list((root/'5bit_results').glob(name+'_5bit*.py'))
                # Evaluate just the authors' assignment expressions using one-bit variables.
                tree=ast.parse(path.read_text())
                body=next(node.body for node in tree.body if isinstance(node,ast.For))
                gates=[a for a in body if isinstance(a,ast.Assign) and isinstance(a.targets[0],ast.Subscript) and a.targets[0].value.id in ('g','y')]
                count=sum(isinstance(n,ast.BitAnd) for a in gates for n in ast.walk(a.value))
                for i in range(32):
                    env=dict(x=[i>>j&1 for j in range(5)],g=[0]*count,y=[0]*5)
                    for a in gates:
                        env[a.targets[0].value.id][a.targets[0].slice.value]=eval(compile(ast.Expression(a.value),'gate','eval'),{'__builtins__':{}},env)
                    assert sum(v<<j for j,v in enumerate(env['y']))==box[i]
                print(json.dumps(dict(exponent=k,name=name,ANDs=count,file=path.name,**witness)),flush=True)
                break
        else: raise ValueError(k)

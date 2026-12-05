"""Rank open cells by printed gap and verify exact one-release neighborhoods."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from urllib.request import urlopen
import json
import re
import sys

ROOT = 'https://aeb.win.tue.nl/codes/'


def decode(raw, n):
    lines = raw.decode().strip().splitlines()
    generators = []
    if lines[0].startswith('$BASE=16'):
        return sorted(int(x,16) for x in lines[1:] if x.strip())
    if lines[0].startswith('$EXEC orbit'):
        end = lines.index('..')
        for line in lines[1:end]:
            g = list(range(n))
            for cycle in re.findall(r'\(([^)]+)\)',line):
                c = list(map(int,cycle.split(',')))
                for x,y in zip(c,c[1:]+c[:1]):
                    g[x] = y
            if "(" not in line:
                g = list(map(int,line.split(",")))
                g.extend(range(len(g),n))
            assert sorted(g)==list(range(n))
            generators.append(g)
        lines = lines[end+1:]
    elif lines[0].startswith('$EXEC cycle'):
        sizes = list(map(int,lines.pop(0).split()[2:]))
        if not sizes:
            sizes = [n]
        elif len(sizes)==1:
            k = sizes[0]
            sizes = [k]*(n//k)+[1]*(n%k)
        assert sum(sizes)==n
        g = []
        for k in sizes:
            start = len(g)
            g.extend(start+(i+1)%k for i in range(k))
        generators.append([n-1-g[n-1-i] for i in range(n)])
    # Coordinate zero is the rightmost printed bit.
    words = {int(''.join(x.split()),2) for x in lines if x.strip()}
    pending = list(words)
    while pending:
        v = pending.pop()
        for g in generators:
            w = sum(1 << g[i] for i in range(n) if v >> i & 1)
            if w not in words:
                words.add(w)
                pending.append(w)
    return sorted(words)


def sweep(n,d,w,code):
    assert len(set(code))==len(code) and all(x.bit_length()<=n and x.bit_count()==w for x in code)
    assert all((a^b).bit_count()>=d for a,b in combinations(code,2))
    incumbent = set(code)
    singles = defaultdict(list)
    free = []
    for positions in combinations(range(n),w):
        x = sum(1<<i for i in positions)
        if x in incumbent:
            continue
        conflict = None
        for y in code:
            if (x^y).bit_count()<d:
                if conflict is not None:
                    break
                conflict = y
        else:
            if conflict is None:
                free.append(x)
            else:
                singles[conflict].append(x)
    gains = sum((a^b).bit_count()>=d for group in singles.values() for a,b in combinations(group,2))
    return dict(insertions=len(free),movable=len(singles),substitutes=sum(map(len,singles.values())),improving_pairs=gains)


def main():
    page = Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else urlopen(ROOT+'Andw.html').read()
    cells = []
    for d in (6,8,10):
        table = page.decode('latin1').split(f'name="d{d}"')[1].split('</table>')[0]
        for row in re.findall(r'<tr>(.*?)</tr>',table,re.S):
            n = re.search(r'<th>(\d+)</th>',row)
            if not n: continue
            n = int(n[1])
            for i,cell in enumerate(re.findall(r'<td>(.*?)</td>',row,re.S)):
                lower = re.search(r'href="([^"]+)">(\d+)</a>',cell)
                upper = re.search(r'-(\d+)',re.sub(r'<sup>.*?</sup>|<[^>]*>','',cell))
                if lower and upper and n<=24:
                    size = int(lower[2])
                    cells.append((int(upper[1])-size,n,d,d//2+1+i,size,lower[1]))
    count = 0
    for gap,n,d,w,size,path in sorted(cells):
        raw = urlopen(ROOT+path,timeout=20).read()
        code = decode(raw,n)
        assert len(code)==size,(path,len(code),size)
        result = sweep(n,d,w,code)
        print(json.dumps(dict(n=n,d=d,w=w,size=size,gap=gap,path=path,sha256=sha256(raw).hexdigest(),**result)),flush=True)
        count += 1
        if count==20: break


if __name__=='__main__':
    main()

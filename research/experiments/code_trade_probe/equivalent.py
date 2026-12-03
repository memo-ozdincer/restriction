"""Find an isometry between unordered sets via partial ordered column multisets."""
import json
from collections import Counter
from pathlib import Path
from fork import columns

def map_sets(first, second):
    def signature(x, words):
        return tuple(sorted((x ^ y).bit_count() for y in words))
    left = {x:signature(x, first) for x in first}
    right = {y:signature(y, second) for y in second}
    if Counter(left.values()) != Counter(right.values()): return None
    choices = {x:[y for y in second if right[y]==left[x]] for x in first}
    order = sorted(first,key=lambda x:len(choices[x]))
    left_columns = [columns(order[:i+1]) for i in range(len(order))]
    def match(images):
        i=len(images)
        if i==len(order):
            return dict(zip(order,images))
        for y in choices[order[i]]:
            if y in images: continue
            next_images=images+[y]
            if columns(next_images)!=left_columns[i]: continue
            result = match(next_images)
            if result is not None: return result
        return None
    return match([])

if __name__=='__main__':
    cases=json.loads(Path('results.json').read_text())['cases'][:4]
    rows=[]
    for n in [10,11,36]:
        for i,a in enumerate(cases):
            for j in range(i):
                mapping=map_sets(a['trajectory'][:n],cases[j]['trajectory'][:n])
                rows.append(dict(length=n,left=i,right=j,mapping=mapping))
                print(n,i,j,mapping is not None)
    Path('isometries.json').write_text(json.dumps(rows,indent=2)+'\n')

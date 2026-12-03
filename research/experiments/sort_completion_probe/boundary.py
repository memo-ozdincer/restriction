"""Challenge the first panel by exhausting the sibling layer choices."""
import gzip
import json
import time
import sys
from panel import Atlas


def run(depth):
    start = time.monotonic()
    atlas = Atlas(8)
    by_layer = {layer:i for i,layer in enumerate(atlas.layers)}
    with gzip.open('panel8.jsonl.gz','rt') as f:
        originals = [json.loads(line) for line in f]
    eligible = {True: {}, False:{}}
    for row in originals:
        label = bool(row['suffix_count'])
        if len(eligible[label]) >= 100:
            continue
        indices = [by_layer[tuple(tuple(pair) for pair in layer)] for layer in row['prefix'][:depth-1]]
        state = atlas.start
        for layer in indices:
            state = atlas.advance(state, layer)
        eligible[label].setdefault(tuple(state), indices)
    seen = set()
    parent = {**eligible[False], **eligible[True]}
    with gzip.open(f'boundary{depth}.jsonl.gz','wt') as f:
        for state, prefix in parent.items():
            for layer in atlas.full:
                words = tuple(atlas.advance(state, layer))
                if words in seen:
                    continue
                idx = len(seen)
                seen.add(words)
                row = atlas.evaluate(idx, prefix + [layer])
                f.write(json.dumps(row,separators=(',',':'))+'\n')
    print(json.dumps(dict(depth=depth,parents=len(parent),label_true=len(eligible[True]),
                          label_false=len(eligible[False]),proposed=len(parent)*len(atlas.full),
                          distinct=len(seen),seconds=time.monotonic()-start)))


if __name__ == '__main__':
    run(int(sys.argv[1]))

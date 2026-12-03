"""All pairs of matching layers indexed as a bitset for each 0-1 input."""
import argparse
import gzip
import itertools
import json
import platform
import random
import time
from pathlib import Path

import numpy as np


def layers(wires):
    if not wires:
        yield ()
        return
    a, *rest = wires
    yield from layers(rest)
    for pos, b in enumerate(rest):
        for tail in layers(rest[:pos] + rest[pos + 1:]):
            yield ((a, b),) + tail


class Atlas:
    def __init__(self, n):
        self.n = n
        self.layers = list(layers(list(range(n))))
        self.full = [i for i, m in enumerate(self.layers) if len(m) == n // 2]
        self.start = list(range(1 << n))
        self.goal = [((1 << x.bit_count()) - 1) << (n - x.bit_count()) for x in self.start]
        images = []
        for layer in self.layers:
            image = []
            for x in self.start:
                y = x
                for a, b in layer:
                    if x & (1 << a) and not x & (1 << b):
                        y ^= (1 << a) | (1 << b)
                image.append(y)
            images.append(image)
        self.images = images
        matrix = np.array(images, dtype=np.uint16)
        final_ok = (matrix == np.array(self.goal)[None, :]).T
        self.bits = []
        for x in self.start:
            # Row-major flat index is first_layer * L + second_layer.
            packed = np.packbits(final_ok[matrix[:, x]].ravel(), bitorder='little')
            self.bits.append(int.from_bytes(packed.tobytes(), 'little'))
        self.all = (1 << len(self.layers)**2) - 1

    def advance(self, state, layer):
        image = self.images[layer]
        return sorted({image[x] for x in state})

    def sample(self, rng, depth, how):
        prefix = []
        state = self.start
        for _ in range(depth):
            sample = rng.sample(self.full, how)
            layer = min(sample, key=lambda i: len(self.advance(state, i)))
            state = self.advance(state, layer)
            prefix.append(layer)
        return prefix

    def evaluate(self, idx, prefix):
        state = self.start
        for layer in prefix:
            state = self.advance(state, layer)
        choices = self.all
        for x in state:
            if self.goal[x] != x:
                choices &= self.bits[x]
        count = choices.bit_count()
        witness = None
        if choices:
            first = (choices & -choices).bit_length() - 1
            indices = divmod(first, len(self.layers))
            verified = state
            for i in indices:
                verified = self.advance(verified, i)
            assert all(self.goal[x] == x for x in verified)
            witness = [self.layers[i] for i in indices]
        return dict(n=self.n, id=idx, prefix=[self.layers[i] for i in prefix],
                    outputs=state, by_weight=[sum(x.bit_count() == w for x in state)
                                             for w in range(self.n+1)],
                    suffix_count=count, witness=witness)


def main(n, out):
    start = time.monotonic()
    atlas = Atlas(n)
    rng = random.Random(20261203)
    sizes = (1, 8, 32)
    deck = itertools.product(atlas.full, repeat=3) if n == 6 else (
        atlas.sample(rng, 4, sizes[i % 3]) for i in range(5000))
    with gzip.open(out, 'wt') as f:
        for i, prefix in enumerate(deck):
            data = atlas.evaluate(i, prefix)
            data['prefix_candidates_per_step'] = None if n == 6 else sizes[i % 3]
            f.write(json.dumps(data, separators=(',', ':')) + '\n')
    print(json.dumps(dict(n=n, wall_seconds=time.monotonic()-start,
                          python=platform.python_version(), platform=platform.platform(),
                          numpy=np.__version__, layers=len(atlas.layers), rows=i+1)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('width', type=int, choices=[6, 8])
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    main(args.width, args.out)

# Minimum Spanning Tree Blitz: Fastest Solver Wins

[![make.fun live](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![Rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/cryoras/makefun-mst-blitz-dec16/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![Reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/cryoras/makefun-mst-blitz-dec16/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Exact minimum spanning tree solver, Built for make.fun. Bounty: https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa

`main.py` (Python 3.13, standard library only) reads one graph from
`/input/<id>.in` (the only file in `/input`) and writes one integer to
`/output/<id>.out`: the exact total weight of a minimum spanning tree, or
`-1` when the graph is not connected. Input is `n m` followed by `m` lines
of `u v w` with 0-based vertices, `1 <= n <= 50000`, `0 <= m <= 100000`, and
`0 <= w < 2^62`. Loops and repeated edges are allowed; a single vertex
answers `0`. The total can pass `2^63` and is written in full.

## How it is fast

Kruskal's algorithm, with every bulk step pushed into C:

- **Parsing.** One `bytes.translate` turns the whole input into a JSON array
  literal (spaces and newlines become commas), and CPython's C JSON scanner
  (`_json.make_scanner`, with a `map(int, data.split())` fallback) converts
  every integer in C. This measured about 1.5x faster than
  `map(int, data.split())` on large inputs, without paying the import cost
  of the `json` package. A trailing dummy element absorbs the final comma,
  so no slice copy of the text is made.
- **Sorting.** Edges are ordered by sorting edge indices with the weight
  list's `__getitem__` as the key: the sort runs entirely in C on plain
  ints and no edge tuples are ever built. This beat tuple edges, packed
  single-int edges, `(weight, index)` pairs, byte-weight ordering, and a
  heap-based scan in local benchmarks, most clearly on many-equal-weights
  inputs.
- **Union-find.** Each root slot stores the negative component size, so one
  list is both parent and size. Path halving plus union by size keeps finds
  near-constant even on long chains whose weights rise along the path, and
  the scan stops the moment `n-1` tree edges are taken.
- **Early `-1`.** Fewer than `n-1` edges answers immediately. For
  mid-density graphs (`m` about `3n`), a C-level endpoint set proves an
  isolated vertex far more cheaply than sorting and scanning every edge;
  outside that band the check is skipped because it costs more than it
  saves.

All arithmetic is exact integer arithmetic: no floats anywhere, so weights
near `2^62` and totals past `2^63` are handled exactly.

## Testing

Local run (the graded run uses `/input` and `/output` automatically):

```sh
printf '4 5\n0 1 1\n1 2 2\n2 3 3\n0 3 4\n1 3 5\n' > sample.txt
python3 main.py sample.txt
# 6
```

Verified against all 7 public examples (including the 17,600-vertex /
50,600-edge practice test), a brute-force oracle on 3,000 small random
graphs (loops, repeated edges, equal weights, zero and near-`2^62`
weights), an independent Prim oracle on 400 medium graphs (dense,
equal-weight, giant-weight, split and isolated-vertex shapes), adversarial
rising-weight chains in both directions, and synthetic replicas of the
described hidden shapes (dense, repeated weights, chain, star, loops and
repeated edges, zeros and giants, both disconnected shapes, and the
50,000 / 100,000 maximum) for timing.

MIT; SPDX-License-Identifier: MIT.

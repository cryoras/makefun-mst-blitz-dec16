"""Exact minimum spanning tree total, built for speed.

Reads one graph from $MAKEFUN_INPUT_DIR/<id>.in (the only file there;
fallback /input) and writes the exact MST total weight, or -1 when
disconnected, to $MAKEFUN_OUTPUT_DIR/<id>.out (fallback /output).
For local testing: python3 main.py <input> [output]  (prints if no output).

Method: Kruskal. The input bytes are turned into a JSON array literal by a
single C-level bytes.translate (space/LF -> comma) and parsed by CPython's C
JSON scanner (_json.make_scanner), which converts every integer in C and
avoids the much heavier `import json`. Edges are ordered by sorting edge
indices with the weight list's __getitem__ as key, so the sort itself runs
entirely in C on plain ints (no tuples are built). Union-find stores the
negative component size in the parent slot of each root, so one list serves
as both parent and size, with path halving and union by size. The scan stops
as soon as n-1 tree edges are taken. Weights and the total are exact Python
integers throughout, so totals past 2**63 are written in full.
"""

import os
import sys

# Bytes translation table: space and LF both become commas.
_TR = bytes.maketrans(b"\n ", b",,")

try:
    from _json import make_scanner

    class _Ctx:
        object_hook = None
        parse_int = int
        parse_float = float
        parse_constant = staticmethod(lambda s: 0)
        strict = True
        object_pairs_hook = None
        memo = {}

    _scan = make_scanner(_Ctx())

    def _parse(data):
        # "n m\nu v w\n..." -> "[n,m,u,v,w,...,0]". The trailing dummy 0
        # absorbs the final comma, saving a slice copy of the whole text;
        # it lands past the last real edge and is never indexed.
        tail = "0]" if data[-1] == 10 else ",0]"
        return _scan("[" + data.translate(_TR).decode() + tail, 0)[0]

except ImportError:  # pragma: no cover - _json ships with CPython
    def _parse(data):
        return list(map(int, data.split()))


def solve(data):
    nums = _parse(data)
    n = nums[0]
    m = nums[1]
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    us = nums[2::3]
    vs = nums[3::3]
    ws = nums[4::3]
    # Mid-density graphs (m about 3n): a C-level endpoint set proves an
    # isolated vertex, hence -1, for far less than sorting and scanning
    # every edge. Outside this band the check costs more than it saves.
    if 5 * n <= 2 * m <= 6 * n and len(set(us).union(vs)) < n:
        return -1
    order = sorted(range(m), key=ws.__getitem__)
    parent = [-1] * n  # root slots hold the negative component size
    total = 0
    taken = 0
    need = n - 1
    for i in order:
        u = us[i]
        v = vs[i]
        if u == v:  # a loop never joins a tree
            continue
        ru = u
        pu = parent[ru]
        while pu >= 0:
            ppu = parent[pu]
            if ppu < 0:
                ru = pu
                break
            parent[ru] = ppu
            ru = ppu
            pu = parent[ru]
        rv = v
        pv = parent[rv]
        while pv >= 0:
            ppv = parent[pv]
            if ppv < 0:
                rv = pv
                break
            parent[rv] = ppv
            rv = ppv
            pv = parent[rv]
        if ru != rv:
            if parent[ru] > parent[rv]:  # smaller component under larger
                ru, rv = rv, ru
            parent[ru] += parent[rv]
            parent[rv] = ru
            total += ws[i]
            taken += 1
            if taken == need:
                return total
    return -1


def main():
    argv = sys.argv
    if len(argv) > 1:
        with open(argv[1], "rb") as f:
            ans = solve(f.read())
        if len(argv) > 2:
            with open(argv[2], "w") as f:
                f.write("%d\n" % ans)
        else:
            print(ans)
        return
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        ans = solve(f.read())
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(out_dir, stem + ".out"), "w") as f:
        f.write("%d\n" % ans)


main()

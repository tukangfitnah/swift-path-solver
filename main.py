#!/usr/bin/env python3
"""Swift Path Solver — fastest exact single-source shortest-path answers.

Reads one case and writes one answer per query: the least total weight of a
directed path from s to t, or -1 when t is unreachable from s.

Grading layout (see the bounty rules): the case is the only file in /input,
named <id>.in; the answers go to /output/<id>.out. For local use the two
paths can also be given on the command line:

    python3 main.py [input_file] [output_file]

Method, written from the brief alone: one Dijkstra run (binary heap, exact
Python integers — never floats, so totals past 2**53 stay exact) per
different query source, with the queries grouped by source first. A run
stops as soon as every distinct target asked from that source is settled,
and repeated (source, target) pairs are answered from one computation.
Zero-weight edges and self-loops are handled by plain Dijkstra, which is
correct for all non-negative weights; s == t answers 0 because the source
is settled at distance 0 before any edge is followed.

Speed notes: the input is parsed with one C-level split + map(int, ...);
the adjacency is a list of (neighbour, weight) tuples per node; distances
live in one list that is reset only over the nodes a run actually touched,
so a case with many sources never pays a fresh O(N) array per source.
Standard library only; no network; deterministic.
"""

import os
import sys
from heapq import heappop, heappush


def solve(in_path, out_path):
    with open(in_path, "rb") as fh:
        raw = fh.read()
    nums = list(map(int, raw.split()))
    p = 0
    n = nums[p]
    m = nums[p + 1]
    q = nums[p + 2]
    p += 3

    # Adjacency: adj[u] is a list of (v, w). Parallel edges are kept as-is;
    # Dijkstra picks the lightest usable one on its own.
    adj = [[] for _ in range(n)]
    for _ in range(m):
        u = nums[p]
        v = nums[p + 1]
        w = nums[p + 2]
        p += 3
        adj[u].append((v, w))

    # Group queries by source, and inside a source by target, so each
    # distinct (source, target) pair is computed once however often asked.
    by_source = {}
    for qi in range(q):
        s = nums[p]
        t = nums[p + 1]
        p += 2
        slots = by_source.get(s)
        if slots is None:
            by_source[s] = {t: [qi]}
        else:
            lst = slots.get(t)
            if lst is None:
                slots[t] = [qi]
            else:
                lst.append(qi)

    answers = [-1] * q
    # One distance array for the whole case. A run records every node it
    # touches (first finite distance) and resets exactly those afterwards,
    # so the array is back to all-infinite without an O(N) sweep.
    dist = [None] * n
    touched = []

    for s, targets in by_source.items():
        # s == t answers 0 at once: the source settles at distance 0.
        remaining = len(targets)
        heap = [(0, s)]
        dist[s] = 0
        touched.append(s)
        push = heappush
        pop = heappop
        while heap:
            d, u = pop(heap)
            # A node can sit in the heap several times; an entry whose
            # distance no longer matches dist[u] was superseded by a
            # shorter one, so it is stale and skipped, never relaxed.
            if dist[u] != d:
                continue
            slots = targets.get(u)
            if slots is not None:
                for qi in slots:
                    answers[qi] = d
                remaining -= 1
                if remaining == 0:
                    break
            du = d
            for v, w in adj[u]:
                nd = du + w
                dv = dist[v]
                if dv is None or nd < dv:
                    if dv is None:
                        touched.append(v)
                    dist[v] = nd
                    push(heap, (nd, v))
        for node in touched:
            dist[node] = None
        del touched[:]

    with open(out_path, "w") as fh:
        fh.write("\n".join(str(a) for a in answers))
        fh.write("\n")


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    elif len(argv) == 2:
        in_path, out_path = argv[1], argv[1] + ".out"
    else:
        in_dir = "/input"
        out_dir = "/output"
        names = [name for name in os.listdir(in_dir) if name.endswith(".in")]
        names.sort()
        in_name = names[0]
        in_path = os.path.join(in_dir, in_name)
        out_path = os.path.join(out_dir, in_name[:-3] + ".out")
        os.makedirs(out_dir, exist_ok=True)
    solve(in_path, out_path)


if __name__ == "__main__":
    main(sys.argv)

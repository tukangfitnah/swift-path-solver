# RESEARCH.md — Shortest Path Blitz

## Task (from the bounty brief + kit RULES.txt)

Python 3.13 program, stdlib only. One case per run: `N M Q`, then M directed
edges `u v w` (0 <= w <= 10^12, parallel edges and self-loops allowed), then
Q queries `s t`. Write one line per query: the least total directed-path
weight from s to t, or -1 if unreachable. Answers are exact integers (totals
can pass 2^53, up to ~10^16), compared line by line.

Grading detail that overrides the brief's wording: the program does NOT use
stdin/stdout. It reads the only file in `/input` (`<id>.in`) and writes to
`/output/<id>.out`. Hidden caps: 1.65 s wall on eight tests, 1.2 s on the
edge-graph test, 0.6 s on the no-edge test, Python start included; 1 CPU,
1024 MB. The reference Dijkstra took 0.28–0.40 s wall on the graders'
hardware, so each cap is 4x+ the reference — a per-source Dijkstra with
early stop is the right shape, and the win is in the constants.

## Approach (implemented in main.py, written from the brief)

1. **Parse once, in C.** `read().split()` + `map(int, ...)` into one int list,
   walked with an index pointer. No per-line splitting.
2. **Group queries by source, dedupe by target.** Each distinct
   (source, target) pair is computed once, however often asked — this is
   what makes the 50,000-queries-over-25-pairs test cheap.
3. **One Dijkstra per distinct source** (binary heap via `heapq`, exact
   `int` distances, never floats). Stops as soon as every distinct target
   of that source is settled. `s == t` answers 0 naturally (source settles
   at distance 0 first). Zero-weight edges and cycles are fine: Dijkstra
   only needs non-negative weights, and a node is only used once popped
   with its final distance.
4. **One distance array, reset by touch list.** Distances live in a single
   list of `None` (unreached); each run records the nodes it touches and
   resets exactly those, so a case with 291 sources never pays a fresh
   O(N) array per source.
5. **Adjacency as lists of (v, w) tuples.** Parallel edges are kept; the
   heap resolves them. No preprocessing pass to drop heavier parallels —
   that pass costs more than it saves at these sizes.

## Measurements (this VM, Python 3.12, wall incl. interpreter start)

| case | time |
|---|---|
| ex1-brief / ex2-edges / ex3-single | < 0.05 s each, exact match |
| p1-practice (13,003 nodes, 27,207 edges, 10,000 q, 3 src) | 0.19 s, exact match (cap 1.6 s) |
| synthetic 20k-node chain, 1e11–1e12 weights, 10,001 q | 0.09 s |
| synthetic fan-out 21k nodes / 52k edges, 10,001 q | 0.15 s |
| synthetic 50k queries over 25 pairs | 0.21 s |
| synthetic 291 sources, ~18k nodes | 0.09 s |
| synthetic 0/1/2 weights, 12,345 nodes, 10,000 q | 0.14 s |
| synthetic road grid 12k nodes / 40k edges, 10,000 q | 0.16 s |

## Verification

- The 3 public examples + the practice case match the kit's reference
  outputs exactly (`tests/check_tests.py`).
- 8 randomized cases (N up to 60, M up to 300, weights up to 10^12,
  zero weights, parallel edges, self-loops, s == t, repeated pairs, M = 0)
  cross-checked against an independently written naive O(N^2) per-query
  Dijkstra — all agree.

## Edge cases handled

- M = 0: everything -1 except s == t (0).
- s == t: 0, even with a self-loop or a zero cycle through s.
- Parallel edges: lightest usable wins; first/middle/last order irrelevant.
- Zero-weight edges and zero cycles: no infinite loop, exact distances.
- Unreachable: -1; a node first reached by a heavier edge is still
  relaxed correctly (no "first reach fixes distance" bug).
- Totals > 2^53: exact ints, no float anywhere in the path arithmetic.
- Duplicate queries: answered from the same computation, in input order.

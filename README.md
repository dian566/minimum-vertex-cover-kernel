# Minimum Vertex Cover: Fast Exact Graph Kernel

[![make.fun](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/dian566/minimum-vertex-cover-kernel/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/dian566/minimum-vertex-cover-kernel/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme)

Entry for the [Minimum Vertex Cover: Fast Exact Graph Kernel](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
bounty on make.fun.

`main.py` (Python standard library only, no network) reads a batch of
undirected graphs from `/input/<id>.in` and writes the exact minimum
vertex cover size of each graph to `/output/<id>.out`, one integer per
line. With no `/input` files it reads the batch from stdin and writes
to stdout, so the public sample checks with `python3 main.py < sample.txt`.

## Approach

Minimum vertex cover = N - maximum independent set, and a maximum
independent set is a maximum clique of the complement graph. The solver
splits each graph into connected components and picks per component:

- Dense or near-regular components: Tomita MCQ maximum clique on the
  complement (bitmask adjacency, greedy-coloring bound, greedy clique
  lower bound first).
- Sparse irregular components: exact kernel branching on the cover
  itself - isolated vertices drop out, a leaf forces its neighbour in,
  branch on a max-degree vertex (take it, or take all its neighbours),
  with a maximal-matching lower bound and a greedy-cover incumbent.

Parsing is a single `map(int, data.split())` over the raw bytes.

Verified against brute force on thousands of random graphs (N <= 16,
densities 0 to 1) and against the kit's public examples
(ex1-brief, ex2-edges, p1-practice).

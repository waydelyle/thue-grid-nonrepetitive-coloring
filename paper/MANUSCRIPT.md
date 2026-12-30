# Exact Nonrepetitive (Thue) Coloring Thresholds for Rectangular Grids: 6-Criticality of 5 x 8, Complete 5-Colorable Boundary, and an Explicit 6-Coloring of 11 x 11

**Author:** Wayde Lyle, Independent (Isle of Man), ORCID `0009-0002-3379-4540`
**Date:** 30 December 2026

## Abstract

We establish machine-verified exact values of the vertex nonrepetitive (Thue) chromatic number `pi(G(m, n))` for finite rectangular grid graphs `G(m, n) = P_m square P_n` (`m <= n`) via SAT-generated DRAT UNSAT refutations and exact unmerged depth-first witness verification with no path-length bound. First, we determine the complete set of 5-colorable full rectangular grids with both sides at least 4 by certifying the sharp width-4 transition `pi(4 x 12) = 5` versus `pi(4 x 13) = 6`, the sharp width-5 transition `pi(5 x 7) = 5` versus `pi(5 x 8) = 6`, and independently confirming the width-6 transition `pi(6 x 6) = 5` versus `pi(6 x 7) = 6` (where `pi >= 5` for `m, n >= 4` is known from Fertin, Raspaud, and Reed (2004), and `pi(6 x 6) <= 5` and `pi(6 x 7) >= 6` follow from Tao, Zhang, Zhang, and Toole (`arXiv:2510.11263`)). Second, we prove that `G(5, 8)` is the unique smallest-area **full rectangle** (up to transposition) requiring 6 colors, and we prove by complete verification of all 40 single-vertex deletions and all 67 single-edge deletions that `G(5, 8)` is 6-critical. We emphasize explicitly that `5 x 8` (40 vertices) is not vertex-minimal among planar graphs (a 7-vertex pentagonal bipyramid already has `pi = 6`) nor among arbitrary square-lattice subgraphs (deleting two further corner vertices from Tao et al.'s 41-vertex corner-deleted `6 x 7` patch yields a DRAT-verified 39-vertex square-lattice subgraph with `pi = 6`, and 39 itself is not claimed minimal). Third, we construct and verify an explicit unrestricted 6-coloring of `G(11, 11)` (`pi(11 x 11) <= 6`), which combines with Tao et al.'s `6 x 7` lower bound to give `pi(s x s) = 6` for all `7 <= s <= 11`. The bounds for the infinite square grid remain `6 <= pi(Z^2) <= 12`. We note explicitly that Toole's 2013 thesis (*Repetition-free vertex colorings of grid graphs*) was inaccessible and unread during literature checks.

---

## 1. Definitions and Scope

For positive integers `m <= n`, let `G(m, n) = P_m square P_n` be the rectangular grid graph on vertex set `V = {0, 1, ..., m*n - 1}`, indexed in row-major order `v = r * n + c` (`0 <= r < m`, `0 <= c < n`), where two vertices are adjacent if and only if their Manhattan distance `|r_1 - r_2| + |c_1 - c_2|` equals `1`. There is no wraparound and there are no diagonal edges.

A vertex coloring `c : V -> {0, ..., k - 1}` is **nonrepetitive** (or **Thue**) if no simple path `P = (u_0, u_1, ..., u_{2r-1})` of even order `2r` (`r >= 1`) in `G` satisfies `c(u_i) = c(u_{r+i})` for all `0 <= i < r`. Paths may contain chords in `G`. Checking whole squares suffices to rule out any square factor along any simple path, since a subpath of a simple path is simple. The **Thue chromatic number** `pi(G)` is the smallest `k` admitting such a coloring. A graph `G` is **`k`-critical** (with respect to `pi`) if `pi(G) = k` and `pi(H) < k` for every proper subgraph `H` of `G`.

Because `pi` is monotone under taking subgraphs (if `H` is a subgraph of `G`, then `pi(H) <= pi(G)`), any positive witness for `G(a, b)` gives an upper bound for every `G(m, n)` with `m <= a` and `n <= b`, and any refutation for `G(a, b)` gives a lower bound for every `G(m, n)` with `a <= m` and `b <= n`.

---

## 2. Main Certified Theorems

### Theorem 1 (Complete 5-Colorable Boundary for Full Rectangles with `m, n >= 4`)

For all integers `4 <= m <= n`:
- `pi(4 x n) = 5` if `4 <= n <= 12`, and `pi(4 x n) >= 6` if `n >= 13` (with `pi(4 x 13) = pi(4 x 14) = 6`).
- `pi(5 x n) = 5` if `5 <= n <= 7`, and `pi(5 x n) >= 6` if `n >= 8` (with `pi(5 x n) = 6` for `8 <= n <= 14`).
- `pi(6 x 6) = 5`, and `pi(6 x n) >= 6` if `n >= 7` (with `pi(6 x n) = 6` for `7 <= n <= 14`).
- `pi(m x n) >= 6` whenever `7 <= m <= n`.

In particular, there are exactly 13 full rectangles (up to transposition) with both sides at least 4 that admit a nonrepetitive 5-coloring: `4 x 4` through `4 x 12` (9 rectangles), `5 x 5` through `5 x 7` (3 rectangles), and `6 x 6` (1 rectangle).

**Proof and Attribution:**
- The lower bound `pi(m x n) >= 5` for all `m, n >= 4` is known from the star-coloring bound of Fertin, Raspaud, and Reed (2004), because every nonrepetitive coloring is a star coloring; it is also independently re-certified here by `g3x4k4.drat.gz` (and `g4x4k4.drat.gz`).
- Width 4: `witnesses/rectangles/g4x12k5.grid` gives `pi(4 x 12) <= 5` (hence `pi(4 x n) = 5` for `4 <= n <= 12`). `certificates/g4x13k5.drat.gz` proves `pi(4 x 13) >= 6`, and `witnesses/rectangles/g4x14k6.grid` gives `pi(4 x 14) <= 6`.
- Width 5: `witnesses/rectangles/g5x7k5.grid` gives `pi(5 x 7) <= 5` (hence `pi(5 x n) = 5` for `5 <= n <= 7`). `certificates/g5x8k5.drat.gz` proves `pi(5 x 8) >= 6`, and `witnesses/rectangles/g5x14k6.grid` (as well as `g5x8k6.grid`) gives `pi(5 x n) <= 6` for `n <= 14`.
- Width 6: `pi(6 x 6) <= 5` and `pi(6 x 7) >= 6` were previously established via the 40-vertex and 41-vertex square-lattice patches of Tao, Zhang, Zhang, and Toole (`arXiv:2510.11263`, Figure 3 and Table 1), and valid 6-colored sub-windows up to `7 x 10` and `9 x 8` already exist inside Arevalo's published partial `10 x 10` witness (September 2026). We independently verify `g6x6k5.grid`, `g6x7k5.drat.gz`, `m6x7d3.drat.gz` (the 41-vertex corner-deleted `6 x 7` patch), and `h6x14.grid` (`6 x 14`, 6 colors).
- Widths `m >= 7`: Every `G(m, n)` with `7 <= m <= n` contains `G(6, 7)`, so `pi(m x n) >= 6`. Q.E.D.

### Theorem 2 (Unique Smallest-Area Full Rectangle with `pi = 6`)

Up to transposition, `G(5, 8)` (area 40) is the unique full rectangular grid `G(m, n)` with area `m * n <= 40` that requires 6 colors.

**Proof:** Assume `1 <= m <= n` and `m * n <= 40`.
- `m = 1`: `pi(1 x n) <= 3` by Thue's theorem (1906).
- `m = 2`: `n <= 20`, so `G(2, n)` is a subgraph of `G(3, 32)`, which is 5-colored by `g3x32k5.grid`.
- `m = 3`: `n <= 13`, also a subgraph of `G(3, 32)` (`g3x32k5.grid`).
- `m = 4`: `n <= 10`, a subgraph of `G(4, 12)` (`g4x12k5.grid`).
- `m = 5`: `n <= 7` is a subgraph of `G(5, 7)` (`g5x7k5.grid`), leaving `n = 8`, where `g5x8k5.drat.gz` and `g5x8k6.grid` prove `pi(5 x 8) = 6`.
- `m = 6`: `n = 6`, which satisfies `pi(6 x 6) = 5` (`g6x6k5.grid`, also anticipated by Tao et al. 2025).
- `m >= 7`: impossible since `m * n >= 49 > 40`.

Thus `5 x 8` is the unique smallest-area full rectangle requiring 6 colors. Q.E.D.

**Important Minimality Qualification (Why `5 x 8` Is Not a Vertex-Minimum Lattice Subgraph):**
Minimality in Theorem 2 holds strictly over **full rectangular grids** `P_m square P_n`.
- Over **general graphs**, `K_6` has 6 vertices and `pi(K_6) = 6`.
- Over **planar graphs**, the 7-vertex pentagonal bipyramid (`C_5` plus two apex vertices) already has `pi = 6`.
- Over **bipartite graphs**, `K_{5,5}` has 10 vertices and `pi = 6`.
- Over **arbitrary square-lattice subgraphs**, `5 x 8` (40 vertices) is **not** vertex-minimal: starting from Tao et al.'s 41-vertex patch (`6 x 7` minus one corner), deleting two additional corner vertices (removing three corner cells from `6 x 7` in total: `(0, 6)`, `(5, 5)`, and `(5, 6)`) produces a DRAT-verified **39-vertex** square-lattice subgraph that also requires 6 colors (and 39 itself is not claimed minimal; the exact minimum vertex count over all square-lattice subgraphs with `pi = 6` remains open).

### Theorem 3 (6-Criticality of `G(5, 8)`)

The grid `G(5, 8)` is 6-critical: `pi(G(5, 8)) = 6`, and every proper subgraph `H` of `G(5, 8)` satisfies `pi(H) <= 5`. Moreover, every maximal proper subgraph (`G(5, 8) - v` for each of the 40 vertices `v`, and `G(5, 8) - e` for each of the 67 edges `e`) has exact Thue chromatic number `pi = 5`.

**Proof:**
Every proper subgraph `H` of `G(5, 8)` is contained in `G(5, 8) - v` for some vertex `v` or in `G(5, 8) - e` for some edge `e`. Under the four dihedral reflections `D_2 = {id, H, V, HV}` of the `5 x 8` rectangle, the 40 vertices partition into 12 orbits represented by `m5x8d3.grid` (omitting `v = 0`) and `d1.grid, d2.grid, d3.grid, d8.grid, d9.grid, d10.grid, d11.grid, d16.grid, d17.grid, d18.grid, d19.grid`, and the 67 edges partition into 20 orbits represented by `e*_*.grid` in `witnesses/deletions_5x8/`. Reconstructing all 40 vertex-deleted graphs and all 67 edge-deleted graphs explicitly via `D_2` reflections and checking each graph with our exact unmerged C++20 DFS verifier confirms 5-colorability for all 107 maximal proper subgraphs (and restoring the omitted edge causes all 20 edge-deletion witnesses to fail on full `G(5, 8)`).

Finally, `G(5, 8)` contains two vertex-disjoint (hence edge-disjoint) copies of `G(3, 4)`: rows `0..2`, columns `0..3` and rows `0..2`, columns `4..7`. Deleting any single vertex or any single edge leaves at least one intact copy of `G(3, 4)`. Since `certificates/g3x4k4.drat.gz` proves `pi(3 x 4) >= 5`, all 107 maximal proper subgraphs have exact value `pi = 5`. Q.E.D.

### Theorem 4 (Explicit 6-Coloring Upper Bound for `11 x 11` and Exact Squares `1 <= s <= 11`)

The `11 x 11` grid satisfies `pi(11 x 11) <= 6`, witnessed explicitly by `witnesses/rectangles/q11.grid`. Combined with the previously known lower bound `pi(11 x 11) >= pi(6 x 7) >= 6` of Tao, Zhang, Zhang, and Toole (`arXiv:2510.11263`), this establishes exact values for all square grids `G(s, s)` with `1 <= s <= 11`:

| Square `s x s` | `pi(s x s)` | Lower-Bound Basis | Upper-Bound Basis |
|---|---|---|---|
| `1 x 1` | 1 | Trivial | Trivial |
| `2 x 2` | 3 | `C_4` cannot be 2-colored nonrepetitively | Explicit 3-coloring |
| `3 x 3` | 4 | `g3x3k3.drat.gz` (and exhaustive enumeration) | `g3x3k4.grid` |
| `4 x 4` | 5 | Fertin, Raspaud, and Reed (2004); `g4x4k4.drat.gz` | Restriction of `g6x6k5.grid` |
| `5 x 5` | 5 | Fertin, Raspaud, and Reed (2004); `g3x4k4.drat.gz` | Restriction of `g6x6k5.grid` |
| `6 x 6` | 5 | Fertin, Raspaud, and Reed (2004); `g3x4k4.drat.gz` | Tao et al. (2025) 40-vertex patch; `g6x6k5.grid` |
| `7 x 7` | 6 | Tao et al. (2025) `6 x 7` lower bound; `g6x7k5.drat.gz` | Implicit in Arevalo (2026) sub-window; `g7x7k6.grid`, `q11.grid` |
| `8 x 8` | 6 | Tao et al. (2025) `6 x 7` lower bound; `g6x7k5.drat.gz` | Implicit in Arevalo (2026) sub-window; `g8x8k6.grid`, `q11.grid` |
| `9 x 9` | 6 | Tao et al. (2025) `6 x 7` lower bound; `g6x7k5.drat.gz` | `rot9.grid`, `q11.grid` |
| `10 x 10` | 6 | Tao et al. (2025) `6 x 7` lower bound; `g6x7k5.drat.gz` | `q10.grid`, `q11.grid` (Arevalo 2026 `10 x 10` witness is partial only) |
| `11 x 11` | 6 | Tao et al. (2025) `6 x 7` lower bound; `g6x7k5.drat.gz` | `q11.grid` (new explicit upper bound) |

The `q11.grid` witness is invariant under clockwise quarter-turn rotation `(r, c) -> (c, 10 - r)` composed with the color permutation `0 -> 4, 1 -> 0, 2 -> 2, 3 -> 1, 4 -> 3, 5 -> 5`. No rotational assumption is ever used in any lower bound.

---

## 3. Exact Verification Methodology and Soundness Proofs

### 3.1 Exact Unmerged Parallel-Prefix DFS (`verification/verify_thue.cpp`)

To verify positive witnesses without any path-length cap or state-merging assumptions, `verify_thue.cpp` implements an unmerged parallel-prefix depth-first search (`--mode pure`), alongside a lossless memoized variant (`--mode memo`) and literal simple-path enumeration (`--mode brute`):

1. Check every active edge `{u, v}` for `c(u) = c(v)` (ruling out `r = 1`).
2. For every active vertex `w_0` and every active vertex `v_0 != w_0` with `c(v_0) = c(w_0)`, recursively extend two vertex-disjoint simple prefixes `(v_0, ..., v_t)` and `(w_0, ..., w_t)` with `c(v_i) = c(w_i)` while maintaining an exact 256-bit visited mask `S`.
3. Whenever `{v_t, w_0}` is an active edge, emit the simple repetitive path `(v_0, ..., v_t, w_0, ..., w_t)` and independently validate its simplicity, edge adjacency, and color repetition.

**Completeness:** Any simple repetitive path `(u_0, ..., u_{2r-1})` with `r >= 2` is visited by starting at `w_0 = u_r`, `v_0 = u_0` and extending `t = 0, ..., r - 2` along `(u_t, u_{r+t})`, hitting the closing edge `{u_{r-1}, u_r}` at step `r - 1`. No length cap is applied at any stage.

**Calibration:** All three engines (`brute`, `pure`, `memo`) agree with zero discrepancies across all `4^6 = 4,096` 4-colorings of `G(2, 3)` (192 valid) and all `3^9 = 19,683` 3-colorings of `G(3, 3)` (0 valid). On `q11.grid`, `--mode pure` explores `704,860` nodes reaching half-length `max_r = 24` in ~13 ms and confirms zero repetitions of any length up to 120.

### 3.2 Soundness of the CNF Encoding and DRAT Refutations

Each of the 12 refutation instances in `certificates/` uses variables:
- `x(v, c) = v * k + c + 1` for `0 <= v < n`, `0 <= c < k` (vertex `v` has color `c`), and
- `eq(u, v) = n * k + v * (v - 1) / 2 + u + 1` for `0 <= u < v < n` (color equality indicator).

The verification script `verification/verify_all.py` independently reconstructs the exact clause multiset of every `.cnf.gz` file and verifies a 1-to-1 match with zero extra or missing clauses across exactly six clause families:
1. **At-least-one (`n` clauses):** `OR_{c=0}^{k-1} x(v, c)`.
2. **At-most-one (`n * C(k, 2)` clauses):** `(-x(v, i) OR -x(v, j))` for `i < j`.
3. **First-occurrence color canonicalization (`n * (k - 1)` clauses):** `(-x(v, j) OR OR_{u=0}^{v-1} x(u, j - 1))` for `j >= 1`.
4. **Equality implication (`C(n, 2) * k` clauses):** `(-x(u, c) OR -x(v, c) OR eq(u, v))`.
5. **Active edge inequality (`|E(G \ mask)|` clauses):** `(-eq(u, v))` for every active edge `{u, v}`.
6. **Simple even-length path cuts (`.cuts.gz`):** `OR_{i=0}^{r-1} (-eq(p_i, p_{r+i}))`, where each serialized path `(p_0, ..., p_{2r-1})` is verified to have even length `>= 4`, pairwise distinct vertices outside `mask`, and active grid edges between consecutive vertices.

**Soundness Theorem:** If `G \ mask` admits a valid nonrepetitive `k`-coloring `c`, extend `c` to any masked vertices by copying an active vertex's color, relabel colors by order of first appearance along `0, ..., n - 1` to obtain an equivalent nonrepetitive `k`-coloring `c'`, and set `x(v, j) = [c'(v) = j]` and `eq(u, v) = [c'(u) = c'(v)]`. All six clause families are satisfied (no masked vertex appears in Families 5 or 6, and no geometric symmetry-breaking clauses appear in any UNSAT formula). Hence unsatisfiability of the CNF rigorously proves `pi(G \ mask) >= k + 1`.

### 3.3 Summary of All 12 DRAT-Verified Refutations

All 12 proofs are pure RUP / resolution refutations verified with upstream `drat-trim` (commit `2e3b2dc0ecf938addbd779d42877b6ed69d9a985`), returning `s VERIFIED`:

| Instance | Graph (`mask`) | `k` | Variables | Clauses | Path Cuts | `drat-trim` Result | Implied Lower Bound |
|---|---|---:|---:|---:|---:|---|---|
| `g2x9k4` | `2 x 9` | 4 | 225 | 1,321 | 504 | `s VERIFIED` | `pi(2 x 9) >= 5` |
| `g3x3k3` | `3 x 3` | 3 | 63 | 214 | 40 | `s VERIFIED` | `pi(3 x 3) >= 4` |
| `g3x4k4` | `3 x 4` | 4 | 114 | 510 | 109 | `s VERIFIED` | `pi(3 x 4) >= 5` |
| `g3x5k4` | `3 x 5` | 4 | 165 | 770 | 178 | `s VERIFIED` | `pi(3 x 5) >= 5` |
| `g3x6k4` | `3 x 6` | 4 | 225 | 1,058 | 239 | `s VERIFIED` | `pi(3 x 6) >= 5` |
| `g4x4k4` | `4 x 4` | 4 | 184 | 780 | 116 | `s VERIFIED` | `pi(4 x 4) >= 5` |
| `g4x5k4` | `4 x 5` | 4 | 270 | 1,154 | 163 | `s VERIFIED` | `pi(4 x 5) >= 5` |
| `g4x13k5` | `4 x 13` | 5 | 1,586 | 66,427 | 58,930 | `s VERIFIED` | `pi(4 x 13) >= 6` |
| `g4x14k5` | `4 x 14` | 5 | 1,820 | 79,172 | 70,538 | `s VERIFIED` | `pi(4 x 14) >= 6` |
| `g5x8k5` | `5 x 8` | 5 | 980 | 21,460 | 16,893 | `s VERIFIED` | `pi(5 x 8) >= 6` |
| `g6x7k5` | `6 x 7` | 5 | 1,071 | 19,647 | 14,641 | `s VERIFIED` | `pi(6 x 7) >= 6` |
| `m6x7d3` | `6 x 7` (`{0}`) | 5 | 1,071 | 18,653 | 13,649 | `s VERIFIED` | `pi(6 x 7 - v_0) >= 6` |

---

## 4. Search Limits and Open Problems

The complete run ledger (`data/dead_end_ledger.csv`) records 53 verified SAT witnesses, 12 DRAT-verified UNSAT refutations, 11 budget-exhausted (`UNKNOWN`) runs, 2 archived negative controls, and 1 input guard corrected on retry. In particular, quarter-turn and folded searches on `12 x 12` and `13 x 13` with 6 colors, and half-turn searches on `6 x 15` with 6 colors, reached their round limits and yield no lower bound.

Open questions left unresolved by this dataset:
1. Does `pi(3 x n) = 5` hold for all `n >= 4`, or is there a finite threshold where `3 x n` requires 6 colors?
2. What is the exact minimum vertex count of a square-lattice subgraph `H subset Z^2` with `pi(H) = 6` (currently known to be at most 39)?
3. What is the largest `s` with `pi(s x s) = 6` (currently `s >= 11`), and what is the true value of `pi(Z^2) in [6, 12]`?

---

## References

1. A. Thue (1906), *Uber unendliche Zeichenreihen*, Norske Vid. Selsk. Skr. I. Mat.-Nat. Kl. Christiana 7, 1-22.
2. G. Fertin, A. Raspaud, and B. Reed (2004), *Star coloring of graphs*, Journal of Graph Theory 47(3), 163-182.
3. D. R. Wood (2021), *Nonrepetitive graph colouring*, Electronic Journal of Combinatorics, Dynamic Survey DS24, `DOI 10.37236/9777` (`arXiv:2009.02001`).
4. W. Tao (2026), *The nonrepetitive coloring of grids*, Discrete Mathematics 349, 114828, `DOI 10.1016/j.disc.2025.114828` (`arXiv:2303.16237`).
5. W. Tao, W. Zhang, Y. Zhang, and J. Toole (2025), *Lower bounds on nonrepetitive coloring of grids*, `arXiv:2510.11263`.
6. F. Arevalo (September 2026), *Nonrepetitive lattices* (computational note and dataset), `https://fabianarevalo.com/nonrepetitive-lattices` and `https://github.com/farev/Matematica/blob/4404f5bd46cd9248807980ea73a8a6467afdb342/conjectures/nonrepetitive-lattices/NOTE.md`.
7. J. Toole (2013), *Repetition-free vertex colorings of grid graphs*, Master's Thesis, California State University San Marcos (inaccessible and unread; known only via citations in Tao et al. 2025).

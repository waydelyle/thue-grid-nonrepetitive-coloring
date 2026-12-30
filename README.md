# Exact Nonrepetitive (Thue) Coloring Thresholds for Rectangular Grids

Machine-verified coloring witnesses and DRAT UNSAT refutations establishing exact nonrepetitive (Thue) vertex chromatic numbers `pi(P_m square P_n)` for finite rectangular grids `G(m, n) = P_m square P_n` (`m <= n`).

![Diagnostic summary of 11 x 11 6-coloring, exact rectangular grid thresholds, and 5 x 8 criticality](figures/diagnostic.png)

## Summary of Certified Results

Let `pi(G)` denote the vertex nonrepetitive (Thue) chromatic number of a graph `G`: the minimum number of colors in a vertex coloring such that no simple path on `2r` vertices (`r >= 1`) has the same color sequence on its first `r` vertices as on its last `r` vertices.

1. **Unique smallest-area full rectangle requiring 6 colors (`pi(5 x 8) = 6`) and 6-criticality.**
   Among all full rectangular grids `G(m, n)` with area `m * n <= 40`, the `5 x 8` grid is the unique rectangle (up to transposition) with `pi(5 x 8) = 6`. Every proper subgraph of `G(5, 8)` is 5-colorable, and every maximal proper subgraph (all 40 single-vertex deletions and all 67 single-edge deletions) has exact value `pi = 5`. Thus `G(5, 8)` is 6-critical.
   - **Scope note on minimality:** This minimality applies strictly to **full rectangles**, not to general planar graphs or arbitrary square-lattice subgraphs. Over planar graphs, the 7-vertex pentagonal bipyramid already has `pi = 6`. Over square-lattice subgraphs, Tao et al. (2025) gave a 41-vertex patch (`6 x 7` minus one corner) with `pi >= 6`, and deleting two further corner vertices from that 41-vertex patch (`6 x 7` minus three corner cells) yields a DRAT-verified 39-vertex square-lattice subgraph that also requires 6 colors (and 39 itself is not claimed minimal). Accordingly, `5 x 8` (40 vertices) is **not** a vertex-minimum square-lattice subgraph with `pi = 6`.

2. **Complete 5-colorable boundary for all full rectangles with both sides at least 4.**
   Combining DRAT-verified 5-color refutations and exact 5- and 6-coloring witnesses settles 5-colorability for every full rectangle `G(m, n)` with `4 <= m <= n`:
   - Width 4: `pi(4 x n) = 5` for `4 <= n <= 12`, and `pi(4 x 13) = pi(4 x 14) = 6` (`pi(4 x n) >= 6` for all `n >= 13`).
   - Width 5: `pi(5 x n) = 5` for `5 <= n <= 7`, and `pi(5 x n) = 6` for `8 <= n <= 14` (`pi(5 x n) >= 6` for all `n >= 8`).
   - Width 6: `pi(6 x 6) = 5` and `pi(6 x n) = 6` for `7 <= n <= 14` (`pi(6 x n) >= 6` for all `n >= 7`).
   - Widths `m >= 7`: every `G(m, n)` with `7 <= m <= n` contains `G(6, 7)`, so `pi(m x n) >= 6`.

3. **Explicit unrestricted 6-coloring of `11 x 11` (`pi(11 x 11) <= 6`, hence `pi(11 x 11) = 6`).**
   We provide an explicit quarter-turn symmetric 6-coloring [`witnesses/rectangles/q11.grid`](witnesses/rectangles/q11.grid) verified with zero path-length cap. Only the upper bound `pi(11 x 11) <= 6` is claimed as new here; the matching lower bound `pi(11 x 11) >= 6` already follows from Tao et al.'s `6 x 7` lower bound (2025), establishing exact values `pi(s x s) = 6` for all squares `7 <= s <= 11` (and `pi(s x s) = 1, 3, 4, 5, 5, 5` for `s = 1, 2, 3, 4, 5, 6`).

4. **Infinite square grid unchanged.**
   The general bounds for the infinite square grid `Z^2` remain `6 <= pi(Z^2) <= 12`, with the upper bound due to Tao (`Discrete Mathematics` 349 (2026) 114828, `DOI 10.1016/j.disc.2025.114828`) and the lower bound due to Tao, Zhang, Zhang, and Toole (`arXiv:2510.11263`).

> **Literature Scope & Priority Caveat:** Toole's 2013 master's thesis (*Repetition-free vertex colorings of grid graphs*, CSU San Marcos) was inaccessible and unread during literature checks. All novelty statements in this repository mean strictly "no prior source located in the searched literature" rather than an unqualified priority claim.

## Exact Threshold Table (`4 <= m <= 6`)

Every lower bound `pi(m x n) >= 5` for `m, n >= 4` is previously known from the star-coloring lower bound of Fertin, Raspaud, and Reed (2004), since every nonrepetitive coloring is a star coloring. In addition, `pi(6 x 6) <= 5` and `pi(6 x 7) >= 6` follow directly from the 40-vertex and 41-vertex patches of Tao, Zhang, Zhang, and Toole (`arXiv:2510.11263`), and valid 6-colored sub-windows up to `7 x 10` and `9 x 8` already exist inside Arevalo's published partial `10 x 10` witness (September 2026).

| Width `m` | `pi = 5` Lengths (`n`) | `pi = 6` Lengths Certified (`n`) | Last 5-Color Witness | First 5-Color DRAT Refutation | 6-Color Witness | Prior Art / Status |
|---|---|---|---|---|---|---|
| 4 | 4 through 12 | 13 through 14 | `g4x12k5.grid` | `g4x13k5.drat.gz` | `g4x14k6.grid` | Lower `>= 5` known (Fertin, Raspaud, and Reed 2004). Exact threshold `4 x 12 / 4 x 13` and `pi(4 x 13) = 6`: no prior source located in searched literature. |
| 5 | 5 through 7 | 8 through 14 | `g5x7k5.grid` | `g5x8k5.drat.gz` | `g5x14k6.grid` | Lower `>= 5` known (Fertin, Raspaud, and Reed 2004). Exact threshold `5 x 7 / 5 x 8`, `pi(5 x 8) = 6`, full-rectangle area minimality, and 6-criticality: no prior source located in searched literature. |
| 6 | 6 | 7 through 14 | `g6x6k5.grid` | `g6x7k5.drat.gz` | `h6x14.grid` | `pi(6 x 6) = 5` previously known/anticipated (Fertin, Raspaud, and Reed 2004 lower `5` + Tao et al. `arXiv:2510.11263` 40-vertex patch upper `5`). Lower bound `pi(6 x 7) >= 6` previously known/anticipated (Tao et al. `arXiv:2510.11263` 41-vertex patch); `pi(6 x 7) <= 6` is also implicit in Arevalo (2026) sub-windows up to `7 x 10`. |

At width `m = 3`, `g3x3k3.drat.gz` + `g3x3k4.grid` certify `pi(3 x 3) = 4`, and `g3x4k4.drat.gz` + `g3x32k5.grid` certify `pi(3 x n) = 5` for `4 <= n <= 32` (no claim is made for `3 x n` with `n > 32`). At width `m = 2`, `control.grid` and `g2x9k4.drat.gz` replicate `pi(2 x 8) = 4` and `pi(2 x 9) >= 5` (Toole 2013, as cited in Tao et al. 2025).

This tabulation directly addresses Open Question 4 of Arevalo (September 2026), which asks for a table of `pi(P_m square P_n)` for small `m`.

## Repository Contents

- [`paper/MANUSCRIPT.md`](paper/MANUSCRIPT.md): Complete technical writeup covering definitions, proofs, CNF encoding soundness, verification methodology, and limitations.
- [`paper/PRIOR_ART.md`](paper/PRIOR_ART.md): Detailed prior-art review, explicit disclosure of Arevalo's partial `10 x 10` witness and its valid sub-windows (`7 x 10`, `9 x 8`), Toole (2013) unread-thesis disclosure, and searched databases.
- [`witnesses/rectangles/`](witnesses/rectangles/): 21 positive `.grid` witnesses including `q11.grid`, `q10.grid`, `rot9.grid`, `h6x14.grid`, `g5x8k6.grid`, `g5x7k5.grid`, `g4x12k5.grid`, `g6x6k5.grid`, `g3x32k5.grid`, and `control.grid`.
- [`witnesses/deletions_5x8/`](witnesses/deletions_5x8/): All 12 vertex-deletion representatives (`m5x8d3.grid`, `d1.grid`..`d19.grid`) and 20 edge-deletion representatives (`e*_*.grid`) of `5 x 8`, generating all 40 vertex deletions and all 67 edge deletions under `D_2` reflections.
- [`witnesses/negative_controls/`](witnesses/negative_controls/): 2 deliberately invalid calibration files (`corrupt.grid`, `reference.grid`) verified to be rejected.
- [`certificates/`](certificates/): All 12 gzip-compressed DIMACS CNF formulas (`.cnf.gz`), serialized simple even-length path cuts (`.cuts.gz`), binary DRAT UNSAT proofs (`.drat.gz`), and `m6x7d3.mask`.
- [`data/dead_end_ledger.csv`](data/dead_end_ledger.csv): Complete 79-row run ledger (53 SAT, 12 UNSAT, 11 UNKNOWN budget limits, 2 negative controls, 1 input guard).
- [`verification/`](verification/): Standalone C++20 exact unmerged Thue DFS verifier (`verify_thue.cpp`), full orchestration and hostile-control test suite (`verify_all.py`), and SAT+DFS search source (`search.cpp`).
- [`figures/`](figures/): Publication figure (`diagnostic.png`) and reproducible Pillow generator script (`generate_figure.py`).
- [`SHA256SUMS`](SHA256SUMS): SHA-256 manifest covering every non-manifest file in the repository.

## Quick Reproduction

Requirements: Python 3.9+, a C++20 compiler (`clang++` or `g++`), and `drat-trim` (or `git` + a C compiler to build pinned upstream `drat-trim` automatically into a temporary directory).

```sh
# 1. Verify integrity of all files
shasum -a 256 -c SHA256SUMS

# 2. Run the full verification suite (calibration, 53 positive witnesses,
#    all 40 vertex + 67 edge deletions of 5 x 8, 2 archived negative controls,
#    all 12 CNF soundness audits + DRAT proof replays, 12 hostile controls,
#    and containment derivations)
python3 verification/verify_all.py --build-drat-trim

# Or, if drat-trim is already installed on PATH:
python3 verification/verify_all.py

# 3. Regenerate the figure (requires Pillow)
python3 figures/generate_figure.py
```

## Citation

If you use these witnesses, certificates, or verification scripts, please cite:

- Wayde Lyle, *Exact Nonrepetitive (Thue) Coloring Thresholds for Rectangular Grids: 6-Criticality of 5 x 8, Complete 5-Colorable Boundary, and an Explicit 6-Coloring of 11 x 11* (2026), GitHub repository `waydelyle/thue-grid-nonrepetitive-coloring`, ORCID `0009-0002-3379-4540`.

## License

Released under the [MIT License](LICENSE). Copyright (c) 2026 Wayde Lyle.

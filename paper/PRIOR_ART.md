# Prior Art, Attribution, and Literature Scope

Last checked: 30 December 2026.

The target parameter is the vertex nonrepetitive (Thue) chromatic number `pi(G)` on finite rectangular grids `G(m, n) = P_m square P_n`. Because no central registry of exact finite-grid Thue chromatic numbers exists, all novelty assessments in this repository mean strictly "no prior source located in the searched literature" rather than an unqualified priority claim.

## 1. Key Primary Literature and Direct Attributions

| Source | Relevant Results & Bounds | Role in This Repository |
|---|---|---|
| **Fertin, Raspaud, and Reed (2004)**, *Star coloring of graphs*, J. Graph Theory 47(3), 163-182 | Proved that the star chromatic number of `G(m, n)` is `5` for all `m, n >= 4`. | Because every nonrepetitive vertex coloring is a star coloring, `pi(m x n) >= 5` for all `m, n >= 4` is previously known and credited directly in our threshold table. |
| **Wood (2021)**, *Nonrepetitive graph colouring*, EJC Dynamic Survey DS24, `DOI 10.37236/9777` (`arXiv:2009.02001`) | Standard survey of vertex nonrepetitive colorings; planar graph bounds `11 <= pi(planar) <= 768`; earlier square-grid upper bound 16; no table of finite rectangles. | Definitions, conventions, and historical context. Edge-coloring results such as Alon, Grytczuk, Haluszczak, and Riordan (2002) are excluded as a distinct parameter. |
| **Tao (2026)**, *The nonrepetitive coloring of grids*, Discrete Mathematics 349, 114828, `DOI 10.1016/j.disc.2025.114828` (`arXiv:2303.16237`) | Proved `5 <= pi(P_n square P_n) <= 12` for large `n` (improving the general upper bound from 16 to 12). | Current best published upper bound `12` for the infinite square lattice `Z^2`. The infinite-grid range remains `[6, 12]`. |
| **Tao, Zhang, Zhang, and Toole (2025)**, `arXiv:2510.11263` (Table 1, Figure 3, Theorem 1.5, Theorem 1.8) | Proved `pi(Z^2) >= 6` via a 41-vertex spiral prefix inside `6 x 7` (specifically `6 x 7` minus one corner) that admits zero 5-colorings, while its 40-vertex prefix (containing `6 x 6` and `4 x 7`) admits two 5-colorings. Cites Toole (2013) for `pi(2 x n) >= 5` (`n >= 9`) and gives `pi(C_10) = 4` (Theorem 1.5). | Directly implies `pi(6 x 6) <= 5` (hence `pi(6 x 6) = 5` with Fertin-Raspaud-Reed) and `pi(6 x 7) >= 6` (hence `pi(s x s) >= 6` for all `s >= 7`, including `11 x 11`). Credited explicitly inside our threshold table and square-grid table. Note that the 41-vertex patch does not fit inside `5 x 8` or `4 x 13`, and Tao et al. neither claim 41 is minimal nor tabulate full rectangles. |
| **Arevalo (September 2026)**, *Nonrepetitive lattices*, `https://fabianarevalo.com/nonrepetitive-lattices` and GitHub `farev/Matematica` (`conjectures/nonrepetitive-lattices/NOTE.md`) | Theorem 1 recertifies the 41-vertex patch. Proposition 5 reports a partial 6-coloring of `10 x 10` free of repetitions on paths up to 18 vertices, explicitly disclosing repetitions at 20 and 24 vertices. **Open Question 4** explicitly asks for a table of `pi(P_m square P_n)` for small `m`. | Saved with normalized header as `witnesses/negative_controls/reference.grid` (rejected by our verifier, confirming repetitions beyond length 18). **Important disclosure:** Arevalo's published `10 x 10` witness already contains completely valid, unrestricted 6-colored rectangular sub-windows up to `7 x 10` and `9 x 8` (and hence `6 x 7`, `6 x 10`, `7 x 7`, and `8 x 8`). Our repository explicitly cites Arevalo's Open Question 4 and does not claim `pi(6 x 7) <= 6`, `pi(7 x 7) <= 6`, or `pi(8 x 8) <= 6` as novel upper bounds. |

## 2. Explicit Minimality Clarification (Full Rectangles vs. General Classes)

The `5 x 8` grid (40 vertices) is the unique smallest-area **full rectangular grid** requiring 6 colors (up to transposition), and is 6-critical under all 40 single-vertex and 67 single-edge deletions. It is **not** a vertex-minimum example over broader graph classes:

| Graph Class | Known Example with `pi = 6` | Vertices | Notes |
|---|---|---|---|
| General graphs | `K_6` | 6 | Trivial minimum |
| Planar graphs | Pentagonal bipyramid (`C_5` plus two apex vertices) | 7 | Exhaustive check |
| Bipartite graphs | `K_{5,5}` | 10 | Exhaustive check |
| Square-lattice subgraphs | `6 x 7` minus three corner cells `(0,6), (5,5), (5,6)` | 39 | DRAT-verified 39-vertex subgraph inside Tao et al.'s 41-vertex patch; 39 is not claimed minimal |
| Full rectangular grids `P_m square P_n` | `G(5, 8)` | 40 | Unique minimum-area full rectangle (up to transposition); 6-critical |

Accordingly, we make no claim that 40 vertices sets a square-lattice subgraph record over Tao et al.'s 41-vertex patch.

## 3. Claim-by-Claim Novelty Accounting

| Result | Status Relative to Searched Literature |
|---|---|
| `pi(4 x 12) = 5` and `pi(4 x 13) = 6` | Lower bound `pi(4 x 12) >= 5` known (Fertin, Raspaud, and Reed 2004). Exact threshold `4 x 12 / 4 x 13`: no prior source located in searched literature. |
| `pi(5 x 7) = 5` and `pi(5 x 8) = 6` | Lower bound `pi(5 x 7) >= 5` known (Fertin, Raspaud, and Reed 2004). Exact threshold `5 x 7 / 5 x 8`: no prior source located in searched literature. |
| `5 x 8` is unique smallest-area full rectangle with `pi = 6` | No prior source located in searched literature. |
| `5 x 8` is 6-critical (all 40 vertex and 67 edge deletions have `pi = 5`) | No prior source located in searched literature. |
| `pi(6 x 6) = 5` | Previously known / anticipated (Fertin, Raspaud, and Reed 2004 + Tao et al. 2025). |
| `pi(6 x 7) = 6` | Lower bound `>= 6` previously known / anticipated (Tao et al. 2025); upper bound `<= 6` implicit in Arevalo (2026) sub-windows. |
| `pi(11 x 11) <= 6` (explicit unrestricted 6-coloring `q11.grid`) | Upper bound `pi(11 x 11) <= 6` (and `q10.grid` unrestricted `10 x 10` 6-coloring): no prior source located in searched literature. Lower bound `pi(11 x 11) >= 6` previously known / anticipated via Tao et al. (2025). |
| Infinite square grid `6 <= pi(Z^2) <= 12` | Previously known (Tao et al. 2025 lower 6; Tao 2026 upper 12); unchanged. |

## 4. Unread Primary Source Disclosure (Toole 2013)

- **J. Toole (2013), *Repetition-free vertex colorings of grid graphs*, Master's Thesis, California State University San Marcos.**
  This thesis was inaccessible due to repository access restrictions and was **not read**. Its title directly covers nonrepetitive vertex colorings of grid graphs, and its contents are known to us only through citations in Tao, Zhang, Zhang, and Toole (`arXiv:2510.11263`), which cite it for `pi(P_2 square P_n) >= 5` (`n >= 9`). Because this thesis could contain additional finite rectangular grid results, we refrain from unqualified "first" claims throughout this repository.

## 5. Searched Databases and Limits

Literature checks covered:
- **arXiv** (title/abstract sweeps for nonrepetitive, Thue, and square-free vertex colorings of grids and lattices)
- **Crossref, HAL, zbMATH, Zenodo** (journal articles, preprints, and datasets)
- **OEIS** (sequence queries; only `A334303` for cycles surfaced)
- **GitHub** (including `WentaoZhangT-Zero/Nonrepetitive`, `farev/Matematica`, `DaiSijie/non-repetetive-graph-coloring`, and open PR searches)
- **Hexagon** (`hexagonmath.org`) and **ResearchGate**

No claim is made regarding unpublished manuscripts, theses behind access walls (notably Toole 2013), non-English publications, or unindexed supplementary files. The mathematical validity of every finite witness and DRAT refutation in this repository stands independently of literature priority.

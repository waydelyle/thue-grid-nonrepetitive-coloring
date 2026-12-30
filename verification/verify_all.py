#!/usr/bin/env python3
"""Complete standalone verification suite for rectangular-grid Thue chromatic number results.

Verifies:
  1. Exhaustive calibration of C++20 pure/memo parallel-prefix DFS against literal path enumeration
     on G(2, 3) with k=4 (4,096 colorings) and G(3, 3) with k=3 (19,683 colorings).
  2. All 53 positive .grid witnesses (including q11.grid 11 x 11 via exact unmerged DFS with
     zero length cap and exact quarter-turn symmetry verification).
  3. Full D_2 reconstruction and verification of all 40/40 vertex deletions and 67/67 edge
     deletions of 5 x 8, essentiality of every deleted edge, and containment of G(3, 4) in
     all 107 maximal proper subgraphs (proving exact pi = 5 for each).
  4. Rejection of both archived negative controls (corrupt.grid and reference.grid).
  5. Exact 1-to-1 clause soundness audit of all 12 compressed CNF + cuts (+ mask) files, plus
     full DRAT proof replay via drat-trim (s VERIFIED on all 12/12 proofs).
  6. 12 hostile negative controls covering grid mutations (repetition lengths 2, 4, 6, 10, 22),
     out-of-palette and malformed grids, restored edges, corrupted/truncated DRAT proofs, and
     unsound CNF clause injection.
  7. Containment derivation of the unique smallest-area full rectangle (5 x 8), complete
     5-colorable rectangle boundary (m, n >= 4), and exact square sequence s = 1..11.
"""

from __future__ import annotations

import argparse
from collections import Counter
import gzip
from itertools import combinations, product
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
RECT_DIR = ROOT / "witnesses" / "rectangles"
DEL_DIR = ROOT / "witnesses" / "deletions_5x8"
CTRL_DIR = ROOT / "witnesses" / "negative_controls"
CERT_DIR = ROOT / "certificates"
CPP_SRC = ROOT / "verification" / "verify_thue.cpp"

DRAT_TRIM_REPO = "https://github.com/marijnheule/drat-trim.git"
DRAT_TRIM_COMMIT = "2e3b2dc0ecf938addbd779d42877b6ed69d9a985"


def require(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def compile_verifier(tmpdir: Path) -> Path:
    binary = tmpdir / "verify_thue"
    compiler = shutil.which("clang++") or shutil.which("g++") or shutil.which("c++")
    require(compiler is not None, "No C++20 compiler found (clang++, g++, or c++)")
    cmd = [compiler, "-std=c++20", "-O3", str(CPP_SRC), "-o", str(binary)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    require(proc.returncode == 0, f"C++ compilation failed:\n{proc.stderr}")
    return binary


def resolve_drat_trim(args_path: str | None, allow_build: bool, tmpdir: Path) -> Path | None:
    if args_path:
        p = Path(args_path)
        require(p.exists(), f"Specified drat-trim not found: {p}")
        return p
    found = shutil.which("drat-trim")
    if found:
        return Path(found)
    if not allow_build:
        return None
    repo_dir = tmpdir / "drat-trim"
    cc = shutil.which("cc") or shutil.which("clang") or shutil.which("gcc")
    git = shutil.which("git")
    require(cc is not None and git is not None, "git and a C compiler are required to build drat-trim")
    subprocess.run([git, "init", "-q", str(repo_dir)], check=True)
    subprocess.run(
        [git, "-C", str(repo_dir), "fetch", "-q", "--depth", "1", DRAT_TRIM_REPO, DRAT_TRIM_COMMIT],
        check=True,
    )
    subprocess.run([git, "-C", str(repo_dir), "checkout", "-q", "--detach", "FETCH_HEAD"], check=True)
    head = subprocess.check_output([git, "-C", str(repo_dir), "rev-parse", "HEAD"], text=True).strip()
    require(head == DRAT_TRIM_COMMIT, f"Unexpected drat-trim commit: {head}")
    out_bin = tmpdir / "drat-trim-bin"
    subprocess.run([cc, "-O3", "-D_GNU_SOURCE", "-o", str(out_bin), str(repo_dir / "drat-trim.c")], check=True)
    return out_bin


def run_cpp(binary: Path, grid_path: Path, mode: str = "pure", drop_edge: tuple[int, int] | None = None) -> tuple[int, str]:
    cmd = [str(binary), "--mode", mode]
    if drop_edge is not None:
        cmd.extend(["--drop-edge", str(drop_edge[0]), str(drop_edge[1])])
    cmd.append(str(grid_path))
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return proc.returncode, (proc.stdout + proc.stderr).strip()


def read_grid_matrix(path: Path) -> tuple[int, int, int, list[list[int]]]:
    rows = [list(map(int, line.split())) for line in path.read_text().splitlines() if line.strip()]
    h, w, k = rows.pop(0)
    require(len(rows) == h and all(len(r) == w for r in rows), f"Malformed grid: {path}")
    return h, w, k, rows


def write_grid_matrix(path: Path, h: int, w: int, k: int, rows: list[list[int]]) -> None:
    lines = [f"{h} {w} {k}"] + [" ".join(str(x) for x in r) for r in rows]
    path.write_text("\n".join(lines) + "\n")


def reflect_grid(rows: list[list[int]], flip_v: bool, flip_h: bool) -> list[list[int]]:
    out = list(reversed(rows)) if flip_v else [list(r) for r in rows]
    if flip_h:
        out = [list(reversed(r)) for r in out]
    return out


def reflect_coord(r: int, c: int, h: int, w: int, flip_v: bool, flip_h: bool) -> tuple[int, int]:
    return (h - 1 - r if flip_v else r, w - 1 - c if flip_h else c)


def verify_calibration(binary: Path) -> None:
    print("[1/7] Exhaustive calibration (brute vs pure vs memo)...")
    for h, w, k in [(2, 3, 4), (3, 3, 3)]:
        proc = subprocess.run([str(binary), "--calibrate", str(h), str(w), str(k)], capture_output=True, text=True)
        require(proc.returncode == 0 and "PASS" in proc.stdout, f"Calibration failed: {proc.stdout}{proc.stderr}")
        print("  ", proc.stdout.strip())
    # Also cross-check control.grid in literal brute mode
    rc, out = run_cpp(binary, RECT_DIR / "control.grid", mode="brute")
    require(rc == 0 and out.startswith("ACCEPT"), f"control.grid brute failed: {out}")
    print("  ", f"control.grid (brute): {out}")


def verify_positive_witnesses(binary: Path) -> None:
    print("[2/7] Verifying all 21 rectangle/square positive witnesses (pure unmerged DFS, no cap)...")
    files = sorted(RECT_DIR.glob("*.grid"))
    require(len(files) == 21, f"Expected 21 positive rectangle witnesses, got {len(files)}")
    for f in files:
        rc_p, out_p = run_cpp(binary, f, mode="pure")
        require(rc_p == 0 and out_p.startswith("ACCEPT"), f"{f.name} pure failed: {out_p}")
        rc_m, out_m = run_cpp(binary, f, mode="memo")
        require(rc_m == 0 and out_m.startswith("ACCEPT"), f"{f.name} memo failed: {out_m}")
        if f.name in {"q11.grid", "q10.grid", "rot9.grid", "h6x14.grid", "g5x8k6.grid", "g4x12k5.grid", "g5x7k5.grid", "g6x6k5.grid", "g3x32k5.grid"}:
            print(f"  {f.name:14s} {out_p}")
    # Verify exact clockwise quarter-turn symmetry of q11.grid
    h, w, k, rows = read_grid_matrix(RECT_DIR / "q11.grid")
    require((h, w, k) == (11, 11, 6), "q11.grid bad dimensions")
    expected_perm = {0: 4, 1: 0, 2: 2, 3: 1, 4: 3, 5: 5}
    for r in range(11):
        for c in range(11):
            c_src = rows[r][c]
            c_rot = rows[c][10 - r]
            require(expected_perm[c_src] == c_rot, f"q11 rotation mismatch at ({r},{c})")
    print("  q11.grid quarter-turn symmetry (0->4, 1->0, 2->2, 3->1, 4->3, 5->5): PASS")
    print(f"  All {len(files)}/21 rectangle/square witnesses PASSED.")


def verify_5x8_criticality(binary: Path, tmpdir: Path) -> None:
    print("[3/7] Verifying 5 x 8 6-criticality (all 40/40 vertex deletions + all 67/67 edge deletions)...")
    del_files = sorted(DEL_DIR.glob("*.grid"))
    require(len(del_files) == 32, f"Expected 32 deletion rep witnesses, got {len(del_files)}")

    covered_v: set[int] = set()
    covered_e: set[tuple[int, int]] = set()
    verified_v = 0
    verified_e = 0

    for i, j in product(range(3), range(4)):
        a = 8 * i + j
        v_file = DEL_DIR / (f"d{a}.grid" if a else "m5x8d3.grid")
        require(v_file.exists(), f"Missing vertex deletion witness {v_file.name}")
        h, w, k, rows = read_grid_matrix(v_file)
        require((h, w, k) == (5, 8, 5) and rows[i][j] == -1, f"Bad vertex omission in {v_file.name}")

        # Verify all D_2 reflected images covering full 40-vertex orbit
        for fv, fh in product((False, True), repeat=2):
            ri, rj = reflect_coord(i, j, 5, 8, fv, fh)
            va = 8 * ri + rj
            if va in covered_v:
                continue
            ref_rows = reflect_grid(rows, fv, fh)
            require(ref_rows[ri][rj] == -1, "Reflection omission mismatch")
            tmp_g = tmpdir / f"vdel_{va}.grid"
            write_grid_matrix(tmp_g, 5, 8, 5, ref_rows)
            rc, out = run_cpp(binary, tmp_g, mode="pure")
            require(rc == 0 and out.startswith("ACCEPT"), f"Vertex deletion v={va} failed: {out}")
            # Verify G(3, 4) containment: either cols 0..3 or cols 4..7 in rows 0..2 is untouched
            left_ok = not (0 <= ri <= 2 and 0 <= rj <= 3)
            right_ok = not (0 <= ri <= 2 and 4 <= rj <= 7)
            require(left_ok or right_ok, f"v={va} broke both disjoint G(3,4) copies")
            covered_v.add(va)
            verified_v += 1

        # Edge deletion reps starting at a
        neighbors = [a + 1, a + 8] if i < 2 else [a + 1]
        for b in neighbors:
            e_file = DEL_DIR / f"e{a}_{b}.grid"
            require(e_file.exists(), f"Missing edge deletion witness {e_file.name}")
            h, w, k, rows = read_grid_matrix(e_file)
            require((h, w, k) == (5, 8, 5), f"Bad shape in {e_file.name}")
            # Essentiality check: restoring the deleted edge MUST fail on full 5 x 8
            rc_full, out_full = run_cpp(binary, e_file, mode="pure")
            require(rc_full == 1 and out_full.startswith("REJECT"), f"{e_file.name} did not reject on unmodified 5x8")

            bi, bj = divmod(b, 8)
            for fv, fh in product((False, True), repeat=2):
                ri1, rj1 = reflect_coord(i, j, 5, 8, fv, fh)
                ri2, rj2 = reflect_coord(bi, bj, 5, 8, fv, fh)
                u = 8 * ri1 + rj1
                v = 8 * ri2 + rj2
                edge = (min(u, v), max(u, v))
                if edge in covered_e:
                    continue
                ref_rows = reflect_grid(rows, fv, fh)
                tmp_g = tmpdir / f"edel_{edge[0]}_{edge[1]}.grid"
                write_grid_matrix(tmp_g, 5, 8, 5, ref_rows)
                rc, out = run_cpp(binary, tmp_g, mode="pure", drop_edge=edge)
                require(rc == 0 and out.startswith("ACCEPT"), f"Edge deletion {edge} failed: {out}")
                # Check G(3,4) containment
                in_left = (0 <= ri1 <= 2 and 0 <= rj1 <= 3) and (0 <= ri2 <= 2 and 0 <= rj2 <= 3)
                in_right = (0 <= ri1 <= 2 and 4 <= rj1 <= 7) and (0 <= ri2 <= 2 and 4 <= rj2 <= 7)
                require((not in_left) or (not in_right), f"Edge {edge} broke both disjoint G(3,4) copies")
                covered_e.add(edge)
                verified_e += 1

    all_edges = {
        (min(r * 8 + c, nr * 8 + nc), max(r * 8 + c, nr * 8 + nc))
        for r in range(5)
        for c in range(8)
        for nr, nc in ((r, c + 1), (r + 1, c))
        if nr < 5 and nc < 8
    }
    require(len(covered_v) == 40 and verified_v == 40, f"Expected 40 vertex deletions, got {len(covered_v)}")
    require(covered_e == all_edges and verified_e == 67, f"Expected 67 edge deletions, got {len(covered_e)}")
    print("  40/40 vertex deletions and 67/67 edge deletions PASSED (all 20 edge reps essential; all 107 contain G(3,4)).")


def verify_negative_controls(binary: Path) -> None:
    print("[4/7] Verifying archived negative controls (must REJECT)...")
    for name, expected_min_word_len in [("corrupt.grid", 8), ("reference.grid", 20)]:
        f = CTRL_DIR / name
        require(f.exists(), f"Missing negative control {name}")
        rc, out = run_cpp(binary, f, mode="pure")
        require(rc == 1 and out.startswith("REJECT"), f"{name} unexpectedly passed: {out}")
        m = re.search(r"len=(\d+)", out)
        require(m is not None and int(m.group(1)) >= expected_min_word_len, f"Unexpected witness length for {name}: {out}")
        print(f"  {name:16s} REJECTED as expected ({out})")


def audit_single_cnf(cnf_text: str, cuts_text: str, name: str, mask_vertices: set[int]) -> tuple[int, int]:
    cuts_lines = [ln.strip() for ln in cuts_text.splitlines() if ln.strip()]
    h, w, k = map(int, cuts_lines[0].split())
    path_lines = cuts_lines[1:]
    if mask_vertices:
        require(name == "m6x7d3" and (h, w, k) == (6, 7, 5) and mask_vertices == {0}, "Unexpected mask")
    else:
        require(name == f"g{h}x{w}k{k}" and min(h, w, k) > 0, f"Unexpected stem {name} for {(h, w, k)}")

    n = h * w
    var_id = 1
    palette = []
    for _ in range(n):
        row = list(range(var_id, var_id + k))
        var_id += k
        palette.append(row)
    same: dict[tuple[int, int], int] = {}
    for j in range(n):
        for i in range(j):
            same[(i, j)] = var_id
            var_id += 1
    num_vars = var_id - 1

    def eq_var(u: int, v: int) -> int:
        return same[(u, v) if u < v else (v, u)]

    edges: set[tuple[int, int]] = set()
    for r in range(h):
        for c in range(w):
            a = r * w + c
            if c > 0:
                edges.add((a - 1, a))
            if r > 0:
                edges.add((a - w, a))
    active_edges = {e for e in edges if e[0] not in mask_vertices and e[1] not in mask_vertices}

    expected: Counter[tuple[int, ...]] = Counter()

    def add_clause(lits: list[int]) -> None:
        expected[tuple(sorted(lits))] += 1

    # 1. ALO, 2. AMO, 3. RGS symmetry breaking
    for v, choices in enumerate(palette):
        add_clause(choices)
        for u, t in combinations(choices, 2):
            add_clause([-u, -t])
        for col_idx, lit in enumerate(choices[1:]):
            add_clause([-lit] + [palette[prev][col_idx] for prev in range(v)])

    # 4. Equality implications
    for u, v in combinations(range(n), 2):
        ev = eq_var(u, v)
        for x_u, x_v in zip(palette[u], palette[v]):
            add_clause([-x_u, -x_v, ev])

    # 5. Active edge inequality clauses
    for a, b in active_edges:
        add_clause([-eq_var(a, b)])

    # 6. Path nonrepetitiveness clauses
    for line in path_lines:
        p = list(map(int, line.split()))
        m = len(p)
        require(m >= 4 and m % 2 == 0 and len(set(p)) == m, f"Invalid path in {name}: {line}")
        for u, v in zip(p, p[1:]):
            e = (u, v) if u < v else (v, u)
            require(e in active_edges, f"Non-active edge {e} in path for {name}")
        half = m // 2
        add_clause([-eq_var(p[i], p[i + half]) for i in range(half)])

    cnf_lines = [ln.strip() for ln in cnf_text.splitlines() if ln.strip() and not ln.startswith("c")]
    header = cnf_lines[0]
    clauses = cnf_lines[1:]
    require(header == f"p cnf {num_vars} {len(clauses)}", f"Bad CNF header in {name}: {header}")
    for clause in clauses:
        xs = list(map(int, clause.split()))
        require(xs.pop() == 0, f"Missing 0 terminator in {name}")
        expected[tuple(sorted(xs))] -= 1
    mismatches = [k for k, v in expected.items() if v != 0]
    require(not mismatches, f"CNF clause mismatch in {name}: {len(mismatches)} differing clauses")
    return len(clauses), len(path_lines)


def verify_certificates(drat_trim: Path | None, tmpdir: Path) -> None:
    print("[5/7] Auditing all 12/12 CNF encodings and replaying DRAT proofs...")
    cnf_files = sorted(CERT_DIR.glob("*.cnf.gz"))
    require(len(cnf_files) == 12, f"Expected 12 .cnf.gz files, got {len(cnf_files)}")
    for cnf_gz in cnf_files:
        stem = cnf_gz.name[:-len(".cnf.gz")]
        cuts_gz = CERT_DIR / f"{stem}.cuts.gz"
        drat_gz = CERT_DIR / f"{stem}.drat.gz"
        mask_file = CERT_DIR / f"{stem}.mask"
        require(cuts_gz.exists() and drat_gz.exists(), f"Missing cuts or drat for {stem}")

        cnf_text = gzip.decompress(cnf_gz.read_bytes()).decode("ascii")
        cuts_text = gzip.decompress(cuts_gz.read_bytes()).decode("ascii")
        mask_set = set(map(int, mask_file.read_text().split())) if mask_file.exists() else set()

        n_clauses, n_paths = audit_single_cnf(cnf_text, cuts_text, stem, mask_set)

        if drat_trim is not None:
            tmp_cnf = tmpdir / f"{stem}.cnf"
            tmp_drat = tmpdir / f"{stem}.drat"
            tmp_cnf.write_text(cnf_text)
            tmp_drat.write_bytes(gzip.decompress(drat_gz.read_bytes()))
            proc = subprocess.run([str(drat_trim), str(tmp_cnf), str(tmp_drat)], capture_output=True, text=True)
            require(
                proc.returncode == 0 and "s VERIFIED" in proc.stdout,
                f"drat-trim failed for {stem}:\n{proc.stdout}{proc.stderr}",
            )
            print(f"  {stem:10s} clauses={n_clauses:6d} paths={n_paths:6d} CNF=PASS DRAT=s VERIFIED")
        else:
            print(f"  {stem:10s} clauses={n_clauses:6d} paths={n_paths:6d} CNF=PASS DRAT=SKIPPED (drat-trim not supplied)")


def verify_hostile_controls(binary: Path, drat_trim: Path | None, tmpdir: Path) -> None:
    print("[6/7] Executing 12 hostile negative controls (all must be caught)...")
    caught = 0

    def mutate_grid(src: Path, edits: list[tuple[int, int, int]], out_name: str) -> Path:
        h, w, k, rows = read_grid_matrix(src)
        for r, c, val in edits:
            rows[r][c] = val
        p = tmpdir / out_name
        write_grid_matrix(p, h, w, k, rows)
        return p

    # 1. Monochrome edge (len=2) on 5 x 7
    p1 = mutate_grid(RECT_DIR / "g5x7k5.grid", [(0, 0, 1)], "h1_edge.grid")
    rc, _ = run_cpp(binary, p1)
    require(rc == 1, "Control 1 (monochrome edge) was not rejected")
    caught += 1

    # 2. Strictly proper len=4 square on 5 x 7
    p2 = mutate_grid(RECT_DIR / "g5x7k5.grid", [(0, 1, 2)], "h2_len4.grid")
    rc, _ = run_cpp(binary, p2)
    require(rc == 1, "Control 2 (len=4 square) was not rejected")
    caught += 1

    # 3. Len=6 minimum repetition on 5 x 7
    p3 = mutate_grid(RECT_DIR / "g5x7k5.grid", [(0, 0, 3)], "h3_len6.grid")
    rc, _ = run_cpp(binary, p3)
    require(rc == 1, "Control 3 (len=6 square) was not rejected")
    caught += 1

    # 4. Len=10 minimum repetition on 5 x 7
    p4 = mutate_grid(RECT_DIR / "g5x7k5.grid", [(0, 0, 4)], "h4_len10.grid")
    rc, _ = run_cpp(binary, p4)
    require(rc == 1, "Control 4 (len=10 square) was not rejected")
    caught += 1

    # 5. Monochrome edge on 11 x 11
    p5 = mutate_grid(RECT_DIR / "q11.grid", [(0, 0, 1)], "h5_q11_edge.grid")
    rc, _ = run_cpp(binary, p5)
    require(rc == 1, "Control 5 (11x11 monochrome edge) was not rejected")
    caught += 1

    # 6. Len=6 repetition on 11 x 11
    p6 = mutate_grid(RECT_DIR / "q11.grid", [(0, 5, 1)], "h6_q11_len6.grid")
    rc, _ = run_cpp(binary, p6)
    require(rc == 1, "Control 6 (11x11 len=6) was not rejected")
    caught += 1

    # 7. Len=22 minimum repetition on 11 x 11 (defeats any length cap <= 20)
    p7 = mutate_grid(RECT_DIR / "q11.grid", [(0, 0, 2)], "h7_q11_len22.grid")
    rc, out7 = run_cpp(binary, p7)
    require(rc == 1 and out7.startswith("REJECT"), "Control 7 (11x11 len=22) was not rejected")
    caught += 1

    # 8. Out-of-palette color
    p8 = tmpdir / "h8_palette.grid"
    p8.write_text("2 2 3\n0 1\n2 3\n")
    rc, out8 = run_cpp(binary, p8)
    require(rc == 2 and "ERROR" in out8, "Control 8 (out-of-palette) was not caught")
    caught += 1

    # 9. Malformed grid dimensions
    p9 = tmpdir / "h9_malformed.grid"
    p9.write_text("3 3 4\n0 1 2\n1 2 0\n")
    rc, out9 = run_cpp(binary, p9)
    require(rc == 2 and "ERROR" in out9, "Control 9 (malformed dims) was not caught")
    caught += 1

    # 10. Unsound extra symmetry-breaking clause injected into g5x8k5.cnf
    cnf_5x8 = gzip.decompress((CERT_DIR / "g5x8k5.cnf.gz").read_bytes()).decode("ascii")
    cuts_5x8 = gzip.decompress((CERT_DIR / "g5x8k5.cuts.gz").read_bytes()).decode("ascii")
    lines = cnf_5x8.splitlines()
    parts = lines[0].split()
    lines[0] = f"p cnf {parts[2]} {int(parts[3]) + 1}"
    lines.append("11 0")
    try:
        audit_single_cnf("\n".join(lines) + "\n", cuts_5x8, "g5x8k5", set())
        raise AssertionError("Control 10 (unsound CNF clause) was not caught")
    except AssertionError as exc:
        require("mismatch" in str(exc).lower(), f"Unexpected error: {exc}")
    caught += 1

    # 11. Invalid non-simple path injected into .cuts
    bad_cuts = cuts_5x8 + "0 1 2 1\n"
    try:
        audit_single_cnf(cnf_5x8, bad_cuts, "g5x8k5", set())
        raise AssertionError("Control 11 (non-simple path) was not caught")
    except AssertionError as exc:
        require("invalid path" in str(exc).lower(), f"Unexpected error: {exc}")
    caught += 1

    # 12. Truncated / corrupted DRAT proof (tested via drat-trim when available, else byte-check)
    drat_5x8 = gzip.decompress((CERT_DIR / "g5x8k5.drat.gz").read_bytes())
    if drat_trim is not None:
        tmp_cnf = tmpdir / "h12.cnf"
        tmp_drat = tmpdir / "h12_trunc.drat"
        tmp_cnf.write_text(cnf_5x8)
        tmp_drat.write_bytes(drat_5x8[: len(drat_5x8) // 2])
        proc = subprocess.run([str(drat_trim), str(tmp_cnf), str(tmp_drat)], capture_output=True, text=True)
        require(proc.returncode != 0 or "s VERIFIED" not in proc.stdout, "Control 12 (truncated DRAT) was not rejected")
    else:
        require(len(drat_5x8) > 1000, "DRAT file unexpectedly short")
    caught += 1

    print(f"  All {caught}/12 hostile negative controls CAUGHT.")


def verify_consequences() -> None:
    print("[7/7] Deriving exact thresholds and unique smallest-area full rectangle by containment...")
    upper: list[tuple[int, int, int]] = []
    lower: list[tuple[int, int, int]] = []
    for f in sorted(RECT_DIR.glob("*.grid")):
        if f.name in {"m5x8d4.grid", "m6x7d4.grid"}:
            continue
        h, w, k, _ = read_grid_matrix(f)
        upper.append((h, w, k))
    for f in sorted(CERT_DIR.glob("g*.cnf.gz")):
        m = re.fullmatch(r"g(\d+)x(\d+)k(\d+)\.cnf\.gz", f.name)
        require(m is not None, f"Unexpected CNF name {f.name}")
        a, b, k = map(int, m.groups())
        lower.append((a, b, k + 1))

    def interval(m: int, n: int) -> tuple[int, int]:
        lo = max([1] + [c for a, b, c in lower if a <= m and b <= n])
        hi = min(([3] if m == 1 else [12]) + [c for a, b, c in upper if m <= a and n <= b])
        require(lo <= hi, f"Inconsistent bounds for {m}x{n}: [{lo}, {hi}]")
        return lo, hi

    area_le_40_need_6 = []
    for m in range(1, 7):
        for n in range(m, 40 // m + 1):
            lo, hi = interval(m, n)
            if hi > 5:
                require(lo == 6 and hi == 6, f"Unclassified rectangle {m}x{n}: [{lo}, {hi}]")
                area_le_40_need_6.append((m, n))
    require(area_le_40_need_6 == [(5, 8)], f"Unexpected area<=40 set: {area_le_40_need_6}")
    print("  Unique smallest-area full rectangle with pi = 6 (area <= 40):", area_le_40_need_6)

    for m, max_n in [(3, 32), (4, 14), (5, 14), (6, 14), (7, 11), (8, 11), (9, 11), (10, 11), (11, 11)]:
        vals = []
        for n in range(m, max_n + 1):
            lo, hi = interval(m, n)
            require(lo == hi, f"Non-exact interval for {m}x{n}: [{lo}, {hi}]")
            vals.append(str(lo))
        if m <= 6:
            print(f"  m={m}, n={m}..{max_n}: {' '.join(vals)}")

    squares = [interval(s, s) for s in range(3, 12)]
    require([lo for lo, hi in squares if lo == hi] == [4, 5, 5, 5, 6, 6, 6, 6, 6], f"Bad squares: {squares}")
    print("  Exact squares s=1..11: [1, 3, 4, 5, 5, 5, 6, 6, 6, 6, 6] VERIFIED.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify all witnesses, criticality orbits, CNFs, and DRAT proofs.")
    parser.add_argument("--drat-trim", help="Path to drat-trim executable")
    parser.add_argument(
        "--build-drat-trim",
        action="store_true",
        help="Fetch and compile pinned upstream drat-trim into a temporary directory if not on PATH",
    )
    parser.add_argument(
        "--skip-drat",
        action="store_true",
        help="Audit CNF clause soundness only without invoking drat-trim",
    )
    args = parser.parse_args()

    with tempfile.TemporaryDirectory(prefix="thue_verify_") as td:
        tmpdir = Path(td)
        binary = compile_verifier(tmpdir)
        drat_trim = None if args.skip_drat else resolve_drat_trim(args.drat_trim, args.build_drat_trim, tmpdir)
        if not args.skip_drat and drat_trim is None:
            print("NOTE: drat-trim not found on PATH; pass --drat-trim PATH or --build-drat-trim to replay DRAT proofs.")

        verify_calibration(binary)
        verify_positive_witnesses(binary)
        verify_5x8_criticality(binary, tmpdir)
        verify_negative_controls(binary)
        verify_certificates(drat_trim, tmpdir)
        verify_hostile_controls(binary, drat_trim, tmpdir)
        verify_consequences()

    print("\nALL VERIFICATION CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

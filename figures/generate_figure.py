"""Generate figures/diagnostic.png with Pillow and Arial or DejaVu Sans."""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
GRID_PATH = ROOT / "witnesses" / "rectangles" / "q11.grid"
OUT_PATH = ROOT / "figures" / "diagnostic.png"

REGULAR_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "DejaVuSans.ttf",
]
BOLD_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "DejaVuSans-Bold.ttf",
]


def find_font(candidates):
    for p in candidates:
        if Path(p).exists():
            return p
    return candidates[-1]


REGULAR = find_font(REGULAR_CANDIDATES)
BOLD = find_font(BOLD_CANDIDATES)


@lru_cache(None)
def get_font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else REGULAR, size)


def load_grid(path):
    rows = [list(map(int, line.split())) for line in path.read_text().splitlines() if line.strip()]
    h, w, k = rows.pop(0)
    assert len(rows) == h and all(len(r) == w for r in rows)
    return {(r, c): rows[r][c] for r in range(h) for c in range(w)}, (h, w, k)


def main():
    paper = "#FFFFFF"
    ink = "#12283D"
    secondary = "#435B71"
    rule = "#D4DEE5"
    accent = "#00756D"

    # 2400 x 1480 canvas at 300 DPI keeps crisp typography and stays well under 250 KB
    W, H = 2400, 1480
    im = Image.new("RGB", (W, H), paper)
    d = ImageDraw.Draw(im)

    def label(x, y, text, size=34, color=ink, bold=False, anchor="lm"):
        d.text((x, y), text, font=get_font(size, bold), anchor=anchor, fill=color)

    def line(x1, y1, x2, y2, col=rule, width=2):
        d.line((x1, y1, x2, y2), col, width)

    def box(x1, y1, x2, y2, fill):
        d.rounded_rectangle((x1, y1, x2, y2), radius=8, fill=fill)

    # Header
    label(80, 76, "Nonrepetitive vertex coloring of rectangular grids", 64, bold=True)
    label(
        80,
        154,
        "On every simple path, two consecutive equal-length blocks of colors must differ.",
        36,
        secondary,
    )
    line(80, 212, 2320, 212, ink, 4)

    # Panel A: 11 x 11 6-coloring
    grid, (n, w, k) = load_grid(GRID_PATH)
    assert (n, w, k) == (11, 11, 6)
    label(80, 280, "A   Explicit 6-coloring of the 11 x 11 grid (q11.grid)", 40, bold=True)

    colors = ["#144969", "#E2A442", "#007F78", "#A14C76", "#95C9E0", "#473A75"]
    grid_px = 924
    step = grid_px / n
    for (i, j), z in grid.items():
        x = 80 + round(j * step)
        y = 342 + round(i * step)
        box(x, y, x + int(step) - 4, y + int(step) - 4, colors[z])
        label(
            x + step / 2 - 2,
            y + step / 2 - 2,
            str(z),
            int(step * 0.52),
            ink if z in (1, 4) else paper,
            True,
            "mm",
        )
    label(
        80,
        1306,
        "Quarter-turn symmetric witness: pi(11 x 11) <= 6.",
        28,
        secondary,
    )
    label(
        80,
        1344,
        "Matches Tao et al. (2025) lower bound 6, giving pi(11 x 11) = 6.",
        28,
        secondary,
    )

    # Panel B: Sharp 5-to-6 transition table
    bx = 1100
    label(bx, 280, "B   Exact Thue chromatic number pi(m x n) for 4 <= m <= 6", 40, bold=True)
    label(bx, 366, "Width", 30, secondary, True)
    for j in range(4, 15):
        label(bx + 210 + 92 * (j - 4), 366, str(j), 30, secondary, True, "mm")

    for i, (width, threshold) in enumerate([(4, 13), (5, 8), (6, 7)]):
        y = 462 + i * 102
        label(bx + 42, y, str(width), 38, ink, True, "mm")
        for j in range(4, 15):
            x = bx + 210 + (j - 4) * 92
            if j < width:
                continue
            val = "5" if j < threshold else "6"
            is_prior = (width == 6 and j == 6) or (width == 6 and j == 7)
            fill = "#CDEBE6" if val == "5" else "#144969"
            box(x - 41, y - 43, x + 41, y + 43, fill)
            txt = val + ("*" if is_prior else "")
            label(x, y, txt, 34, paper if val == "6" else ink, True, "mm")

    label(
        bx,
        754,
        "Columns give length n. Blank cells repeat a transposed grid. All values are exact.",
        28,
        secondary,
    )
    label(
        bx,
        796,
        "* Prior bounds: pi >= 5 for m, n >= 4 (Fertin, Raspaud, and Reed 2004);",
        26,
        secondary,
    )
    label(
        bx,
        832,
        "  pi(6 x 6) <= 5 and pi(6 x 7) >= 6 (Tao et al. 2025).",
        26,
        secondary,
    )
    line(bx, 876, 2320, 876)

    # Panel C: 5 x 8 criticality and full-rectangle minimality
    label(bx, 938, "C   5 x 8: unique smallest-area full rectangle with pi = 6", 40, bold=True)
    for t, x in [("40 vertices", bx), ("67 edges", bx + 420), ("6-critical", bx + 820)]:
        label(x, 1034, t, 46, accent, True)
    label(
        bx,
        1120,
        "Deleting any single vertex or edge leaves a 5-colorable graph (exact pi = 5).",
        31,
        ink,
    )
    label(
        bx,
        1172,
        "D2 reflections cover all 40 vertex and 67 edge deletions from 12 + 20 cases.",
        31,
        ink,
    )
    label(
        bx,
        1232,
        "Scope: minimal among full rectangles only (a 7-vertex planar graph and a",
        28,
        secondary,
    )
    label(
        bx,
        1272,
        "39-vertex square-lattice subgraph inside Tao et al.'s 41-vertex patch also have pi = 6).",
        28,
        secondary,
    )

    # Footer
    line(80, 1390, 2320, 1390)
    label(
        80,
        1434,
        "Cartesian products of paths  |  DRAT-verified SAT lower bounds and exact unmerged DFS witness checks  |  Infinite grid remains in [6, 12]",
        27,
        secondary,
    )

    im.save(OUT_PATH, dpi=(300, 300), optimize=True)
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    main()

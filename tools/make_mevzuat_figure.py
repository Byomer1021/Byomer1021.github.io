"""Render the mevzuat-rag chunking figure.

    python tools/make_mevzuat_figure.py [path/to/mevzuat-rag]

Writes assets/img/mevzuat-cut.png at 1600x900, the figure in the results
section of /projects/mevzuat/. (The card and hero are a screenshot of the
demo, assets/img/mevzuat-card.png.) Left: the same regulation
text cut two ways, by article and by 721-character window. Right: how often
each cut brings the evidence sentence into the top five, on the frozen test
set.

The numbers are read from the project's own result files before drawing
(results/sonuc.md, results/bolunme/e5-test.md, docs/olcumler.md), so the
figure cannot drift from the repository. The repository defaults to a
sibling folder named mevzuat-rag.
"""

import pathlib
import re
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img" / "mevzuat-cut.png"
REPO = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "mevzuat-rag"

W, H = 1600, 900

BG = (14, 14, 18)
PANEL = (22, 22, 28)
EDGE = (48, 50, 58)
LINE = (58, 60, 70)
TEXT = (229, 225, 231)
DIM = (132, 148, 149)
# Validated with the dataviz palette checker on #0e0e12 (dark): lightness
# band, chroma, CVD and normal-vision separation all pass.
WINDOW = (217, 135, 63)    # #d9873f
ARTICLE = (18, 169, 181)   # #12a9b5
EVIDENCE = (229, 225, 231)

FONTS = pathlib.Path("C:/Windows/Fonts")

# What the figure claims. Checked against the repository in verify().
R5 = {"BM25": (0.274, 0.377), "e5": (0.429, 0.618)}
DIFF = {"BM25": "+10.4 pts  [+3.3, +17.9]", "e5": "+18.9 pts  [+8.5, +28.8]"}
N_TEST = 106
SPLIT_Q = 25
SPLIT_ARTICLES = "60.1%"


def font(name, size):
    path = FONTS / name
    if not path.exists():
        raise SystemExit(f"font not found: {path}")
    return ImageFont.truetype(str(path), size)


def verify():
    sonuc = (REPO / "results" / "sonuc.md").read_text(encoding="utf-8")
    primary = sonuc.split("## Primary set", 1)[1].split("## All-PDF set", 1)[0]
    if f"n = {N_TEST}" not in primary:
        raise SystemExit(f"primary set is not n = {N_TEST}")
    names = {"BM25": "BM25", "e5": "e5 (multilingual-e5-base)"}
    for key, (win, art) in R5.items():
        for label, want in (("721-character windows (baseline)", win),
                            ("article chunks (method)", art)):
            row = next(r for r in primary.splitlines()
                       if r.startswith(f"| {names[key]} + {label} |"))
            got = float(row.split("|")[3].split()[0])
            if got != want:
                raise SystemExit(f"{key} {label}: figure says {want}, sonuc.md says {got}")
    for key, text in DIFF.items():
        d, lo, hi = re.findall(r"[+-]?\d+\.\d+", text)
        row = next(r for r in primary.splitlines()
                   if r.startswith(f"| {names[key]} | +"))
        cell = row.split("|")[2]
        want = f"{float(d) / 100:+.3f} [{float(lo) / 100:+.3f}, {float(hi) / 100:+.3f}]"
        if cell.strip() != want:
            raise SystemExit(f"{key} difference: figure says {want}, sonuc.md says {cell.strip()}")
    bol = (REPO / "results" / "bolunme" / "e5-test.md").read_text(encoding="utf-8")
    if f"n = {N_TEST}" not in bol or f"bölünen soru: {SPLIT_Q} " not in bol:
        raise SystemExit("split-evidence count does not match results/bolunme/e5-test.md")
    olc = (REPO / "docs" / "olcumler.md").read_text(encoding="utf-8")
    if f"**bölünen madde oranı** | **%{SPLIT_ARTICLES[:-1]}**" not in olc:
        raise SystemExit("split-article share does not match docs/olcumler.md")
    print("  verified against the repository")


def bar(d, x0, y0, length, thick, color):
    """A bar anchored at x0, square at the baseline, 4 px round at the data end."""
    d.rounded_rectangle([x0, y0, x0 + length, y0 + thick], radius=4, fill=color)
    d.rectangle([x0, y0, x0 + 6, y0 + thick], fill=color)


def strip(d, x, y, w, lh, cuts, color, mono_s):
    """One document column: headings, body lines, the evidence, and the cuts."""
    lines = (["MADDE 9"] + ["b"] * 6 + ["MADDE 10"] + ["b"] * 2 + ["e"] * 4
             + ["b"] * 2 + ["MADDE 11"] + ["b"] * 5)
    widths = [0.92, 0.81, 0.95, 0.74, 0.88, 0.62, 0.9, 0.85, 0.97, 0.79, 0.93, 0.7,
              0.89, 0.83, 0.94, 0.66, 0.91, 0.86, 0.95, 0.78, 0.9, 0.58]
    rail = x
    tx = x + 22
    tw = w - 30
    for i, kind in enumerate(lines):
        ly = y + i * lh
        if kind.startswith("MADDE"):
            d.text((tx, ly + lh / 2), kind, font=mono_s, fill=TEXT, anchor="lm")
        else:
            fill = EVIDENCE if kind == "e" else LINE
            d.rounded_rectangle([tx, ly + 7, tx + tw * widths[i], ly + lh - 7],
                                radius=3, fill=fill)
    # chunk rail: one segment per chunk, 2 px gap at each cut
    edges = [0] + cuts + [len(lines)]
    for a, b in zip(edges, edges[1:]):
        d.rounded_rectangle([rail, y + a * lh + 2, rail + 6, y + b * lh - 2],
                            radius=3, fill=color)
    for c in cuts:
        cy = y + c * lh
        d.line([rail + 12, cy, x + w, cy], fill=color, width=3)
    return y + len(lines) * lh


def main():
    verify()

    mono = lambda s: font("CascadiaMono.ttf", s)
    sans = lambda s: font("segoeui.ttf", s)
    sans_b = lambda s: font("segoeuib.ttf", s)

    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # No title: the card grid puts its badge in the top-left corner, and the
    # page already has the name above the image. The subtitle sits top right.
    d.text((W - 64, 120), "same documents · same chunk count · same questions",
           font=mono(21), fill=DIM, anchor="rs")

    # ---------------- left: how the text is cut ----------------
    lx, ly, lw, lh_panel = 64, 172, 700, 664
    d.rounded_rectangle([lx, ly, lx + lw, ly + lh_panel], radius=14, fill=PANEL,
                        outline=EDGE, width=2)
    col_w, gap = 290, 56
    cx = [lx + 36, lx + 36 + col_w + gap]
    heads = [("721-character windows", WINDOW), ("article chunks", ARTICLE)]
    for (label, color), x in zip(heads, cx):
        d.rounded_rectangle([x, ly + 36, x + 16, ly + 52], radius=3, fill=color)
        d.text((x + 26, ly + 44), label, font=sans_b(23), fill=TEXT, anchor="lm")
    top, lh = ly + 84, 21
    end = strip(d, cx[0], top, col_w, lh, [6, 12, 18], WINDOW, mono(15))
    strip(d, cx[1], top, col_w, lh, [7, 17], ARTICLE, mono(15))
    # the evidence callout under the columns
    d.rounded_rectangle([cx[0], end + 26, cx[0] + 40, end + 34], radius=3, fill=EVIDENCE)
    d.text((cx[0] + 52, end + 30), "the sentence that answers the question",
           font=sans(20), fill=DIM, anchor="lm")
    d.text((cx[0], end + 66), f"Windows cut {SPLIT_ARTICLES} of the articles. In {SPLIT_Q} of",
           font=sans(20), fill=DIM, anchor="lm")
    d.text((cx[0], end + 92), f"the {N_TEST} test questions they split the evidence.",
           font=sans(20), fill=DIM, anchor="lm")

    # ---------------- right: R@5 ----------------
    rx = 836
    d.text((rx, 190), "evidence in the top 5 (R@5)", font=sans_b(30), fill=TEXT)
    d.text((rx, 236), f"frozen test set · n = {N_TEST} questions", font=mono(19), fill=DIM)

    x0, scale = rx + 96, 560          # baseline and pixels per 1.0
    y_axis_top, y_axis_bot = 300, 760
    for t in (0.25, 0.5, 0.75, 1.0):
        gx = x0 + t * scale
        d.line([gx, y_axis_top, gx, y_axis_bot], fill=(30, 31, 38), width=1)
        d.text((gx, y_axis_bot + 18), f"{t:.2f}".rstrip("0").rstrip("."),
               font=mono(17), fill=DIM, anchor="mm")
    d.text((x0, y_axis_bot + 18), "0", font=mono(17), fill=DIM, anchor="mm")

    thick = 40
    groups = [("BM25", 330), ("e5", 560)]
    for key, gy in groups:
        win, art = R5[key]
        d.text((rx, gy + thick + 1), key, font=sans_b(28), fill=TEXT, anchor="lm")
        bar(d, x0, gy, win * scale, thick, WINDOW)
        bar(d, x0, gy + thick + 2, art * scale, thick, ARTICLE)
        d.text((x0 + win * scale + 12, gy + thick / 2), f"{win:.3f}",
               font=mono(22), fill=TEXT, anchor="lm")
        d.text((x0 + art * scale + 12, gy + thick + 2 + thick / 2), f"{art:.3f}",
               font=mono(22), fill=TEXT, anchor="lm")
        d.text((x0 + 14, gy + 2 * thick + 30), DIFF[key], font=mono(20), fill=DIM, anchor="lm")
    d.line([x0, y_axis_top, x0, y_axis_bot], fill=EDGE, width=2)

    d.text((rx, 838), "95% paired bootstrap intervals. Both exclude zero.",
           font=sans(19), fill=DIM)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, optimize=True)
    print(f"  wrote {OUT.relative_to(ROOT)}  ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

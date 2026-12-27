"""Draw the cad-guidance demo plan with the checker's three findings marked on it.

    python tools/make_cad_figure.py <folder>

Writes assets/img/cad-plan.png. <folder> holds two files made in the project's
own (private) repository:

    neufert_plan_hatali.json         the drawing, from scripts/neufert_plan.py --cikti <folder>
    neufert_plan_hatali_rapor.json   the checker's report on it, submission mode, wide profile

The plan is a demo drawing with no student data in it. Every marker sits on the
elements the report names, so nothing here is placed by hand. Dimension lines,
the section mark and the title block are left out to keep the picture readable
at the size the page shows it.
"""

import json
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img" / "cad-plan.png"

WIDTH = 1240          # final width in pixels
SUPER = 3             # drawn larger, then scaled down for smooth lines
MARGIN = 7.0          # mm around the plan

BG = (14, 14, 18)
WALL = (229, 225, 231)
LINE = (150, 164, 166)
FAINT = (52, 58, 62)
TEXT = (229, 225, 231)
DIM = (132, 148, 149)
MANDATORY = (255, 180, 171)
ADVICE = (0, 220, 229)

HIDDEN = {"OLCU", "KESIT", "PAFTA", "KUZEY", "YAZI"}
FONTS = pathlib.Path("C:/Windows/Fonts")


def font(name, size):
    p = FONTS / name
    return ImageFont.truetype(str(p), size) if p.exists() else ImageFont.load_default()


def box(points):
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return [min(xs), min(ys), max(xs), max(ys)]


def join(boxes):
    return [min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes)]


def main():
    folder = pathlib.Path(sys.argv[1])
    plan = json.loads((folder / "neufert_plan_hatali.json").read_text(encoding="utf-8"))
    report = json.loads((folder / "neufert_plan_hatali_rapor.json").read_text(encoding="utf-8"))

    lines = [x for x in plan["cizgiler"] if x["katman"] not in HIDDEN]
    fills = [d for d in plan["dolgular"] if d["katman"] not in HIDDEN]
    by_id = {x["id"]: x for x in plan["cizgiler"]}
    x0, y0, x1, y1 = join([box(x["noktalar"]) for x in lines])
    x0, y0, x1, y1 = x0 - MARGIN, y0 - MARGIN, x1 + MARGIN, y1 + MARGIN

    k = WIDTH * SUPER / (x1 - x0)                       # pixels per mm
    size = (WIDTH * SUPER, round((y1 - y0) * k))
    im = Image.new("RGB", size, BG)
    d = ImageDraw.Draw(im, "RGBA")

    def px(p):
        return ((p[0] - x0) * k, (y1 - p[1]) * k)

    for f in fills:
        for ring in f["halkalar"]:
            if len(ring) >= 3:
                d.polygon([px(p) for p in ring], fill=WALL)
    order = {"ZEMIN TARAMA": 0, "TEFRIS": 1, "PENCERE": 2, "KORKULUK": 2, "KAPI": 3, "DUVAR": 4}
    for x in sorted(lines, key=lambda x: order.get(x["katman"], 1)):
        pts = [px(p) for p in x["noktalar"]]
        if x.get("kapali"):
            pts.append(pts[0])
        colour = {"ZEMIN TARAMA": FAINT, "DUVAR": WALL}.get(x["katman"], LINE)
        width = max(round(max(x["kalinlik_mm"], 0.16) * k), SUPER)
        d.line(pts, fill=colour, width=width, joint="curve")

    # Room names only: areas and level marks are too small to read here.
    name_font = font("arialbd.ttf", round(3.1 * k))
    rooms = {"SALON", "MUTFAK", "HOL", "EBEVEYN YATAK ODASI", "BANYO", "ÇOCUK ODASI", "BALKON"}
    drawn = set()
    for y in plan["yazilar"]:
        t = y["metin"].strip()
        if t in rooms and t not in drawn:
            drawn.add(t)
            b = y["kutu"]
            c = px(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2))
            w = d.textlength(t, font=name_font)
            pad = 1.0 * k
            d.rectangle([c[0] - w / 2 - pad, c[1] - 2.2 * k, c[0] + w / 2 + pad, c[1] + 2.2 * k], fill=BG)
            d.text(c, t, font=name_font, fill=TEXT, anchor="mm")
    missing = rooms - drawn
    if missing:
        raise SystemExit(f"room names not found in the drawing: {sorted(missing)}")

    # One marker per finding, in the order of the page's list.
    label_font, badge_font = font("arialbd.ttf", round(4.0 * k)), font("arialbd.ttf", round(5.0 * k))
    found = {h["kural"]: h for h in report["hatalar"]}
    if set(found) != {"kapi_dar", "yatak_cevresi_dar", "mutfak_duzeni"}:
        raise SystemExit(f"the report does not have the three expected findings: {sorted(found)}")

    def marker(n, b, colour, label, badge, text_at):
        a, c = px((b[0], b[3])), px((b[2], b[1]))
        d.rounded_rectangle([a[0], a[1], c[0], c[1]], radius=1.6 * k, outline=colour + (255,),
                            fill=colour + (34,), width=round(0.75 * k))
        r = 4.3 * k
        m = px(badge)
        d.ellipse([m[0] - r, m[1] - r, m[0] + r, m[1] + r], fill=colour)
        d.text(m, str(n), font=badge_font, fill=BG, anchor="mm")
        if label:
            t = px(text_at)
            d.text(t, label, font=label_font, fill=colour, anchor="mm")

    def colour_of(rule):
        return MANDATORY if found[rule]["kanit"]["zorunlu"] else ADVICE

    door = box(by_id[found["kapi_dar"]["ogeler"][0]]["noktalar"])
    marker(1, [door[0] - 2.5, door[1] - 3.5, door[2] + 2.5, door[3] + 2.0], colour_of("kapi_dar"),
           f"{found['kapi_dar']['kanit']['en_dar_cm']} cm", (door[2] + 2.5, door[3] + 2.0),
           ((door[0] + door[2]) / 2, door[1] - 7.5))

    # The gap runs from the bed's lower edge down to the wall. 1 mm on the sheet is 5 cm.
    bed = box(by_id[found["yatak_cevresi_dar"]["ogeler"][0]]["noktalar"])
    gap = found["yatak_cevresi_dar"]["kanit"]["en_az_cm"]
    marker(2, [bed[0], bed[1] - gap / 5, bed[2], bed[1]], colour_of("yatak_cevresi_dar"),
           f"{gap} cm", (bed[2], bed[1]), ((bed[0] + bed[2]) / 2, bed[1] - gap / 10))

    row = join([box(by_id[i]["noktalar"]) for i in found["mutfak_duzeni"]["ogeler"]])
    marker(3, [row[0] - 1.6, row[1] - 1.6, row[2] + 1.6, row[3] + 1.6], colour_of("mutfak_duzeni"),
           "", (row[2] + 1.6, row[3] + 1.6), None)

    im = im.resize((WIDTH, round(size[1] / SUPER)), Image.LANCZOS)
    im.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(OUT, optimize=True)
    print(f"{OUT.relative_to(ROOT)}: {im.size[0]}x{im.size[1]}, {OUT.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()

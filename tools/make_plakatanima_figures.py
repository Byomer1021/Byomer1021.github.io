"""Draw the plakatanima figures and its card from the project's own results.

    python tools/make_plakatanima_figures.py [path/to/plakatanima]
    python tools/build_pages.py

Writes, all of it from results/capraz*.csv, nothing typed by hand:

    tools/figures/plakatanima-stages.html    plates read after each step, with 95% intervals
    tools/figures/plakatanima-plates.html    every one of the 272 plates, by recording
    tools/figures/plakatanima-corners.html   crops read, by how far off the predicted corners were
    assets/img/card-plakatanima.jpg          the card (needs Pillow, numpy, opencv and the generator)

Then it checks that the numbers in the text of the pages are still the numbers in
results/capraz.json, and stops if not. The results hold no plate text, only right or wrong.
"""

import csv
import json
import pathlib
import random
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT.parent / "plakatanima").resolve()
FIGURES = ROOT / "tools" / "figures"

READ, MISSED = "#338ced", "#363943"        # the card, the page has its colours in plakatanima.head.html
STAGES = [
    ("sentetik", "Synthetic plates only", "Sadece sentetik plakalar"),
    ("ince", "+ fine-tuned on real plates", "+ gerçek plakalarla ince ayar"),
    ("cozumleyici", "+ decoder that knows the plate format", "+ plaka biçimini bilen çözümleyici"),
    ("tam", "+ a model finds the corners", "+ köşeleri model buluyor"),
]
RECORDINGS = [("maltepe", "Daylight", "Gündüz"), ("istabul_yagmur", "Rain", "Yağmur"), ("istanbul_gece", "Night", "Gece")]


def two(en, tr):
    return f'<span data-lang="en">{en}</span><span data-lang="tr">{tr}</span>'


def percent(share):
    return two(f"{100 * share:.0f}%", f"%{100 * share:.0f}")


def rows_of(name):
    with (REPO / "results" / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def stages(found):
    """One row per step: a bar for the plates read, a thin line for the interval."""
    n = found["plaka"]
    out = ['<table class="pl-stages">', "<thead><tr>", f"<th>{two('step', 'adım')}</th>", '<th aria-hidden="true"></th>',
           f"<th>{two('plates read', 'okunan plaka')}</th>", f"<th>{two('95% interval', '%95 aralığı')}</th>", "</tr></thead>", "<tbody>"]
    for key, en, tr in STAGES:
        right, (low, high) = found["dogru"][key], found["aralik"][key]
        out.append(f'<tr{" class=pl-final" if key == "tam" else ""}><td>{two(en, tr)}</td>'
                   f'<td aria-hidden="true"><div class="pl-track"><i style="width:{100 * right / n:.1f}%"></i>'
                   f'<b style="left:{100 * low:.1f}%;width:{100 * (high - low):.1f}%"></b></div></td>'
                   f"<td>{right} / {n}</td><td>{two(f'{100 * low:.0f} to {100 * high:.0f}%', f'%{100 * low:.0f} ile {100 * high:.0f}')}</td></tr>")
    return "\n".join(out + ["</tbody>", "</table>"])


def state(row):
    return "read" if row["tam"] == "1" else "hand" if row["cozumleyici"] == "1" else "none"


def plates(rows):
    """One cell per plate. Three states, the legend says which."""
    order = {"read": 0, "hand": 1, "none": 2}
    legend = "".join(f'<li><i class="pl-{k}"></i>{two(*t)}</li>' for k, t in (
        ("read", ("read without help", "yardımsız okundu")),
        ("hand", ("read only when a person marks the corners", "sadece köşeleri insan işaretleyince okundu")),
        ("none", ("not read", "okunmadı"))))
    out = ['<div class="pl-plates">', f'<ul class="pl-legend">{legend}</ul>']
    for key, en, tr in RECORDINGS:
        mine = sorted((state(r) for r in rows if r["kayit"] == key), key=order.get)
        read = mine.count("read")
        out.append(f'<div class="pl-recording"><p><b>{two(en, tr)}</b> {two(f"{read} of {len(mine)}", f"{len(mine)} plakanın {read} tanesi")}</p>'
                   f'<div class="pl-cells" aria-hidden="true">{"".join(f"<i class=pl-{s}></i>" for s in mine)}</div></div>')
    return "\n".join(out + ["</div>"])


def corners(found):
    out = ['<table class="pl-stages pl-corners">', "<thead><tr>",
           f"<th>{two('corners off by, share of the plate width', 'köşe hatası, plaka genişliğine oranı')}</th>", '<th aria-hidden="true"></th>',
           f"<th>{two('read right', 'doğru okunan')}</th>", f"<th>{two('crops', 'kırpma')}</th>", "</tr></thead>", "<tbody>"]
    for low, high, right, n in found["kose_hatasina_gore_tam"]:
        name = (f"{100 * low:.0f} to {100 * high:.0f}%", f"%{100 * low:.0f} ile {100 * high:.0f}") if high else (f"over {100 * low:.0f}%", f"%{100 * low:.0f} üstü")
        out.append(f'<tr><td>{two(*name)}</td><td aria-hidden="true"><div class="pl-track"><i style="width:{100 * right / max(n, 1):.1f}%"></i></div></td>'
                   f"<td>{percent(right / max(n, 1))}</td><td>{n}</td></tr>")
    return "\n".join(out + ["</tbody>", "</table>"])


def card(rows):
    """1600x900: what the generator draws on the left, what came of 272 real plates on the right."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    sys.path.insert(0, str(REPO / "scripts"))
    import generate_plates as g

    image = Image.new("RGB", (1600, 900), (14, 14, 18))
    draw = ImageDraw.Draw(image)
    face = lambda size, bold=False: ImageFont.truetype(f"C:/Windows/Fonts/segoeui{'b' if bold else ''}.ttf", size)   # noqa: E731
    # There is no province 90 or 99, so none of these belongs to a car.
    rng = random.Random(4)
    fonts = g.fontlari_bul()
    for i, text in enumerate(("90ABC90", "99KLM099", "95TR9595", "98SEN98", "92PLT092", "94YOL94")):
        clean, _ = g.temiz_plaka(text, fonts[0], rng)
        worn = g.goruntuleme(g.kose_hatasi(g.fiziksel_yipranma(clean, rng), rng), rng, 0.08 * i, [240 - 24 * i])
        w, h = 330, 72
        tile = Image.fromarray(worn[:, :, ::-1].astype(np.uint8)).resize((w, h), Image.BICUBIC)
        image.paste(tile, (110 + (i % 2) * (w + 24), 372 + (i // 2) * (h + 24)))
    draw.text((110, 262), "Trained on plates it drew itself", font=face(40, True), fill=(229, 225, 231))
    draw.text((110, 314), "and on 272 real ones, labelled by hand", font=face(27), fill=(147, 163, 164))

    read, n = sum(state(r) == "read" for r in rows), len(rows)
    columns, size, gap, left, top = 17, 29, 6, 900, 200
    for i in range(n):
        x, y = left + (i % columns) * (size + gap), top + (i // columns) * (size + gap)
        draw.rounded_rectangle((x, y, x + size, y + size), 5, fill=READ if i < read else MISSED)
    draw.text((left, top - 68), f"{read} of {n} read without help", font=face(40, True), fill=(229, 225, 231))
    target = ROOT / "assets/img/card-plakatanima.jpg"
    image.save(target, quality=90)
    print("->", target)


def check(found):
    """Every claim in the text, next to the value it must have."""
    n, right, low_high = found["plaka"], found["dogru"], found["aralik"]
    cost = found["kose_modelinin_bedeli"]
    claims = {
        "plakatanima.html": [f"{right['tam']} / {n}", f"{right['cozumleyici']} / {n}", f"{cost['kayip']}", f"{cost['kazanc']}"],
        "projects.html": [f"{right['tam']} of {n}", f"{n} plakanın {right['tam']}"],
        "cv.html": [f"{right['tam']} of {n}", f"{n} plakanın {right['tam']}"],
        "contact.script.js": [f"{right['tam']} of {n}", f"{n} plakanın {right['tam']}"],
        "../cv/cv_content.py": [f"{right['tam']} of {n}"],
    }
    missing = [f"{page}: {v}" for page, values in claims.items() for v in values
               if v not in re.sub(r"\s+", " ", (ROOT / "tools/bodies" / page).read_text(encoding="utf-8"))]
    if missing:
        raise SystemExit("The pages and results/capraz.json disagree:\n  " + "\n  ".join(missing))


if __name__ == "__main__":
    found = json.loads((REPO / "results/capraz.json").read_text(encoding="utf-8"))
    rows = rows_of("capraz.csv")
    for name, drawn in (("stages", stages(found)), ("plates", plates(rows)), ("corners", corners(found))):
        (FIGURES / f"plakatanima-{name}.html").write_text(drawn + "\n", encoding="utf-8", newline="\n")
        print("->", FIGURES / f"plakatanima-{name}.html")
    card(rows)
    check(found)
    print("every number on the pages matches")

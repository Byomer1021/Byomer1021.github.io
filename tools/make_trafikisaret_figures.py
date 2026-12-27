"""Draw the trafikisaret figures from the project's own results.

    python tools/make_trafikisaret_figures.py [path/to/trafikisaret]
    python tools/build_pages.py

Writes, all of it from the repository's tables, nothing typed by hand:

    tools/figures/trafikisaret-overlap.html   the same sign boxed in two frames, before and after
    tools/figures/trafikisaret-results.html   finding a sign in daylight, rain and at night
    tools/figures/trafikisaret-refusal.html   the detector's boxes before and after the second model may refuse them
    tools/figures/trafikisaret-sizes.html     the share of signs found, by size
    tools/figures/trafikisaret-classes.html   the second model, class by class
    tools/figures/trafikisaret-signs.html     one crop of each class with the model's answer
    tools/figures/trafikisaret-refused.html   what the detector took for a sign and the second model threw out
    assets/img/trafikisaret-signs.jpg         the crops of the last two (need the frames, which are not public)
    assets/img/trafikisaret-refused.jpg

Then it checks that the numbers written in the page's text are still the numbers in
results/findings.json, and stops if not. Needs numpy and opencv.
"""

import json
import pathlib
import re
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT.parent / "trafikisaret").resolve()
FIGURES = ROOT / "tools" / "figures"
sys.path.insert(0, str(REPO / "scripts"))

from evaluate import Data, agreement      # noqa: E402
from metrics import read_csv              # noqa: E402

OLD, NEW = "#7b8691", "#338ced"
CONDITIONS = {"gunduz": ("Daylight", "Gündüz"), "yagmur": ("Rain", "Yağmur"), "gece": ("Night", "Gece"),
              "hepsi": ("All frames", "Bütün kareler")}
NAMES = {
    "dur": ("Stop", "Dur"), "yol_ver": ("Give way", "Yol ver"),
    "girisi_olmayan_yol": ("No entry", "Girişi olmayan yol"),
    "park_yasak": ("No parking", "Park yasak"), "duraklama_park_yasak": ("No stopping", "Duraklama yasak"),
    "sola_donulmez": ("No left turn", "Sola dönülmez"), "saga_donulmez": ("No right turn", "Sağa dönülmez"),
    "u_donusu_yasak": ("No U-turn", "U dönüşü yasak"), "hiz_siniri": ("Speed limit", "Hız sınırı"),
    "kamyon_giremez": ("No lorries", "Kamyon giremez"),
    "ileri_mecburi": ("Straight ahead only", "İleri mecburi"), "saga_mecburi": ("Right only", "Sağa mecburi"),
    "sola_mecburi": ("Left only", "Sola mecburi"), "yandan_gidiniz": ("Pass this side", "Yandan gidiniz"),
    "ileri_ve_yana_mecburi": ("Ahead or turn", "İleri ve yana mecburi"),
    "ada_etrafinda_donunuz": ("Roundabout", "Ada etrafında dönünüz"),
    "yaya_gecidi_uyari": ("Crossing ahead", "Yaya geçidi uyarısı"), "yaya_gecidi": ("Pedestrian crossing", "Yaya geçidi"),
    "okul_gecidi": ("School crossing", "Okul geçidi"), "kasisli_yol": ("Speed bump ahead", "Kasisli yol"),
    "kasis_paneli": ("Speed bump plate", "Kasis paneli"), "viraj": ("Bend ahead", "Viraj"),
    "viraj_paneli": ("Chevron board", "Viraj paneli"), "isikli_isaret_uyari": ("Lights ahead", "Işıklı işaret uyarısı"),
    "diger_uyari": ("Other warning", "Diğer uyarı"), "tek_yon": ("One way", "Tek yön"),
    "iki_yonlu_yol": ("Two-way road", "İki yönlü yol"), "ana_yol": ("Priority road", "Ana yol"),
    "otopark": ("Parking", "Otopark"), "hastane": ("Hospital", "Hastane"), "durak": ("Bus stop", "Durak"),
    "?": ("not on my list", "listemde yok"),
}
#: A sign in the picture, in pixels, and how many of them share a row of the image file.
SIDE, PER_ROW = 112, 8
#: Places that are no sign, chosen by eye so that no plate and no face is in the picture:
#: frame, the middle of the box as a share of the frame, what is really there.
REFUSED = [
    ("istabul_yagmur_01013", 0.0993, 0.4644, ("a smiling shop sign", "gülen yüzlü tabela")),
    ("istabul_yagmur_00278", 0.8009, 0.6398, ("a wing mirror", "yan ayna")),
    ("istabul_yagmur_00927", 0.6541, 0.5897, ("the back of a sign", "levhanın arkası")),
    ("istabul_yagmur_00974", 0.9351, 0.3481, ("a jerrycan", "bidon")),
    ("istanbul_gece_01328", 0.0432, 0.7566, ("a tail light", "stop lambası")),
    ("istabul_yagmur_00785", 0.8514, 0.4821, ("a sticker", "çıkartma")),
    ("maltepe_01579", 0.5114, 0.3230, ("a flag", "bayrak")),
    ("maltepe_02670", 0.4455, 0.5381, ("a store sign", "mağaza tabelası")),
]


def two(en, tr):
    return f'<span data-lang="en">{en}</span><span data-lang="tr">{tr}</span>'


def number(value, digits=3):
    return two(f"{value:.{digits}f}", f"{value:.{digits}f}".replace(".", ","))


def percent(share):
    return two(f"{100 * share:.0f}%", f"%{100 * share:.0f}")


def overlap(pairs):
    """Two histograms on one scale. Left of the line, AP50 would call one box a miss."""
    edges = np.linspace(0, 1, 26)
    counts = [np.histogram(np.clip(pairs[:, i], 0, 0.9999), edges)[0] for i in (0, 1)]
    top = max(c.max() for c in counts)
    names = (("Drawn by hand in both frames", "İki karede de elle çizilmiş"),
             ("Fitted to the edge of the sign", "Levhanın kenarına oturtulmuş"))
    out = ['<div class="ts-overlap">']
    for i, (name, count, color) in enumerate(zip(names, counts, (OLD, NEW))):
        bars = "".join(f'<rect x="{100 * edges[k] + 0.25:.2f}" y="{100 - 100 * n / top:.2f}" width="3.5" height="{100 * n / top:.2f}"/>'
                       for k, n in enumerate(count) if n)
        middle, low = np.median(pairs[:, i]), np.mean(pairs[:, i] < 0.5)
        said = two(f"median {middle:.2f}, {100 * low:.0f}% under one half", f"ortanca {middle:.2f}".replace(".", ",") + f", yarımın altında %{100 * low:.0f}")
        out.append(f'<div><div class="ts-head"><h4>{two(*name)}</h4><p>{said}</p></div>'
                   '<div class="ts-plot"><svg aria-hidden="true" preserveAspectRatio="none" viewBox="0 0 100 100">'
                   '<rect class="ts-miss" x="0" y="0" width="50" height="100"/>'
                   f'<g fill="{color}">{bars}</g><line x1="50" x2="50" y1="0" y2="100"/></svg></div></div>')
    ticks = "".join(f'<span style="left:{100 * float(t):g}%">{two(t, t.replace(".", ","))}</span>' for t in ("0", "0.25", "0.5", "0.75", "1"))
    out.append(f'<div class="ts-x">{ticks}</div>'
               f'<p class="ts-label">{two(f"overlap of the two boxes, {len(pairs)} pairs", f"iki kutunun örtüşmesi, {len(pairs)} çift")}</p></div>')
    return "\n".join(out)


def results(found):
    out = ['<table class="ts-table">', "<thead><tr>", "<th></th>", f"<th>{two('frames', 'kare')}</th>", f"<th>{two('signs', 'levha')}</th>",
           "<th>AP50</th>", f"<th>{two('signs found', 'bulunan levha')}</th>", f"<th>{two('boxes that are signs', 'levha çıkan kutu')}</th>",
           "</tr></thead>", "<tbody>"]
    for key, name in CONDITIONS.items():
        d = found[key]
        out.append(f'<tr{" class=ts-all" if key == "hepsi" else ""}><td>{two(*name)}</td><td>{d["kare"]}</td><td>{d["kutu"]}</td>'
                   f'<td>{number(d["ap50"])}</td><td>{percent(d["duyarlik"])}</td><td>{percent(d["kesinlik"])}</td></tr>')
    return "\n".join(out + ["</tbody>", "</table>"])


def refusal(alone, both):
    """The same boxes twice: as the detector scored them, and after the second model could refuse them."""
    panels = (("karede_yanlis", ("wrong boxes in a hundred frames", "yüz karedeki yanlış kutu"), lambda v: f"{100 * v:.0f}"),
              ("duyarlik", ("signs found", "bulunan levha"), percent))
    keys = ((OLD, ("detector alone", "yalnız dedektör")), (NEW, ("both models", "iki model")))
    heads = "".join(f'<th><i class="ts-key" style="background:{color}"></i>{two(*name)}</th>' for color, name in keys)
    out = []
    for key, title, say in panels:
        top = 1 if key == "duyarlik" else max(part[c][key] for part in (alone, both) for c in CONDITIONS)
        out += ['<table class="ts-bars ts-two">', "<colgroup><col><col><col><col></colgroup>",
                f'<thead><tr><th colspan="2">{two(*title)}</th>{heads}</tr></thead>', "<tbody>"]
        for c, name in CONDITIONS.items():
            pair = "".join(f'<i style="width:{100 * part[c][key] / top:.1f}%;background:{color}"></i>'
                           for part, (color, _) in zip((alone, both), keys))
            out.append(f'<tr><td>{two(*name)}</td><td aria-hidden="true"><div class="ts-pair">{pair}</div></td>'
                       f"<td>{say(alone[c][key])}</td><td>{say(both[c][key])}</td></tr>")
        out += ["</tbody>", "</table>"]
    return "\n".join(out)


def bars(rows, head):
    """A table whose second column is a bar, 0 to 100%."""
    out = ['<table class="ts-bars">', "<thead><tr>", *(f"<th>{two(*h)}</th>" if h else '<th aria-hidden="true"></th>' for h in head),
           "</tr></thead>", "<tbody>"]
    for name, share, note in rows:
        out.append(f'<tr><td>{two(*name)}</td><td aria-hidden="true"><div class="ts-track"><i style="width:{100 * share:.1f}%"></i></div></td>'
                   f"<td>{percent(share)}</td><td>{note}</td></tr>")
    return "\n".join(out + ["</tbody>", "</table>"])


def sizes(bands):
    rows = []
    for key, band in bands.items():
        low, _, high = key.rstrip("+").partition("-")
        name = (f"{low} to {high} px", f"{low}-{high} px") if high else (f"over {low} px", f"{low} px üstü")
        rows.append((name, band["duyarlik"], band["kutu"]))
    return bars(rows, (("short side", "kısa kenar"), None, ("found", "bulunan"), ("signs", "levha")))


def classes(table):
    """The classes with the most boxes first, down one column and then down the other."""
    rows = [(NAMES[key], row["duyarlik"], row["levha"]) for key, row in table.items()]
    head = (("class", "sınıf"), None, ("named right", "doğru ad"), ("different signs", "ayrı levha"))
    half = (len(rows) + 1) // 2
    return "\n".join(['<div class="ts-columns">', bars(rows[:half], head), bars(rows[half:], head), "</div>"])


def sheet(places, target, room):
    """The crops of these places side by side in one image file."""
    import cv2
    from train_classifier import NATIVE, cut, read_image

    tiles = [cut(read_image(NATIVE / f"{frame}.jpg"), box, 2 * SIDE, room) for frame, box in places]
    tiles += [np.zeros_like(tiles[0])] * (-len(tiles) % PER_ROW)
    image = np.vstack([np.hstack(tiles[i:i + PER_ROW]) for i in range(0, len(tiles), PER_ROW)])
    cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 86])[1].tofile(str(ROOT / "assets/img" / target))
    print("->", ROOT / "assets/img" / target)


def spot(i):
    return f'<i style="background-position:-{i % PER_ROW * SIDE}px -{i // PER_ROW * SIDE}px"></i>'


def refused(rows):
    """The confidence of the detector and the chance of a sign that the second model left it."""
    picked = []
    for frame, x, y, what in REFUSED:
        here = [r for r in rows if r["frame"] == frame]
        away = [abs((float(r["x1"]) + float(r["x2"])) / 2 - x) + abs((float(r["y1"]) + float(r["y2"])) / 2 - y) for r in here]
        picked.append((here[int(np.argmin(away))], what))
        assert min(away) < 0.002, (frame, x, y)
    sheet([(r["frame"], np.array([float(r[c]) for c in ("x1", "y1", "x2", "y2")])) for r, _ in picked], "trafikisaret-refused.jpg", 0.5)
    out = [f'<div class="ts-signs ts-refused" style="--sheet:{PER_ROW * SIDE}px">']
    for i, (r, what) in enumerate(picked):
        first, second = f"{100 * float(r['score']):.0f}", f"{100 * float(r['sign']):.0f}"
        out.append(f'<div class="ts-sign">{spot(i)}<span>{two(*what)}</span>'
                   f'<small>{two(f"detector {first}%", f"dedektör %{first}")}</small>'
                   f'<small>{two(f"second model {second}%", f"ikinci model %{second}")}</small></div>')
    return "\n".join(out + ["</div>"])


def signs(names, kinds):
    """One crop of each class, picked at random among those big enough to see, and what the model said."""
    data, rng = Data(), np.random.default_rng(2)
    picked = []
    for kind in kinds:
        rows = [r for r in names if r["class"] == kind]
        big = [r for r in rows if min(np.array(data.truth[r["frame"]][int(r["box"])][3:]) * (1920, 1080)
                                      - np.array(data.truth[r["frame"]][int(r["box"])][1:3]) * (1920, 1080)) >= 24]
        picked.append((big or rows)[rng.integers(len(big or rows))])
    sheet([(r["frame"], np.array(data.truth[r["frame"]][int(r["box"])][1:])) for r in picked], "trafikisaret-signs.jpg", 0.12)
    out = [f'<div class="ts-signs" style="--sheet:{PER_ROW * SIDE}px">']
    for i, r in enumerate(picked):
        right = r["said"] == r["class"]
        chance = f"{100 * float(r['chance']):.0f}"
        note = "" if right else f'<small>{two("really: " + NAMES[r["class"]][0], "aslında: " + NAMES[r["class"]][1])}</small>'
        out.append(f'<div class="ts-sign{"" if right else " ts-wrong"}">{spot(i)}'
                   f'<span>{two(*NAMES[r["said"]])}</span><small>{two(chance + "%", "%" + chance)}</small>{note}</div>')
    return "\n".join(out + ["</div>"])


def check(body, f):
    """Every claim on the page, next to the value it must have."""
    d, names, alone = f["bulma"], f["siniflandirici"], f["eleme"]["yalniz_dedektor"]["hepsi"]
    refused = sum(turn.get("degil", 0) for turn in f["etiket"]["denetim"].values())
    plain = lambda v, n=3: (f"{v:.{n}f}", f"{v:.{n}f}".replace(".", ","))      # noqa: E731
    share = lambda v: (f"{100 * v:.0f}%", f"%{100 * v:.0f}")                    # noqa: E731
    whole = lambda v: (f"{v}", f"{v}")                                          # noqa: E731
    claims = {
        "AP50": plain(d["ap50"]), "AP50, detector alone": plain(alone["ap50"]),
        "places that are not a sign": (f"{refused:,}", f"{refused:,}".replace(",", ".")),
        "wrong boxes, detector alone": whole(f"{100 * alone['karede_yanlis']:.0f}"),
        "wrong boxes, both models": whole(f"{100 * d['hepsi']['karede_yanlis']:.0f}"), "signs": whole(d["hepsi"]["kutu"]), "missing in version one": whole(f["etiket"]["puanlanan"]["v1de_yoktu"]),
        "overlap by hand": plain(f["etiket"]["ayni_levha_iki_kare"]["elle"]["medyan"], 2),
        "names not on the list": whole(f["etiket"]["v1_kutularinin_adi"]["listede_yoktu"]),
        "version one, corrected labels": plain(f["ayni_kareler"]["v1"]["ap50"]), "version two, same frames": plain(f["ayni_kareler"]["v2"]["ap50"]),
        "version one, daylight": plain(f["ayni_kareler"]["v1"]["gunduz"]), "version one, dark": plain(f["ayni_kareler"]["v1"]["yagmur_gece"]),
        "names right": share(names["dogruluk"]), "classes": whole(names["sinif"]), "named signs": whole(names["kutu"]),
        "end to end": share(f["bastan_sona"]["bulunan_ve_dogru_adlanan"]),
        "unknown": share(names["listede_olmayan"]["bilmiyorum_denen"]),
        "found, marked by a person": share(d["levhayi_kim_bulmustu"]["elle"]["duyarlik"]),
        "found, pointed at by a model": share(d["levhayi_kim_bulmustu"]["modelin_gosterdigi"]["duyarlik"]),
    }
    text = re.sub(r"\s+", " ", body)
    missing = [f"{name}: {v}" for name, pair in claims.items() for v in set(pair) if v not in text]
    if missing:
        raise SystemExit("The page and results/findings.json disagree:\n  " + "\n  ".join(missing))


if __name__ == "__main__":
    f = json.loads((REPO / "results/findings.json").read_text(encoding="utf-8"))
    drawn = {"overlap": overlap(agreement(Data())), "results": results(f["bulma"]), "sizes": sizes(f["bulma"]["boya_gore"]),
             "refusal": refusal(f["eleme"]["yalniz_dedektor"], f["bulma"])}
    if "siniflandirici" in f:
        kinds = f["siniflandirici"]["siniflar"]
        drawn["classes"] = classes(kinds)
        if (REPO / "data/frames_native").is_dir():
            drawn["signs"] = signs(read_csv(REPO / "results/names.csv"), list(kinds))
            drawn["refused"] = refused(read_csv(REPO / "results/named_detections.csv"))
    for name, text in drawn.items():
        (FIGURES / f"trafikisaret-{name}.html").write_text(text + "\n", encoding="utf-8", newline="\n")
        print("->", FIGURES / f"trafikisaret-{name}.html")
    check((ROOT / "tools/bodies/trafikisaret.html").read_text(encoding="utf-8"), f)
    print("every number on the page matches")

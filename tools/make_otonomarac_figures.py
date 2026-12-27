"""Draw the otonomarac figures from the project's own results.

    python tools/make_otonomarac_figures.py [path/to/otonomarac]
    python tools/build_pages.py

Writes, all of it from the repository's tables, nothing typed by hand:

    tools/figures/otonomarac-ttc.html       how far the time to collision is off, version 1 and 2
    tools/figures/otonomarac-scores.html    every other score of the two versions, side by side
    tools/figures/otonomarac-weather.html   the same check on six dashcam clips

Then it checks that the numbers written in the text of tools/bodies/otonomarac.html are
still the numbers in results/kitti.json, and stops if not. Needs numpy.
"""

import json
import pathlib
import re
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT.parent / "otonomarac").resolve()
FIGURES = ROOT / "tools" / "figures"
sys.path[:0] = [str(REPO / "scripts"), str(REPO / "src")]

from kitti_score import replay      # noqa: E402

OLD, NEW = "#7b8691", "#338ced"
EDGES = np.linspace(0, 2, 41)
CLIPS = {"kuru sehir": ("Dry, city", "Kuru, şehir"), "kuru kirsal": ("Dry, rural", "Kuru, kırsal"),
         "yagmur, acik yol": ("Rain, open road", "Yağmur, açık yol"), "yagmur, sis": ("Rain, mist", "Yağmur, sis"),
         "gece, otoyol": ("Night, motorway", "Gece, otoyol"), "gece, sehir": ("Night, city", "Gece, şehir")}
#: Fewer observations than this and no share is given.
FEW = 20


def two(en, tr):
    return f'<span data-lang="en">{en}</span><span data-lang="tr">{tr}</span>'


def percent(share):
    return two(f"{100 * share:.0f}%", f"%{100 * share:.0f}")


def ttc():
    """Two histograms on one scale: the time said, divided by the true time."""
    rows = [r for r in replay("test") if r["rate"] == r["rate"] and r["rate"] > 0.1]
    ratios = [np.array([r[f"ttc_{k}"] * r["rate"] for r in rows if r[f"ttc_{k}"] == r[f"ttc_{k}"]]) for k in ("v1", "v2")]
    counts = [np.histogram(np.clip(v, 0, 1.999), EDGES)[0] for v in ratios]
    top = max(c.max() for c in counts)
    names = (("Version one, distance read where the wheels touch the road", "İlk sürüm, mesafe tekerin yere değdiği satırdan"),
             ("Version two, from how fast the box grows", "İkinci sürüm, kutunun büyüme hızından"))
    out = ['<div class="ot-ttc">']
    for ratio, count, name, color in zip(ratios, counts, names, (OLD, NEW)):
        bars = "".join(f'<rect x="{50 * EDGES[i] + 0.12:.2f}" y="{100 - 100 * n / top:.2f}" width="2.26" height="{100 * n / top:.2f}"/>'
                       for i, n in enumerate(count) if n)
        inside = np.mean(np.abs(ratio - 1) < 0.2)
        said = f"{len(ratio):,}", f"{len(ratio):,}".replace(",", ".")
        total = f"{len(rows):,}", f"{len(rows):,}".replace(",", ".")
        out.append(
            f'<div><div class="ot-head"><h4>{two(*name)}</h4><p>'
            + two(f"{said[0]} times given for {total[0]} observations, {100 * inside:.0f}% within a fifth of the truth",
                  f"{total[1]} gözlemde {said[1]} süre, %{100 * inside:.0f}'i gerçeğin beşte biri içinde")
            + '</p></div><div class="ot-plot"><svg aria-hidden="true" preserveAspectRatio="none" viewBox="0 0 100 100">'
              '<rect class="ot-band" x="40" y="0" width="20" height="100"/>'
              f'<g fill="{color}">{bars}</g><line x1="50" x2="50" y1="0" y2="100"/></svg></div></div>')
    ticks = "".join(f'<span style="left:{50 * float(t):g}%">{two(t, t.replace(".", ","))}</span>' for t in ("0", "0.4", "0.8", "1", "1.2", "1.6"))
    ticks += f'<span style="left:100%">{two("2 or more", "2 ve üstü")}</span>'
    out.append(f'<div class="ot-x">{ticks}</div><p class="ot-label">{two("time said / true time (laser)", "söylenen süre / gerçek süre (lazer)")}</p></div>')
    return "\n".join(out)


def scores(test):
    """The two versions on the ten unseen drives, one row per question."""
    d1, d2 = test["mesafe"]["zemin"], test["mesafe"]["v2"]
    t1, t2 = test["sure"]["v1"], test["sure"]["v2"]
    w1, w2 = test["uyari"]["v1"], test["uyari"]["v2"]
    tenth = lambda v: two(f"{100 * v:.1f}%", f"%{100 * v:.1f}".replace(".", ","))                # noqa: E731
    cars = test["uyari"]["gereken_arac"]
    rows = [
        (two("Median distance error", "Mesafede medyan hata"), tenth(d1["medyan_hata"]), tenth(d2["medyan_hata"]), True),
        (two("Times given, of the observations of a closing car", "Yaklaşan araç gözlemlerinin kaçında süre verdi"),
         percent(t1["uretilen"]), percent(t2["uretilen"]), True),
        (two("Those within a fifth of the truth", "Bunlardan beşte birden az şaşan"),
         percent(t1["yuzde20_icinde"]), percent(t2["yuzde20_icinde"]), True),
        (two("Times given to cars that were not closing in", "Yaklaşmayan araca verilen süre"),
         t1["yaklasmayana_sure"], t2["yaklasmayana_sure"], True),
        (two("Warning frames that were right", "Haklı çıkan uyarı kareleri"), percent(w1["kesinlik"]), percent(w2["kesinlik"]), True),
        (two(f"Cars warned about, of the {cars} that needed it", f"Uyarı gereken {cars} araçtan uyarılan"),
         w1["uyarilan_arac"], w2["uyarilan_arac"], True),
        (two("Cars warned about without need", "Gereksiz yere uyarılan araç"),
         w1["bosuna_uyarilan_arac"], w2["bosuna_uyarilan_arac"], False),
    ]
    out = ['<table class="ot-scores">', "<thead><tr>", f"<th>{two('ten unseen drives', 'görülmemiş on sürüş')}</th>",
           f"<th>{two('version one', 'ilk sürüm')}</th>", f"<th>{two('version two', 'ikinci sürüm')}</th>", "</tr></thead>", "<tbody>"]
    for name, old, new, better in rows:
        out.append(f'<tr{"" if better else " class=ot-worse"}><td>{name}</td><td>{old}</td><td>{new}</td></tr>')
    return "\n".join(out + ["</tbody>", "</table>"])


def weather(scenes):
    """A table whose second column is a dot plot, 0 to 100%."""
    ticks = "".join(f'<span style="left:{t}%">{percent(t / 100)}</span>' for t in (0, 25, 50, 75, 100))
    out = ['<table class="sc-closure ot-weather">', "<thead><tr>",
           f"<th>{two('clip', 'klip')}</th>", f'<th aria-hidden="true"><div class="sc-axis">{ticks}</div></th>',
           f"<th>{two('version two', 'ikinci sürüm')}</th>", f"<th>{two('version one', 'ilk sürüm')}</th>",
           "</tr></thead>", "<tbody>"]
    for key, name in CLIPS.items():
        old, new = scenes[key]["v1"], scenes[key]["v2"]
        at, was = 100 * new["yuzde20_icinde"], 100 * old["yuzde20_icinde"] if old["gozlem"] >= FEW else None
        marks = f'<i class="sc-dot" style="left:{at:.1f}%"></i>'
        if was is not None:
            marks = (f'<i class="sc-link" style="left:{was:.1f}%;width:{at - was:.1f}%"></i>'
                     f'<i class="sc-ring" style="left:{was:.1f}%"></i>') + marks
        none = two("no time given", "süre vermedi") if not old["gozlem"] else two("too few", "çok az")
        out.append(f'<tr class="sc-over"><td>{two(*name)}</td><td aria-hidden="true"><div class="sc-track">{marks}</div></td>'
                   f"<td>{percent(at / 100)}</td><td>{none if was is None else percent(was / 100)}</td></tr>")
    return "\n".join(out + ["</tbody>", "</table>"])


def check(body, kitti):
    """Every claim on the page, next to the value it must have."""
    test = kitti["test"]
    v1, v2 = test["sure"]["v1"], test["sure"]["v2"]
    w1, w2 = test["uyari"]["v1"], test["uyari"]["v2"]
    share = lambda v: (f"{100 * v:.0f}%", f"%{100 * v:.0f}")                                    # noqa: E731
    tenth = lambda v: (f"{100 * v:.1f}%", f"%{100 * v:.1f}".replace(".", ","))                   # noqa: E731
    plain = lambda v: (f"{v}", f"{v}".replace(".", ","))                                         # noqa: E731
    claims = {
        "distance, v2": tenth(test["mesafe"]["v2"]["medyan_hata"]),
        "depth network": tenth(test["mesafe"]["derinlik+yol"]["medyan_hata"]),
        "times within a fifth, v2": share(v2["yuzde20_icinde"]), "times within a fifth, v1": share(v1["yuzde20_icinde"]),
        "times given, v2": share(v2["uretilen"]), "times given, v1": share(v1["uretilen"]),
        "cars": plain(test["mesafe"]["arac"]),
        "cars warned about": (f"{w2['uyarilan_arac']} of the {test['uyari']['gereken_arac']}",
                              f"{test['uyari']['gereken_arac']} aracın {w2['uyarilan_arac']}"),
        "needless": (f"{w2['bosuna_uyarilan_arac']} cars", f"{w2['bosuna_uyarilan_arac']} araca"),
        "needless, v1": (f"version one had {w1['bosuna_uyarilan_arac']}", f"ilk sürümde bu {w1['bosuna_uyarilan_arac']}'ti"),
        "times too short, v1": (f"{100 * (1 - v1['oran_medyan']):.0f}% too short", f"%{100 * (1 - v1['oran_medyan']):.0f} kısaydı"),
    }
    text = re.sub(r"\s+", " ", body)
    missing = [f"{name}: {v}" for name, pair in claims.items() for v in pair if v not in text]
    if missing:
        raise SystemExit("The page and results/kitti.json disagree:\n  " + "\n  ".join(missing))


if __name__ == "__main__":
    results = REPO / "results"
    kitti = json.loads((results / "kitti.json").read_text(encoding="utf-8"))
    scenes = json.loads((results / "own_scenes.json").read_text(encoding="utf-8"))["sahne"]
    for name, drawn in (("ttc", ttc()), ("scores", scores(kitti["test"])), ("weather", weather(scenes))):
        (FIGURES / f"otonomarac-{name}.html").write_text(drawn + "\n", encoding="utf-8", newline="\n")
        print("->", FIGURES / f"otonomarac-{name}.html")
    check((ROOT / "tools/bodies/otonomarac.html").read_text(encoding="utf-8"), kitti)
    print("every number on the page matches")

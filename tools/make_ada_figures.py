"""Draw the ada-llm-gnn figures from the project's own results.

    python tools/make_ada_figures.py [path/to/ada-llm-gnn]
    python tools/build_pages.py

Writes, all of it from the repository's tables, nothing typed by hand:

    tools/figures/ada-sizes.html    verdict by number of rooms, version 1 and 2, with the numbers under the lines
    tools/figures/ada-limits.html   the ADA limits, and where the trained agents draw the line

Then it checks that the numbers written in the text of tools/bodies/ada.html, and the ones the
other pages and the CV quote, are still the numbers in results/*.json, and stops if not.
Standard library only.
"""

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT.parent / "ada-llm-gnn").resolve()
FIGURES = ROOT / "tools" / "figures"

OLD, NEW = "#7b8691", "#338ced"
LOW, HIGH = 0.3, 1.0
#: More rooms than this were in no training building.
SEEN = 8

LIMITS = [
    ("door", "clear_width_mm 815", "Door, clear width", "Kapı, temiz geçiş genişliği", "≥ 815"),
    ("door", "threshold_height_mm 13", "Door, threshold", "Kapı, eşik", "≤ 13"),
    ("door", "hardware_height_mm 865", "Door, lowest handle", "Kapı, en alçak kol", "≥ 865"),
    ("door", "hardware_height_mm 1220", "Door, highest handle", "Kapı, en yüksek kol", "≤ 1220"),
    ("door", "maneuvering_pull_mm 1525", "Floor in front, pull side", "Kapı önü, çekme tarafı", "≥ 1525"),
    ("door", "maneuvering_push_mm 1220", "Floor in front, push side", "Kapı önü, itme tarafı", "≥ 1220"),
    ("room", "turning_space_diameter_mm 1525", "Room, turning space", "Oda, dönüş alanı", "≥ 1525"),
]


def two(en, tr):
    return f'<span data-lang="en">{en}</span><span data-lang="tr">{tr}</span>'


def comma(text):
    return two(text, text.replace(".", ","))


def sizes(part):
    """Lines over a table: every column of the table stands under its point."""
    rooms = [int(n) for n in part]
    n = len(rooms)
    x = lambda i: 100 * (i + 0.5) / n                                                   # noqa: E731
    y = lambda v: 100 * (HIGH - v) / (HIGH - LOW)                                       # noqa: E731
    value = {k: [part[str(r)][k]["macro_f1"] for r in rooms] for k in ("v1", "v2")}
    edge = 100 * sum(r <= SEEN for r in rooms) / n

    grid = "".join(f'<line class="ad-grid" x1="0" x2="100" y1="{y(t):.2f}" y2="{y(t):.2f}"/>' for t in (0.4, 0.6, 0.8, 1.0))
    ticks = "".join(f'<span style="top:{y(t):.2f}%">{comma(f"{t:.1f}")}</span>' for t in (0.4, 0.6, 0.8, 1.0))
    chance = f'<line class="ad-chance" x1="0" x2="100" y1="{y(1 / 3):.2f}" y2="{y(1 / 3):.2f}"/>'
    lines = "".join(
        f'<polyline fill="none" stroke="{color}" points="' + " ".join(f"{x(i):.2f},{y(v):.2f}" for i, v in enumerate(value[k])) + '"/>'
        for k, color in (("v1", OLD), ("v2", NEW)))
    dots = "".join(f'<i class="ad-{k}" style="left:{x(i):.2f}%;top:{y(v):.2f}%"></i>'
                   for k in ("v1", "v2") for i, v in enumerate(value[k]))
    out = ['<div class="ad-sizes">',
           '<div class="ad-plot" aria-hidden="true">',
           f'<div class="ad-unseen" style="left:{edge:.2f}%"><span>{two("never seen in training", "eğitimde hiç görülmedi")}</span></div>',
           f'<svg preserveAspectRatio="none" viewBox="0 0 100 100">{grid}{chance}{lines}</svg>',
           f'<div class="ad-ticks">{ticks}</div>{dots}',
           f'<span class="ad-chance-text" style="top:{y(1 / 3):.2f}%">{two("always the same answer", "hep aynı cevap")}</span>',
           "</div>",
           '<table class="ad-table"><thead><tr>', f'<th scope="row">{two("rooms", "oda")}</th>',
           *(f'<th scope="col">{r}</th>' for r in rooms), "</tr></thead><tbody>"]
    for key, name in (("v2", ("version 2", "ikinci sürüm")), ("v1", ("version 1", "ilk sürüm"))):
        cells = "".join(f"<td>{comma(f'{v:.3f}')}</td>" for v in value[key])
        out.append(f'<tr class="ad-{key}"><th scope="row"><i></i>{two(*name)}</th>{cells}</tr>')
    return "\n".join(out + ["</tbody></table>", "</div>"])


def limits(learned):
    out = ['<table class="ad-limits">', "<thead><tr>", f"<th>{two('what is measured, mm', 'ölçülen, mm')}</th>",
           f"<th>{two('ADA', 'ADA')}</th>", f"<th>{two('the agent says no from', 'ajan şurada hayır diyor')}</th>", "</tr></thead>", "<tbody>"]
    for agent, key, en, tr, rule in LIMITS:
        row = learned[agent][key]
        sign = "<" if "≥" in rule else ">"
        out.append(f"<tr><td>{two(en, tr)}</td><td>{rule}</td><td>{sign} {comma(f'{row['median']:.1f}')}</td></tr>")
    return "\n".join(out + ["</tbody>", "</table>"])


def worst(learned):
    """The largest distance between a learned limit and the value where the right answer changes, in mm."""
    rows = [learned[agent][key] for agent, key, *_ in LIMITS]
    return max(abs(row["median"] - row["true_flip"]) for row in rows)


def check(by_size, learned, paper):
    """Every claim on the pages, next to the value it must have."""
    full, holes = by_size["complete"], by_size["with_missing"]
    n = by_size["buildings_per_size"]
    wrong = lambda part, size, key: part[size][key]["missed"] + part[size][key]["false_alarms"]   # noqa: E731
    f = lambda v: (f"{v:.3f}", f"{v:.3f}")                                                         # noqa: E731
    row = paper["table"]["v2"]
    right = paper["buildings"] - round(row["0.0"]["missed"]["mean"] + row["0.0"]["false_alarms"]["mean"])
    claims = {
        "20 rooms, right": (f"{n - wrong(full, '20', 'v2')} / {n}",) * 2,
        "20 rooms, v1": f(full["20"]["v1"]["macro_f1"]),
        "paper buildings": (f"{right} / {paper['buildings']}",) * 2,
        "missing, v2": (f"{row['0.3']['missed']['mean']:.0f}",) * 2,
        "missing, 20 rooms": f(holes["20"]["v2"]["macro_f1"]),
        "missing, 20 rooms, rule engine": f(holes["20"]["rule skips"]["macro_f1"]),
        "20 rooms, old networks on the new buildings": f(full["20"]["old_design"]["macro_f1"]),
        "worst limit": (f"{worst(learned):.1f} mm",) * 2,
    }
    for key, en, tr in (("v1", "got {}.", "{}'tü"), ("old_design", "get {} wrong", "{}'ü yanlış"), ("v2", "gets {}.", "sürümde {}.")):
        total = f"{sum(wrong(full, size, key) for size in full):,}"
        claims[f"wrong verdicts, {key}"] = (en.format(total), tr.format(total.replace(",", ".")))
    for key in ("v1_infer", "v2", "rule_not_checked", "rule_fail"):
        row = paper["table"][key]["0.3"]
        claims[f"30% deleted, {key}"] = tuple(
            f'">{text}</td>' for text in (f"{row['macro_f1']['mean']:.3f}", *(f"{row[k]['mean']:.0f}" for k in ("missed", "false_alarms"))))
    good = n - wrong(full, "20", "v2")
    elsewhere = {"projects.html": (f"{good} of {n}", f"{n} yeni binanın {good}'inde"),
                 "cv.html": (f"{good} of {n}", f"{n} yeni binanın {good}'inde"),
                 "contact.script.js": (f"{good} of {n}", f"{n} yeni binanın {good}'inde"),
                 "../cv/cv_content.py": (f"{good} of {n}", f"(macro F1 {full['20']['v1']['macro_f1']:.3f})")}
    said = {"ada.html": [v for pair in claims.values() for v in pair], **elsewhere}
    missing = [f"{page}: {v}" for page, values in said.items() for v in values
               if v not in re.sub(r"\s+", " ", (ROOT / "tools/bodies" / page).read_text(encoding="utf-8"))]
    if missing:
        raise SystemExit("The pages and results/*.json disagree:\n  " + "\n  ".join(missing))


if __name__ == "__main__":
    load = lambda name: json.loads((REPO / "results" / f"{name}.json").read_text(encoding="utf-8"))   # noqa: E731
    by_size, learned, paper = load("by_size"), load("learned_limits"), load("paper_buildings")
    for name, drawn in (("sizes", sizes(by_size["complete"])), ("limits", limits(learned))):
        (FIGURES / f"ada-{name}.html").write_text(drawn + "\n", encoding="utf-8", newline="\n")
        print("->", FIGURES / f"ada-{name}.html")
    check(by_size, learned, paper)
    print("every number on the pages matches")

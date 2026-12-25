"""Draw the smart-city figures from the project's own results.

    python tools/make_smartcity_figures.py [path/to/smart-city-traffic-analysis]
    python tools/build_pages.py

Writes, all of it from the repository's tables, nothing typed by hand:

    tools/figures/smartcity-closure.html    load pushed onto the neighbours, all trips and yellow taxis only
    tools/figures/smartcity-boroughs.html   communities found in the trips next to the real boroughs
    tools/figures/smartcity-hours.html      three zones through the day
    assets/img/smartcity-card.png           the card on /projects/

It also copies the interactive map (map.js, map.css, map_data.json), so the site
and the repository run the same code. Then it checks that every number written in
tools/bodies/smart-city.html is still the number in findings.json, and stops if not.

build_pages.py puts a figure into a page where its body says <!-- FIGURE:name -->.
The figures are HTML and inline SVG, so they use the page's fonts and language switch.

Needs what the repository needs (pip install -r requirements.txt) and Pillow.
"""

import collections
import json
import pathlib
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT.parent / "smart-city-traffic-analysis").resolve()
FIGURES = ROOT / "tools" / "figures"
sys.path.insert(0, str(REPO))

from config.city_config import get_city_config                      # noqa: E402
from local_pipeline import core                                     # noqa: E402
from local_pipeline.findings import load_shapes, share_by_hour      # noqa: E402

JFK, LAGUARDIA, MIDTOWN_CENTER, EAST_VILLAGE = 132, 138, 161, 79

# Validated on #0e0e12 with the dataviz palette checker: lightness, chroma, colour
# blindness between touching boroughs, contrast.
BOROUGH = {"Queens": "#338ced", "Brooklyn": "#e76624", "Manhattan": "#00a888", "Bronx": "#d28e05", "Staten Island": "#9887ef"}
LINES = {LAGUARDIA: "#338ced", MIDTOWN_CENTER: "#e76624", EAST_VILLAGE: "#00a888"}
SURFACE, NEUTRAL, INK = "#0e0e12", "#33353d", "#e5e1e7"


def two(en, tr, tag="span"):
    return f'<{tag} data-lang="en">{en}</{tag}><{tag} data-lang="tr">{tr}</{tag}>'


def number(x, digits):
    """1234.5 in both notations."""
    en = f"{x:,.{digits}f}"
    return two(en, en.replace(",", "_").replace(".", ",").replace("_", "."))


# ------------------------------------------------------------------ closure
def closure(whole, part):
    """A table whose second column is a dot plot. The axis is logarithmic, because the values are factors."""
    low, high = np.log(0.3), np.log(40)
    at = lambda v: round(100 * (np.log(v) - low) / (high - low), 2)
    ticks = "".join(f'<span style="left:{at(t)}%">{t:g}</span>' for t in (1, 3, 10, 30))
    out = ['<table class="sc-closure">', "<thead><tr>",
           f"<th>{two('zone', 'bölge')}</th>", f'<th aria-hidden="true"><div class="sc-axis">{ticks}</div></th>',
           f"<th>{two('all trips', 'bütün yolculuklar')}</th>", f"<th>{two('yellow taxis only', 'yalnız sarı taksi')}</th>",
           "</tr></thead>", "<tbody>"]
    for row in whole["closure"]["top"][:8]:
        now, old = row["ratio"], part[row["zone"]]
        a, b = sorted((at(now), at(old)))
        big = " sc-over" if now > 1 else ""
        out.append(
            f'<tr class="{big.strip()}"><td>{row["name"]}</td>'
            f'<td aria-hidden="true"><div class="sc-track" style="--one:{at(1)}%">'
            f'<i class="sc-link" style="left:{a}%;width:{round(b - a, 2)}%"></i>'
            f'<i class="sc-ring" style="left:{at(old)}%"></i><i class="sc-dot" style="left:{at(now)}%"></i></div></td>'
            f"<td>{number(now, 2)}</td><td>{number(old, 2 if old < 10 else 1)}</td></tr>")
    return "\n".join(out + ["</tbody>", "</table>"])


# ------------------------------------------------------------------ boroughs
def simplify(ring, tolerance):
    """Douglas-Peucker, without recursion."""
    keep = np.zeros(len(ring), bool)
    keep[[0, -1]] = True
    stack = [(0, len(ring) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        line, rest = ring[b] - ring[a], ring[a + 1:b] - ring[a]
        length = np.hypot(*line)
        gap = np.hypot(*rest.T) if length == 0 else np.abs(line[0] * rest[:, 1] - line[1] * rest[:, 0]) / length
        i = int(gap.argmax())
        if gap[i] > tolerance:
            keep[a + 1 + i] = True
            stack += [(a, a + 1 + i), (a + 1 + i, b)]
    return ring[keep]


def scaler(shapes, width):
    """Feet to drawing units, y pointing down. Returns the function and the height."""
    every = np.vstack([r for rings in shapes.values() for r in rings])
    lo, hi = every.min(axis=0), every.max(axis=0)
    k = width / (hi[0] - lo[0])
    return (lambda ring: np.column_stack([(ring[:, 0] - lo[0]) * k, (hi[1] - ring[:, 1]) * k])), (hi[1] - lo[1]) * k


def path(rings, to_page, tolerance=0.4):
    """One path for many rings, in relative tenths of a unit so the page stays small."""
    out = []
    for ring in rings:
        p = simplify(to_page(ring), tolerance)
        if len(p) < 4 or np.ptp(p[:, 0]) * np.ptp(p[:, 1]) < 1.2:
            continue
        p = np.round(p * 10).astype(int)[:-1]
        steps = np.diff(p, axis=0)
        out.append(f"M{p[0][0]} {p[0][1]}l" + " ".join(f"{dx} {dy}" for dx, dy in steps if dx or dy) + "z")
    return "".join(out)


def boroughs(G, cfg, shapes):
    group = {}
    for c in core.communities(G):
        main = collections.Counter(cfg.districts[n] for n in c).most_common(1)[0][0]
        group.update({n: main for n in c})
    moved = [z for z in shapes if z in group and group[z] != cfg.districts.get(z)]
    to_page, height = scaler(shapes, 460)
    rings = lambda zones: [r for z in zones for r in shapes[z]]

    shared = [f'<path d="{path(rings([z for z in shapes if z in group and z not in moved and group[z] == b]), to_page)}" fill="{color}"/>'
              for b, color in BOROUGH.items()]
    shared.append(f'<path d="{path(rings([z for z in shapes if z not in group]), to_page)}" fill="{NEUTRAL}"/>')

    # The labels sit in the same place on both maps, so they always come from the real boroughs.
    labels = []
    for b in BOROUGH:
        every = [to_page(r) for z in shapes if cfg.districts.get(z) == b for r in shapes[z]]
        x, y = np.median([r.mean(axis=0) for r in every], axis=0)
        anchor = "middle"
        if b == "Manhattan":  # narrow: a label on top would hide it
            near = np.vstack(every)
            x, anchor = near[np.abs(near[:, 1] - y) < 12, 0].min() - 8, "end"
        labels.append(f'<text x="{x * 10:.0f}" y="{y * 10:.0f}" text-anchor="{anchor}">{b}</text>')

    def one(of, title, note, first):
        own = "".join(f'<path d="{path(shapes[z], to_page)}" fill="{BOROUGH.get(of.get(z), NEUTRAL)}"/>' for z in moved)
        base = f'<g id="sc-nyc" stroke="{SURFACE}" stroke-width="5">{"".join(shared)}</g>' if first else '<use href="#sc-nyc"/>'
        return (f'<div><h4>{title}</h4><p>{note}</p>\n<svg aria-hidden="true" viewBox="0 0 4600 {height * 10:.0f}">'
                f'{base}<g stroke="{INK}" stroke-width="11" stroke-linejoin="round">{own}</g><g class="sc-names">{"".join(labels)}</g></svg></div>')

    same = len(group) - len(moved)
    return "\n".join([
        '<div class="sc-maps">',
        one(group, two("Found in the trips", "Yolculuklardan çıkan"), two("Five communities. The algorithm never saw a map.", "Beş topluluk. Algoritma haritayı hiç görmedi."), True),
        one(cfg.districts, two("The real boroughs", "Gerçek ilçeler"), two(f"{same} of {len(group)} zones have the same colour on both maps.", f"{len(group)} bölgenin {same} tanesi iki haritada da aynı renkte."), False),
        "</div>"]), moved


# ------------------------------------------------------------------ hours
def hours(share, cfg, top=15):
    """Lines in a stretched SVG, every word in HTML, so the text keeps its size on a phone."""
    panels = []
    for weekend, en, tr in ((False, "Weekdays", "Hafta içi"), (True, "Weekends", "Hafta sonu")):
        lines = "".join(f'<polyline points="{" ".join(f"{h},{round(top - v, 2)}" for h, v in enumerate(share[weekend][z]))}" stroke="{c}"/>' for z, c in LINES.items())
        grid = "".join(f'<line x1="0" x2="23" y1="{y}" y2="{y}"/>' for y in range(0, top + 1, 5))
        ys = "".join(f'<span class="sc-y" style="bottom:{100 * y / top:.1f}%">{two(f"{y}%", f"%{y}")}</span>' for y in range(0, top + 1, 5))
        xs = "".join(f'<span class="sc-x" style="left:{100 * h / 23:.1f}%">{h:02d}</span>' for h in range(0, 24, 6))
        z = max(LINES, key=lambda k: max(share[weekend][k]))
        h, v = int(np.argmax(share[weekend][z])), max(share[weekend][z])
        peak = (f'<span class="sc-peak" style="left:{100 * h / 23:.1f}%;bottom:{100 * v / top:.1f}%">'
                f'{cfg.get_zone_name(z).replace(" Airport", "")} {two(f"{v:.1f}%", f"%{v:.1f}".replace(".", ","))}</span>')
        data = json.dumps({cfg.get_zone_name(k): [round(x, 1) for x in share[weekend][k]] for k in LINES}, ensure_ascii=False).replace('"', "&quot;")
        panels.append(f'<div><h4>{two(en, tr)}</h4>\n<div class="sc-plot" data-series="{data}">{ys}{xs}{peak}'
                      f'<svg aria-hidden="true" preserveAspectRatio="none" viewBox="0 0 23 {top}"><g class="sc-grid">{grid}</g><g class="sc-lines">{lines}</g></svg></div></div>')
    legend = "".join(f'<span style="--c:{c}">{cfg.get_zone_name(z)}</span>' for z, c in LINES.items())
    return "\n".join([f'<p class="sc-legend">{legend}</p>', '<div class="sc-hours">', *panels, "</div>"])


# ------------------------------------------------------------------ card
def card(shapes, near, ratio, path_out):
    """The two airports, the zones that touch them, and how much more those zones would carry."""
    scale, w, h = 2, 1600, 900
    img = Image.new("RGB", (w * scale, h * scale), SURFACE)
    d = ImageDraw.Draw(img)
    to_page, _ = scaler(shapes, 1450 * scale)
    centre = {z: np.vstack([to_page(r) for r in shapes[z]]).mean(axis=0) for z in (JFK, LAGUARDIA)}
    dx, dy = np.array([960, 440]) * scale - (centre[JFK] + centre[LAGUARDIA]) / 2  # both airports in the frame
    around = near[JFK] | near[LAGUARDIA]
    order = sorted(shapes, key=lambda z: (z in around, z in (JFK, LAGUARDIA)))
    for z in order:
        fill = "#338ced" if z in (JFK, LAGUARDIA) else "#e76624" if z in around else "#24262d"
        for ring in shapes[z]:
            pts = [(x + dx, y + dy) for x, y in to_page(ring)]
            d.polygon(pts, fill=fill)
            d.line(pts + pts[:1], fill=SURFACE, width=2 * scale)
    fonts = pathlib.Path("C:/Windows/Fonts")
    big, small = (ImageFont.truetype(str(fonts / f), s * scale) for f, s in (("segoeuib.ttf", 58), ("segoeui.ttf", 28)))
    for z, name, (tx, ty) in ((JFK, "JFK", (1330, 790)), (LAGUARDIA, "LaGuardia", (1210, 130))):
        x, y = centre[z] + (dx, dy)
        tx, ty = tx * scale, ty * scale
        d.line([(x, y), (tx - 14 * scale, ty - 10 * scale)], fill=INK, width=2 * scale)
        d.ellipse([x - 6 * scale, y - 6 * scale, x + 6 * scale, y + 6 * scale], fill=INK)
        d.text((tx, ty), f"+{100 * ratio[z]:.0f}%", font=big, fill=INK, anchor="ls", stroke_width=5 * scale, stroke_fill=SURFACE)
        d.text((tx, ty + 34 * scale), name, font=small, fill="#a9b6b7", anchor="ls", stroke_width=4 * scale, stroke_fill=SURFACE)
    # Flat colours: a palette keeps the picture as it is at under half the size.
    img.resize((w, h), Image.LANCZOS).quantize(256, kmeans=3, dither=Image.Dither.NONE).save(path_out, optimize=True)


# ------------------------------------------------------------------ the page says what the results say
def verify(found, share, moved, body):
    whole, part = found["whole"], found["part"]
    top = whole["closure"]["top"]
    names = [r["zone"] for r in top if r["ratio"] > 1]
    assert names == [JFK, LAGUARDIA], f"not the two airports any more: {names}"
    lost, slots = whole["critical"]["lost_pct"], {s["slot"]: s for s in whole["hours"]}
    v1 = {r["min_trips"]: r["components"] for r in part["threshold"]["rows"]}
    assert v1[50] == 16 and {r["min_trips"]: r["components"] for r in whole["threshold"]["rows"]}[365] == 1
    assert max(share[False][LAGUARDIA]) == share[False][LAGUARDIA][4] and round(100 / share[False][LAGUARDIA][4]) == 7  # "one trip in seven"
    assert slots["hafta sonu gece 00-04"]["top"][0]["zone"] == EAST_VILLAGE
    own = part["share_of_whole"]["zones"]["JFK Airport"]
    assert 19 < own["own_pct"] < 21 and own["neighbours_pct"] < 2                                                      # "a fifth", "under 2%"
    want = {  # English notation, digits after the point
        "raw rows": (whole["rows"]["raw"], 0), "kept %": (100 * whole["rows"]["kept"] / whole["rows"]["raw"], 1),
        "zones": (whole["graph"]["zones"], 0), "routes": (whole["graph"]["edges"], 0),
        "JFK": (top[0]["ratio"], 2), "LaGuardia": (top[1]["ratio"], 2),
        "same borough": (whole["graph"]["zones"] - len(moved), 0),
        "PageRank five": (lost["pagerank_top5"], 1), "busiest five": (lost["busiest5"], 1), "random five": (lost["random5_mean"], 1),
        "yellow share": (part["share_of_whole"]["all_trips_pct"], 0),
    }
    missing = []
    for name, (value, digits) in want.items():
        en = f"{value:,.{digits}f}"
        tr = en.replace(",", "_").replace(".", ",").replace("_", ".")
        missing += [f"{name}: {text}" for text in {en, tr} if text not in body]
    if missing:
        raise SystemExit("smart-city.html does not say what findings.json says:\n  " + "\n  ".join(missing))
    print(f"  verified {len(want)} numbers in smart-city.html against findings.json")


def main():
    cfg, data = get_city_config("nyc"), REPO / "data" / "nyc"
    found = json.loads((REPO / "results/new_york_city/findings.json").read_text(encoding="utf-8"))
    by_hour, _ = core.read_table(data / "by_hour_2023.parquet")
    yellow, _ = core.read_table(data / "by_hour_2023_yellow.parquet")
    near = core.load_neighbours(data / "nyc_zone_neighbors.csv")
    shapes = load_shapes(data / "taxi_zones.zip")
    ratio = {name: core.closure_table(core.zone_load(t, cfg.pseudo_zones), near).set_index("zone")["ratio"].to_dict()
             for name, t in (("all", by_hour), ("yellow", yellow))}
    share = {w: share_by_hour(by_hour, cfg, list(LINES), w) for w in (False, True)}
    G = core.build_graph(core.od_table(by_hour, cfg.pseudo_zones), found["min_trips"])

    FIGURES.mkdir(exist_ok=True)
    maps, moved = boroughs(G, cfg, shapes)
    for name, html in (("closure", closure(found["whole"], ratio["yellow"])), ("boroughs", maps), ("hours", hours(share, cfg))):
        (FIGURES / f"smartcity-{name}.html").write_text(html + "\n", encoding="utf-8")
        print(f"  wrote tools/figures/smartcity-{name}.html ({len(html) / 1024:.0f} KB)")
    card(shapes, near, ratio["all"], ROOT / "assets/img/smartcity-card.png")
    print("  wrote assets/img/smartcity-card.png")
    for src, dst in (("web/map.js", "assets/js/smartcity-map.js"), ("web/map.css", "assets/css/smartcity-map.css"),
                     ("results/new_york_city/map_data.json", "assets/data/smartcity-map.json")):
        shutil.copyfile(REPO / src, ROOT / dst)
        print(f"  copied {dst}")
    verify(found, share, moved, (ROOT / "tools/bodies/smart-city.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()

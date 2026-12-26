"""Draw the smart-city figures from the project's own results.

    python tools/make_smartcity_figures.py [path/to/smart-city-traffic-analysis]
    python tools/build_pages.py

Writes, all of it from the repository's tables, nothing typed by hand:

    tools/figures/smartcity-panel.html      four questions, each answered with all trips and with yellow taxis only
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


def turkish(en):
    """1,234.5 -> 1.234,5"""
    return en.replace(",", "_").replace(".", ",").replace("_", ".")


def number(x, digits):
    """1234.5 in both notations."""
    en = f"{x:,.{digits}f}"
    return two(en, turkish(en))


def percent(x, digits):
    en = f"{x:.{digits}f}"
    return two(f"{en}%", f"%{turkish(en)}")


# ------------------------------------------------------------------ panel
# Inside a group the boroughs always come in this order, so the colours that touch are ones
# everybody can tell apart. Checked with the same palette checker, on #131317.
IN_A_GROUP = ["Brooklyn", "Queens", "Bronx", "Manhattan", "Staten Island"]
LISTED, CLOSED, ROWS = 10, 5, 12


def answers(by_hour, cfg, found, min_trips):
    """What the four charts need, from one table. The numbers findings.json also has must come out the same."""
    G = core.build_graph(core.od_table(by_hour, cfg.pseudo_zones), min_trips)
    score, flow = core.pagerank(G), core.total_flow(G)
    trips = {n: G.in_degree(n, "weight") + G.out_degree(n, "weight") for n in G}
    first, second = (sorted(s, key=lambda n: (-s[n], n)) for s in (score, trips))
    lost = {"rank": [core.flow_lost(G, first[:k]) for k in range(CLOSED + 1)],
            "busy": [core.flow_lost(G, second[:k]) for k in range(CLOSED + 1)],
            "random": [0.0] + [float(core.random_flow_lost(G, k).mean()) for k in range(1, CLOSED + 1)]}
    groups = [sorted(c, key=lambda n: (IN_A_GROUP.index(cfg.districts[n]) if cfg.districts[n] in IN_A_GROUP else 9, -trips[n])) for c in core.communities(G)]
    leads = [collections.Counter(cfg.districts[n] for n in c).most_common(1)[0] for c in groups]
    out = {"score": score, "share": {n: 100 * trips[n] / flow for n in G}, "by_score": first, "by_trips": second,
           "lost": lost, "groups": groups, "at_home": 100 * sum(n for _, n in leads) / len(G),
           "spearman": found["critical"]["spearman_with_trips"], "rows": found["rows"]["raw"],
           "stay": 100 * sum(w for u, v, w in G.edges(data="weight") if cfg.districts[u] == cfg.districts[v] == "Staten Island")
           / max(1, sum(w for u, _, w in G.edges(data="weight") if cfg.districts[u] == "Staten Island"))}
    assert [cfg.get_zone_name(z) for z in first[:LISTED]] == [r["name"] for r in found["critical"]["top"]]
    assert [round(lost[k][-1], 1) for k in ("rank", "busy", "random")] == [found["critical"]["lost_pct"][k] for k in ("pagerank_top5", "busiest5", "random5_mean")]
    assert [len(c) for c in groups] == found["communities"]["sizes"]
    assert round(out["at_home"], 1) == found["communities"]["districts"]["in_main_district_pct"]
    return out


def either(a, b, tag="span", more=""):
    """The answer with every trip and the one with yellow taxis only. The switch shows one of the two."""
    return f'<{tag}{more} data-of="all">{a}</{tag}><{tag}{more} data-of="yellow">{b}</{tag}>'


def panel(every, yellow, cfg):
    """Both answers are on the page. Where the same mark is in both, it carries two positions
    (--x --y and --u --v), and the switch only changes which pair the style sheet reads."""
    zones = every["by_trips"]
    name, borough = cfg.get_zone_name, lambda z: cfg.districts[z]
    kind = lambda z: IN_A_GROUP.index(borough(z)) if borough(z) in IN_A_GROUP else 5
    left_out = [z for z in zones if z not in yellow["score"]]
    tile = lambda i, title, hero, note, chart: (f'<article class="sp-tile"><h3 id="sp-{i}">{title}</h3>\n<p class="sp-hero">{hero}</p>\n'
                                                f'<p class="sp-note">{note}</p>\n{chart}</article>')

    # 1. the ten zones with the highest score
    lists = [every["by_score"][:LISTED], yellow["by_score"][:LISTED]]
    widest = max(s["score"][s["by_score"][0]] for s in (every, yellow))
    rows = []
    for z in lists[0] + [z for z in lists[1] if z not in lists[0]]:
        a, b = (t.index(z) if z in t else LISTED for t in lists)
        gone = " ".join(c for c, at in (("no-all", a), ("no-yellow", b)) if at == LISTED)
        p, q = (100 * s["score"][z] for s in (every, yellow))
        rows.append(f'<li class="{gone}" data-z="{zones.index(z)}" style="--c:{BOROUGH[borough(z)]};--y:{a};--v:{b};--x:{p / widest:.1f}%;--u:{q / widest:.1f}%">'
                    f'<span>{name(z)}</span><i></i><b>{either(percent(p, 2), percent(q, 2))}</b></li>'.replace(' class=""', ""))
    ranked = (f'<div class="sp-rank" role="img" aria-labelledby="sp-1" tabindex="0"><ol>{"".join("<li></li>" for _ in range(LISTED))}</ol>\n'
              f'<ul>{"".join(rows)}</ul></div>')

    # 2. trips lost while five zones close
    top = 36
    points = lambda v: " ".join(f"{k},{top - x:.2f}" for k, x in enumerate(v))
    lines = "".join(f'<g class="sp-lines" data-line="{of}"><polygon points="0,{top} {points(s["lost"]["rank"])} {CLOSED},{top}"/><polyline class="busy" points="{points(s["lost"]["busy"])}"/>'
                    f'<polyline class="random" points="{points(s["lost"]["random"])}"/><polyline class="rank" points="{points(s["lost"]["rank"])}"/></g>'
                    for of, s in (("all", every), ("yellow", yellow)))
    dots = "".join(f'<i style="--x:{100 * k / CLOSED:.0f};--y:{100 * a / top:.2f};--v:{100 * b / top:.2f}"></i>'
                   for k, (a, b) in enumerate(zip(every["lost"]["rank"], yellow["lost"]["rank"])) if k)
    grid = "".join(f'<line x1="0" x2="{CLOSED}" y1="{top - y}" y2="{top - y}"/>' for y in range(0, top, 10))
    ys = "".join(f'<span class="sp-y" style="bottom:{100 * y / top:.1f}%">{percent(y, 0)}</span>' for y in range(0, top, 10))
    xs = "".join(f'<span class="sp-x" style="left:{100 * k / CLOSED:.0f}%">{k}</span>' for k in range(CLOSED + 1))
    last = lambda k: either(*(percent(s["lost"][k][-1], 1) for s in (every, yellow)))
    steeper = yellow["lost"]["rank"][-1] / every["lost"]["rank"][-1]
    loss = (f'<div class="sp-plot sp-loss" role="img" aria-labelledby="sp-2" tabindex="0" style="--grow:{steeper:.3f}">{ys}{xs}'
            f'<svg aria-hidden="true" preserveAspectRatio="none" viewBox="0 0 {CLOSED} {top}"><defs><linearGradient id="sp-fade" x1="0" x2="0" y1="0" y2="1">'
            f'<stop offset="0" stop-color="{INK}" stop-opacity=".2"/><stop offset="1" stop-color="{INK}" stop-opacity="0"/></linearGradient></defs>'
            f'<g class="sc-grid">{grid}</g>{lines}</svg>{dots}</div>\n'
            f'<p class="sp-axis">{two("zones closed", "kapanan bölge")}</p>\n'
            f'<ul class="sp-read"><li class="rank">{two("PageRank&rsquo;s first five", "PageRank&rsquo;in ilk beşi")}<b>{last("rank")}</b></li>'
            f'<li class="busy">{two("the five busiest", "en yoğun beş")}<b>{last("busy")}</b></li>'
            f'<li class="random">{two("five at random", "rastgele beş")}<b>{last("random")}</b></li></ul>')

    # 3. the place of every zone in the two lists
    place = {id(s): ({z: i for i, z in enumerate(s["by_trips"])}, {z: i for i, z in enumerate(s["by_score"])}, len(s["score"]) - 1) for s in (every, yellow)}
    marks = []
    for z in zones:
        x, y, n = place[id(every)]
        style = f"--x:{100 - 100 * x[z] / n:.1f};--y:{100 - 100 * y[z] / n:.1f}"
        u, v, m = place[id(yellow)]
        if z in u:
            style += f";--u:{100 - 100 * u[z] / m:.1f};--v:{100 - 100 * v[z] / m:.1f}"
        css = " ".join(c for c, on in (("island", borough(z) == "Staten Island"), ("no-yellow", z not in u)) if on)
        marks.append(f'<i class="{css}" style="{style}"></i>'.replace(' class=""', ""))
    island = [z for z in zones if borough(z) == "Staten Island"]
    x, y, n = place[id(every)]
    lead = min(island, key=y.get)
    cloud = (f'<div class="sp-plot sp-cloud" role="img" aria-labelledby="sp-3" tabindex="0">'
             f'<svg aria-hidden="true" preserveAspectRatio="none" viewBox="0 0 1 1"><line x1="0" x2="1" y1="1" y2="0"/></svg>'
             f'<span class="sp-up">{two("↑ higher PageRank", "↑ daha yüksek PageRank")}</span>'
             f'{"".join(marks)}<span class="sp-word" style="left:{104 - 100 * x[lead] / n:.0f}%;bottom:{100 - 100 * y[lead] / n:.0f}%">Staten Island</span></div>\n<p class="sp-axis">{two("more trips →", "daha çok yolculuk →")}</p>')

    # 4. the groups found in the trips, one square per zone
    cell, counts = {}, []
    for of, s in (("all", every), ("yellow", yellow)):
        column = 0
        for c in s["groups"] + ([left_out] if of == "yellow" else []):
            counts.append(f'<span data-of="{of}" style="--x:{column}">{len(c)}</span>')
            for i, z in enumerate(c):
                cell.setdefault(z, []).append((column + i // ROWS, i % ROWS))
            column += -(-len(c) // ROWS) + 1
        width = column - 1 if of == "all" else max(width, column - 1)
    squares = "".join(f'<i class="b{kind(z)}{" no-yellow" if z in left_out else ""}" style="--x:{cell[z][0][0]};--y:{cell[z][0][1]};--u:{cell[z][1][0]};--v:{cell[z][1][1]}"></i>' for z in zones)
    cells = f'<div class="sp-cells" role="img" aria-labelledby="sp-4" tabindex="0" style="--n:{width};--m:{ROWS}"><p>{"".join(counts)}</p><div>{squares}</div></div>'

    def option(value, s, en, tr, on=""):
        size = f'{s["rows"] / 1e6:.1f}'
        return (f'<label><input type="radio" name="sp-data" value="{value}"{on}/><b>{two(size + "M", turkish(size) + "M")}</b>'
                f'<span>{two(en, tr)}</span></label>')

    key = "".join(f'<span style="--c:{c}">{b}</span>' for b, c in BOROUGH.items())
    left = len([z for z in island if z in yellow["score"]])
    # The Turkish endings after these percentages are written for these numbers.
    assert [round(x) for x in (every["stay"], every["at_home"], yellow["at_home"])] == [92, 93, 54]
    data = json.dumps({"names": [name(z) for z in zones], "boroughs": [borough(z).replace("EWR", "Newark") for z in zones],
                       "score": [[round(100 * s["score"][z], 2) if z in s["score"] else None for z in zones] for s in (every, yellow)],
                       "lost": [{k: [round(x, 1) for x in v] for k, v in s["lost"].items()} for s in (every, yellow)],
                       "closed": [[[name(z) for z in s[k][:CLOSED]] for k in ("by_score", "by_trips")] for s in (every, yellow)]}, ensure_ascii=False, separators=(",", ":"))
    return "\n".join([
        '<div class="sp" data-show="all">', '<div class="sp-bar">',
        f'<fieldset class="sp-switch"><legend>{two("Trips in the data", "Verideki yolculuklar")}</legend>',
        option("all", every, "all trips", "bütün yolculuklar", " checked"),
        option("yellow", yellow, "yellow taxis only", "yalnız sarı taksi"), "</fieldset>",
        f'<p class="sp-key">{key}</p>', "</div>", '<div class="sp-tiles">',
        tile(1, two("Most critical zones", "En kritik bölgeler"), either(name(lists[0][0]), name(lists[1][0])),
             two("PageRank: how often you would be in the zone if you kept taking the next trip at random.",
                 "PageRank: hep rastgele bir sonraki yolculuğa binsen bu bölgede ne sıklıkta olurdun."), ranked),
        tile(2, two("Five zones close, one by one", "Beş bölge sırayla kapanıyor"), last("rank"),
             two("of the trips between zones are gone once PageRank&rsquo;s first five close. The five busiest cost slightly more.",
                 "PageRank&rsquo;in ilk beşi kapanınca bölgeler arası yolculukların kaybolan kısmı. En yoğun beş bölge biraz daha pahalı."), loss),
        tile(3, two("PageRank or a plain count", "PageRank mı, düz sayım mı"), either(*(number(s["spearman"], 2) for s in (every, yellow))),
             either(two(f"rank correlation of the two lists. On the line, a zone has the same place in both. Staten Island stands above it: {every['stay']:.0f}% of its trips stay on the island, so a random rider gets stuck there.",
                        f"iki listenin sıra korelasyonu. Çizgiye oturan bölge ikisinde de aynı sırada. Staten Island çizginin üstünde kalıyor: yolculuklarının %{every['stay']:.0f}&rsquo;si adada kalıyor, rastgele yolcu oraya takılıyor."),
                    two(f"rank correlation of the two lists. On the line, a zone has the same place in both. Yellow taxis leave {left} of the {len(island)} Staten Island zones, and the lists are nearly the same.",
                        f"iki listenin sıra korelasyonu. Çizgiye oturan bölge ikisinde de aynı sırada. Sarı taksiyle Staten Island&rsquo;ın {len(island)} bölgesinden {left} tanesi kalıyor ve listeler neredeyse aynı.")), cloud),
        tile(4, two("Communities in the trips", "Yolculuklardaki topluluklar"),
             either(*(two(f"{len(s['groups'])} groups", f"{len(s['groups'])} topluluk") for s in (every, yellow))),
             either(two(f"Each square is a zone in the colour of its real borough. {every['at_home']:.0f}% are in a group where their own borough leads.",
                        f"Her kare bir bölge, rengi gerçek ilçesi. %{every['at_home']:.0f}&rsquo;ü kendi ilçesinin çoğunlukta olduğu grupta."),
                    two(f"Each square is a zone in the colour of its real borough. {yellow['at_home']:.0f}% are in a group where their own borough leads. The {len(left_out)} hollow ones drop out, no route there has 365 yellow taxi trips a year.",
                        f"Her kare bir bölge, rengi gerçek ilçesi. %{yellow['at_home']:.0f}&rsquo;ü kendi ilçesinin çoğunlukta olduğu grupta. İçi boş {len(left_out)} bölge dışarıda kaldı, oradaki hiçbir rotada yılda 365 sarı taksi yolculuğu yok.")), cells),
        "</div>", tables(every, yellow, cfg), f'<script class="sp-data" type="application/json">{data}</script>', "</div>"])


def tables(every, yellow, cfg):
    """The same numbers to read instead of look at."""
    name = cfg.get_zone_name
    both = lambda span: f'<th colspan="{span}">{two("all trips", "bütün yolculuklar")}</th><th colspan="{span}">{two("yellow taxis only", "yalnız sarı taksi")}</th>'
    head = lambda span, cells: f'<thead><tr><th></th>{both(span)}</tr><tr>{cells}</tr></thead>'
    th = lambda *texts: "".join(f"<th>{two(*t) if t else ''}</th>" for t in texts)
    pair = (("zone", "bölge"), ("PageRank", "PageRank"), ("share of trips", "yolculuk payı"))
    ranked = "".join(f"<tr><td>{i + 1}</td>" + "".join(f'<td>{name(z)}</td><td>{percent(100 * s["score"][z], 2)}</td><td>{percent(s["share"][z], 2)}</td>'
                                                       for s in (every, yellow) for z in [s["by_score"][i]]) + "</tr>" for i in range(LISTED))
    lost = "".join(f"<tr><td>{k}</td>" + "".join(f'<td>{percent(s["lost"][m][k], 1)}</td>' for s in (every, yellow) for m in ("rank", "busy", "random")) + "</tr>"
                   for k in range(1, CLOSED + 1))
    ways = (("PageRank", "PageRank"), ("busiest", "en yoğun"), ("random", "rastgele"))
    made_of = lambda c: ", ".join(f"{n} {b.replace('EWR', 'Newark')}" for b, n in collections.Counter(cfg.districts[z] for z in c).most_common())
    grouped = "".join(f"<tr><td>{i + 1}</td>" + "".join(f'<td>{made_of(s["groups"][i]) if i < len(s["groups"]) else ""}</td>' for s in (every, yellow)) + "</tr>"
                      for i in range(max(len(s["groups"]) for s in (every, yellow))))
    table = lambda title, top, body, css="": f'<table{css}><caption>{title}</caption>{top}<tbody>{body}</tbody></table>'
    return "\n".join([
        f'<details class="sp-tables"><summary>{two("The same numbers as tables", "Aynı sayılar tablo olarak")}</summary>', "<div>",
        table(two("The ten highest PageRanks. The share is the part of the trips between zones that start or end there.",
                  "En yüksek on PageRank. Pay, bölgeler arası yolculukların ne kadarının orada başladığı ya da bittiği."),
              head(3, th(None, *pair, *pair)), ranked),
        table(two("Trips between zones that are lost", "Bölgeler arası yolculuklardan kaybolan"),
              head(3, th(("closed", "kapanan"), *ways, *ways)), lost, ' class="sp-figures"'),
        table(two("Zones in each group, by real borough", "Her gruptaki bölgeler, gerçek ilçesine göre"), head(1, ""), grouped).replace("<tr></tr>", ""),
        "</div></details>"])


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
    every, only = answers(by_hour, cfg, found["whole"], found["min_trips"]), answers(yellow, cfg, found["part"], found["min_trips"])

    FIGURES.mkdir(exist_ok=True)
    maps, moved = boroughs(G, cfg, shapes)
    for name, html in (("panel", panel(every, only, cfg)), ("closure", closure(found["whole"], ratio["yellow"])), ("boroughs", maps), ("hours", hours(share, cfg))):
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

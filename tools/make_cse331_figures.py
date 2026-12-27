"""Draw the cse331 figures from the numbers in that repository.

    python tools/make_cse331_figures.py [path/to/cse331-computer-organization]
    python tools/build_pages.py

Reads proofs/noticed.json and proofs/noticed_first_version.json (written by
proofs/mistakes.py) and fpga/results.json (written by fpga/measure.py). Writes

    tools/figures/cse331-mistakes.html    who noticed which planted mistake
    tools/figures/cse331-fpga.html        size and clock of each design

Then it checks that the numbers in the text of the pages are still the numbers
in those files, and stops if not. The card is drawn by make_cse331_card.py.
"""

import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT.parent / "cse331-computer-organization").resolve()
FIGURES = ROOT / "tools" / "figures"

DESIGNS = [("datapath", "datapath", "datapath"), ("processor", "processor", "işlemci"),
           ("multiplier", "multiplier", "çarpan")]
FPGA = [
    ("adder", "32-bit adder, 32 full adders", "32 bit toplayıcı, 32 tam toplayıcı"),
    ("adder+", "the same as <code>a + b</code>", "aynısı, <code>a + b</code> olarak"),
    ("datapath", "datapath made of gates", "kapılardan datapath"),
    ("core", "processor without memories", "belleksiz işlemci"),
    ("processor", "processor with 1 KB program, 4 KB data", "işlemci, 1 KB program ve 4 KB veriyle"),
    ("multiplier", "multiplier, 35 cycles per product", "çarpan, çarpım başına 35 çevrim"),
    ("multiplier*", "<code>a * b</code> in one cycle, 4 DSP blocks", "tek çevrimde <code>a * b</code>, 4 DSP bloğu"),
]


def two(en, tr):
    return f'<span data-lang="en">{en}</span><span data-lang="tr">{tr}</span>'


def number(value, digits=0):
    en = f"{value:,.{digits}f}"
    return two(en, en.translate(str.maketrans(",.", ".,")))


def load(name):
    return json.loads((REPO / name).read_text(encoding="utf-8"))


def mistakes(today, first):
    """One row of cells per kind of check, one cell per planted mistake."""
    rows = [
        (("Tests of the first version", "İlk sürümün testleri"), [r["tests"] for r in first]),
        (("Tests of today", "Bugünkü testler"), [r["tests"] for r in today]),
        (("20 random programs, compared with MARS", "MARS'la karşılaştırılan 20 rastgele program"),
         [r["random"] for r in today]),
        (("Proofs", "Kanıtlar"), [r["proof"] for r in today]),
    ]
    legend = "".join(f'<li><i class="cs-{k}"></i>{two(*t)}</li>' for k, t in (
        ("yes", ("noticed", "fark etti")), ("no", ("missed", "kaçırdı"))))
    out = ['<div class="cs-mistakes">', f'<ul class="cs-legend">{legend}</ul>']
    for (en, tr), seen in rows:
        counted = [s for s in seen if s is not None]
        groups = []
        for design, d_en, d_tr in DESIGNS:
            mine = [(r["mistake"], s) for r, s in zip(today, seen) if r["design"] == design]
            cells = "".join("<i></i>" if s is None else
                            f'<i class="cs-{"yes" if s else "no"}" title="{html.escape(what)}"></i>' for what, s in mine)
            groups.append(f'<div style="flex:{len(mine)}">{cells}</div>')
        out.append(f'<div class="cs-row"><p><b>{two(en, tr)}</b><span>{sum(counted)} / {len(counted)}</span></p>'
                   f'<div class="cs-cells" aria-hidden="true">{"".join(groups)}</div></div>')
    names = "".join(f'<div style="flex:{sum(r["design"] == d for r in today)}">{two(en, tr)}</div>' for d, en, tr in DESIGNS)
    return "\n".join([*out, f'<div class="cs-cells cs-names" aria-hidden="true">{names}</div>', "</div>"])


def fpga(found):
    out = ['<table class="cs-fpga">', "<thead><tr>", f'<th>{two("design", "tasarım")}</th>',
           "<th>LUT</th>", f'<th class="cs-wide">{two("flip-flops", "flip-flop")}</th>', "<th>MHz</th>",
           f'<th class="cs-wide">{two("slowest to fastest", "en yavaş ile en hızlı")}</th>', "</tr></thead>", "<tbody>"]
    for key, en, tr in FPGA:
        d = found["designs"][key]
        out.append(f'<tr{" class=cs-ref" if key[-1] in "+*" else ""}><td>{two(en, tr)}</td><td>{number(d["LUT"])}</td>'
                   f'<td class="cs-wide">{number(d["FF"]) if d["FF"] else ""}</td><td>{number(d["MHz"], 1)}</td>'
                   f'<td class="cs-wide">{number(d["slowest"], 1)} {two("to", "ile")} {number(d["fastest"], 1)}</td></tr>')
    return "\n".join(out + ["</tbody>", "</table>"])


def check(today, first, found):
    """Every claim in the text, next to the value it must have."""
    n = len(today)
    old, new = sum(r["tests"] for r in first), sum(r["tests"] for r in today)
    random = [r["random"] for r in today if r["random"] is not None]
    d = found["designs"]
    larger = round(d["adder"]["LUT"] / d["adder+"]["LUT"], 1)
    slower = round(d["adder+"]["MHz"] / d["adder"]["MHz"], 1)
    product, dsp = 35e3 / d["multiplier"]["MHz"], 1e3 / d["multiplier*"]["MHz"]
    claims = {
        "cse331.html": [
            f"{n} of {n}", f"{n} hatanın {n}", f"{old} of the {n}", f"{new} of them", f"{sum(random)} of the {len(random)}",
            f"{larger} times larger", f"{slower} times slower", f"{product:.0f} ns", f"{dsp:.0f} ns",
            f"{d['processor']['load is slowest']} of {found['seeds']}", f"{d['processor']['MHz']:.0f} MHz",
        ],
        "projects.html": [f"{n} of {n}"],
        "cv.html": [f"all {n}"],
        "../cv/cv_content.py": [f"all {n}"],
    }
    wrong = [f"{name}: {claim}" for name, wanted in claims.items() for claim in wanted
             if claim not in (ROOT / "tools" / "bodies" / name).read_text(encoding="utf-8")]
    if wrong:
        sys.exit("not in the text any more:\n  " + "\n  ".join(wrong))


def main():
    today, first = load("proofs/noticed.json"), load("proofs/noticed_first_version.json")
    assert [r["mistake"] for r in today] == [r["mistake"] for r in first], "the two runs planted different mistakes"
    found = load("fpga/results.json")
    for name, text in (("cse331-mistakes", mistakes(today, first)), ("cse331-fpga", fpga(found))):
        (FIGURES / f"{name}.html").write_text(text + "\n", encoding="utf-8", newline="\n")
        print("->", name)
    check(today, first, found)


if __name__ == "__main__":
    main()

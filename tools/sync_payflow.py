"""Bring the PayFlow page up to date with the PayFlow repository.

    python tools/sync_payflow.py [path/to/payflow]
    python tools/build_pages.py

1. Copies the interpreter into assets/payflow/. The playground runs these files.
2. Runs every example of the playground, and the code shown on the page, through _runner.py.
3. Draws tools/figures/payflow-compare.html from the repository's results/compare.json.
4. Compares the numbers in the texts with the repository.

Stops at the first thing that is no longer true.
"""

import ast
import html
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT.parent / "payflow").resolve()
COPIES = ROOT / "assets" / "payflow"
BODIES = ROOT / "tools" / "bodies"
MODULES = ("money", "lexer", "parser", "ast_nodes", "type_checker", "interpreter")
REGIONS = ("US", "EU", "TR", "JP")

REASONS = {
    "arithmetic that the interpreter cannot do": ("arithmetic the interpreter cannot do", "yorumlayıcının yapamadığı hesap"),
    "a percent above 100": ("a percent above 100", "100'ün üstünde yüzde"),
    "a function ended without a result": ("a function that ended without a result", "sonuç vermeden biten fonksiyon"),
    "a plan without a price was shown": ("a plan without a price", "fiyatı olmayan plan"),
    "two currencies met": ("two currencies in one sum", "aynı işlemde iki para birimi"),
    "something was shown that is not a price or a trial": ("something else shown as a price", "fiyat diye başka bir şey gösterme"),
}


def copy():
    for name in MODULES:
        text = (REPO / "src" / f"{name}.py").read_text(encoding="utf-8")
        (COPIES / f"{name}.py").write_text(text, encoding="utf-8", newline="\n")
    print("copied:", ", ".join(MODULES))


def presets() -> dict:
    script = (ROOT / "assets/js/payflow-playground.js").read_text(encoding="utf-8")
    found = re.findall(r"^    (\w+): \[\n(.*?)\n    \]\.join\('\\n'\)", script, re.S | re.M)
    return {name: "\n".join(ast.literal_eval(f"[{lines}]")) for name, lines in found}


def try_examples(body):
    """An example ends in a type error if its name says so, and runs otherwise."""
    from _runner import run_source

    programs = presets()
    names = dict(re.findall(r'<option value="(\w+)">([^<]+)</option>', body))
    names = {value: text for value, text in names.items() if value not in REGIONS}
    assert set(names) == set(programs), (set(names), set(programs))
    for value, name in names.items():
        for region in REGIONS:
            result = json.loads(run_source(programs[value], region))
            expected = "type" if name.startswith("type error") else "done"
            assert result["phase"] == expected, (name, region, result["phase"], result["error"])
        print(f"  {name}: {(result['error'] or result['output']).strip()}")

    written, said = (re.sub(r"<[^>]+>", "", html.unescape(re.sub(r"</?span[^>]*>", "", block)))
                     for block in re.findall(r"<pre[^>]*><code>(.*?)</code></pre>",
                                             body[body.index("THE PROMISE"):body.index("PLAYGROUND")], re.S))
    functions = written[:written.index("...")]
    signatures = json.loads(run_source(functions))["signatures"].splitlines()
    assert signatures == [line for line in said.splitlines() if line.startswith("fn ")], signatures
    error = json.loads(run_source(programs["leak"]))["error"].split(": ", 1)[1]
    assert error in " ".join(said.split()), error


def table(report) -> str:
    old, new = report["course"], report["v2"]
    rows = [("accepted by the type checker", "tip denetleyicisinin kabul ettiği", old["accepted"], new["accepted"], ""),
            ("of those, went wrong while running", "bunlardan çalışırken yanlış giden",
             old["accepted_and_went_wrong"], new["accepted_and_went_wrong"], "text-on-surface")]
    rows += [(*REASONS[reason], count, new["reasons"].get(reason, 0), None) for reason, count in old["reasons"].items()]
    out = []
    for en, tr, a, b, tone in rows:
        number = lambda n: f'<span data-lang="en">{n:,}</span><span data-lang="tr">{f"{n:,}".replace(",", ".")}</span>'   # noqa: E731
        size = "p-space-sm" if tone is not None else "px-space-sm py-1 pl-space-lg text-outline"
        wrong, right = ("text-error", "text-tertiary-fixed-dim") if tone else ("", "")
        out.append(f'<tr{"" if tone is None else TOP}><td class="{size} {tone or ""}"><span data-lang="en">{en}</span>'
                   f'<span data-lang="tr">{tr}</span></td>'
                   f'<td class="{size} text-right tabular-nums {wrong}">{number(a)}</td>'
                   f'<td class="{size} text-right tabular-nums {right}">{number(b)}</td></tr>')
    return "\n".join(out)


TOP = ' style="border-top: 1px solid rgba(255,255,255,0.06);"'


def check(report):
    """Every number the site gives for PayFlow, next to the file it is written in."""
    import interpreter

    count = ("import unittest, sys; sys.path.insert(0, 'tests'); import test_operators as o;"
             "print(unittest.TestLoader().discover('tests').countTestCases(), len(o.VALUES) ** 2 * len(o.BINARY))")
    tests, combinations = subprocess.run([sys.executable, "-X", "utf8", "-c", count], cwd=REPO, check=True,
                                         capture_output=True, text=True).stdout.split()
    accepted, programs, tried = f"{report['v2']['accepted']:,}", f"{report['programs']:,}", f"{int(combinations):,}"
    turkish = lambda n: n.replace(",", ".")                                                           # noqa: E731
    let_through = f"{report['course']['accepted_and_went_wrong']:,}"
    assert report["v2"]["accepted_and_went_wrong"] == 0
    assert len(interpreter.FAULTS) == 6 and interpreter.MAX_CALLS == 1000
    assert len(list((REPO / "examples").glob("*.pf"))) == 7
    assert len(list((REPO / "examples/errors").glob("*.pf"))) == 8
    claims = {
        BODIES / "payflow.html": [f"0 / {accepted}", f">{tests}<", f"{tried} combinations", f"{turkish(tried)} birleşim",
                                  f"{programs} random programs", f"{turkish(programs)} rastgele program"],
        BODIES / "projects.html": [f"{accepted} accepted", f"{turkish(accepted)} program"],
        BODIES / "cv.html": [f"{tests} tests", f"{tests} test,", f"{programs} random", f"{turkish(programs)} rastgele"],
        ROOT / "tools/cv/cv_content.py": [f"{tests} tests", f"{programs} random", f"let {let_through} through"],
        BODIES / "method.html": [f"{let_through} / {report['course']['accepted']:,}", f"0 / {accepted}"],
        BODIES / "contact.script.js": [f"0 of {accepted} accepted", f"{turkish(accepted)} rastgele programdan yanlış giden 0"],
    }
    wrong = [f"{path.name}: {claim}" for path, said in claims.items() for claim in said
             if claim not in re.sub(r'\s*"\s*\n\s*"', "", path.read_text(encoding="utf-8"))]
    if wrong:
        raise SystemExit("Not in the text, or no longer true:\n  " + "\n  ".join(wrong))
    print(f"the texts agree with the repository ({tests} tests)")


if __name__ == "__main__":
    copy()
    sys.path.insert(0, str(COPIES))
    try_examples((BODIES / "payflow.html").read_text(encoding="utf-8"))
    report = json.loads((REPO / "results/compare.json").read_text(encoding="utf-8"))
    figure = ROOT / "tools/figures/payflow-compare.html"
    figure.write_text(table(report) + "\n", encoding="utf-8", newline="\n")
    print("->", figure)
    check(report)

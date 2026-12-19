"""The technical skills, in one place.

The front page, the CV page, the terminal and both PDFs all list them. They used
to be five hand-kept lists that had drifted apart, and all five named frameworks
that no project uses. Edit here and rebuild:

    python tools/build_pages.py
    python tools/cv/build_cv.py

The rule for this list: an entry needs real use behind it, normally a project or
a course repository, and `WHERE` says which one. An entry without a line in WHERE stops the build.
"""

# key, Turkish key for the terminal, icon, colour token, border colour, entries
GROUPS = [
    ("Languages", "diller", "code", "primary", "0,245,255",
     ["Python", "C#", "JavaScript", "TypeScript", "SQL", "C++", "C", "Java", "Verilog",
      "HTML/CSS"]),
    ("Frameworks", "framework", "layers", "secondary", "208,188,255",
     ["ASP.NET Core", "Entity Framework Core", "Node.js", "Express", "React",
      "React Native (Expo)", "Flutter"]),
    ("AI & Data", "yapay zekâ", "neurology", "primary-fixed-dim", "0,245,255",
     ["PyTorch", "PyTorch Geometric", "Transformers", "LoRA", "YOLO", "OpenCV", "RAG", "MCP",
      "scikit-learn", "NumPy", "Pandas", "NetworkX", "ONNX", "TensorRT",
      "OpenVINO"]),
    ("Databases & Tools", "araçlar", "build", "tertiary-fixed-dim", "105,246,185",
     ["SQL Server", "PostgreSQL", "SQLite", "Git", "GitHub Actions", "Docker", "Linux", "nginx",
      "Azure App Service", "Firebase", "Jira"]),
    ("Core Concepts", "kavramlar", "psychology", "on-surface-variant", "255,255,255",
     ["Object-Oriented Programming", "Data Structures", "Clean Architecture", "Multi-Tenancy",
      "REST APIs", "Machine Learning", "Deep Learning", "Computer Vision"]),
]

# Left off the one-page CV, where every group has to fit on one line.
NOT_ON_ONE_PAGE = {"TensorRT", "OpenVINO", "ONNX", "NetworkX", "PyTorch Geometric", "nginx"}
GROUPS_ON_ONE_PAGE = ("Languages", "Frameworks", "AI & Data", "Databases & Tools")

WHERE = {
    "Python": "most projects", "C#": "Shorties", "JavaScript": "respos, Shorties",
    "TypeScript": "respos mobile", "SQL": "respos, Shorties", "C++": "plakatanima decoder",
    "C": "CSE 102 and 108, Besleme Kahramanları", "Java": "CSE 222 and 241",
    "Verilog": "cse331", "HTML/CSS": "this site, respos",
    "ASP.NET Core": "Shorties", "Entity Framework Core": "Shorties", "Node.js": "respos",
    "Express": "respos", "React": "respos, Jarvis", "React Native (Expo)": "Shorties, respos",
    "Flutter": "Mobile Fitness Tracker (team)",
    "PyTorch": "plakatanima, ada-llm-gnn", "PyTorch Geometric": "ada-llm-gnn",
    "Transformers": "ada-llm-gnn, otonomarac", "LoRA": "ada-llm-gnn",
    "YOLO": "otonomarac, trafikisaret, plakatanima, gozcu", "OpenCV": "floorplan-parser, otonomarac",
    "RAG": "mevzuat-rag, dosya-arama", "MCP": "dosya-arama, cad-guidance-plugin",
    "scikit-learn": "ada-llm-gnn, smart-city", "NumPy": "most Python projects",
    "Pandas": "smart-city", "NetworkX": "smart-city, floorplan-parser",
    "ONNX": "plakatanima", "TensorRT": "plakatanima",
    "OpenVINO": "gozcu",
    "SQL Server": "Shorties", "PostgreSQL": "respos", "SQLite": "dosya-arama",
    "Git": "all", "GitHub Actions": "Shorties, respos, ada-llm-gnn",
    "Docker": "Jarvis, ada-llm-gnn and mevzuat-rag demos", "Linux": "respos server",
    "nginx": "respos server", "Azure App Service": "Shorties backend",
    "Firebase": "Shorties analytics and crash reports",
    "Jira": "a team project run in sprints, no longer online",
    "Object-Oriented Programming": "CSE 241", "Data Structures": "CSE 222",
    "Clean Architecture": "Shorties", "Multi-Tenancy": "respos",
    "REST APIs": "Shorties, respos", "Machine Learning": "AI projects",
    "Deep Learning": "AI projects", "Computer Vision": "otonomarac, plakatanima",
}

# The terminal speaks Turkish too. Product names stay as they are.
TURKISH = {
    "Object-Oriented Programming": "Nesne Yönelimli Programlama",
    "Data Structures": "Veri Yapıları", "REST APIs": "REST API",
    "Machine Learning": "Makine Öğrenmesi", "Deep Learning": "Derin Öğrenme",
    "Computer Vision": "Bilgisayarlı Görü",
}

_missing = [i for g in GROUPS for i in g[5] if i not in WHERE]
if _missing:
    raise SystemExit(f"skills.py: no project named for {_missing}")


def _esc(s):
    return s.replace("&", "&amp;")


def _chips(items, rgb, surface):
    out = []
    for n, item in enumerate(items):
        border = f"rgba({rgb},0.2)" if n < 4 else "rgba(255,255,255,0.1)"
        out.append(f'<span class="px-3 py-1.5 rounded {surface} font-label-code-md '
                   f'text-label-code-md text-on-surface" style="border: 1px solid {border};">'
                   f'{_esc(item)}</span>')
    return "\n".join(out)


def cards():
    """The two-column cards on the front page. A fifth card takes the full width."""
    out = []
    for n, (key, _, icon, colour, rgb, items) in enumerate(GROUPS):
        wide = " md:col-span-2" if n == len(GROUPS) - 1 and len(GROUPS) % 2 else ""
        out.append(f'''<div class="p-space-xl rounded-xl bg-surface-container-low/50 flex flex-col gap-space-md reveal{wide}" style="border: 1px solid rgba(255,255,255,0.08);">
<div class="flex items-center gap-space-xs">
<span class="material-symbols-outlined text-{colour} text-[20px]">{icon}</span>
<span class="font-label-code-sm text-label-code-sm text-{colour} uppercase tracking-widest">{_esc(key)}</span>
</div>
<div class="flex flex-wrap gap-space-xs">
{_chips(items, rgb, "bg-surface-container-lowest")}
</div>
</div>''')
    return "\n\n".join(out)


def rows():
    """The label and chips rows on the CV page."""
    out = []
    for n, (key, _, _icon, _colour, rgb, items) in enumerate(GROUPS):
        rule = ' pt-space-md" style="border-top: 1px solid rgba(255,255,255,0.06);"' if n else '"'
        out.append(f'''<div class="flex flex-col sm:flex-row gap-space-md{rule}>
<span class="font-label-code-sm text-label-code-sm text-outline uppercase tracking-widest sm:w-48 shrink-0 pt-space-2xs">{_esc(key)}</span>
<div class="flex flex-wrap gap-space-xs">
{_chips(items, rgb, "bg-surface-container-low")}
</div>
</div>''')
    return "\n\n".join(out)


def terminal(lang, pad=13, width=72):
    """Lines of a JS string array for the terminal's `stack` command."""
    lines = []
    for key, key_tr, *_rest, items in GROUPS:
        head = (key if lang == "en" else key_tr).lower()
        if len(head) >= pad:                       # "databases & tools"
            head = head.split(" ")[-1]
        if lang == "tr":
            items = [TURKISH.get(i, i) for i in items]
        line = head.ljust(pad)
        for n, item in enumerate(items):
            piece = item if n == 0 else " · " + item
            if len(line) + len(piece) > width:
                lines.append(line)
                line, piece = " " * pad, item
            line += piece
        lines.append(line)
    assert not any("'" in line for line in lines)
    return ",\n".join(f"        '{line}'" for line in lines)


def for_pdf(short=False):
    """(key, comma separated entries) pairs."""
    out = []
    for key, *_rest, items in GROUPS:
        if short and key not in GROUPS_ON_ONE_PAGE:
            continue
        out.append((key, ", ".join(i for i in items if not (short and i in NOT_ON_ONE_PAGE))))
    return out

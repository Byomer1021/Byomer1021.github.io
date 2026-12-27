# omercanatli.com

Personal portfolio of Ömer Can Atlı — Computer Engineering at Gebze Technical
University. Backend, AI, web and mobile.

Kişisel portfolyo sitesi. Türkçe için sağ üstteki **TR** anahtarına bas.

## What is here

| URL | Contents |
|---|---|
| `/` | About: profile, education, languages, technical skills, work experience |
| `/projects/` | Card grid: nine open-source projects, the graduation project, two projects in development, three products and three hobby projects |
| `/projects/<name>/` | One page per project: figures, measurements, docs and links |
| `/method/` | Four working rules and the table of measurements that changed a decision |
| `/cv/` | Full CV, downloadable as PDF |
| `/contact/` | Contact details behind a small interactive shell |

## Running it

Serve the folder — the URLs are directory-based, so opening the files directly
will not resolve the links:

```bash
python -m http.server 4173
```

## Editing it

Pages are assembled from one shared shell so the header, footer and meta block
cannot drift apart across eleven pages. Edit the body in `tools/bodies/<name>.html`,
then regenerate:

```bash
python tools/build_pages.py
```

The generated HTML is committed and GitHub Pages serves it directly, so nothing
runs on the server and the build is only needed when editing.

Tailwind comes from a CDN and the design tokens live in `assets/js/tw-config.js`.
Both languages sit in the markup as `[data-lang]` elements and CSS hides the
inactive one, so the page is readable before any script runs.

## The smart-city map

`/projects/smart-city/` carries an interactive Leaflet map. Click a taxi zone to
close it, and the map shows what the zones that touch it would then carry. The
script, its stylesheet and `assets/data/smartcity-map.json` are copies of the files
in [the project's repo](https://github.com/Byomer1021/smart-city-traffic-analysis),
so the site and the repo run the same code. The three charts on the page and the
card picture are drawn from the project's results as well. Refresh all of it after
the project changes:

```bash
python tools/make_smartcity_figures.py ../smart-city-traffic-analysis
python tools/build_pages.py
```

The first script also compares the main numbers in `tools/bodies/smart-city.html`
with the project's `findings.json`, and stops if one of them no longer holds. Its
output lands in `tools/figures/`. A body pulls a file from there with
`<!-- FIGURE:name -->`.

Tiles come from Esri's Dark Gray Canvas, which needs no API key. CARTO's dark
basemap now watermarks every tile with "API KEY REQUIRED" and OpenStreetMap's
own servers block generic clients, so neither is usable here.

## Figures drawn from the projects' own results

Four more pages work like the smart-city one. Each script reads the result tables
in the project's repository, writes its figures to `tools/figures/`, compares the
numbers in the page's text with the results, and stops if one of them no longer
holds:

```bash
python tools/make_otonomarac_figures.py ../otonomarac
python tools/make_ada_figures.py ../ada-llm-gnn
python tools/make_trafikisaret_figures.py ../trafikisaret
python tools/make_plakatanima_figures.py ../plakatanima
python tools/build_pages.py
```

Each script says at the top what it needs. The sheet of traffic signs is cut from the
original frames, which are not public. Without the frames the script leaves the sheet
as it is.

## The hobby projects

`/projects/meydan/`, `/projects/kart/` and `/projects/jarvis/` are the three
hobby projects. Their repositories are private, so the pages carry figures
and no source links.

`/play/kart-firtinasi/` is the kart racer itself: one built HTML file copied
from the game's `dist/` folder. It is served as it is and does not go through
the page shell. Re-copy after rebuilding the game:

```bash
cp ../kart-firtinasi/dist/index.html play/kart-firtinasi/index.html
```

The dashboard picture on the Jarvis page is the real dashboard running on
invented data. The real one shows a calendar and open tasks and must never be
screenshotted for this site.

## dosya-arama

`/projects/dosya-arama/` describes a private tool built for a lawyer. The page and
its figure use fictional case files and public law text only. Nothing from a real
case, and nothing that identifies the lawyer, may ever go on this site. The figure:

```bash
python tools/make_dosya_arama_card.py
```

When it has a real user, move the card to Products and fix the counts in the text.

## gözcü

`/projects/gozcu/` is an offline Turkish image assistant, still in development. Its
repository is private for now. The figure reruns the detector on one HIT-UAV frame
and stops if the numbers on the page no longer hold:

```bash
python tools/make_gozcu_card.py
```

HIT-UAV is CC BY 4.0, so its frames may be shown with credit. Frames from VisDrone,
LLVIP or FLIR may not be put on this site. All numbers on the page are validation
numbers. Replace them when the locked test split has been opened.

## The PayFlow playground

`/projects/payflow/` runs a real programming language in the visitor's browser.
`assets/payflow/` holds the six modules copied verbatim from
[the payflow repo](https://github.com/Byomer1021/payflow), plus `_runner.py`,
which is the only file written for this site. Pyodide loads them into a
browser filesystem and the page calls `run_source()` across that boundary as
JSON.

The copy is deliberate. Fetching the modules from raw.githubusercontent.com
would mean the playground silently changes whenever that repo does, including
in ways that break it. When the language changes:

```bash
python tools/sync_payflow.py ../payflow
python tools/build_pages.py
```

This copies the modules, runs every example of the playground, draws the page's
figure and compares its numbers with the repository.

Pyodide is ~10 MB and is fetched only when the visitor presses RUN, so the page
costs one script tag until then.

The card figure is generated, not screenshotted:

```bash
python tools/make_payflow_card.py
```

It runs the program it depicts through the interpreter first and refuses to
render if the answer is no longer 8.91 USD, so the figure cannot go stale
without the build failing.

## The CV

`tools/cv/cv_content.py` holds the CV once; `python tools/cv/build_cv.py`
renders it to HTML and prints two PDFs with headless Chrome:

| File | Pages | For |
|---|---|---|
| `assets/cv/omer-can-atli-cv.pdf` | 3 | the full record |
| `assets/cv/omer-can-atli-cv-1page.pdf` | 1 | applications that ask for one page |

Single column on purpose — applicant tracking systems parse multi-column CVs
badly, and print-to-pdf keeps the text selectable so they can read it at all.

## Deployment

GitHub Pages, custom domain in `CNAME`.

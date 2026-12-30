"""The CV, in one place.

Both the three-page and the one-page PDF are rendered from this, so a fact fixed
here is fixed in both. `short` is the compressed line used on the one-pager;
where it is absent the full text is reused.

Every number here is measured and appears in the repository it belongs to.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import skills  # noqa: E402

CONTACT = {
    "name": "Ömer Can Atlı",
    "title": "Computer Engineer  |  Software Developer  |  AI & Backend",
    "site": "omercanatli.com",
    "email": "atli.omercan_2001@hotmail.com",
    "phone": "+90 536 426 1897",
    "location": "Maltepe, İstanbul, Türkiye",
    "github": "github.com/Byomer1021",
    "linkedin": "linkedin.com/in/ömer-can-atlı",
    "linkedin_url": "https://www.linkedin.com/in/%C3%B6mer-can-atli-8a9b491b5/",
}

SUMMARY = (
    "Final-year Computer Engineering student at Gebze Technical University with a deep "
    "interest in backend systems and artificial intelligence. I build across the stack — "
    ".NET and Node.js backends, React and React Native clients, and applied "
    "computer-vision, language-model and graph pipelines in Python. Creator and lead developer of two "
    "shipped products, and nine open-source projects published with the measurements "
    "that say where each one breaks."
)

SUMMARY_SHORT = (
    "Final-year Computer Engineering student at Gebze Technical University. Backend and "
    "AI focused, building across the stack: .NET and Node.js backends, React and React "
    "Native clients, computer-vision, language-model and graph pipelines in Python. Creator and lead "
    "developer of two shipped products."
)

EXPERIENCE = [{
    "role": "Intern — Network Management Directorate",
    "org": "Türk Telekom, İstanbul",
    "dates": "July 2025 – August 2025",
    "bullets": [
        "Rotational internship across the Transmission, MPLS-IP, DSL, Mobile Core, "
        "Central Office and TTVPN units.",
        "Hands-on with xDSL/FTTH access technologies, MPLS, BNG, traffic monitoring "
        "and fault analysis on a national backbone network.",
    ],
    "short": [
        "Rotational internship across Transmission, MPLS-IP, DSL, Mobile Core, Central "
        "Office and TTVPN; hands-on with xDSL/FTTH, MPLS, BNG, traffic monitoring and "
        "fault analysis.",
    ],
}]

PRODUCTS = [
    {
        "name": "Shorties",
        "role": "Creator & Lead Developer",
        "link": "shorties.tr",
        "url": "https://shorties.tr",
        "bullets": [
            "An exam-preparation ecosystem that turns a question bank into short vertical "
            "videos with AI: one shared architecture across three separate apps.",
            "Designed and built the .NET backend on a Clean Architecture split "
            "(API / Business / Core / DataAccess), the React Native (Expo) client and the "
            "Python video-generation engine, over MSSQL.",
            "YKS Shorties is live on the App Store and Google Play at version 2, with "
            "subscriptions through RevenueCat; KPSS and ALES are in development on the "
            "same stack.",
        ],
        "stack": "C# · .NET · Clean Architecture · REST API · MSSQL · React Native (Expo) · Python · RevenueCat",
        "short": [
            "Exam-prep ecosystem turning a question bank into AI-generated short videos; "
            "one .NET Clean Architecture backend, React Native client and Python video "
            "engine across three apps. YKS live on both stores at v2 with RevenueCat "
            "subscriptions; KPSS and ALES in development.",
        ],
    },
    {
        "name": "respos",
        "role": "Creator & Lead Developer",
        "link": "resposapp.com",
        "url": "https://resposapp.com",
        "bullets": [
            "A multi-tenant SaaS point-of-sale system for restaurants: one Node.js/Express "
            "backend serves many tenants, each with isolated data and self-service sign-up.",
            "Layered backend (routes → services → repositories) with JWT authentication and "
            "per-restaurant module access. Tests that try to cross from one restaurant into "
            "another have to pass before every deploy.",
            "Live table plan, kitchen display system, recipe-based stock tracking, shift "
            "and cash management, and discount authorisation with an audit log.",
        ],
        "stack": "Node.js · Express · React · React Native (Expo) · JWT · Multi-tenancy",
        "short": [
            "Multi-tenant SaaS POS for restaurants: one Node.js/Express backend serving "
            "many tenants with isolated data, React and Expo clients, JWT auth, live table "
            "plan, kitchen display and recipe-based stock.",
        ],
    },
]

# Not finished and the code is not public, so neither a product nor open source.
# Three-page PDF and website only: the one-page CV is full. When dosya-arama is in
# use, move it to PRODUCTS and say so in the summary. gözcü's numbers are from the
# validation split; replace them when the test run is done.
IN_DEVELOPMENT = [
    {
        "name": "dosya-arama",
        "role": "Creator & Lead Developer",
        "link": "omercanatli.com/projects/dosya-arama",
        "url": "https://omercanatli.com/projects/dosya-arama/",
        "bullets": [
            "Case-file search for a lawyer who works with ChatGPT. Documents are indexed on "
            "the lawyer's own computer and served as MCP tools, so ChatGPT receives only the "
            "closest passages, each with its page number.",
            "Hybrid search (multilingual-e5 and BM25) puts the evidence in the first six "
            "passages for 35 of 36 questions on a fictional test file. The call log exposed one "
            "question that used 107,899 tokens, and the fix cut it to 17,844 with the same "
            "correct answer.",
            "Local OCR for scans, SQL over Excel tables, strict separation between cases and a "
            "Windows installer. Tested on my own machine, not yet installed for the user.",
        ],
        "stack": "Python · MCP · multilingual-e5 · BM25 · SQLite · Tesseract",
    },
    {
        "name": "gözcü",
        "role": "Creator & Lead Developer",
        "link": "omercanatli.com/projects/gozcu",
        "url": "https://omercanatli.com/projects/gozcu/",
        "bullets": [
            "An assistant for computers with no network, answering Turkish questions about "
            "drone and thermal camera footage. A detector does the counting, never the "
            "language model.",
            "On thermal drone frames the ready-made detector scored 0.08 mAP50 and the "
            "fine-tuned one 0.88. Exact counts reach 75% on fixed thermal cameras.",
            "OpenVINO cut a thermal frame from 124 to 81 ms on the CPU with the same "
            "accuracy. All results are on validation data. The test questions are still to "
            "be written.",
        ],
        "stack": "Python · PyTorch · YOLO26 · OpenVINO · llama.cpp · Qwen3.5",
    },
]

# Team project, code closed, still running. Three-page PDF and website only. The
# numbers are from the second training round (a test set opened once) and from two
# measurements in late December: 760 new plans, and 285 questions opened after the
# code was frozen. The rule list answers those questions, not the model.
GRADUATION = [
    {
        "name": "cad-guidance-plugin",
        "role": "Team of four, in progress",
        "link": "omercanatli.com/projects/cad-guidance",
        "url": "https://omercanatli.com/projects/cad-guidance/",
        "bullets": [
            "A FreeCAD assistant for architecture students. A rule checker finds what breaks "
            "the course rubric and the housing rules, and a fine-tuned 2-billion-parameter "
            "model running offline explains each error and answers questions.",
            "My part: the core of the rule checker and the MCP server around it, the pipeline "
            "that anonymises five years of student drawings, the synthetic drawing generators, "
            "the second round of training and a local LLM judge (Gemma 4 26B) that scores the "
            "models. In its own exam the judge caught 113 of 114 planted errors.",
            "On 760 new generated plans the checker found 529 of 560 planted errors and raised "
            "no false warning on the 200 clean ones. On a test set opened once, all 350 "
            "explanations passed the automatic checks, up from 322 after the first round.",
            "I moved general questions in the chat from the model to the checker's rule list, "
            "which took right answers from 72 to 175 of 285 unseen questions. No real student "
            "has used it yet.",
        ],
        "stack": "Python · Shapely · MCP · FreeCAD · Qwen3.5-2B · LoRA · llama.cpp",
    },
]

OPEN_SOURCE = [
    {
        "name": "otonomarac",
        "url": "https://github.com/Byomer1021/otonomarac",
        "tagline": "Distance and time to collision from one dashcam",
        "bullets": [
            "Detection (YOLO), tracking (ByteTrack), drivable-area segmentation and a "
            "bird's-eye map from a calibrated camera. A car's distance comes from its box "
            "height, the seconds to collision from how fast the box grows.",
            "Checked against KITTI's laser on ten drives kept aside for the end (348 cars): "
            "6.8% median distance error, and 69% of the collision times within a fifth of "
            "the truth, up from 24% in the first version.",
        ],
        "stack": "Python · PyTorch · OpenCV · Gradio",
        "demo": "https://huggingface.co/spaces/byomer1021/otonomarac",
        "short": "Distance and time to collision from one dashcam. Checked against KITTI's "
                 "laser on ten unseen drives: 6.8% median distance error, 69% of the times "
                 "within a fifth of the truth. Live demo on Hugging Face Spaces.",
    },
    {
        "name": "trafikisaret",
        "url": "https://github.com/Byomer1021/trafikisaret",
        "tagline": "Turkish traffic-sign dataset and two-stage recogniser",
        "bullets": [
            "1018 signs in 788 dashcam frames by day, in rain and at night. Checking the first "
            "version with a model's help showed that a third of them had no label and that its "
            "boxes were loose.",
            "A detector that reads the full-size frame, and a second model that names 28 classes "
            "and throws out what is not a sign. On signs they have not seen: AP50 0.916, and "
            "91% of the names right.",
        ],
        "stack": "Python · YOLO · Dataset construction",
        "short": "1018 Turkish traffic signs by day, in rain and at night, and a detector plus "
                 "classifier trained on them. On signs it has not seen: AP50 0.916, 91% of the "
                 "names right.",
    },
    {
        "name": "smart-city-traffic-analysis",
        "url": "https://github.com/Byomer1021/smart-city-traffic-analysis",
        "tagline": "Every New York taxi, Uber and Lyft trip of 2023 as one graph",
        "bullets": [
            "271.6 million raw rows become one hour-level table. Pandas and Spark build it "
            "separately and a test keeps the two identical (177 s in Spark on one laptop).",
            "Of the big zones, only JFK and LaGuardia would more than double their neighbours' "
            "load if they closed. Communities found in the trips alone put 240 of 258 zones in "
            "their real borough.",
        ],
        "stack": "Pandas · PySpark · NetworkX",
        "short": "271.6M NYC taxi, Uber and Lyft trips as one graph, built with both Pandas and "
                 "Spark. Of the big zones, only the two airports would more than double their "
                 "neighbours' load if they closed.",
    },
    {
        "name": "plakatanima",
        "url": "https://github.com/Byomer1021/plakatanima",
        "tagline": "Turkish licence plate recognition, measured end to end",
        "bullets": [
            "Reads 155 of 272 plates with no help. Every plate was read by models that had "
            "not seen it, over eight rounds of training. With the corners marked by hand it "
            "is 184, so the corner model costs 29.",
            "Synthetic generator calibrated against 272 hand-labelled real plates, a CTC "
            "recogniser fine-tuned on them, and a constrained beam search over the Turkish "
            "plate grammar written in C++.",
            "Exported to ONNX and TensorRT FP16 on a rented T4: 24.7x on YOLO and 5.4x on "
            "the recogniser, with all 157 crops decoding to identical plates.",
        ],
        "stack": "Python · PyTorch · CTC · ONNX · TensorRT · C++",
        "short": "Turkish plate recognition, measured end to end: 155 of 272 plates read with no "
                 "help, each by models that had not seen it. Decoder in C++, TensorRT FP16 at "
                 "24.7x on a T4.",
    },
    {
        "name": "payflow",
        "url": "https://github.com/Byomer1021/payflow",
        "tagline": "A domain-specific programming language for subscription billing",
        "bullets": [
            "Hand-written lexer, recursive-descent parser, type checker and tree-walking "
            "interpreter in pure Python, without a parser generator or any dependency. 106 tests.",
            "The type checker works out the currency of every amount by unification, also "
            "through functions that never name one. Of 20,000 random programs, none that it "
            "accepted went wrong while running. The first version let 2,185 through.",
            "Runs live in the browser: the same modules loaded into Pyodide, so a visitor "
            "sees the errors of the real type checker.",
        ],
        "stack": "Python · Recursive descent · Type systems · Pyodide",
        "demo": "https://omercanatli.com/projects/payflow/",
        # No `short`, so this entry is left off the one-page CV. A fifth
        # open-source entry pushes the volunteer section onto a second page,
        # and a one-page CV that is two pages is not one of the two things
        # this file is for. Give it a `short` if something else comes off.
        "short": None,
    },
    {
        "name": "cse331-computer-organization",
        "url": "https://github.com/Byomer1021/cse331-computer-organization",
        "tagline": "A MIPS program in assembly, and the processor built to run it",
        "bullets": [
            "Single-cycle MIPS32 processor in Verilog with 43 instructions. It runs the "
            "text analyzer from the assembly assignment unchanged, and 300 random programs "
            "end the same way as on the simulator MARS.",
            "Formal proofs with Yosys, ABC and Bitwuzla that the processor, a datapath made "
            "of gates and a multiplier follow their descriptions for every input. The proofs "
            "noticed all 32 planted mistakes.",
        ],
        "stack": "Verilog · MIPS assembly · Yosys · Icarus Verilog · MARS",
        # Same reason as above: the one-page CV has no room for it. Since
        # 2026-10-22 it is on the CV page only: ada-llm-gnn took its place in the
        # three-page PDF, which is full.
        "short": None,
        "in_pdf": False,
    },
    {
        "name": "floorplan-parser",
        "url": "https://github.com/Byomer1021/floorplan-parser",
        "tagline": "Floor plans to walls, doors, windows and a room graph, no learned models",
        "bullets": [
            "Two-scale morphology, skeleton and probabilistic Hough lines, a quarter-arc "
            "door template and a distance-transform watershed turn a raster plan into "
            "walls, openings, rooms and a room-door graph; no neural network anywhere.",
            "Thresholds chosen on 62 development plans and the held-out test split "
            "measured once: wall IoU 0.913, door F1 0.904, window F1 0.830, room F1 "
            "0.770 under strict one-to-one matching.",
        ],
        "stack": "Python · OpenCV · scikit-image · NetworkX",
        "demo": "https://huggingface.co/spaces/byomer1021/floorplan-parser",
        # Off the one-page CV since 2026-10-22: ada-llm-gnn took its place, and two
        # floor-plan projects on one page read as one.
        "short": None,
    },
    {
        "name": "ada-llm-gnn",
        "url": "https://github.com/Byomer1021/ada-llm-gnn",
        "tagline": "Wheelchair accessibility of IFC buildings: LLM-generated data, GNN agents",
        "bullets": [
            "A large LLM generates labelled single-storey buildings that code writes to IFC "
            "and a rule engine verifies. A LoRA-tuned Qwen2.5-7B takes over the generation "
            "(81% valid against 4% untuned, 2,013 buildings).",
            "Three GNN agents check doors, rooms and reachability. Trained on at most 8 rooms, "
            "the second version is right on 398 of 400 unseen buildings with 20 rooms, where "
            "the first one was hardly better than a constant answer (macro F1 0.390).",
        ],
        "stack": "Python · PyTorch Geometric · LoRA · vLLM · IfcOpenShell",
        # In both PDFs since 2026-10-22, in place of cse331 (full) and floorplan-parser
        # (one page).
        "short": "Wheelchair accessibility of IFC buildings with GNN agents. Right on 398 of "
                 "400 unseen 20-room buildings.",
    },
    {
        "name": "mevzuat-rag",
        "url": "https://github.com/Byomer1021/mevzuat-rag",
        "tagline": "Turkish question answering over university regulations (team of four, NLP course)",
        "bullets": [
            "Controlled test of article chunks against the same number of 721-character "
            "windows on a hand-written test set frozen before the run: evidence R@5 "
            "0.274 to 0.377 with BM25 and 0.429 to 0.618 with multilingual-e5, both 95% "
            "intervals above zero.",
            "Built the knowledge base (114 sources, 5,537 chunks), the chunking, the "
            "experiment pipeline and the Streamlit demo that cites article and page.",
        ],
        "stack": "Python · BM25 · multilingual-e5 · Qwen3 · Streamlit",
        "demo": "https://huggingface.co/spaces/byomer1021/mevzuat-rag",
        # Added 2026-11-29. In the three-page PDF only: with a sixth entry the
        # one-page CV runs to two. To put it there, swap it with one of the
        # others by moving this text into "short" and setting theirs to None:
        # "Turkish QA over university regulations, team of four: article chunks
        # beat equal-count windows on a frozen test set, evidence R@5 0.429 to
        # 0.618 (e5)."
        "short": None,
    },
]

EDUCATION = [
    {"school": "Gebze Technical University", "detail": "B.Sc. Computer Engineering",
     "dates": "Expected 2027", "where": "Kocaeli"},
    {"school": "Şehit Mustafa Serin Science High School", "detail": "Science track",
     "dates": "Graduated 2019", "where": "Balıkesir"},
]

# From tools/skills.py, shared with the website.
SKILLS = skills.for_pdf()
SKILLS_SHORT = skills.for_pdf(short=True)

LANGUAGES = "Turkish — native  ·  English — Advanced (C1)"

VOLUNTEER = [
    'C developer, "Besleme Kahramanları"',
    "Member, GTÜ Bilgisayar Topluluğu",
    "AFAD disaster response volunteer",
    "Member, GTU Search and Rescue Club (GETAK)",
]

# One line on the one-pager; the full version keeps the formal wording.
VOLUNTEER_SHORT = [
    'C developer, "Besleme Kahramanları"',
    "GTÜ Bilgisayar Topluluğu",
    "AFAD disaster response volunteer",
    "GETAK Search and Rescue Club",
]

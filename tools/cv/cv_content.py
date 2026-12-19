"""The CV, in one place.

Both the three-page and the one-page PDF are rendered from this, so a fact fixed
here is fixed in both. `short` is the compressed line used on the one-pager;
where it is absent the full text is reused.

Every number here is measured and appears in the repository it belongs to.
"""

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
    ".NET and Node.js backends, React Native and Flutter clients, and applied "
    "computer-vision and graph pipelines in Python. Creator and lead developer of two "
    "shipped products, and nine open-source projects published with the measurements "
    "that say where each one breaks."
)

SUMMARY_SHORT = (
    "Final-year Computer Engineering student at Gebze Technical University. Backend and "
    "AI focused, building across the stack: .NET and Node.js backends, React Native and "
    "Flutter clients, computer-vision and graph pipelines in Python. Creator and lead "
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
            "Layered backend (routes → services → repositories) with tenant scoping in the "
            "service layer, JWT authentication and per-restaurant module access.",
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
# model results are the team's measurements, so they are labelled as such. Update
# the numbers when the second training round is done.
GRADUATION = [
    {
        "name": "cad-guidance-plugin",
        "role": "Team of four, in progress",
        "link": "omercanatli.com/projects/cad-guidance",
        "url": "https://omercanatli.com/projects/cad-guidance/",
        "bullets": [
            "A FreeCAD assistant for architecture students. A rule checker finds what breaks "
            "the course rubric, and a fine-tuned 2-billion-parameter model running offline "
            "explains each error and how to fix it.",
            "My part: the rule checker (17 rules from the instructor's grading form, 21 from "
            "ISO standards for machine drawings) and the MCP server around it, the pipeline "
            "that anonymises five years of student drawings, the synthetic drawing generators and 11,105 of the 21,594 "
            "teacher-labelled training examples.",
            "Team result: faulty feedback went from 67.7% of 300 test reports with the untuned "
            "model to 0 of 1,094 test answers after fine-tuning. Instructors have not "
            "evaluated the answers yet.",
        ],
        "stack": "Python · Shapely · MCP · FreeCAD · Qwen3.5-2B · LoRA · llama.cpp",
    },
]

OPEN_SOURCE = [
    {
        "name": "otonomarac",
        "url": "https://github.com/Byomer1021/otonomarac",
        "tagline": "Monocular driving perception and bird's-eye-view mapping",
        "bullets": [
            "Detection (YOLO), multi-object tracking (ByteTrack), monocular depth "
            "(Depth Anything V2), drivable-area segmentation, ground-plane homography and "
            "time-to-collision, built end to end over eight weeks.",
            "Deployed as a public Gradio demo on Hugging Face Spaces, running CPU-only on "
            "the free tier.",
        ],
        "stack": "Python · PyTorch · OpenCV · Gradio",
        "demo": "https://huggingface.co/spaces/byomer1021/otonomarac",
        "short": "Single-camera driving perception: detection, tracking, monocular depth, "
                 "segmentation, ground-plane projection and time-to-collision over eight "
                 "weeks. Live public demo on Hugging Face Spaces.",
    },
    {
        "name": "trafikisaret",
        "url": "https://github.com/Byomer1021/trafikisaret",
        "tagline": "Turkish traffic-sign dataset and two-stage recogniser",
        "bullets": [
            "717 bounding boxes labelled by hand over 787 frames of own dashcam footage in "
            "daylight, rain and night.",
            "Class-agnostic detector plus a 14-class crop classifier: 0.953 recall on a "
            "held-out test set; detector mAP50 0.515 overall — 0.608 in daylight, 0.361 in "
            "rain and at night.",
        ],
        "stack": "Python · YOLO · Dataset construction",
        "short": "Turkish traffic-sign dataset labelled from scratch — 717 boxes over 787 "
                 "frames of day, rain and night — with a two-stage detector and classifier: "
                 "0.953 test recall, mAP50 0.515.",
    },
    {
        "name": "smart-city-traffic-analysis",
        "url": "https://github.com/Byomer1021/smart-city-traffic-analysis",
        "tagline": "38.3 million New York taxi trips modelled as a graph",
        "bullets": [
            "PageRank, Louvain communities and a node-removal simulation over 258 zones and "
            "9,990 edges; full pipeline runs in 40.7 s.",
            "Removing the five most critical zones costs 34.1% of network flow; removing "
            "JFK Airport splits the graph from one connected component into sixteen.",
        ],
        "stack": "PySpark · GraphFrames · NetworkX · Pandas",
        "short": "38.3M NYC taxi trips as one graph: PageRank, Louvain communities and a "
                 "node-removal simulation over 258 zones. Removing JFK splits the network "
                 "into sixteen components.",
    },
    {
        "name": "plakatanima",
        "url": "https://github.com/Byomer1021/plakatanima",
        "tagline": "Turkish licence plate recognition, measured end to end",
        "bullets": [
            "Reads 18 of 34 plates correctly on a held-out test set fully automatically, "
            "and 22 with the corners marked by hand — the page leads with both, because "
            "only the first is what a camera would deliver. The four-plate gap is not "
            "resolved by this sample (McNemar p ~ 0.34).",
            "Synthetic generator calibrated against 272 hand-labelled real plates, a CTC "
            "recogniser fine-tuned on them, and a constrained beam search over the Turkish "
            "plate grammar written in C++.",
            "Exported to ONNX and TensorRT FP16 on a rented T4: 24.7x on YOLO and 5.4x on "
            "the recogniser, with all 157 crops decoding to identical plates.",
        ],
        "stack": "Python · PyTorch · CTC · ONNX · TensorRT · C++",
        "short": "Turkish plate recognition measured end to end: 18 of 34 plates read fully "
                 "automatically, a generator calibrated against 272 labelled plates, a "
                 "constrained decoder in C++, and TensorRT FP16 at 24.7x on a T4.",
    },
    {
        "name": "payflow",
        "url": "https://github.com/Byomer1021/payflow",
        "tagline": "A domain-specific programming language for subscription billing",
        "bullets": [
            "Hand-written lexer, recursive-descent parser, type checker and tree-walking "
            "interpreter in pure Python — no parser generator, no third-party dependencies, "
            "50 unit tests.",
            "Money carries its currency in the type, a domain-specific split operator rounds "
            "per step with banker's rounding, and paywall exhaustiveness is enforced by the "
            "grammar rather than checked afterwards.",
            "Runs live in the browser: the same five modules loaded into Pyodide, so a "
            "visitor sees the errors the real type checker raises rather than an imitation.",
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
            "Single-cycle MIPS32 processor in Verilog covering 36 integer instructions, "
            "and a gate-level datapath for the preceding assignment where a 32-bit adder "
            "is 32 chained full adders and set-less-than is sign XOR overflow.",
            "370 self-checking assertions across the four assignments, run by one "
            "command. The MIPS text analyzer written in assembly runs on the processor "
            "built two assignments later, and the two agree on every count.",
        ],
        "stack": "Verilog · MIPS assembly · Icarus Verilog · MARS",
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
            "and a rule engine verifies; a LoRA-tuned Qwen2.5-7B takes over the generation "
            "(81% valid against 4% untuned, 2,013 buildings).",
            "Three GNN agents, the route agent on a transit graph, check doors, rooms and "
            "reachability; on 336 unseen buildings the verdict reaches macro F1 0.938, and "
            "with 30% of the values deleted 3 of 225 inaccessible buildings are missed.",
        ],
        "stack": "Python · PyTorch Geometric · LoRA · vLLM · IfcOpenShell",
        # In both PDFs since 2026-10-22, in place of cse331 (full) and floorplan-parser
        # (one page).
        "short": "Wheelchair accessibility of IFC buildings with LLM-generated data and GNN "
                 "agents; verdict macro F1 0.938 on unseen buildings.",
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

SKILLS = [
    ("Languages", "Java, C++, C, C#, Python, JavaScript, SQL, HTML/CSS"),
    ("Frameworks & Libraries", ".NET, Spring Boot, Django, Flutter, React Native, "
                               "Scikit-learn, TensorFlow (basic), NumPy, Pandas"),
    ("Tools & Platforms", "Git, Docker, Jira, Maven, Firebase, MSSQL, MySQL, SQL Server"),
    ("Core Concepts", "Object-Oriented Programming, Data Structures, Machine Learning, "
                      "Deep Learning"),
]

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

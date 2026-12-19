"""Render the dosya-arama card and hero image.

    python tools/make_dosya_arama_card.py [path/to/dosya-arama]

Writes assets/img/dosya-arama-card.png at 1600x900. Left: the test case file
that stays on the computer. Right: what one question sends to ChatGPT.

The case file is fictional and only counted here, never quoted. The passages
shown are public law text (Turkish Code of Obligations and Commercial Code),
the real top three results for the question. No client document is involved
and none may ever be used for this figure.

The numbers are checked against the project's docs/olcumler.md before
drawing. The repository defaults to a sibling folder named dosya-arama.
"""

import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img" / "dosya-arama-card.png"
REPO = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "dosya-arama"

W, H = 1600, 900
BG = (14, 14, 18)
PANEL = (22, 22, 28)
CARD = (30, 31, 38)
EDGE = (48, 50, 58)
TEXT = (229, 225, 231)
SOFT = (186, 190, 198)
DIM = (132, 148, 149)
CYAN = (0, 245, 255)
GREEN = (78, 222, 163)

FONTS = pathlib.Path("C:/Windows/Fonts")

FILES = [
    ("PDF", "laws", 4),
    ("DOCX", "contract and addenda", 3),
    ("XLSX", "invoices, account ledger", 3),
    ("PDF", "reconciliations", 2),
    ("EML", "e-mails", 19),
    ("PDF", "the other side's petition", 1),
]
FILE_TOKENS = "485.920"
MEDIAN_TOKENS = "1.344"

QUESTION = "ceza koşulu ne zaman aşırı görülüp indirilir"
# (source, page, article, text, the part to highlight)
HITS = [
    ("TTK_6102.pdf", "s. 7", "MADDE 22",
     "Tacir sıfatını haiz borçlu [...] aşırı ücret veya ceza kararlaştırılmış olduğu "
     "iddiasıyla ücret veya sözleşme cezasının indirilmesini mahkemeden isteyemez.", ""),
    ("TBK_6098.pdf", "s. 36", "MADDE 182",
     "Taraflar, cezanın miktarını serbestçe belirleyebilirler. [...] "
     "Hâkim, aşırı gördüğü ceza koşulunu kendiliğinden indirir.",
     "Hâkim, aşırı gördüğü ceza koşulunu kendiliğinden indirir."),
    ("TBK_6098.pdf", "s. 106", "MADDE 525",
     "Sözleşmede aşırı bir ücret kararlaştırılmışsa, borçlunun istemi üzerine, bu ücret "
     "hâkim tarafından hakkaniyete uygun olarak indirilebilir.", ""),
]


def font(name, size):
    path = FONTS / name
    if not path.exists():
        raise SystemExit(f"font not found: {path}")
    return ImageFont.truetype(str(path), size)


def verify():
    text = (REPO / "docs" / "olcumler.md").read_text(encoding="utf-8")
    need = [
        f"| `ara` çıktısı, 6 parça, medyan | {MEDIAN_TOKENS} |",
        f"| Dosyanın tamamı | {FILE_TOKENS} |",
        f"kurgusal): {sum(n for _, _, n in FILES)} belge",
    ]
    for line in need:
        if line not in text:
            raise SystemExit(f"not in docs/olcumler.md: {line}")
    print("  verified against the repository")


def words(d, x, y, width, text, mark, fnt, lh):
    """Wrap `text`, drawing the words that belong to `mark` highlighted."""
    start = text.find(mark) if mark else -1
    pos, cx, cy = 0, x, y
    space = d.textlength(" ", font=fnt)
    for w in text.split(" "):
        wl = d.textlength(w, font=fnt)
        if cx + wl > x + width:
            cx, cy = x, cy + lh
        hot = start >= 0 and start <= pos < start + len(mark)
        d.text((cx, cy), w, font=fnt, fill=CYAN if hot else SOFT)
        cx += wl + space
        pos += len(w) + 1
    return cy + lh


def main():
    verify()
    mono = lambda s: font("CascadiaMono.ttf", s)  # noqa: E731
    sans = lambda s: font("segoeui.ttf", s)  # noqa: E731
    bold = lambda s: font("segoeuib.ttf", s)  # noqa: E731

    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    top, bottom = 186, 872  # the card grid puts its badge in the top-left corner

    # ---------------- left: the case file ----------------
    x0, x1 = 60, 590
    d.text((x0, top - 22), "STAYS ON THE COMPUTER", font=mono(21), fill=GREEN, anchor="ls")
    d.rounded_rectangle([x0, top, x1, bottom], radius=14, fill=PANEL, outline=EDGE, width=2)
    y = top + 34
    for kind, label, n in FILES:
        d.rounded_rectangle([x0 + 28, y, x0 + 110, y + 48], radius=6, fill=CARD, outline=EDGE)
        d.text((x0 + 69, y + 24), kind, font=mono(19), fill=DIM, anchor="mm")
        d.text((x0 + 130, y + 24), label, font=sans(25), fill=TEXT, anchor="lm")
        d.text((x1 - 30, y + 24), str(n), font=mono(25), fill=TEXT, anchor="rm")
        y += 71
    d.line([x0 + 28, y + 8, x1 - 28, y + 8], fill=EDGE, width=2)
    d.text((x0 + 28, y + 36), f"{FILE_TOKENS.replace('.', ',')} tokens", font=bold(38), fill=TEXT)
    d.text((x0 + 28, y + 90), "fictional test file, indexed locally", font=sans(22), fill=DIM)
    d.text((x0 + 28, y + 122), "vector search + keyword search", font=sans(22), fill=DIM)

    # ---------------- arrow ----------------
    ax, ay = 616, (top + bottom) // 2
    d.line([ax, ay, ax + 44, ay], fill=CYAN, width=4)
    d.polygon([(ax + 44, ay - 12), (ax + 64, ay), (ax + 44, ay + 12)], fill=CYAN)

    # ---------------- right: what is sent ----------------
    x0, x1 = 706, W - 60
    d.text((x0, top - 22), "GOES TO CHATGPT", font=mono(21), fill=CYAN, anchor="ls")
    d.text((x1, top - 22), "over MCP", font=mono(21), fill=DIM, anchor="rs")
    d.rounded_rectangle([x0, top, x1, bottom], radius=14, fill=PANEL, outline=EDGE, width=2)
    d.rounded_rectangle([x0 + 26, top + 26, x1 - 26, top + 84], radius=29, outline=CYAN, width=2)
    d.text((x0 + 52, top + 55), QUESTION, font=sans(25), fill=TEXT, anchor="lm")

    y, hh, pitch = top + 104, 138, 152
    for src, page, article, text, mark in HITS:
        edge = CYAN if mark else EDGE
        d.rounded_rectangle([x0 + 26, y, x1 - 26, y + hh], radius=10, fill=CARD, outline=edge, width=2)
        d.text((x0 + 46, y + 11), f"{src}  ·  {page}", font=mono(20), fill=GREEN)
        d.text((x1 - 46, y + 11), article, font=mono(20), fill=DIM, anchor="ra")
        end = words(d, x0 + 46, y + 41, x1 - x0 - 92, text, mark, sans(22), 28)
        if end > y + hh - 8:
            raise SystemExit(f"passage overflows its box: {article}")
        y += pitch
    d.text((x0 + 26, y + 4), "+ 3 more passages", font=sans(22), fill=DIM)
    d.text((x0 + 26, bottom - 66), f"{MEDIAN_TOKENS.replace('.', ',')} tokens", font=bold(38), fill=TEXT)
    d.text((x1 - 26, bottom - 24), "median search, 36 test questions", font=sans(22), fill=DIM, anchor="rs")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, optimize=True)
    print(f"  wrote {OUT.relative_to(ROOT)}  ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

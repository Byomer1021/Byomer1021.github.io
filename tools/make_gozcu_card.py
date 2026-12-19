"""Render the gözcü card and hero image.

    python tools/make_gozcu_card.py [path/to/gozcu]

Writes assets/img/gozcu-card.png at 1600x900. Left: one thermal drone frame
with what the detector found, missed and made up. Right: three answers to the
same question.

The frame is HIT-UAV (Suo et al., Scientific Data 10, 227, 2023), CC BY 4.0,
which allows redistribution with credit. Boxes and the zoom are added here and
the page says so. Frames from VisDrone, LLVIP or FLIR may never be used on this
site: their terms do not allow it.

Nothing is typed in by hand. The detector runs again, the labels and the vision
model's answer are read from the repository, and the script stops if the story
the page tells no longer holds. The repository defaults to a sibling folder.
"""

import json
import pathlib
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img" / "gozcu-card.png"
REPO = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "gozcu"
FRAME = "hit-uav__0_110_60_0_03679"
QUESTION = "Görüntüde kaç kişi var?"

W, H = 1600, 900
BG = (14, 14, 18)
PANEL = (22, 22, 28)
CARD = (30, 31, 38)
EDGE = (48, 50, 58)
TEXT = (229, 225, 231)
DIM = (132, 148, 149)
CYAN = (0, 245, 255)
GREEN = (78, 222, 163)
AMBER = (255, 184, 77)
RED = (255, 107, 107)

FONTS = pathlib.Path("C:/Windows/Fonts")
ZOOM = (306, 162, 398, 224)  # the group of people, in frame pixels


def font(name, size):
    path = FONTS / name
    if not path.exists():
        raise SystemExit(f"font not found: {path}")
    return ImageFont.truetype(str(path), size)


def iou(a, b):
    w = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    h = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    area = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - w * h
    return w * h / area


def load():
    val = REPO / "data" / "processed" / "v1"
    frame = val / "images" / "val" / f"{FRAME}.jpg"
    img = Image.open(frame).convert("RGB")
    labels = []
    for line in (val / "labels" / "val" / f"{FRAME}.txt").read_text().splitlines():
        c, cx, cy, bw, bh = map(float, line.split())
        if int(c) == 0:
            labels.append(((cx - bw / 2) * img.width, (cy - bh / 2) * img.height,
                           (cx + bw / 2) * img.width, (cy + bh / 2) * img.height))

    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "tespit.json"
        subprocess.run(["uv", "run", "gozcu", "tespit", str(frame), "--kamera", "iha",
                        "--modalite", "termal", "--cikti", str(out)],
                       cwd=REPO, check=True, capture_output=True)
        found = [t["kutu"] for t in json.loads(out.read_text(encoding="utf-8"))["tespitler"]
                 if t["ust"] == "insan"]

    hit, false, left = [], [], list(labels)
    for box in found:
        best = max(left, key=lambda g: iou(box, g), default=None)
        if best is not None and iou(box, best) >= 0.5:
            hit.append(box)
            left.remove(best)
        else:
            false.append(box)
    if (len(labels), len(hit), len(left), len(false)) != (6, 5, 1, 1):
        raise SystemExit(f"the page says 6 people, 5 found, 1 missed, 1 false; now "
                         f"{len(labels)}, {len(hit)}, {len(left)}, {len(false)}")

    pilot = json.loads((REPO / "results" / "dil" / "on_deneme_qwen3.5-4b.json")
                       .read_text(encoding="utf-8"))
    vlm = [s["cevap"] for s in pilot["gorsel"]
           if s["kaynak"] == "hit-uav" and s["ust"] == "insan" and s["etiket"] == 6]
    notes = (REPO / "docs" / "olcumler.md").read_text(encoding="utf-8")
    if vlm != ["Görüntüde 3 kişi var."] or (pilot["ozet"]["dogru"], pilot["ozet"]["soru"]) != (7, 21) \
            or "| **Toplam** | **10/21** | 6/21 | 7/21 |" not in notes:
        raise SystemExit("the pilot numbers changed in the repository")
    print("  verified against the repository")
    return img, hit, left, false


def main():
    img, hit, missed, false = load()
    mono = lambda s: font("CascadiaMono.ttf", s)  # noqa: E731
    sans = lambda s: font("segoeui.ttf", s)  # noqa: E731
    bold = lambda s: font("segoeuib.ttf", s)  # noqa: E731

    canvas = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(canvas)
    top, bottom = 150, 872  # the card grid puts its badge in the top-left corner

    # ---------------- left: the frame ----------------
    s = (bottom - top) / img.height
    x0 = 48
    fw = round(img.width * s)
    canvas.paste(img.resize((fw, bottom - top), Image.LANCZOS), (x0, top))
    d.text((x0, top - 18), "THERMAL DRONE FRAME", font=mono(21), fill=GREEN, anchor="ls")

    def boxes(ox, oy, k, crop, width, pad):
        for group, colour in ((hit, CYAN), (missed, AMBER), (false, RED)):
            for b in group:
                if b[2] < crop[0] or b[0] > crop[2] or b[3] < crop[1] or b[1] > crop[3]:
                    continue
                d.rectangle([max(ox, ox + (b[0] - crop[0]) * k - pad), oy + (b[1] - crop[1]) * k - pad,
                             ox + (b[2] - crop[0]) * k + pad, oy + (b[3] - crop[1]) * k + pad],
                            outline=colour, width=width)

    boxes(x0, top, s, (0, 0, img.width, img.height), 3, 4)

    k = 4.6
    zw, zh = round((ZOOM[2] - ZOOM[0]) * k), round((ZOOM[3] - ZOOM[1]) * k)
    zx, zy = x0 + 20, bottom - zh - 20
    d.rectangle([x0 + ZOOM[0] * s, top + ZOOM[1] * s, x0 + ZOOM[2] * s, top + ZOOM[3] * s],
                outline=TEXT, width=2)
    d.line([x0 + ZOOM[0] * s, top + ZOOM[3] * s, zx, zy], fill=TEXT, width=2)
    d.line([x0 + ZOOM[2] * s, top + ZOOM[3] * s, zx + zw, zy], fill=TEXT, width=2)
    canvas.paste(img.crop(ZOOM).resize((zw, zh), Image.BICUBIC), (zx, zy))
    boxes(zx, zy, k, ZOOM, 4, 0)
    d.rectangle([zx, zy, zx + zw, zy + zh], outline=TEXT, width=2)

    # ---------------- right: one question, three answers ----------------
    x0, x1 = x0 + fw + 36, W - 48
    d.text((x0, top - 18), "SAME QUESTION, THREE ANSWERS", font=mono(21), fill=CYAN, anchor="ls")
    d.rounded_rectangle([x0, top, x1, top + 62], radius=31, outline=CYAN, width=2)
    d.text((x0 + 28, top + 31), QUESTION, font=sans(26), fill=TEXT, anchor="lm")

    def answer(y, h, who, what, colour):
        d.rounded_rectangle([x0, y, x1, y + h], radius=12, fill=CARD, outline=colour, width=2)
        d.text((x0 + 24, y + 20), who, font=mono(19), fill=DIM)
        d.text((x0 + 24, y + 48), what, font=bold(32), fill=TEXT)

    y = top + 84
    answer(y, 112, "LABELS", "6 people", EDGE)
    y += 130
    answer(y, 236, "DETECTOR + RULES", "Görüntüde 6 kişi var.", CYAN)
    for i, (colour, line) in enumerate(((CYAN, "5 found"), (AMBER, "1 missed"),
                                        (RED, "1 that is not there"))):
        ly = y + 120 + i * 36
        d.rectangle([x0 + 26, ly - 10, x0 + 46, ly + 10], outline=colour, width=3)
        d.text((x0 + 62, ly), line, font=sans(25), fill=TEXT, anchor="lm")
    y += 254
    answer(y, 112, "VISION MODEL, QWEN3.5-4B", "Görüntüde 3 kişi var.", EDGE)
    d.text((x0, bottom - 58), "21 pilot questions", font=sans(22), fill=DIM, anchor="ls")
    d.text((x0, bottom - 22), "10 right against 7", font=bold(30), fill=TEXT, anchor="ls")
    d.text((x1, bottom), "HIT-UAV, CC BY 4.0", font=sans(18), fill=DIM, anchor="rs")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT, optimize=True)
    print(f"  wrote {OUT.relative_to(ROOT)}  ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

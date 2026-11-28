#!/usr/bin/env python3
"""
build_intro.py  -  makes assets/intro.svg for the GitHub profile README.

Left panel : your photo rendered as green-cyan binary (0/1) characters, with a slow scan line.
Right panel: a terminal window that types your introduction with a blinking cursor, then loops.

Usage (needs Pillow:  pip install pillow):
    python tools/build_intro.py --photo me.jpg --out assets/intro.svg
Options:
    --invert        flips brightness (dark hair/features become bright characters)
    --crop x0,y0,x1,y1  zoom on the face, in photo pixels (aspect about 0.96 wide:tall)
    --floor 0.3     lift dark areas such as hair so they stay visible
    --equalize      boost contrast on the subject only
    --keep-bg       keep a bright backdrop instead of blanking it
    --contrast 1.4  stronger contrast (1.0 = unchanged)
    --cy 0.40       vertical crop centre, 0 = top of photo, 1 = bottom (faces: 0.3-0.45)
    --speed 0.04    seconds per typed character
Edit the LINES list below to change the typed text.
"""
import argparse, random, sys
from xml.sax.saxutils import escape
from PIL import Image, ImageOps, ImageEnhance

# ----------------------------------------------------------------- text to type
# ("kind", "text")  kind: cmd = "$ " prompt line, out = plain output, hi = highlighted output, blank = empty line
LINES = [
    ("cmd",  "whoami"),
    ("hi",   "Mughil R | Embedded & IoT Engineer | Coimbatore, India"),
    ("blank", ""),
    ("cmd",  "cat objective.txt"),
    ("out",  "I design the board, write the firmware and own the device-side"),
    ("out",  "connectivity: schematic and PCB layout, STM32 / ESP32 firmware,"),
    ("out",  "MQTT telemetry and OTA updates for devices running in the field."),
    ("out",  "My controller board runs in 29 deployed units, with 20 more built,"),
    ("out",  "tested and ready to ship. Next: an SMD STM32G474 + ESP32-S3 board."),
    ("out",  "Looking for a full-time Embedded / IoT Engineer role."),
    ("blank", ""),
    ("cmd",  ""),
]

# ----------------------------------------------------------------- layout
W, H = 1200, 400
FACE_X, FACE_Y = 20, 20
COLS, ROWS = 64, 58
CW, LH, FS_FACE = 5.4, 6.2, 8.8          # face cell width / line height / font size
TERM_X, TERM_Y, TERM_W, TERM_H = 410, 20, 770, 360
TX, TY0, TLH, FS, TCW = 440, 100, 24, 15, 9.0   # text x, first baseline, line height, font size, char width
MAXCH = int((TERM_W - 60) / TCW)

BG, PANEL = "#0B1315", "#0F1E21"
LEVELS = [(0.20, None), (0.42, "a"), (0.62, "b"), (0.82, "c"), (1.01, "d")]


def face_rows(path, invert, contrast, cy, mask_bg=True, crop=None, floor=0.0, equalize=False):
    from PIL import ImageDraw
    im = Image.open(path).convert("L")
    if crop:
        im = im.crop(crop)
    im = ImageOps.fit(im, (COLS * 8, int(COLS * 8 * (ROWS * LH) / (COLS * CW))), centering=(0.5, cy))
    # background mask: flood-fill the bright backdrop from the top corners so it stays empty
    mask = None
    if mask_bg:
        probe = im.copy()
        for pt in [(0, 0), (probe.width - 1, 0)]:
            if probe.getpixel(pt) > 200:
                ImageDraw.floodfill(probe, pt, 7, thresh=28)
        mask = probe.point(lambda v: 255 if v == 7 else 0)
    if equalize and mask is not None:
        im = ImageOps.equalize(im, mask=ImageOps.invert(mask))
    else:
        im = ImageOps.autocontrast(im, cutoff=1)
    if contrast != 1.0:
        im = ImageEnhance.Contrast(im).enhance(contrast)
    if invert:
        im = ImageOps.invert(im)
    im = im.resize((COLS, ROWS), Image.LANCZOS)
    if mask is not None:
        mask = mask.resize((COLS, ROWS), Image.BOX)
        mpx = mask.load()
    px = im.load()
    rnd = random.Random(7)
    rows = []
    for r in range(ROWS):
        runs, cur, start = [], None, 0
        line = []
        for c in range(COLS):
            v = px[c, r] / 255.0
            if mask is not None and mpx[c, r] > 110:
                v = 0.0
            elif floor:
                v = floor + (1 - floor) * v
            cls = None
            for th, name in LEVELS:
                if v < th:
                    cls = name
                    break
            ch = rnd.choice("01") if cls else " "
            line.append((cls, ch))
        # group consecutive cells with the same class
        i = 0
        while i < COLS:
            cls = line[i][0]
            j = i
            while j < COLS and line[j][0] == cls:
                j += 1
            if cls:
                runs.append((i, "".join(ch for _, ch in line[i:j]), cls))
            i = j
        rows.append(runs)
    return rows


def build(args):
    for kind, t in LINES:
        n = len(t) + (2 if kind == "cmd" else 0)
        if n > MAXCH:
            sys.exit(f"Line too long ({n} > {MAXCH} chars): {t}")

    # ---- face
    face = []
    for r, runs in enumerate(face_rows(args.photo, args.invert, args.contrast, args.cy, not args.keep_bg, tuple(int(v) for v in args.crop.split(',')) if args.crop else None, args.floor, args.equalize)):
        if not runs:
            continue
        y = FACE_Y + 30 + r * LH
        out, prev_end = [], 0
        for c, txt, cls in runs:
            dx = (c - prev_end) * CW
            out.append(f'<tspan class="{cls}"' + (f' dx="{dx:.1f}"' if dx else "") + f">{txt}</tspan>")
            prev_end = c + len(txt)
        face.append(f'<text x="{FACE_X + 6}" y="{y:.1f}">' + "".join(out) + "</text>")
    face_svg = "\n".join(face)

    # ---- typing timeline
    dt = args.speed
    t = 0.6
    events = []          # per typed line: dict
    line_y = TY0
    for kind, text in LINES:
        if kind == "blank":
            line_y += TLH
            t += 0.25
            continue
        prefix = "$ " if kind == "cmd" else ""
        full = prefix + text
        n = len(full)
        start = t
        t += n * dt
        events.append(dict(kind=kind, prefix=prefix, text=text, n=n, y=line_y, start=start, end=t))
        t += 0.45 if kind in ("cmd", "out", "hi") else 0
        line_y += TLH
    hold = 6.0
    T = t + hold

    def kt(x):
        return min(max(x / T, 0), 1)

    parts = []
    covers = []
    cursor_x, cursor_y, cursor_k = [f"{TX}"], [f"{events[0]['y'] - 14}"], ["0"]
    for e in events:
        n, y = e["n"], e["y"]
        # cover rect hides the not-yet-typed part of the line
        xs, ws, ks = [f"{TX}"], [f"{(TERM_X + TERM_W - 16) - TX}"], ["0"]
        for k in range(0, n + 1):
            tk = e["start"] + k * dt
            xk = TX + k * TCW
            xs.append(f"{xk:.1f}")
            ws.append(f"{(TERM_X + TERM_W - 16) - xk:.1f}")
            ks.append(f"{kt(tk):.5f}")
            cursor_x.append(f"{xk:.1f}")
            cursor_y.append(f"{y - 14}")
            cursor_k.append(f"{kt(tk):.5f}")
        # after finishing, cover width -> 0 for the rest of the cycle
        xs.append(f"{TX + n * TCW:.1f}"); ws.append("0"); ks.append(f"{kt(e['end'] + 0.0001):.5f}")
        covers.append(
            f'<rect x="{TX}" y="{y - 17}" height="{TLH}" fill="{PANEL}" width="{(TERM_X + TERM_W - 16) - TX}">'
            f'<animate attributeName="x" dur="{T:.2f}s" repeatCount="indefinite" calcMode="discrete" values="{";".join(xs)}" keyTimes="{";".join(ks)}"/>'
            f'<animate attributeName="width" dur="{T:.2f}s" repeatCount="indefinite" calcMode="discrete" values="{";".join(ws)}" keyTimes="{";".join(ks)}"/>'
            f"</rect>")
        cls = {"cmd": "t-out", "out": "t-out", "hi": "t-hi"}[e["kind"]]
        if e["prefix"]:
            parts.append(f'<text x="{TX}" y="{y}" textLength="{n * TCW}" lengthAdjust="spacing"><tspan class="t-p">$ </tspan><tspan class="{cls}">{escape(e["text"])}</tspan></text>')
        else:
            parts.append(f'<text x="{TX}" y="{y}" textLength="{n * TCW}" lengthAdjust="spacing" class="{cls}">{escape(e["text"])}</text>')

    # cursor keyframes must be strictly non-decreasing and unique per keyTime pair; dedupe by keeping order
    cursor = (
        f'<rect width="{TCW}" height="18" fill="#00F0FF" x="{TX}" y="{events[0]["y"] - 14}">'
        f'<animate attributeName="x" dur="{T:.2f}s" repeatCount="indefinite" calcMode="discrete" values="{";".join(cursor_x)}" keyTimes="{";".join(cursor_k)}"/>'
        f'<animate attributeName="y" dur="{T:.2f}s" repeatCount="indefinite" calcMode="discrete" values="{";".join(cursor_y)}" keyTimes="{";".join(cursor_k)}"/>'
        f'<animate attributeName="opacity" dur="0.9s" repeatCount="indefinite" values="1;1;0;0" keyTimes="0;0.5;0.5001;1" calcMode="discrete"/>'
        f"</rect>")

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Introduction: Mughil R, Embedded and IoT engineer. I design the board, write the firmware and own the device-side connectivity.">
<title>Mughil R - introduction</title>
<style>
text{{font-family:'JetBrains Mono','Fira Code','Consolas','Courier New',monospace}}
.a{{fill:#0f4a52}} .b{{fill:#1f8f9b}} .c{{fill:#00c8d6}} .d{{fill:#b8ffff}}
.t-p{{fill:#00F0FF}} .t-out{{fill:#d6e4e7}} .t-hi{{fill:#7CFFB2;font-weight:700}}
.lab{{fill:#7e9aa0;font-size:10px;letter-spacing:2px}}
@media (prefers-reduced-motion: reduce){{ animate,animateTransform{{display:none}} }}
</style>
<defs>
<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r="1" fill="#17353b"/></pattern>
<linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#00F0FF" stop-opacity="0"/><stop offset="0.5" stop-color="#00F0FF" stop-opacity="0.22"/><stop offset="1" stop-color="#00F0FF" stop-opacity="0"/></linearGradient>
<clipPath id="faceclip"><rect x="{FACE_X}" y="{FACE_Y}" width="370" height="360" rx="10"/></clipPath>
</defs>
<rect width="{W}" height="{H}" fill="{BG}"/><rect width="{W}" height="{H}" fill="url(#dots)"/>

<!-- face panel -->
<rect x="{FACE_X}" y="{FACE_Y}" width="370" height="360" rx="10" fill="{PANEL}" stroke="#1f6a73"/>
<text class="lab" x="{FACE_X + 14}" y="{FACE_Y + 20}">FACE.BIN  ·  01001101</text>
<g font-size="{FS_FACE}" clip-path="url(#faceclip)">
{face_svg}
<rect x="{FACE_X}" y="{FACE_Y}" width="370" height="60" fill="url(#scan)"><animateTransform attributeName="transform" type="translate" values="0 -40;0 340;0 -40" dur="5s" repeatCount="indefinite"/></rect>
</g>
<circle cx="{FACE_X + 346}" cy="{FACE_Y + 16}" r="3.2" fill="#7CFFB2"><animate attributeName="opacity" values="1;0.2;1" dur="1.6s" repeatCount="indefinite"/></circle>

<!-- terminal panel -->
<rect x="{TERM_X}" y="{TERM_Y}" width="{TERM_W}" height="{TERM_H}" rx="10" fill="{PANEL}" stroke="#1f6a73"/>
<path d="M{TERM_X} {TERM_Y + 38} H{TERM_X + TERM_W}" stroke="#1f6a73" stroke-opacity=".6"/>
<circle cx="{TERM_X + 22}" cy="{TERM_Y + 19}" r="5" fill="#FF5F57"/><circle cx="{TERM_X + 42}" cy="{TERM_Y + 19}" r="5" fill="#FFB347"/><circle cx="{TERM_X + 62}" cy="{TERM_Y + 19}" r="5" fill="#7CFFB2"/>
<text class="lab" x="{TERM_X + 90}" y="{TERM_Y + 23}">mughil@embedded : ~/profile</text>

<g font-size="{FS}">
{chr(10).join(parts)}
{chr(10).join(covers)}
{cursor}
</g>
</svg>
'''
    return svg


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--photo", required=True)
    ap.add_argument("--out", default="assets/intro.svg")
    ap.add_argument("--invert", action="store_true")
    ap.add_argument("--floor", type=float, default=0.0, help="lift dark areas (hair) so they still show, e.g. 0.3")
    ap.add_argument("--equalize", action="store_true", help="local-contrast boost on the subject")
    ap.add_argument("--crop", default=None, help="x0,y0,x1,y1 in photo pixels to zoom on the face")
    ap.add_argument("--keep-bg", action="store_true", help="do not blank a bright backdrop")
    ap.add_argument("--contrast", type=float, default=1.25)
    ap.add_argument("--cy", type=float, default=0.40)
    ap.add_argument("--speed", type=float, default=0.04)
    a = ap.parse_args()
    s = build(a)
    open(a.out, "w", encoding="utf-8").write(s)
    print(f"wrote {a.out} ({len(s) / 1024:.0f} KB)")

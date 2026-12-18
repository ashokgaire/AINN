"""The six infographics of the extension lab with the vacuum agents (one per topic).

Draws each picture as SVG, renders it with Chrome or Chromium, and saves a PNG in scripts/chapter2/lab90/.
chapter2_lab90.py puts the PNG files inside the notebook. Run this script only after changing a picture.
The numbers are the ones students get in the lab: the flat with seed 1 and the routes of Task 5.
"""
import math
import random
import shutil
import subprocess
import sys
import tempfile
from io import BytesIO
from pathlib import Path

OUT = Path(__file__).resolve().parent / "chapter2" / "lab90"
W = 1100
INK, MUTED, LINE, PAPER = "#1c2b4b", "#55647e", "#d5deea", "#f3f6fb"
TEAL, AMBER, RED, SLATE, INDIGO = "#0b858c", "#b96c00", "#cb3347", "#4b5a6d", "#5a49c6"
NIGHT = "#111b36"
PLAN = ["...#..", ".#....", "....#.", ".#...."]
DUST = [(2, 0), (2, 2), (3, 1), (4, 0), (4, 1), (4, 3), (5, 0), (5, 2)]  # Flat(seed=1)
MONO = "'Ubuntu Sans Mono','Noto Sans Mono','DejaVu Sans Mono',monospace"


# ---------------------------------------------------------------- small drawing kit
def t(x, y, text, size=18, weight=400, fill=INK, anchor="start", family="Lato", extra=""):
    return (f"<text x='{x:.1f}' y='{y:.1f}' font-size='{size}' font-weight='{weight}' fill='{fill}' "
            f"text-anchor='{anchor}' font-family=\"{family}\" {extra}>{text}</text>")


def lines(x, y, rows, size=18, step=None, **kw):
    return "".join(t(x, y + i * (step or size * 1.36), row, size, **kw) for i, row in enumerate(rows))


def rect(x, y, w, h, r=0, fill="none", stroke="none", sw=1, extra=""):
    return f"<rect x='{x:.1f}' y='{y:.1f}' width='{w:.1f}' height='{h:.1f}' rx='{r}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}' {extra}/>"


def circle(x, y, r, fill="none", stroke="none", sw=1, extra=""):
    return f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r:.1f}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}' {extra}/>"


def path(d, stroke=INK, sw=3, fill="none", extra=""):
    return f"<path d='{d}' stroke='{stroke}' stroke-width='{sw}' fill='{fill}' stroke-linecap='round' stroke-linejoin='round' {extra}/>"


def group(inner, x=0, y=0, rotate=0, scale=1, extra=""):
    return f"<g transform='translate({x:.1f},{y:.1f}) rotate({rotate}) scale({scale})' {extra}>{inner}</g>"


def head(x, y, angle, size=12, fill=INK):
    """An arrow head with its tip at (x, y)."""
    return group(f"<path d='M0 0 L{-size * 1.25} {-size * .72} L{-size * .9} 0 L{-size * 1.25} {size * .72} Z' fill='{fill}'/>", x, y, angle)


def line_badge(x, y, n, fill, text=""):
    """A pill that names the code line this part of the picture belongs to."""
    label = f"line {n}"
    w = 64
    out = rect(x, y, w, 28, 14, fill) + t(x + w / 2, y + 19.5, label, 16, 700, "#fff", "middle")
    return out + (t(x + w + 11, y + 20.5, text, 18.5, 800, fill) if text else "")


def capsule(x, y, w, text, fill, size=17, h=36):
    """A message that travels round the loop (centred on x, y)."""
    return (rect(x - w / 2, y - h / 2 + 4, w, h, h / 2, "#1c2b4b", extra="opacity='.16'")
            + rect(x - w / 2, y - h / 2, w, h, h / 2, fill, "#fff", 2.5)
            + t(x, y + size * .35, text, size, 600, "#fff", "middle", MONO))


DEFS = f"""
<radialGradient id='body' cx='.38' cy='.32' r='.8'><stop offset='0' stop-color='#ffffff'/><stop offset='.62' stop-color='#eef2f8'/><stop offset='1' stop-color='#c3cedd'/></radialGradient>
<radialGradient id='shell' cx='.36' cy='.28' r='.9'><stop offset='0' stop-color='#6f82a9'/><stop offset='.55' stop-color='#3a4c75'/><stop offset='1' stop-color='#202d4c'/></radialGradient>
<radialGradient id='dome' cx='.36' cy='.3' r='.85'><stop offset='0' stop-color='#4d5a74'/><stop offset='.55' stop-color='#1d2536'/><stop offset='1' stop-color='#0d121d'/></radialGradient>
<radialGradient id='beam' cx='.5' cy='.5' r='.5'><stop offset='0' stop-color='#fff' stop-opacity='1'/><stop offset='.7' stop-color='#fff' stop-opacity='.96'/><stop offset='1' stop-color='#fff' stop-opacity='0'/></radialGradient>
<linearGradient id='glass' x1='0' x2='1'><stop offset='0' stop-color='#cfdcec'/><stop offset='.24' stop-color='#ffffff'/><stop offset='.55' stop-color='#e8eff8'/><stop offset='1' stop-color='#b9c9dd'/></linearGradient>
<linearGradient id='glassV' x1='0' x2='0' y1='0' y2='1'><stop offset='0' stop-color='#cfdcec'/><stop offset='.24' stop-color='#ffffff'/><stop offset='.55' stop-color='#e8eff8'/><stop offset='1' stop-color='#b9c9dd'/></linearGradient>
<linearGradient id='water' x1='0' x2='0' y1='0' y2='1'><stop offset='0' stop-color='#63b3ea'/><stop offset='1' stop-color='#2a6fc0'/></linearGradient>
<linearGradient id='ice' x1='0' x2='1' y1='0' y2='1'><stop offset='0' stop-color='#f4fbff'/><stop offset='.5' stop-color='#cbe6f8'/><stop offset='1' stop-color='#a5cfee'/></linearGradient>
<linearGradient id='pot' x1='0' x2='1'><stop offset='0' stop-color='#d98158'/><stop offset='1' stop-color='#a8532f'/></linearGradient>
<filter id='soft' x='-30%' y='-30%' width='160%' height='170%'><feDropShadow dx='0' dy='5' stdDeviation='7' flood-color='#1c2b4b' flood-opacity='.17'/></filter>
<filter id='lift' x='-30%' y='-30%' width='160%' height='170%'><feDropShadow dx='0' dy='2.5' stdDeviation='2.6' flood-color='#1c2b4b' flood-opacity='.28'/></filter>
<filter id='blur'><feGaussianBlur stdDeviation='3'/></filter>
"""
for _name, _hex in (("teal", "#19b3b8,#0b858c,#06565d"), ("slate", "#93a3ba,#5c6c86,#35435c"), ("red", "#f0707f,#cb3347,#8d1c2d")):
    a, b, c = _hex.split(",")
    DEFS += (f"<radialGradient id='m_{_name}' cx='.34' cy='.28' r='.85'><stop offset='0' stop-color='{a}'/>"
             f"<stop offset='.55' stop-color='{b}'/><stop offset='1' stop-color='{c}'/></radialGradient>")


def marble(x, y, r, kind):
    return (f"<ellipse cx='{x + 2:.1f}' cy='{y + r * .95:.1f}' rx='{r * .8:.1f}' ry='{r * .26:.1f}' fill='#1c2b4b' opacity='.2'/>"
            + circle(x, y, r, f"url(#m_{kind})")
            + f"<ellipse cx='{x - r * .34:.1f}' cy='{y - r * .42:.1f}' rx='{r * .28:.1f}' ry='{r * .17:.1f}' fill='#fff' opacity='.8' transform='rotate(-28 {x - r * .34:.1f} {y - r * .42:.1f})'/>")


def robot(x, y, r=26, ring=TEAL, angle=0):
    """The vacuum robot from above. Angle 0 looks to the right."""
    k = r / 26
    brush = "".join(f"<path d='M17 18 L{17 + 13 * math.cos(a):.1f} {18 + 13 * math.sin(a):.1f}' stroke='#35486f' stroke-width='1.7' stroke-linecap='round'/>"
                    for a in (0.2, 1.4, 2.6, 4.6, 5.6))
    inner = (f"<circle cx='1.5' cy='4' r='26.5' fill='{INK}' opacity='.28' filter='url(#blur)'/>{brush}"
             + circle(0, 0, 25, "url(#shell)", "#e6ecf5", 3) + circle(0, 0, 26.6, "none", "#1c2b4b", 1)
             + "<path d='M15.5 -17.5 A23.4 23.4 0 0 1 15.5 17.5' stroke='#93a3ba' stroke-width='4.2' fill='none' stroke-linecap='round'/>"
             + path("M5.5 -19.5 V19.5", "#1c2742", 1.4)
             + circle(-7, 0, 9.6, "#1c2742") + circle(-7, 0, 8.6, "url(#body)", "#aab8cb", 1)
             + rect(9, -6.5, 4.6, 13, 2.3, ring))
    return group(inner, x, y, angle, k)


def dust(x, y, s, seed=0, n=17):
    rng = random.Random(seed * 97 + 5)
    out = ""
    for _ in range(n):
        a, d = rng.uniform(0, 6.283), s * .36 * math.sqrt(rng.random())
        out += circle(x + d * math.cos(a), y + d * math.sin(a) * .9, rng.uniform(.016, .046) * s, rng.choice(["#5a4632", "#7b6446", "#3f3a3a", "#8d7a5c"]))
    for _ in range(3):
        a, b = x + rng.uniform(-.28, .2) * s, y + rng.uniform(-.25, .25) * s
        out += path(f"M{a:.1f} {b:.1f} q{rng.uniform(4, 9):.1f} {rng.uniform(-9, 9):.1f} {rng.uniform(9, 15):.1f} {rng.uniform(-3, 3):.1f}", "#4d4036", 1.3)
    return out


def furniture(x, y, s, kind):
    k = s / 74
    if kind == "sofa":
        body = (rect(5, 8, 64, 60, 11, "#263760") + rect(13, 26, 22.5, 32, 6, "#5670a8") + rect(38.5, 26, 22.5, 32, 6, "#5670a8")
                + rect(10, 10, 54, 14, 6, "#3a4f85") + rect(42, 29, 15, 15, 4, "#e9b23c", extra="transform='rotate(14 49 36)'"))
    elif kind == "table":
        body = (circle(37, 13, 9, "#3a4f85") + circle(37, 61, 9, "#3a4f85") + circle(13, 37, 9, "#3a4f85") + circle(61, 37, 9, "#3a4f85")
                + circle(37, 37, 23, "#a9703d") + circle(37, 37, 23, "none", "#c98f57", 2.5) + circle(37, 37, 13, "none", "#97602f", 1)
                + circle(44, 31, 6, "#fff") + circle(44, 31, 4, "#5b3a22"))
    elif kind == "plant":
        leaves = "".join(f"<path d='M0 0 C{7 if i % 2 else 9} -9 8 -24 0 -{30 if i % 2 else 25} C-8 -24 -{7 if i % 2 else 9} -9 0 0' fill='{['#3f7d4e', '#55996a', '#2f6640'][i % 3]}' transform='rotate({i * 40})'/>" for i in range(9))
        body = circle(37, 38, 17, "url(#pot)") + group(leaves, 37, 37) + circle(37, 37, 4, "#24512f")
    else:
        books = "".join(rect(11 + i * 8.8, 19 + (i * 7) % 5, 7, 36 - (i * 5) % 8, 1.5, c) for i, c in enumerate(["#cb3347", "#e9b23c", "#8fbce0", "#f3f6fb", "#6f9a6b", "#b98a5a"]))
        body = rect(5, 9, 64, 56, 6, "#7d5a4a") + rect(9, 13, 56, 47, 3, "#5d4034") + books
    return group(f"<g filter='url(#lift)'>{body}</g>", x, y, 0, k)


FURNITURE = {(3, 0): "sofa", (1, 1): "table", (4, 2): "plant", (1, 3): "shelf"}


def floor_tile(x, y, s, i, j):
    base = "#ecd8ba" if (i + j) % 2 else "#f1e0c6"
    out = rect(x, y, s + .4, s + .4, 0, base)
    for q in (1, 2, 3):
        out += f"<path d='M{x:.1f} {y + q * s / 4:.1f} h{s:.1f}' stroke='#d3b68c' stroke-width='.8' opacity='.6'/>"
    for q in range(4):
        out += f"<path d='M{x + s * ((i * 5 + j * 3 + q * 7) % 9 + .5) / 9:.1f} {y + q * s / 4:.1f} v{s / 4:.1f}' stroke='#d3b68c' stroke-width='.8' opacity='.6'/>"
    return out


def flat(x, y, s, dirty=DUST, cols=range(6), rows=range(4), wall=True, over=None):
    """The flat, or a part of it. `over(i, j, px, py)` can paint on a floor square."""
    cols, rows = list(cols), list(rows)
    w, h = s * len(cols), s * len(rows)
    out = rect(x - 8, y - 8, w + 16, h + 16, 9, "#35486f", extra="filter='url(#soft)'") if wall else ""
    top = ""
    for b, j in enumerate(rows):
        for a, i in enumerate(cols):
            px, py = x + a * s, y + b * s
            out += floor_tile(px, py, s, i, j)
            if PLAN[j][i] == "#":
                top += furniture(px, py, s, FURNITURE[(i, j)])
            else:
                out += over(i, j, px, py) if over else ""
                if (i, j) in dirty:
                    out += dust(px + s / 2, py + s / 2, s, i * 7 + j)
    return out + top


def page(height, title, sub, body):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{height}' viewBox='0 0 {W} {height}'><defs>{DEFS}</defs>"
            + rect(0, 0, W, height, 0, PAPER)
            + t(44, 60, title, 34, 900, INK, extra="letter-spacing='-.4'") + t(44, 91, sub, 19, 400, MUTED) + body + "</svg>")


# ---------------------------------------------------------------- 1  the percept
def percept():
    s, y0 = 78, 162
    xl, xr = 52, 1100 - 52 - 6 * s
    out = t(xl - 6, 140, "What you see", 21, 800) + t(xr - 6, 140, "What the robot senses", 21, 800, TEAL)
    under = dust(xl + 2.5 * s, y0 + .5 * s, 1.28 * s, 3, 34)
    out += flat(xl, y0, s) + under + robot(xl + 2.5 * s, y0 + .5 * s, 21, "#58d5c9", 90)
    # the robot's side: everything is dark except its own square
    cx, cy = xr + 2.5 * s, y0 + .5 * s
    out += flat(xr, y0, s) + dust(cx, cy, 1.28 * s, 3, 34)
    out += f"<mask id='dark'><rect x='{xr - 8}' y='{y0 - 8}' width='{6 * s + 16}' height='{4 * s + 16}' fill='#fff'/><rect x='{cx - s / 2}' y='{cy - s / 2}' width='{s}' height='{s}' rx='9' fill='#000'/></mask>"
    out += f"<clipPath id='room'><rect x='{xr - 8}' y='{y0 - 8}' width='{6 * s + 16}' height='{4 * s + 16}' rx='9'/></clipPath>"
    out += rect(xr - 8, y0 - 8, 6 * s + 16, 4 * s + 16, 9, NIGHT, extra="mask='url(#dark)'")
    out += f"<g clip-path='url(#room)'><g mask='url(#dark)'><circle cx='{cx}' cy='{cy}' r='150' fill='#58d5c9' opacity='.06'/><circle cx='{cx}' cy='{cy}' r='102' fill='#58d5c9' opacity='.10'/></g></g>"
    for j in range(4):
        for i in range(6):
            if abs(i - 2) + j > 1:
                out += t(xr + (i + .5) * s, y0 + (j + .5) * s + 10, "?", 29, 700, "#5d7099", "middle", extra="opacity='.75'")
    out += rect(cx - s / 2, cy - s / 2, s, s, 9, "none", "#58d5c9", 3)
    out += robot(cx, cy, 21, "#58d5c9", 90)
    # open and blocked sides
    for dx, dy, ang in ((-1, 0, 180), (0, 1, 90)):
        out += path(f"M{cx + dx * (s / 2 + 9)} {cy + dy * (s / 2 + 9)} L{cx + dx * (s / 2 + 27)} {cy + dy * (s / 2 + 27)}", "#58d5c9", 5)
        out += head(cx + dx * (s / 2 + 40), cy + dy * (s / 2 + 40), ang, 15, "#58d5c9")
    out += path(f"M{cx + s / 2 + 9} {cy - 25} v50", "#ff9aa6", 6)
    out += path(f"M{cx - 25} {y0 - 4} h50", "#ff9aa6", 6)
    # three answers
    top = y0 + 4 * s + 46
    cards = [("Where am I?", "percept.place", "(2, 0)", "column 2, row 0"),
             ("Is it dirty here?", "percept.dirty", "True", "only this one square"),
             ("Which ways are open?", "percept.free", "('LEFT', 'DOWN')", "a wall above, a sofa on the right")]
    widths, gap = (290, 300, 390), 16
    x = 44
    for (q, name, value, note), w in zip(cards, widths):
        out += rect(x, top, w, 126, 14, "#fff", LINE, 1.4, "filter='url(#soft)'")
        out += t(x + 24, top + 34, q, 19, 800) + t(x + 24, top + 60, name, 16.5, 500, TEAL, family=MONO)
        out += t(x + 24, top + 89, value, 23, 700, INK, family=MONO) + t(x + 24, top + 112, note, 16, 400, MUTED)
        x += w + gap
    return page(top + 158, "You see the whole flat. The robot senses one square.", "One percept gives three short answers. Everything else stays dark: the flat is partially observable.", out)


# ---------------------------------------------------------------- 2  the loop
def face(x, y, k=1):
    """The agent: a small thinking robot head."""
    inner = (path("M0 -74 V-92", "#35486f", 5) + circle(0, -98, 8, "#e9b23c") + rect(-74, -22, 14, 44, 6, "#8b9bb4") + rect(60, -22, 14, 44, 6, "#8b9bb4")
             + rect(-64, -74, 128, 124, 34, "url(#body)", "#8b9bb4", 1.6, "filter='url(#lift)'") + rect(-49, -54, 98, 78, 22, "#131c30")
             + rect(-31, -32, 17, 25, 8, "#58d5c9") + rect(14, -32, 17, 25, 8, "#58d5c9") + path("M-13 6 q13 9 26 0", "#58d5c9", 4))
    return group(inner, x, y, 0, k)


def loop():
    out = ""
    top, bottom, mid = 178, 432, 305
    xl, xr = 252, 848
    # the two sides
    out += rect(44, 128, 452, 356, 20, "#fff", LINE, 1.4) + rect(604, 128, 452, 356, 20, "#fff", LINE, 1.4)
    # wall with two hatches
    out += rect(522, 116, 56, 380, 8, "#35486f", extra="filter='url(#soft)'")
    for q in range(12):
        out += f"<path d='M522 {130 + q * 31} h56 M{536 if q % 2 else 560} {130 + q * 31} v{31 if q < 11 else 22}' stroke='#4d638f' stroke-width='1.4'/>"
    for y, c in ((top, TEAL), (bottom, RED)):
        out += rect(513, y - 33, 74, 66, 12, c) + rect(513, y - 23, 74, 46, 4, "#fff")
    # the track: world -> sense -> decide -> act -> world
    r = (bottom - top) / 2
    out += path(f"M{xl} {top} H{xr}", "#bfe3e4", 18) + path(f"M{xr} {top} A{r} {r} 0 0 1 {xr} {bottom}", "#f3dcb5", 18)
    out += path(f"M{xr} {bottom} H{xl}", "#f3c5cb", 18) + path(f"M{xl} {bottom} A{r} {r} 0 0 1 {xl} {top}", "#cfd7e2", 18)
    for x in (640, 806):
        out += head(x, top, 0, 14, TEAL)
    for x in (770, 460, 300):
        out += head(x, bottom, 180, 14, RED)
    out += head(xr + r, mid + 8, 90, 15, AMBER) + head(xl - r, mid - 8, -90, 15, SLATE)
    # the world
    s = 58
    out += flat(180, 234, s, [(3, 1)], cols=(1, 2, 3), rows=(0, 1)) + dust(180 + 1.5 * s, 234 + .5 * s, 1.25 * s, 3, 30) + robot(180 + 1.5 * s, 234 + .5 * s, 16, "#58d5c9", 90)
    out += t(267, 386, "The world", 22, 900, INK, "middle")
    # the mind
    out += face(848, 302, .78) + t(848, 386, "The agent", 22, 900, INK, "middle")
    out += capsule(413, top, 176, "(2, 0), dirty", TEAL)
    out += capsule(690, bottom, 96, "SUCK", RED)
    out += line_badge(616, 139, 1, TEAL) + t(690, 159, "SENSE", 18, 900, TEAL)
    out += line_badge(898, 139, 2, AMBER) + t(972, 159, "DECIDE", 18, 900, AMBER)
    out += line_badge(340, 448, 3, RED) + t(414, 468, "ACT", 18, 900, RED)
    # three rounds in a row
    y0 = 560
    out += t(44, 538, "Three rounds of the same three lines", 21, 900)
    rounds = [((2, 0), True, "SUCK", "round 3"), ((2, 0), False, "DOWN", "round 4"), ((2, 1), False, "RIGHT", "round 5")]
    for n, (place, dirty, action, name) in enumerate(rounds):
        x = 44 + n * 344
        out += rect(x, y0, 324, 112, 14, "#fff", LINE, 1.4)
        i, j = place
        out += f"<clipPath id='tile{n}'><rect x='{x + 14}' y='{y0 + 14}' width='84' height='84' rx='9'/></clipPath><g clip-path='url(#tile{n})'>"
        out += floor_tile(x + 14, y0 + 14, 84, i, j) + (dust(x + 56, y0 + 56, 100, 14, 26) if dirty else "") + "</g>"
        out += robot(x + 56, y0 + 56, 20, "#58d5c9", {"SUCK": 90, "DOWN": 90, "RIGHT": 0}[action])
        out += t(x + 114, y0 + 33, name, 17, 800, MUTED)
        out += circle(x + 121, y0 + 56, 6, TEAL) + t(x + 135, y0 + 62, f"{place}, {'dirty' if dirty else 'clean'}", 17.5, 600, INK, family=MONO)
        out += circle(x + 121, y0 + 86, 6, RED) + t(x + 135, y0 + 92, action, 17.5, 600, INK, family=MONO)
        if n < 2:
            out += head(x + 340, y0 + 56, 0, 13, SLATE)
    out += lines(44, 708, ["Rounds 3 and 4 happen on the same square, but the percept is new, because the action changed the world.",
                           "That is why line 1 stands inside the loop and not above it."], 18.5, fill=MUTED)
    return page(758, "One loop, two hatches, three lines", "The agent never touches the world directly. A percept comes in through one hatch, an action goes out through the other.", out)


# ---------------------------------------------------------------- 3  the reflex agent as a marble run
def tube(d, w=38):
    return (path(d, "#9fb2cb", w + 5) + path(d, "#eaf1f9", w) + path(d, "#ffffff", w * .3, extra=f"opacity='.85' transform='translate({-w * .16:.1f},{-w * .12:.1f})'"))


def tray(x, y, w, colour):
    return (f"<path d='M{x - w / 2} {y} l12 46 h{w - 24} l12 -46 z' fill='#fff' stroke='{colour}' stroke-width='3' stroke-linejoin='round' filter='url(#lift)'/>")


def reflex():
    out = ""
    cx = 420
    # tubes first, machine parts on top
    out += tube(f"M{cx} 226 V286") + tube(f"M{cx - 54} 340 C{cx - 190} 362 {cx - 236} 400 {cx - 236} 500")
    out += tube(f"M{cx + 54} 340 C{cx + 108} 348 {cx + 150} 356 {cx + 150} 392") + tube(f"M{cx + 150} 530 V560")
    # funnel
    out += f"<path d='M{cx - 92} 152 H{cx + 92} L{cx + 26} 232 H{cx - 26} Z' fill='url(#glass)' stroke='#9fb2cb' stroke-width='2.5' stroke-linejoin='round'/>"
    out += marble(cx - 28, 162, 20, "teal") + marble(cx + 25, 160, 20, "slate")
    out += path(f"M{cx - 112} 158 H{cx - 130}", TEAL, 2.5) + t(cx - 140, 152, "a percept", 18.5, 800, TEAL, "end") + t(cx - 140, 176, "from a dirty square", 17, 400, MUTED, "end")
    out += path(f"M{cx + 112} 158 H{cx + 130}", SLATE, 2.5) + t(cx + 140, 152, "a percept", 18.5, 800, SLATE) + t(cx + 140, 176, "from a clean square", 17, 400, MUTED)
    # the gate
    out += f"<path d='M{cx} 270 L{cx + 94} 330 L{cx} 390 L{cx - 94} 330 Z' fill='#fff' stroke='{AMBER}' stroke-width='3.5' stroke-linejoin='round' filter='url(#soft)'/>"
    out += t(cx, 338, "dirty?", 25, 900, AMBER, "middle")
    out += t(cx - 124, 333, "True", 18, 600, INK, "end", MONO) + t(cx + 112, 327, "False", 18, 600, INK, "start", MONO)
    out += line_badge(cx - 32, 404, 1, AMBER)
    out += marble(cx - 208, 408, 17, "teal")
    # left tray
    out += marble(cx - 236, 516, 19, "red") + tray(cx - 236, 516, 150, RED) + t(cx - 236, 546, "SUCK", 20, 700, RED, "middle", MONO)
    out += line_badge(cx - 268, 576, 2, RED)
    # the wheel of free directions
    wx, wy, r = cx + 150, 460, 74
    out += circle(wx, wy + 4, r + 9, INK, extra="opacity='.14' filter='url(#blur)'") + circle(wx, wy, r + 9, "#35486f")
    for q, (name, ang, free) in enumerate((("RIGHT", 0, True), ("DOWN", 90, True), ("LEFT", 180, False), ("UP", 270, True))):
        a0, a1 = math.radians(ang - 45), math.radians(ang + 45)
        out += (f"<path d='M{wx} {wy} L{wx + r * math.cos(a0):.1f} {wy + r * math.sin(a0):.1f} A{r} {r} 0 0 1 {wx + r * math.cos(a1):.1f} {wy + r * math.sin(a1):.1f} Z' "
                f"fill='{'#fff' if free else '#c9d2de'}' stroke='#35486f' stroke-width='2'/>")
        mx, my = wx + 48 * math.cos(math.radians(ang)), wy + 48 * math.sin(math.radians(ang))
        if free:
            hot = name == "UP"
            ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            out += path(f"M{mx - 11 * ux:.1f} {my - 11 * uy:.1f} L{mx + 4 * ux:.1f} {my + 4 * uy:.1f}", RED if hot else SLATE, 5) + head(mx + 16 * ux, my + 16 * uy, ang, 14, RED if hot else SLATE)
        else:
            out += path(f"M{mx - 8} {my - 8} l16 16 m0 -16 l-16 16", "#8292a8", 4)
    out += circle(wx, wy, 14, "#35486f") + circle(wx, wy, 5, "#e9b23c")
    out += f"<path d='M{wx - 11} {wy - r - 20} h22 l-11 22 z' fill='#e9b23c' stroke='#fff' stroke-width='2'/>"
    out += line_badge(wx + 100, wy - 48, 3, RED) + lines(wx + 100, wy + 4, ["A spin picks one", "open direction."], 18, fill=INK) + t(wx + 100, wy + 52, "LEFT is blocked here.", 17, 400, MUTED)
    out += marble(wx, 572, 19, "red") + tray(wx, 572, 150, RED) + t(wx, 602, "UP", 20, 700, RED, "middle", MONO)
    # the empty drawer
    x, y = 826, 152
    out += rect(x, y, 230, 250, 16, "#fff", LINE, 1.4, "filter='url(#soft)'")
    out += rect(x + 35, y + 26, 160, 52, 6, "#8d6a4f") + rect(x + 41, y + 32, 148, 40, 3, "#3a2a20")
    out += f"<path d='M{x + 41} {y + 72} h148 l18 34 h-184 z' fill='#c49a73'/><path d='M{x + 49} {y + 72} h132 l12 25 h-156 z' fill='#5a4232'/>"
    out += rect(x + 23, y + 104, 184, 30, 5, "#a97c56") + rect(x + 96, y + 114, 38, 8, 4, "#e9d3b4")
    out += t(x + 115, y + 166, "The memory drawer", 19, 900, INK, "middle") + lines(x + 115, y + 191, ["is always empty. The next", "marble meets the same", "machine again."], 17, fill=MUTED, anchor="middle")
    return page(654, "A reflex agent is a marble run", "Drop a percept in at the top. An action comes out at the bottom. Nothing stays inside.", out)


# ---------------------------------------------------------------- 4  memory: paint and cards
def arrow_card(x, y, name, w=78, colour=INDIGO, tilt=0, text=True):
    ang = {"RIGHT": 0, "DOWN": 90, "LEFT": 180, "UP": 270}[name]
    ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    inner = rect(-w / 2, -24, w, 48, 8, "#fff", colour, 2.4, "filter='url(#lift)'")
    ax = 0 if not text else 0
    inner += path(f"M{ax - 12 * ux:.1f} {-12 * uy:.1f} L{ax + 3 * ux:.1f} {3 * uy:.1f}", colour, 6) + head(ax + 16 * ux, 16 * uy, ang, 15, colour)
    return group(inner, x, y, tilt)


def pile(x, y, cards, under):
    """A pile of cards seen from the front: `under` hidden cards and the visible top ones."""
    out = f"<ellipse cx='{x}' cy='{y + 27}' rx='54' ry='8' fill='{INK}' opacity='.14'/>"
    for q in range(under):
        out += rect(x - 39, y + 16 - q * 6, 78, 9, 3, "#fff", "#8d80dd", 1.6)
    if cards:
        out += arrow_card(x, y - under * 6 + 2, cards[-1])
    return out


def memory():
    out, s, y0, pw, gap = "", 66, 176, 244, 13
    known = {(0, 0), (1, 0), (2, 0), (2, 1), (3, 1), (4, 1), (5, 1), (5, 0)}
    frames = [dict(title="Something new: go", cols=(3, 4, 5), at=(5, 0), look=180, known=known, dirty=[(4, 0), (5, 2)], new=[(4, 0)], move="LEFT"),
              dict(title="Dead end", cols=(3, 4, 5), at=(4, 0), look=180, known=known | {(4, 0)}, dirty=[(5, 2)], new=[], move="RIGHT"),
              dict(title="One more card back", cols=(3, 4, 5), at=(5, 0), look=90, known=known | {(4, 0)}, dirty=[(5, 2)], new=[], move="DOWN"),
              dict(title="The pile is empty", cols=(0, 1, 2), at=(0, 0), look=90, known={(i, j) for i in range(6) for j in range(4)}, dirty=[], new=[], move=None)]
    texts = [["Put a LEFT card on the pile,", "then move left."],
             ["Nothing new. Take the top", "card, do the opposite."],
             ["Take UP off, so move down.", "Below, new floor is waiting."],
             ["Nothing new, no card left.", "What should it do now?"]]
    for n, f in enumerate(frames):
        x = 44 + n * (pw + gap)
        out += rect(x, 126, pw, 482, 16, "#fff", LINE, 1.4, "filter='url(#soft)'")
        out += circle(x + 29, 151, 14, INK) + t(x + 29, 157, str(n + 1), 17, 900, "#fff", "middle") + t(x + 52, 158, f["title"], 19.5, 900)
        mx = x + (pw - 3 * s) / 2

        def over(i, j, px, py, f=f):
            if (i, j) in f["known"]:
                return rect(px + 3, py + 3, s - 6, s - 6, 8, "#c9c1f3", extra="opacity='.9'")
            if (i, j) in f["new"]:
                return rect(px + 4, py + 4, s - 8, s - 8, 8, "#fff", "#d98a00", 3.5, "fill-opacity='.55' stroke-dasharray='9 6'")
            return ""

        out += flat(mx, y0 + 10, s, f["dirty"], f["cols"], (0, 1, 2), over=over)
        rx, ry = mx + (f["at"][0] - f["cols"][0] + .5) * s, y0 + 10 + (f["at"][1] + .5) * s
        if f["move"]:
            ux, uy = {"LEFT": (-1, 0), "RIGHT": (1, 0), "DOWN": (0, 1)}[f["move"]]
            ang = {"LEFT": 180, "RIGHT": 0, "DOWN": 90}[f["move"]]
            out += path(f"M{rx + ux * 26} {ry + uy * 26} L{rx + ux * 44} {ry + uy * 44}", "#fff", 11) + head(rx + ux * 64, ry + uy * 64, ang, 21, "#fff")
            out += path(f"M{rx + ux * 26} {ry + uy * 26} L{rx + ux * 46} {ry + uy * 46}", RED, 6) + head(rx + ux * 61, ry + uy * 61, ang, 16, RED)
        out += robot(rx, ry, 21, "#a99ee6", f["look"])
        # the pile of cards
        px, py = x + 76, 506
        if n == 0:
            out += pile(px, py, ["UP"], 6) + arrow_card(x + 178, 452, "LEFT", tilt=8) + path(f"M{x + 160} 420 C{x + 145} 400 {x + 108} 404 {x + 88} 428", MUTED, 3) + head(x + 82, 436, 125, 12, MUTED)
        elif n == 1:
            out += pile(px, py, ["UP"], 6) + arrow_card(x + 178, 466, "LEFT", tilt=10) + path(f"M{x + 88} 430 C{x + 108} 402 {x + 145} 400 {x + 164} 424", MUTED, 3) + head(x + 169, 433, 62, 12, MUTED)
        elif n == 2:
            out += pile(px, py, ["RIGHT"], 5) + arrow_card(x + 178, 466, "UP", tilt=10) + path(f"M{x + 88} 434 C{x + 108} 404 {x + 145} 400 {x + 164} 424", MUTED, 3) + head(x + 169, 433, 62, 12, MUTED)
        else:
            out += rect(x + 72, 482, 100, 50, 8, "none", "#a99ee6", 2.4, "stroke-dasharray='8 7'")
            out += t(x + 122, 518, "?", 30, 900, INDIGO, "middle") + line_badge(x + 90, 436, 3, INDIGO)
        out += lines(x + 18, 567, texts[n], 16.6, 22, fill=INK)
    # what the pictures mean
    y = 634
    out += rect(46, y, 38, 38, 8, "#c9c1f3", "#8d80dd", 1.5)
    out += t(98, y + 14, "Painted:", 17.5) + t(170, y + 14, "self.visited", 17, 600, INDIGO, family=MONO)
    out += line_badge(98, y + 22, 1, INDIGO) + t(172, y + 42, "paints the floor.", 17, 400, MUTED)
    out += rect(386, y, 38, 38, 8, "#fff", "#d98a00", 3.2, "stroke-dasharray='8 6'")
    out += t(438, y + 14, "New: not painted yet", 17.5) + line_badge(438, y + 22, 2, INDIGO) + t(512, y + 42, "keeps only these ways.", 17, 400, MUTED)
    out += arrow_card(760, y + 20, "LEFT", 58) + t(804, y + 14, "Cards:", 17.5) + t(862, y + 14, "self.trail", 17, 600, INDIGO, family=MONO)
    out += t(804, y + 42, "Last card on, first card off.", 17, 400, MUTED)
    return page(706, "Memory is paint on the floor and a pile of cards", "Steps 12, 14, 15 and 47 of the memory agent in flat 1. You will see the same moments in your own run.", out)


# ---------------------------------------------------------------- 5  two judges
def receipt(x, y, w, h):
    zig = "".join(f"l{w / 22:.2f} {7 if q % 2 else -7}" for q in range(22))
    return f"<path d='M{x} {y} h{w} v{h} " + "".join(f"l{-w / 22:.3f} {9 if q % 2 == 0 else -9}" for q in range(22)) + "z' fill='#fffdf8' filter='url(#soft)'/>"


def rosette(x, y, colour="#d98a00"):
    pts = " ".join(f"{(34 if q % 2 else 28) * math.cos(q * math.pi / 14):.1f},{(34 if q % 2 else 28) * math.sin(q * math.pi / 14):.1f}" for q in range(28))
    return group(f"<path d='M-16 18 L-24 58 L-9 48 L0 60 L9 48 L24 58 L16 18 Z' fill='#b96c00'/><polygon points='{pts}' fill='{colour}' filter='url(#lift)'/>"
                 + circle(0, 0, 21, "#fff6e0") + t(0, 7, "1st", 19, 900, "#8a5200", "middle"), x, y, 8, .8)


def photo(x, y, s, body, caption, note, code):
    w, h = 6 * s + 24, 4 * s + 24
    return (rect(x, y, w, h + 56, 4, "#fff", extra="filter='url(#soft)'") + group(body, x + 12, y + 12)
            + t(x + 14, y + h + 20, caption, 19, 900) + t(x + w - 14, y + h + 20, code, 15.5, 500, INDIGO, "end", MONO) + t(x + 14, y + h + 43, note, 16.5, 400, MUTED))


def judges():
    s = 45
    tidy = flat(0, 0, s, [], wall=False) + robot(.5 * s, .5 * s, 16, "#b9c6d8")
    swirl = "".join(path(f"M{.5 * s + r * math.cos(a):.1f} {.5 * s + r * math.sin(a):.1f} A{r} {r} 0 0 1 {.5 * s + r * math.cos(a + 1.5):.1f} {.5 * s + r * math.sin(a + 1.5):.1f}", RED, 2.6, extra="opacity='.75'")
                    for r, a in ((21, .2), (21, 2.3), (21, 4.4), (28, .6)))
    greedy = flat(0, 0, s, DUST, wall=False) + swirl + robot(.5 * s, .5 * s, 16, "#ff7a88")
    out = photo(44, 128, s, tidy, "Tidy", "cleans 8 squares, stops at step 47", "MemoryAgent")
    out += photo(44, 410, s, greedy, "Greedy", "sucks 80 times on one clean square", "always_suck")

    def bill(x, name, rule, code, rows, winner):
        w = 342
        o = receipt(x, 128, w, 536) + t(x + w / 2, 172, name, 25, 900, INK, "middle") + t(x + w / 2, 199, rule, 17.5, 400, MUTED, "middle")
        o += t(x + w / 2, 227, code, 14.8, 500, INDIGO, "middle", MONO)
        yy = 246
        for who, items, total in rows:
            win = who == winner
            o += f"<path d='M{x + 22} {yy} h{w - 44}' stroke='#b9c6d8' stroke-width='1.6' stroke-dasharray='5 5'/>"
            o += t(x + 24, yy + 33, who, 21, 900)
            for q, (a, b) in enumerate(items):
                o += t(x + 24, yy + 64 + q * 27, a, 17.5, 400, INK, family=MONO) + t(x + w - 24, yy + 64 + q * 27, b, 17.5, 400, INK, "end", MONO)
            o += rect(x + 16, yy + 130, w - 32, 50, 8, "#fff1cf" if win else "#eef2f8")
            o += t(x + 28, yy + 162, "score", 18, 800) + t(x + w - 28, yy + 164, total, 27, 900, INK, "end")
            if win:
                o += rosette(x + w / 2 + 18, yy + 148)
            yy += 200
        return o

    minus = "−"
    out += bill(358, "Judge A", "pays for clean squares, steps cost", "10 * cleaned - 1 * steps",
                [("Tidy", [("8 clean x 10", "80"), ("47 steps x 1", minus + "47")], "33"),
                 ("Greedy", [("0 clean x 10", "0"), ("80 steps x 1", minus + "80")], minus + "80")], "Tidy")
    out += bill(714, "Judge B", "pays for every use of the suction", "10 * sucks",
                [("Tidy", [("8 sucks x 10", "80")], "80"), ("Greedy", [("80 sucks x 10", "800")], "800")], "Greedy")
    return page(704, "Same day, two judges, two winners", "Both robots worked in flat 1. Nothing changed except the performance measure.", out)


# ---------------------------------------------------------------- 6  expected score: melt the ice
def melt():
    base, k = 520, 3.1   # score 0 stands at y = base, one point is k pixels high
    Y = lambda v: base - v * k
    routes = {"A": [(0.61, 67), (0.27, 61), (0.12, 23)], "B": [(0.73, 73), (0.23, 67), (0.04, 10)], "C": [(0.84, 81), (0.15, 65), (0.01, 15)]}
    mean = {r: sum(p * v for p, v in o) for r, o in routes.items()}
    out = ""
    for v in (0, 25, 50, 75, 100):
        out += f"<path d='M84 {Y(v)} H1062' stroke='#dde5ef' stroke-width='1.3'/>" + t(74, Y(v) + 6, str(v), 16, 400, MUTED, "end")
    out += t(44, 182, "score", 16.5, 700, MUTED)

    def glass(x, w):
        return path(f"M{x - 5} {Y(100) - 6} V{base + 1} Q{x - 5} {base + 7} {x + 3} {base + 7} H{x + w - 3} Q{x + w + 5} {base + 7} {x + w + 5} {base + 1} V{Y(100) - 6}", "#8ea3bf", 4.5)

    def blocks(x, w, data, solid):
        o, at = "", x
        for p, v in data:
            bw, h = p * w, v * k
            if solid:
                o += rect(at + 1, Y(v), bw - 2, h, 4, "url(#ice)", "#7db4dc", 1.6)
                o += path(f"M{at + 6} {Y(v) + 7} H{at + bw - 7}", "#fff", 3.4) + (path(f"M{at + 7} {Y(v) + 16} V{Y(v) + h * .4}", "#fff", 3, extra="opacity='.8'"))
                if bw > 60:
                    o += path(f"M{at + bw * .62} {Y(v) + h * .52} l{bw * .16} {-h * .1} M{at + bw * .68} {Y(v) + h * .6} l{bw * .1} {-h * .07}", "#fff", 2.4, extra="opacity='.9'")
            else:
                o += rect(at + .8, Y(v), max(1.2, bw - 1.6), h, 3, "none", "#1d4f8f", 1.7, "stroke-dasharray='5 5' opacity='.62'")
            at += bw
        return o

    def water(x, w, level, hot=False):
        y = Y(level)
        o = f"<path d='M{x - 3} {y} q{(w + 6) / 8} -5 {(w + 6) / 4} 0 t{(w + 6) / 4} 0 t{(w + 6) / 4} 0 t{(w + 6) / 4} 0 V{base + 5} H{x - 3} Z' fill='url(#water)' opacity='{1 if hot else .72}'/>"
        rng = random.Random(int(x))
        for _ in range(int(w / 22)):
            o += circle(x + rng.uniform(.08, .92) * w, rng.uniform(y + 30, base - 14), rng.uniform(2, 5), "#fff", extra="opacity='.35'")
        return o

    # route A as ice, then as water
    x1, x2, w = 100, 452, 270
    out += glass(x1, w) + blocks(x1, w, routes["A"], True)
    at = x1
    for (p, v), name in zip(routes["A"], ("on time", "delayed", "incident")):
        bw, c = p * w, at + p * w / 2
        out += t(c, Y(v) - 10, str(v), 20, 900, INK, "middle")
        out += t(c + (10 if name == "incident" else 0), base + 30, f"{p}", 18, 800, INK, "middle") + t(c + (16 if name == "incident" else -4 if name == "delayed" else 0), base + 52, name, 16.5, 400, MUTED, "middle")
        at += bw
    out += t(x1, 150, "1  Freeze", 21, 900) + t(x1 + 101, 150, "one block per outcome", 17.5, 400, MUTED)
    out += path("M396 356 H424", "#d98a00", 7) + head(442, 356, 0, 19, "#d98a00")
    sun = "".join(path(f"M{413 + 21 * math.cos(q * math.pi / 4):.1f} {306 + 21 * math.sin(q * math.pi / 4):.1f} L{413 + 28 * math.cos(q * math.pi / 4):.1f} {306 + 28 * math.sin(q * math.pi / 4):.1f}", "#e9b23c", 4) for q in range(8))
    out += circle(413, 306, 14, "#e9b23c") + sun
    out += water(x2, w, mean["A"]) + blocks(x2, w, routes["A"], False) + glass(x2, w)
    out += t(x2, 150, "2  Melt", 21, 900) + t(x2 + 80, 150, "the ice fills the tank", 17.5, 400, MUTED)
    out += rect(x2 + w / 2 - 78, Y(30) - 42, 156, 82, 12, "#1f5ca8") + t(x2 + w / 2, Y(30), "60.1", 40, 900, "#fff", "middle") + t(x2 + w / 2, Y(30) + 25, "expected score", 18, 700, "#fff", "middle")
    out += t(x2 + w / 2, base + 34, "A main road", 18.5, 800, INK, "middle")
    # the other two routes
    out += t(786, 150, "3  Compare", 21, 900) + t(786 + 115, 150, "the levels", 17.5, 400, MUTED)
    for x, r, name in ((786, "B", "B park path"), (922, "C", "C tunnel")):
        ww = 118
        out += water(x, ww, mean[r], r == "C") + blocks(x, ww, routes[r], False) + glass(x, ww)
        out += rect(x + ww / 2 - 40, Y(30) - 33, 80, 46, 10, "#1f5ca8") + t(x + ww / 2, Y(30), f"{mean[r]:.1f}", 30, 900, "#fff", "middle") + t(x + ww / 2, base + 34, name, 18.5, 800, INK, "middle")
    fx, fy = 1029, Y(mean["C"])
    out += path(f"M{fx + 16} {fy} V{fy - 62}", INK, 3.4) + f"<path d='M{fx + 16} {fy - 62} h-92 l12 15 l-12 15 h92 z' fill='{AMBER}'/>" + t(fx - 24, fy - 41, "highest", 16.5, 900, "#fff", "middle")
    out += circle(fx + 16, fy, 5, INK)
    # the two lines of code
    y = 602
    out += rect(44, y, 506, 92, 14, "#fff", LINE, 1.4) + line_badge(62, y + 18, 1, "#2a6fc0", "The area of one block")
    out += t(62, y + 74, "Width is the probability, height is the score.", 17.5, 400, MUTED)
    out += rect(566, y, 490, 92, 14, "#fff", LINE, 1.4) + line_badge(584, y + 18, 2, AMBER, "Is this level higher than the best so far?")
    out += t(584, y + 74, "The agent keeps the route with the highest level.", 17.5, 400, MUTED)
    return page(722, "Expected score: melt the ice and read the level", "A wide block is a likely outcome. A high block is a good one. The amount of ice never changes, only its shape.", out)


PICTURES = {"1_percept": percept, "2_loop": loop, "3_reflex": reflex, "4_memory": memory, "5_judges": judges, "6_expected": melt}


def render(only=(), pictures=None, out=OUT):
    browser = next((p for p in map(shutil.which, ("google-chrome", "chromium", "chromium-browser", "chrome")) if p), None)
    if not browser:
        sys.exit("Chrome or Chromium is needed to render the pictures.")
    out.mkdir(parents=True, exist_ok=True)
    for name, draw in (pictures or PICTURES).items():
        if only and name not in only:
            continue
        svg = draw()
        height = int(svg.split("height='", 1)[1].split("'", 1)[0])
        with tempfile.TemporaryDirectory() as tmp:
            page_file, shot = Path(tmp) / "p.html", Path(tmp) / "p.png"
            page_file.write_text(f"<!doctype html><meta charset='utf-8'><style>html,body{{margin:0}}svg{{display:block}}</style>{svg}", encoding="utf-8")
            subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp}/profile", "--force-device-scale-factor=1.8",
                            f"--window-size={W},{height}", f"--screenshot={shot}", page_file.as_uri()], check=True, capture_output=True, timeout=90)
            data = shot.read_bytes()
        kind = "webp" if name.startswith("slide_") else "png"
        try:
            from PIL import Image
            small = BytesIO()
            full = Image.open(BytesIO(data)).convert("RGB")
            if kind == "webp":  # a slide picture is only used inside a web page, and WebP keeps all colours
                full.save(small, "WEBP", quality=90, method=6)
            else:  # a notebook picture: fewer colours make the PNG about four times smaller
                full.quantize(palette=full.quantize(256, method=Image.Quantize.MAXCOVERAGE, kmeans=3), dither=Image.Dither.FLOYDSTEINBERG).save(small, "PNG", optimize=True)
            data = small.getvalue()
        except ImportError:
            if kind == "webp":
                sys.exit("Pillow is needed for the slide pictures: pip install pillow")
        (out / f"{name}.{kind}").write_bytes(data)
        print(f"{name}.{kind}  {W}x{height}  {len(data) // 1024} KB")


if __name__ == "__main__":
    render(sys.argv[1:])

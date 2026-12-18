"""The infographics of the extension lab with the restaurant agents and of the reinforcement learning slides.

Uses the drawing kit of chapter2_lab90_art.py and saves the files in scripts/chapter2/lab04/ (PNG for the notebook, WebP for slides).
Run this script only after changing a picture. It needs Chrome or Chromium.
"""
import math
import sys
from pathlib import Path

from chapter2_lab90_art import (AMBER, INDIGO, INK, LINE, MONO, MUTED, RED, SLATE, TEAL, W, capsule, circle, dust, face, floor_tile,
                                group, head, line_badge, lines, page, path, rect, receipt, render, robot, t)

OUT = Path(__file__).resolve().parent / "chapter2" / "lab04"
BLUE = "#2a6fc0"


def pill(x, y, text, fill, w=None):
    w = w or 26 + len(text) * 9
    return rect(x, y, w, 30, 15, fill) + t(x + w / 2, y + 20.5, text, 16.5, 800, "#fff", "middle")


def bowl(x, y, k=1, steam=True):
    momo = "".join(f"<ellipse cx='{mx}' cy='{my}' rx='8.5' ry='6.5' fill='#fdf3df' stroke='#d9c094' stroke-width='1.2'/><path d='M{mx - 4} {my - 3} q4 -4 8 0 M{mx} {my - 6} v5' stroke='#d9c094' stroke-width='1.2' fill='none'/>"
                   for mx, my in ((-9, -9), (9, -9), (0, -13)))
    wisps = "".join(f"<path d='M{i * 8} -24 q6 -7 0 -14 q-5 -6 1 -12' stroke='#9fb2cb' stroke-width='2.2' fill='none' stroke-linecap='round' opacity='.75'/>" for i in (-1, 0, 1)) if steam else ""
    return group(f"{wisps}{momo}<path d='M-20 -7 C-18 9 18 9 20 -7 Z' fill='#c93a2b'/><path d='M-17 -2 C-8 4 8 4 17 -2' stroke='#f6c9a8' stroke-width='2' fill='none'/>", x, y, 0, k)


def waiter(x, y, k=1, eye="#58d5c9", tray=True, look=0):
    """The waiter robot from the front, standing on (x, y)."""
    body = ("<ellipse cx='0' cy='3' rx='25' ry='9' fill='#1c2b4b' opacity='.18'/><ellipse cx='0' cy='0' rx='19' ry='7.5' fill='#27365a'/>"
            "<path d='M-18 -3 C-23 -34 -19 -52 0 -52 C19 -52 23 -34 18 -3 C10 4 -10 4 -18 -3 Z' fill='url(#body)' stroke='#8b9bb4' stroke-width='1.2'/>"
            "<rect x='-14.5' y='-45' width='29' height='19' rx='8' fill='#131c30'/>"
            f"<rect x='{-9 + look}' y='-41' width='5.5' height='9' rx='2.6' fill='{eye}'/><rect x='{3.5 + look}' y='-41' width='5.5' height='9' rx='2.6' fill='{eye}'/>"
            "<path d='M0 -21 L-8 -25 V-17 Z M0 -21 L8 -25 V-17 Z' fill='#c93a2b'/>")
    arm = ("<path d='M18 -27 Q31 -33 27 -57' stroke='#8b9bb4' stroke-width='4.5' fill='none' stroke-linecap='round'/>"
           "<ellipse cx='18' cy='-58' rx='26' ry='6' fill='#7f8fa8'/><ellipse cx='18' cy='-60' rx='26' ry='6' fill='#dfe6f0'/>" + bowl(18, -62, .78)) if tray else ""
    return group(body + arm, x, y, 0, k)


def bubble(x, y, w, rows, tail="left", fill="#fff", size=18, colour=INK):
    h = 22 + len(rows) * size * 1.36
    tx = x + 34 if tail == "left" else x + w - 34
    return (f"<g filter='url(#lift)'><rect x='{x}' y='{y}' width='{w}' height='{h:.0f}' rx='14' fill='{fill}'/>"
            f"<path d='M{tx - 11} {y + h - 2:.0f} l{4 if tail == 'left' else 18} 20 l18 -20 z' fill='{fill}'/></g>" + lines(x + 17, y + 13 + size, rows, size, fill=colour))


def guest(x, y, k=1, shirt="#2f7f86", smile=True):
    mouth = "<path d='M-5 -46 q5 5 10 0' stroke='#2a1d18' stroke-width='1.8' fill='none' stroke-linecap='round'/>" if smile else "<path d='M-4 -45 h8' stroke='#2a1d18' stroke-width='1.8'/>"
    return group(f"<path d='M-21 0 C-21 -36 21 -36 21 0 Z' fill='{shirt}'/><circle cx='0' cy='-50' r='14' fill='#d9a077'/>"
                 f"<path d='M-14.5 -51 A14.5 14.5 0 0 1 14.5 -51 Q6 -57 -14.5 -51 Z' fill='#2a1d18'/><circle cx='-5' cy='-50' r='1.7' fill='#2a1d18'/><circle cx='5' cy='-50' r='1.7' fill='#2a1d18'/>{mouth}", x, y, 0, k)


# ---------------------------------------------------------------- 1  three agents
def three():
    out = ""
    cols = [("Part 1", "The rule waiter", AMBER, "#fdf1dc", "You write every rule.", ["It knows only the words", "that you thought of."]),
            ("Part 2", "The language waiter", INDIGO, "#ebe8fb", "A model has read a lot of text.", ["You describe the tools.", "It chooses one."]),
            ("Part 3", "The learning waiter", TEAL, "#dff1f1", "It collects points.", ["You choose the points.", "It finds the way."])]
    w, gap, y0 = 326, 17, 126
    for n, (part, name, colour, tint, how, rows) in enumerate(cols):
        x = 44 + n * (w + gap)
        out += rect(x, y0, w, 466, 18, "#fff", LINE, 1.4, "filter='url(#soft)'")
        out += f"<path d='M{x} {y0 + 18} a18 18 0 0 1 18 -18 h{w - 36} a18 18 0 0 1 18 18 v222 h{-w} z' fill='{tint}'/>"
        out += pill(x + 18, y0 + 16, part, colour)
        floor = y0 + 226
        out += f"<path d='M{x} {floor} h{w}' stroke='{colour}' stroke-width='2' opacity='.35'/>"
        if n == 0:
            out += waiter(x + 82, floor - 6, 1.62, "#e9b23c", look=2)
            bx, by = x + 170, y0 + 62
            out += f"<g filter='url(#lift)'><rect x='{bx}' y='{by}' width='140' height='152' rx='8' fill='#fff'/><rect x='{bx}' y='{by}' width='13' height='152' rx='5' fill='{AMBER}'/></g>"
            for q, (a, b) in enumerate((("menu", "show it"), ("table", "find one"), ("bill", "add it up"))):
                yy = by + 33 + q * 43
                out += t(bx + 24, yy, f"if “{a}”", 16.5, 700, INK) + head(bx + 37, yy + 14, 0, 9, AMBER) + t(bx + 43, yy + 19, b, 16, 400, MUTED)
        elif n == 1:
            out += waiter(x + 82, floor - 6, 1.62, "#a99ee6", look=2)
            for q, (word, dx, dy, size, op) in enumerate((("hungry", 176, 66, 21, 1), ("eat", 264, 74, 17, .6), ("dishes", 168, 101, 18, .75), ("menu", 236, 110, 25, 1), ("order", 176, 138, 23, 1),
                                                          ("thukpa", 244, 146, 17, .65), ("pay", 172, 170, 18, .7), ("check", 216, 182, 21, 1), ("bill", 276, 176, 18, .75), ("sit", 176, 205, 17, .6), ("table", 222, 213, 20, .95))):
                out += t(x + dx, y0 + dy, word, size, 800, INDIGO, extra=f"opacity='{op}'")
        else:
            cells = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (3, 2)]
            s = 47
            gx, gy = x + 124, y0 + 68
            for j in range(3):
                for i in range(4):
                    wet = (i, j) in ((1, 1), (3, 1))
                    depth = cells.index((i, j)) / 5 if (i, j) in cells else None
                    fill = "#fff" if depth is None else ["#e4e0fa", "#cfc8f5", "#b4a9ee", "#9486e0", "#7463d2", "#5a49c6"][cells.index((i, j))]
                    out += rect(gx + i * s + 1.5, gy + j * s + 1.5, s - 3, s - 3, 7, fill)
                    if wet:
                        out += f"<ellipse cx='{gx + i * s + s / 2}' cy='{gy + j * s + s / 2}' rx='17' ry='13' fill='#5fb0e6'/><ellipse cx='{gx + i * s + s / 2 - 3}' cy='{gy + j * s + s / 2 - 2}' rx='9' ry='6' fill='#a5d6f4'/>"
            for (i, j), label in zip(cells, ("", "−1", "−1", "−1", "−1", "+20")):
                if label:
                    out += t(gx + (i + .5) * s, gy + (j + .5) * s + 7, label, 17, 800, "#fff" if cells.index((i, j)) > 2 else INK, "middle")
            out += waiter(x + 48, floor - 6, 1.3, look=2)
        out += t(x + 20, floor + 41, name, 24, 900, INK) + t(x + 20, floor + 72, how, 18.5, 700, colour) + lines(x + 20, floor + 104, rows, 18, fill=MUTED)
        fails = [["It fails when a customer", "uses other words."], ["It can misunderstand, or", "promise what is not true."], ["At the start it fails a lot.", "It needs many tries."]][n]
        out += f"<path d='M{x + 20} {floor + 152} h{w - 40}' stroke='{LINE}' stroke-width='1.5'/>" + lines(x + 20, floor + 181, fails, 18, fill=INK)
    return page(626, "One restaurant, three waiters", "Two talk to the customers and one carries the food. Each gets its knowledge in a different way.", out)


# ---------------------------------------------------------------- 2  the rule waiter at work
def rules():
    out = ""
    y = 318
    # the customer
    out += rect(44, 128, 250, 316, 18, "#fff", LINE, 1.4) + guest(169, 420, 1.75) + bubble(66, 152, 206, ["“A table for 4,", "please.”"], size=20)
    out += head(330, y, 0, 16, TEAL) + path(f"M300 {y} H316", TEAL, 6)
    # the decision: a card file
    x0 = 340
    out += rect(x0, 128, 366, 316, 18, "#fff", LINE, 1.4) + pill(x0 + 18, 144, "Task 1", AMBER) + t(x0 + 106, 165, "DECIDE: the first rule that fits", 17.5, 800, AMBER)
    for q, (word, tool, hit) in enumerate((("menu", "show_menu", 0), ("table", "find_table", 1), ("order", "order_food", 2), ("bill", "get_bill", 2))):
        yy = 190 + q * 61
        on = hit == 1
        dim = "opacity='.42'" if hit == 2 else ""
        out += (f"<g {dim}>" + rect(x0 + 18, yy, 330, 50, 10, "#fff1cf" if on else "#f3f6fb", AMBER if on else LINE, 3 if on else 1.4)
                + t(x0 + 34, yy + 31, f"“{word}” in text?", 18, 800 if on else 500) + path(f"M{x0 + 196} {yy + 25} h14", AMBER if on else MUTED, 3) + head(x0 + 222, yy + 25, 0, 10, AMBER if on else MUTED)
                + t(x0 + 230, yy + 31, tool, 16.5, 700 if on else 500, INK, family=MONO) + "</g>")
        if hit == 0:
            out += path(f"M{x0 + 338} {yy + 18} l-13 13 m0 -13 l13 13", MUTED, 3)
    out += head(742, y, 0, 16, RED) + path(f"M712 {y} H728", RED, 6)
    # the action
    x1 = 752
    out += rect(x1, 128, 304, 316, 18, "#fff", LINE, 1.4) + pill(x1 + 18, 144, "Task 2", RED) + t(x1 + 106, 165, "ACT: run the tool", 17.5, 800, RED)
    out += capsule(x1 + 152, 212, 262, "find_table(people=4)", RED, 17, 40)
    for q, (seats, name) in enumerate(((2, "1"), (4, "2"), (4, "3"), (6, "4"))):
        cx, cy = x1 + 54 + q * 66, 296
        good = q == 1
        for a in range(seats):
            ang = math.pi * 2 * a / seats + .4
            out += circle(cx + 25 * math.cos(ang), cy + 25 * math.sin(ang), 7, "#3a4f85" if good else "#c3cedd")
        out += circle(cx, cy, 20, "#a9703d" if good else "#dcd3c8", AMBER if good else "none", 4) + t(cx, cy + 7, name, 19, 900, "#fff" if good else MUTED, "middle")
    out += bubble(x1 + 18, 352, 268, ["Table 2 is free. It has 4 seats."], "right", "#fdecef", 17)
    # what it cannot do
    out += rect(44, 474, 1012, 116, 18, "#fff", LINE, 1.4) + guest(98, 574, 1.05, "#8a5aa8", False)
    out += bubble(142, 494, 420, ["“There are 3 of us. Where can we sit?”"], size=20)
    out += path("M590 532 H640", MUTED, 4) + head(654, 532, 0, 13, MUTED)
    out += t(676, 525, "No rule fits: the word “table” is missing.", 20, 800) + t(676, 553, "We understand it. The rules see only words.", 18, 400, MUTED)
    return page(624, "The rule waiter looks for words", "A message comes in, the first rule that fits chooses a tool, and the tool does the work.", out)


# ---------------------------------------------------------------- 3  LangChain: the ticket window
def hatch():
    out = ""
    out += rect(44, 128, 520, 360, 18, "#fff", LINE, 1.4) + rect(646, 128, 410, 360, 18, "#fff", LINE, 1.4)
    out += t(66, 160, "The model only reads and writes text", 19, 900, INDIGO) + t(668, 160, "Your Python functions", 19, 900, RED)
    # wall with the window
    out += rect(577, 116, 56, 384, 8, "#35486f", extra="filter='url(#soft)'")
    for q in range(12):
        out += f"<path d='M577 {130 + q * 31} h56 M{591 if q % 2 else 615} {130 + q * 31} v{31 if q < 11 else 22}' stroke='#4d638f' stroke-width='1.4'/>"
    out += rect(562, 214, 86, 178, 12, "#d98a00") + rect(562, 226, 86, 154, 4, "#fff8ea")
    out += rect(556, 283, 98, 34, 8, "#d98a00") + t(605, 306, "LangChain", 18, 900, "#1c2b4b", "middle")
    # people
    out += guest(106, 462, 1.35) + bubble(62, 250, 178, ["“Please bring", "me one thukpa.”"], size=18) + circle(62, 250, 15, INK) + t(62, 256, "1", 17, 900, "#fff", "middle")
    out += face(300, 356, .78)
    out += path("M160 420 C194 424 214 414 236 396", TEAL, 5) + head(243, 390, -38, 13, TEAL)
    # ticket out
    out += f"<g filter='url(#lift)'><path d='M352 190 h196 v66 h-196 z' fill='#fff1cf'/></g>" + t(364, 217, "order_food(", 16, 700, INK, family=MONO) + t(364, 241, "“thukpa”, 1)", 16, 700, INK, family=MONO)
    out += circle(352, 190, 15, INK) + t(352, 196, "2", 17, 900, "#fff", "middle")
    out += path("M368 314 C410 306 456 288 486 268", INDIGO, 4, extra="stroke-dasharray='2 9'")
    out += path("M552 242 H642 C664 242 658 330 666 336", AMBER, 6) + head(681, 337, 8, 14, AMBER)
    # kitchen stations
    def station(x, y, name, on, art):
        return (rect(x, y, 176, 92, 12, "#fdecef" if on else "#f3f6fb", RED if on else LINE, 3 if on else 1.4) + group(art, x + 88, y + 40)
                + t(x + 88, y + 82, name, 15.5, 700 if on else 500, INK if on else MUTED, "middle", MONO))
    board = rect(-30, -28, 60, 42, 5, "#35486f") + "".join(path(f"M-21 {-18 + q * 11} h{[30, 22, 34][q]}", "#fff", 3) for q in range(3))
    tables = "".join(circle(dx, -6, 12, "#a9703d") + circle(dx - 15, -6, 4, "#3a4f85") + circle(dx + 15, -6, 4, "#3a4f85") for dx in (-26, 26))
    pot = path("M-24 -14 h48 v16 q0 12 -12 12 h-24 q-12 0 -12 -12 z", "#35486f", 3, "#5c6c86") + path("M-34 -10 h10 M24 -10 h10", "#35486f", 5) + path("M-10 -22 q5 -6 0 -12 M8 -22 q5 -6 0 -12", "#9fb2cb", 3)
    till = rect(-24, -8, 48, 22, 4, "#35486f") + rect(-16, -28, 32, 16, 3, "#d8f0e4", "#35486f", 2) + "".join(circle(-14 + q * 9.5, 3, 2.6, "#fff") for q in range(4))
    out += station(682, 190, "show_menu", False, board) + station(868, 190, "find_table", False, tables)
    out += station(682, 298, "order_food", True, pot) + station(868, 298, "get_bill", False, till)
    out += circle(682, 298, 15, INK) + t(682, 304, "3", 17, 900, "#fff", "middle")
    # result back
    out += path("M682 366 C668 366 664 366 652 366", RED, 5) + path("M650 366 H520", RED, 6) + head(506, 366, 180, 15, RED)
    out += f"<g filter='url(#lift)'><path d='M682 412 h362 v58 h-362 z' fill='#fdecef'/></g>" + t(696, 436, "“The kitchen is making 1 thukpa.", 17, 600) + t(696, 459, "Price: Rs 220.”", 17, 600)
    out += bubble(356, 396, 190, ["“One thukpa is", "coming. Rs 220.”"], "left", "#ebe8fb", 17) + circle(356, 396, 15, INK) + t(356, 402, "4", 17, 900, "#fff", "middle")
    # what the model knows about a tool
    y = 520
    out += rect(44, y, 1012, 132, 18, "#fff", LINE, 1.4)
    out += t(66, y + 36, "All that the model knows about a tool", 20, 900) + lines(66, y + 66, ["It never sees your code. The docstring tells it", "when to use the tool, so write it with care."], 17.5, fill=MUTED)
    out += rect(492, y + 18, 544, 96, 10, "#f3f6fb")
    out += t(508, y + 46, "order_food(dish: str, quantity: int)", 17, 700, INK, family=MONO) + rect(504, y + 58, 520, 46, 8, "#fff1cf")
    out += t(514, y + 78, "Send an order to the kitchen. Use it when the", 16.5, 500, INK) + t(514, y + 97, "customer wants to eat or drink a dish.", 16.5, 500, INK)
    return page(686, "The model writes a ticket. LangChain carries it.", "The model cannot touch the kitchen. It writes which tool it wants, and LangChain runs your function.", out)


# ---------------------------------------------------------------- 4  reinforcement learning
def tiles(x, y, s, marks=(), glow=None):
    """The restaurant floor of the lab from above."""
    plan = ["SFFFF", "FHFHF", "FFFHF", "HFFFF", "FFHFG"]
    out = rect(x - 7, y - 7, 5 * s + 14, 5 * s + 14, 9, "#35486f", extra="filter='url(#soft)'")
    for j, row in enumerate(plan):
        for i, c in enumerate(row):
            out += rect(x + i * s, y + j * s, s + .4, s + .4, 0, "#ecd8ba" if (i + j) % 2 else "#f1e0c6")
            if glow and (i, j) in glow:
                out += rect(x + i * s + 2, y + j * s + 2, s - 4, s - 4, 6, glow[(i, j)])
            cx, cy = x + (i + .5) * s, y + (j + .5) * s
            if c == "H":
                out += f"<ellipse cx='{cx}' cy='{cy}' rx='{s * .36}' ry='{s * .28}' fill='#5fb0e6'/><ellipse cx='{cx - 2}' cy='{cy - 2}' rx='{s * .2}' ry='{s * .13}' fill='#a5d6f4'/>"
            if c == "G":
                out += "".join(circle(cx + dx * s * .36, cy + dy * s * .36, s * .1, "#3a4f85") for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) + circle(cx, cy, s * .3, "#fff", "#c93a2b", 2.5)
    return out


def reward_loop():
    out = ""
    # robot on the left, restaurant on the right
    out += rect(44, 132, 330, 344, 20, "#ebe8fb") + rect(726, 132, 330, 344, 20, "#fdf1dc")
    out += t(209, 168, "The robot", 23, 900, INDIGO, "middle") + t(891, 168, "The restaurant", 23, 900, AMBER, "middle")
    out += waiter(188, 438, 2.45, look=2)
    out += tiles(785, 202, 43)
    out += group("".join(circle(0, 0, r, "none", "#58d5c9", 3, f"opacity='{o}'") for r, o in ((25, .9), (33, .45))), 785 + 2.5 * 43, 202 + 2.5 * 43) + waiter(785 + 2.5 * 43, 202 + 2.5 * 43 + 15, .62)
    # arrows
    def flow(y, colour, left):
        a, b = (384, 712) if not left else (716, 388)
        return path(f"M{a} {y} H{b + (-14 if not left else 14)}", colour, 20, extra="opacity='.25'") + head(b, y, 0 if not left else 180, 25, colour)
    out += flow(214, RED, False) + capsule(548, 214, 178, "go right", RED, 20, 46) + t(548, 176, "Action", 21, 900, RED, "middle")
    out += flow(318, AMBER, True) + capsule(552, 318, 112, "−1", AMBER, 23, 46) + t(552, 280, "Reward", 21, 900, AMBER, "middle")
    out += flow(422, TEAL, True) + capsule(552, 422, 214, "square 12", TEAL, 20, 46) + t(552, 384, "New state", 21, 900, TEAL, "middle")
    # one line of code
    y = 504
    out += rect(44, y, 1012, 74, 16, "#1c2b4b")
    parts = [("new_state", "#58d5c9"), (", ", "#fff"), ("reward", "#f4c25b"), (", ended, ... = env.step(", "#fff"), ("action", "#ff9aa6"), (")", "#fff")]
    out += f"<text x='72' y='{y + 46}' font-size='24' font-weight='600' font-family=\"{MONO}\" xml:space='preserve'>" + "".join(f"<tspan fill='{c}'>{w}</tspan>" for w, c in parts) + "</text>"
    out += t(1030, y + 45, "one line of Gymnasium", 18.5, 600, "#b9c6d8", "end")
    # points
    for n, (icon, points, text, colour) in enumerate((("table", "+20", "reaches the table", TEAL), ("wet", "−10", "slips in a puddle", RED), ("step", "−1", "every other step", SLATE))):
        x = 44 + n * 343
        out += rect(x, 600, 326, 78, 14, "#fff", LINE, 1.4)
        cx, cy = x + 46, 639
        if icon == "table":
            out += "".join(circle(cx + dx * 21, cy + dy * 21, 6, "#3a4f85") for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) + circle(cx, cy, 17, "#fff", "#c93a2b", 3)
        elif icon == "wet":
            out += f"<ellipse cx='{cx}' cy='{cy}' rx='25' ry='19' fill='#5fb0e6'/><ellipse cx='{cx - 3}' cy='{cy - 3}' rx='14' ry='9' fill='#a5d6f4'/>"
        else:
            out += "".join(f"<ellipse cx='{cx - 12 + q * 12}' cy='{cy + (7 if q % 2 else -7)}' rx='7' ry='4.6' fill='#8292a8'/>" for q in range(3))
        out += t(x + 88, 649, points, 30, 900, colour) + t(x + 158, 646, text, 18, 500)
    return page(710, "Nobody shows the robot the way", "It acts, the restaurant answers with points and a new square, and the robot remembers what paid off.", out)


# ---------------------------------------------------------------- 5  the surprise
def surprise():
    out = ""
    X = lambda v: 110 + v * 88
    y = 258
    out += rect(44, 126, 1012, 240, 18, "#fff", LINE, 1.4)
    out += path(f"M{X(0) - 20} {y} H{X(10) + 20}", "#c3cedd", 6)
    for v in range(11):
        out += path(f"M{X(v)} {y - 9} v18", "#8292a8", 2.5) + t(X(v), y + 37, str(v), 18, 600, MUTED, "middle")
    out += path(f"M{X(4)} {y} H{X(8)}", TEAL, 5, extra="stroke-dasharray='2 11'") + path(f"M{X(4)} {y} H{X(6) - 12}", INDIGO, 11)
    out += circle(X(4), y, 13, "#fff", INK, 4) + f"<path d='M{X(8)} {y - 19} l17 19 l-17 19 l-17 -19 z' fill='{TEAL}'/>" + circle(X(6), y, 14, INDIGO, "#fff", 4)
    out += t(X(4), 172, "Its guess", 21, 900, INK, "middle") + t(X(4), 199, "4", 23, 800, INK, "middle")
    out += t(X(8), 172, "What it got", 21, 900, TEAL, "middle") + t(X(8), 199, "8", 23, 800, TEAL, "middle")
    out += t(X(6), 331, "Its new guess: 6", 21, 900, INDIGO, "middle") + ""
    out += t(1030, 331, "It believes half of the surprise.", 17.5, 400, MUTED, "end")
    # the sums, with the lines of code
    rows = [("", "what it got", "reward + 0.9 * best of the next square", "−1 + 0.9 × 10", "8", TEAL),
            ("1", "surprise", "what it got − guess", "8 − 4", "4", INK),
            ("2", "new guess", "guess + 0.5 * surprise", "4 + 0.5 × 4", "6", INDIGO)]
    for n, (line, name, code, sums, result, colour) in enumerate(rows):
        yy = 384 + n * 56
        out += rect(44, yy, 1012, 48, 10, "#fff" if n % 2 == 0 else "#fafcff", LINE, 1.2)
        out += line_badge(58, yy + 10, line, INDIGO) if line else t(90, yy + 30, "given", 16.5, 600, MUTED, "middle")
        out += t(142, yy + 31, name, 19, 900, colour) + t(268, yy + 31, code, 16.5, 500, INK, family=MONO) + t(890, yy + 31, sums, 19, 500, MUTED, "end") + t(1028, yy + 32, f"= {result}", 22, 900, colour, "end")
    # values travel back from the table
    y1 = 566
    out += t(44, y1 + 18, "The value travels back from the table, one square per delivery", 21, 900)
    chain = [[0.0] * 6]
    for _ in range(12):
        q = chain[-1][:]
        for i in range(6):       # one delivery straight to the table
            nxt = q[i + 1] if i < 5 else 0
            q[i] += .5 * ((20 if i == 5 else -1) + .9 * nxt - q[i])
        chain.append(q)
    for n, k in enumerate((1, 3, 12)):
        x = 44 + n * 343
        out += rect(x, y1 + 34, 326, 148, 14, "#fff", LINE, 1.4) + t(x + 16, y1 + 60, f"after {k} {'delivery' if k == 1 else 'deliveries'}", 17.5, 700, MUTED)
        base = y1 + 166
        for i, v in enumerate(chain[k]):
            h = max(4, 12 + v * 4)
            shade = "#e9e2d3" if v <= 0 else ["#cfc8f5", "#b4a9ee", "#9486e0", "#7463d2", "#5a49c6"][min(4, int(v / 4))]
            out += rect(x + 18 + i * 41, base - h, 37, h, 4, shade)
        out += rect(x + 18 + 6 * 41, base - 92, 37, 92, 4, "#fdf1dc") + group("".join(circle(dx * 11, dy * 11, 3.4, "#3a4f85") for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) + circle(0, 0, 8.5, "#fff", "#c93a2b", 2.4), x + 18 + 6 * 41 + 18.5, base - 72)
        out += waiter(x + 18 + 18, base - max(4, 12 + chain[k][0] * 4) + 1, .5, tray=False)
    return page(784, "Learning means correcting a guess", "Before each move the robot guesses how many points will follow. Then it moves and corrects the guess.", out)


# ---------------------------------------------------------------- lab slide: both labs, drawn to scale
def two_labs():
    """Each lab is a row of rooms. The width of a room is its time: 1 minute is 11.2 pixels."""
    x0, per, tall = 46, 11.2, 136
    wall = "#35486f"
    X = lambda minute: x0 + minute * per
    out = ""

    def frame(y, tag, name, where, colour, rooms, scene):
        """Heading, rooms with doors, the minutes on the walls and one label for each room."""
        svg = pill(x0 - 2, y, tag, colour, 84) + t(x0 + 96, y + 23, name, 23, 900) + t(X(90), y + 23, f"{where}, 90 minutes", 18.5, 600, MUTED, "end")
        top = y + 46
        svg += rect(x0 - 8, top - 8, 90 * per + 16, tall + 16, 10, wall, extra="filter='url(#soft)'")
        for n, (a, b, label, work) in enumerate(rooms):
            clip = f"{tag[-1]}{n}"
            svg += f"<clipPath id='room{clip}'><rect x='{X(a):.1f}' y='{top}' width='{(b - a) * per:.1f}' height='{tall}'/></clipPath><g clip-path='url(#room{clip})'>{scene(n, X(a), top, (b - a) * per)}</g>"
        for n, (a, b, label, work) in enumerate(rooms):
            if n:                                    # a wall with an open door
                svg += rect(X(a) - 3, top, 6, 44, 0, wall) + rect(X(a) - 3, top + 96, 6, tall - 96, 0, wall)
            mid, below = (X(a) + X(b)) / 2, top + tall
            svg += t(X(a) if n else X(0) - 4, below + 29, str(a), 16, 700, colour, "middle" if n else "start")
            svg += t(mid, below + 53, label, 18.5, 900, INK, "middle") + t(mid, below + 76, work, 17, 400, MUTED, "middle")
        return svg + t(X(90) + 4, top + tall + 29, "90", 16, 700, colour, "end")

    def home(n, x, y, w):
        cx, cy, s = x + w / 2, y + tall / 2, 46
        svg = "".join(floor_tile(x + i * s, y + j * s, s, i + n, j) for i in range(int(w / s) + 1) for j in range(3))
        if n == 0:
            svg += robot(cx, cy, 27, "#58d5c9")
        elif n == 1:                                 # sense, decide, act
            svg += circle(cx, cy, 47, "none", "#fff", 17, "opacity='.75'")
            for k, colour in enumerate((TEAL, AMBER, RED)):
                a, b = math.radians(-82 + k * 120), math.radians(8 + k * 120)
                svg += path(f"M{cx + 47 * math.cos(a):.1f} {cy + 47 * math.sin(a):.1f} A47 47 0 0 1 {cx + 47 * math.cos(b):.1f} {cy + 47 * math.sin(b):.1f}", colour, 9)
                c = math.radians(26 + k * 120)
                svg += head(cx + 47 * math.cos(c), cy + 47 * math.sin(c), 26 + k * 120 + 84, 16, colour)
            svg += robot(cx, cy, 23, "#58d5c9")
        elif n == 2:                                 # dirty, so suck
            svg += dust(cx - 36, cy, 96, 3, 34) + robot(cx - 36, cy, 25, "#58d5c9") + capsule(cx + 39, cy, 76, "SUCK", RED, 17, 36)
        elif n == 3:                                 # painted squares are remembered
            gx, gy = cx - 92, cy - 46
            for q in range(8):
                i, j = q % 4, q // 4
                px, py = gx + i * 46, gy + j * 46
                if (i, j) == (3, 1):
                    svg += dust(px + 23, py + 23, 46, 5, 13) + rect(px + 3, py + 3, 40, 40, 7, "none", "#d98a00", 3.5, "stroke-dasharray='8 6'")
                else:
                    svg += rect(px + 2, py + 2, 42, 42, 7, "#cbc3ec")
            svg += robot(gx + 3.5 * 46, gy + 23, 18, "#a99ee6", 90)
        elif n == 4:                                 # five cleaned squares, twenty steps
            bill = receipt(cx - 54, y + 15, 108, 100)
            for q, (a, b) in enumerate((("5 × 10", "50"), ("steps", "−20"))):
                bill += t(cx - 42, y + 43 + q * 25, a, 17, 500, MUTED) + t(cx + 42, y + 43 + q * 25, b, 17, 700, RED if q else INK, "end")
            svg += bill + path(f"M{cx - 42} {y + 78} H{cx + 42}", LINE, 2) + t(cx - 42, y + 102, "score", 17, 800) + t(cx + 42, y + 103, "30", 21, 900, TEAL, "end")
        elif n == 5:                                 # the expected scores of the three routes in Task 5
            for q, (name, value) in enumerate((("A", 60.1), ("B", 69.1), ("C", 77.9))):
                tall_bar, px = (value - 35) * 1.9, cx - 62 + q * 43
                svg += rect(px, y + 116 - tall_bar, 37, tall_bar + 30, 5, TEAL if q == 2 else "#8fa0b8") + t(px + 18.5, y + 138 - tall_bar, f"{value:.0f}", 17, 800, "#fff", "middle") + t(px + 18.5, y + 128, name, 17, 700, "#fff", "middle")
        else:
            svg += path(f"M{cx - 10} {cy + 34} V{cy - 34}", INK, 4.5) + f"<path d='M{cx - 8} {cy - 34} h30 l-9 12 l9 12 h-30 z' fill='{RED}'/>"
        return svg

    def restaurant(n, x, y, w):
        ground, cx = y + tall - 24, x + w / 2
        tint, dark = (("#e7edf5", SLATE), ("#fdf1dc", AMBER), ("#ebe8fb", INDIGO), ("#dff1f1", TEAL), ("#e7edf5", SLATE))[n]
        svg = rect(x, y, w + 1, tall, 0, tint) + rect(x, ground, w + 1, 24, 0, "#ecd8ba") + path(f"M{x} {ground} h{w}", dark, 2, extra="opacity='.35'")
        if n == 0:
            svg += path(f"M{cx} {ground + 7} V{ground - 30}", "#97602f", 7) + rect(cx - 33, ground - 38, 66, 9, 4, "#a9703d") + bowl(cx, ground - 42, 1.15)
        elif n == 1:
            svg += waiter(x + 43, ground + 10, 1.1, "#e9b23c", look=2)
            svg += f"<g filter='url(#lift)'>{rect(x + 99, y + 20, 82, 84, 7, '#fff')}{rect(x + 99, y + 20, 8, 84, 4, AMBER)}</g>"
            for q, word in enumerate(("menu", "table", "bill")):
                svg += t(x + 113, y + 45 + q * 24, f"if “{word}”", 15, 700)
        elif n == 2:
            svg += bubble(x + 12, y + 8, 126, ["“I am hungry.”"], size=16.5) + guest(x + 46, y + tall, 1)
            svg += waiter(x + 176, ground + 10, 1.1, "#a99ee6", look=-2) + capsule(x + 273, y + 86, 116, "show_menu()", INDIGO, 15, 36)
        elif n == 3:
            svg += waiter(x + 43, ground + 10, 1.1, look=2)
            cells, s, gx, gy = [(0, 0), (1, 0), (2, 0), (2, 1), (3, 1), (4, 1)], 41, x + 101, y + 25
            shades = ["#e4e0fa", "#cfc8f5", "#b4a9ee", "#9486e0", "#7463d2", "#5a49c6"]
            for j in range(2):
                for i in range(5):
                    k = cells.index((i, j)) if (i, j) in cells else None
                    svg += rect(gx + i * s + 1.5, gy + j * s + 1.5, s - 3, s - 3, 7, "#fff" if k is None else shades[k])
                    if (i, j) in ((1, 1), (3, 0)):
                        svg += f"<ellipse cx='{gx + (i + .5) * s}' cy='{gy + (j + .5) * s}' rx='14.5' ry='11' fill='#5fb0e6'/><ellipse cx='{gx + (i + .5) * s - 3}' cy='{gy + (j + .5) * s - 2}' rx='8' ry='5' fill='#a5d6f4'/>"
                    elif k:
                        svg += t(gx + (i + .5) * s, gy + (j + .5) * s + 6, "+20" if k == 5 else "−1", 16, 800, "#fff" if k > 2 else INK, "middle")
        else:
            svg += path(f"M{cx - 10} {ground + 6} V{ground - 64}", INK, 4.5) + f"<path d='M{cx - 8} {ground - 64} h30 l-9 12 l9 12 h-30 z' fill='{RED}'/>"
        return svg

    out += frame(122, "Lab 03", "Three agents for a robot vacuum", "plain Python", TEAL,
                 [(0, 10, "Start", "just look"), (10, 25, "The loop", "Task 1"), (25, 40, "Reflex agent", "Task 2"), (40, 58, "Agent with memory", "Task 3"),
                  (58, 72, "Score", "Task 4"), (72, 85, "Best choice", "Task 5"), (85, 90, "Finish", "")], home)
    out += frame(422, "Lab 04", "Three waiters for one restaurant", "Google Colab", INDIGO,
                 [(0, 8, "Start", "set up"), (8, 25, "Rule waiter", "Tasks 1 and 2"), (25, 55, "Language waiter", "Tasks 3 and 4, LangChain"),
                  (55, 83, "Learning waiter", "Tasks 5 and 6, Gymnasium"), (83, 90, "Finish", "compare")], restaurant)
    return page(706, "Two labs of 90 minutes", "The wider the room, the more time you have for it.", out)


def for_slide(draw):
    """The same picture without its heading: on a slide the slide title says it."""
    def cropped():
        svg = draw()
        height = int(svg.split("height='", 1)[1].split("'", 1)[0])
        cut = 112
        return svg.replace(f"height='{height}' viewBox='0 0 {W} {height}'", f"height='{height - cut}' viewBox='0 {cut} {W} {height - cut}'", 1)
    return cropped


PICTURES = {"1_three": three, "2_rules": rules, "3_hatch": hatch, "4_reward": reward_loop, "5_surprise": surprise,
            "slide_reward": for_slide(reward_loop), "slide_surprise": for_slide(surprise),
            "slide_labs": for_slide(two_labs)}

if __name__ == "__main__":
    render(sys.argv[1:], PICTURES, OUT)

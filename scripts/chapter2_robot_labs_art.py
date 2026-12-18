"""The infographics of the five robot labs, with the robot and the campus of Simulation 4.

Uses the drawing kit of chapter2_lab90_art.py and saves PNG files in scripts/chapter2/robot_labs/art/, and the road of
the slides as WebP. Run this script only after changing a picture. It needs Chrome or Chromium, Pillow and IPython.
"""
import sys
from pathlib import Path

from chapter2_lab90_art import AMBER, DEFS, INDIGO, INK, LINE, MONO, MUTED, PAPER, RED, SLATE, TEAL, W, capsule, circle, group, head, lines, page, path, rect, render, t

HERE = Path(__file__).resolve().parent / "chapter2" / "robot_labs"
OUT = HERE / "art"
world = {"__name__": "world"}
exec(compile((HERE / "world.py").read_text(encoding="utf-8"), "world.py", "exec"), world)
S = world["S"]                                   # one square of the campus, 44 units
BLUE, GREEN, GOLD, VIOLET = "#2f7fd6", "#0f9d76", "#c98a06", "#8e5bd8"


def bot(x, y, colour=TEAL, letter="", k=1.0, angle=0):
    return group(world["_robot"](letter, colour, str(angle)), x, y, 0, k, "font-family='Lato'")


def tiles(cols, rows, walls=(), water=(), glass=(), coins=()):
    """A piece of the campus, with its corner at (0, 0)."""
    out = "".join(rect(x * S, y * S, S + .4, S + .4, 0, "#ebe4d4" if (x + y) % 2 else "#f2ecdf") for y in range(rows) for x in range(cols))
    out += "".join(world["_water"](x * S, y * S) for x, y in water)
    out += "".join(group(world["MONEY"], x * S + S / 2, y * S + S / 2) for x, y in coins)
    out += "".join(world["_wall"](x * S, y * S) for x, y in sorted(walls, key=lambda q: q[1]))
    return out + "".join(world["_glass"](x * S, y * S) for x, y in glass)


def mid(square):
    return square[0] * S + S / 2, square[1] * S + S / 2


def trail(squares, colour, dash="", sw=5, opacity=.75):
    d = "M" + "L".join("{:.0f} {:.0f}".format(*mid(q)) for q in squares)
    return path(d, colour, sw, extra=f"opacity='{opacity}'" + (f" stroke-dasharray='{dash}'" if dash else ""))


def fog(x, y, w, h):
    """The same hatch that hides unseen squares in the simulation."""
    d = "".join(f"M{x + i:.0f} {y + min(h, i):.0f}L{x + min(w, i):.0f} {y + max(0, i - w):.0f}" if 0 else f"M{x + max(0, i - h):.0f} {y + min(i, h):.0f}L{x + min(i, w):.0f} {y + max(0, i - w):.0f}" for i in range(22, int(w + h), 22))
    return rect(x, y, w, h, 0, "#dbe3ed") + f"<path d='{d}' stroke='#b9c6d8' stroke-width='1.4'/>"


def label(x, y, text, fill):
    w = 20 + len(text) * 9.2
    return rect(x, y, w, 28, 14, fill) + t(x + w / 2, y + 19.5, text, 16, 800, "#fff", "middle")


# ---------------------------------------------------------------- the road through the five labs
def arrows(table):
    """Learned directions, as Lab 4 draws them: darker means more points ahead."""
    out = ""
    for (x, y), (angle, value) in table.items():
        cx, cy = mid((x, y))
        out += rect(x * S, y * S, S, S, 0, "#c98a06", extra=f"opacity='{value}'") + group(path("M-9 0H5M-1 -6L6 0L-1 6", "#8a5a00", 3), cx, cy, angle)
    return out


STOPS = [
    dict(colour="#e4572e", letter="R", text=["It reacts to", "what it senses"], walls=[(2, 1)], robot=(1, 1), way=[(0, 1), (1, 1), (1, 2), (2, 2), (3, 2), (3, 1)]),
    dict(colour=TEAL, letter="", text=["It knows what", "counts as success"], walls=[(1, 1), (2, 1)], water=[(1, 2), (2, 2)], robot=(0, 1), way=[(0, 1), (0, 0), (1, 0), (2, 0), (3, 0), (3, 1)]),
    dict(colour=BLUE, letter="G", text=["It remembers, plans", "and compares"], walls=[(1, 0), (2, 0), (2, 1)], robot=(0, 2), way=[(0, 1), (0, 2), (1, 2), (2, 2), (3, 2), (3, 1)]),
    dict(colour=GOLD, letter="L", text=["It learns from", "experience"], walls=[(2, 1)], robot=(1, 0), way=[(0, 1), (1, 1), (1, 0), (2, 0), (3, 0), (3, 1)]),
    dict(colour=GREEN, letter="U", text=["It is tested", "and repaired"], walls=[(1, 2)], glass=[(1, 1)], water=[(2, 1)], robot=(2, 0), way=[(0, 1), (0, 0), (1, 0), (2, 0), (3, 0), (3, 1)]),
]


def extras(n):
    """What is new for the robot in lab n, drawn on its piece of the campus."""
    if n == 1:
        x, y = mid((1, 1))
        return "".join(f"<path d='M{x} {y}L{x + dx * 62 - dy * 22} {y + dy * 62 - dx * 22}L{x + dx * 62 + dy * 22} {y + dy * 62 + dx * 22}Z' fill='#0d8b8f' opacity='.2'/>" for dx, dy in ((0, -1), (0, 1), (-1, 0))) + f"<path d='M{x} {y}L{x + 30} {y - 16}V{y + 16}Z' fill='{RED}' opacity='.4'/>"
    if n == 2:
        return group(world["MONEY"], *mid((2, 0))) + capsule(*mid((1, 0)), 46, "+15", GREEN, 15, 24) + capsule(3.3 * S, 2.5 * S, 40, "−4", RED, 15, 24)
    if n == 3:
        return rect(0, 0, 4 * S, 3 * S, 0, BLUE, extra="opacity='.1'") + "".join(path(f"M{i * S} 0V{3 * S}", BLUE, 1, extra="opacity='.35'") for i in range(1, 4)) + "".join(path(f"M0 {i * S}H{4 * S}", BLUE, 1, extra="opacity='.35'") for i in (1, 2))
    if n == 4:
        return arrows({(0, 0): (90, .06), (0, 1): (0, .12), (1, 1): (270, .2), (1, 0): (0, .28), (2, 0): (0, .4), (3, 0): (90, .55), (0, 2): (270, .05), (1, 2): (270, .1), (3, 2): (270, .4)})
    return ""


def road(now, whole=False):
    """The five stops. now is the lab of this notebook. The labs after it are still covered with fog."""
    out, w, y0 = "", 4 * S, 16 if whole else 74
    step = w + 33
    for n, stop in enumerate(STOPS, 1):
        x, ahead = 44 + (n - 1) * step, n > now and not whole
        here = n == now and not whole
        if n < 5:
            done = whole or n < now
            out += path(f"M{x + w - 22} {y0 + 1.5 * S}h{33 + 44}", STOPS[n - 1]["colour"] if done else "#b9c6d8", 5, extra="" if done else "stroke-dasharray='2 11'")
        pieces = {k: stop.get(k, ()) for k in ("walls", "water", "glass")}
        inner = tiles(4, 3, **pieces) + (extras(n) if n != 2 else "")
        done = whole or n < now
        inner += trail(stop["way"], stop["colour"], "" if done else "2 10", opacity=.8) + (extras(n) if n == 2 else "")
        if n == 5:
            inner += group(world["FLAG"], *mid((3, 1)))
        if here or whole:
            inner += bot(*mid(stop["robot"]), stop["colour"], stop["letter"], 1.12, {1: 90, 2: 270, 3: 0, 4: 0, 5: 0}[n])
        if ahead:
            inner = fog(0, 0, w, 3 * S) + (group(world["FLAG"], *mid((3, 1)), extra="opacity='.8'") if n == 5 else "")
        clip = f"stop{n}"
        frame = rect(x - 5, y0 - 5, w + 10, 3 * S + 10, 15, "#fff", stop["colour"] if here else LINE, 4 if here else 1.5, "filter='url(#soft)'" if here or whole else "")
        out += (f"{frame}<clipPath id='{clip}'><rect x='{x}' y='{y0}' width='{w}' height='{3 * S}' rx='10'/></clipPath>"
                f"<g clip-path='url(#{clip})'>{group(inner, x, y0)}</g>")
        if here:
            out += f"<path d='M{x + w / 2 - 12} {y0 - 14}h24l-12 13z' fill='{stop['colour']}'/>" + label(x + w / 2 - 66, y0 - 41, "you are here", stop["colour"])
        elif done and not whole:
            out += circle(x + w - 4, y0 + 2, 14, stop["colour"], "#fff", 3) + path(f"M{x + w - 10.5} {y0 + 2.5}l4.5 4.5l8 -9", "#fff", 3.4)
        ink = MUTED if ahead else INK
        out += t(x, y0 + 3 * S + 36, f"Lab {n}", 21, 900, stop["colour"] if not ahead else MUTED) + lines(x, y0 + 3 * S + 62, stop["text"], 17.5, 23, weight=600, fill=ink)
    height = y0 + 3 * S + 104
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{height}' viewBox='0 0 {W} {height}'><defs>{DEFS}</defs>" + rect(0, 0, W, height, 0, "#ffffff" if whole else PAPER) + out + "</svg>")


# ---------------------------------------------------------------- Lab 1: the loop of every agent
def loop():
    cols, rows, x0, y0 = 10, 7, 44, 150
    walls = [(3, 0), (3, 1), (5, 2), (5, 3), (5, 4), (7, 5), (2, 5), (8, 1)]
    here = (4, 3)
    board = tiles(cols, rows, walls, [(6, 5)]) + group(world["HOME"], *mid((0, 3)))
    seen = {(i, j) for i in (3, 4, 5) for j in (2, 3, 4)}
    board += "".join(fog(i * S, j * S, S + .5, S + .5) for j in range(rows) for i in range(cols) if (i, j) not in seen)
    cx, cy = mid(here)
    board += "".join(f"<path d='M{cx} {cy}L{cx + dx * 66 - dy * 24} {cy + dy * 66 - dx * 24}L{cx + dx * 66 + dy * 24} {cy + dy * 66 + dx * 24}Z' fill='{TEAL}' opacity='.22'/>" for dx, dy in ((0, -1), (0, 1), (-1, 0)))
    board += f"<path d='M{cx} {cy}L{cx + 26} {cy - 16}V{cy + 16}Z' fill='{RED}' opacity='.5'/>" + bot(cx, cy, "#e4572e", "", 1.1) + group(world["FLAG"], *mid((9, 3)))
    out = rect(x0 - 7, y0 - 7, cols * S + 14, rows * S + 14, 16, "#fff", LINE, 1.5, "filter='url(#soft)'")
    out += f"<clipPath id='map'><rect x='{x0}' y='{y0}' width='{cols * S}' height='{rows * S}' rx='11'/></clipPath><g clip-path='url(#map)'>{group(board, x0, y0)}</g>"
    out += label(x0 + 14, y0 + 12, "1  the environment", SLATE)
    # the robot, opened: sensor, decision, actuator
    rx, ry, rw, rh = 756, 143, 300, 322
    out += rect(rx, ry, rw, rh, 46, "#e4572e", "#fff", 5, "filter='url(#soft)'") + rect(rx + 13, ry + 13, rw - 26, rh - 26, 36, "#fff8f4")
    for dy in (34, rh - 68):
        out += rect(rx - 13, ry + dy, 20, 34, 6, "#27365a") + rect(rx + rw - 7, ry + dy, 20, 34, 6, "#27365a")
    rowy = [ry + 36, ry + 120, ry + 222]
    out += label(rx + 34, rowy[0], "2  perception", TEAL) + t(rx + 34, rowy[0] + 56, "free: N, S, W", 21, 700, INK, family=MONO)
    out += label(rx + 34, rowy[1] + 14, "3  decision", INDIGO) + lines(rx + 34, rowy[1] + 68, ["The goal is in the east,", "but east is not free."], 18.5, 25, fill=INK)
    out += label(rx + 34, rowy[2] + 10, "4  action", RED) + t(rx + 168, rowy[2] + 33, "S", 24, 800, INK, family=MONO) + t(rx + 192, rowy[2] + 31, "(go south)", 18.5, 400, MUTED)
    # the two channels
    out += path(f"M{x0 + cx + 8} {y0 + 2 * S + 8} C {x0 + cx + 40} 176 560 {rowy[0] + 14} 724 {rowy[0] + 14}", TEAL, 7) + head(742, rowy[0] + 14, 0, 18, TEAL)
    out += path(f"M744 {rowy[2] + 24} C 640 {rowy[2] + 24} 420 {y0 + cy + 170} {x0 + cx + 6} {y0 + cy + 66}", RED, 7) + head(x0 + cx - 2, y0 + cy + 48, -116, 18, RED)
    out += capsule(620, rowy[0] + 17, 106, "sensors", TEAL, 17, 34) + capsule(620, rowy[2] + 35, 118, "actuators", RED, 17, 34)
    out += lines(44, 512, ["The grey squares exist, but the robot does not know them: its percept covers only the squares around it.",
                           "After the action, the environment has changed. The loop starts again with a new percept."], 18.5, fill=MUTED)
    return page(562, "The robot never sees the campus, only a percept of it", "One round of the loop. Your program is the part inside the robot.", out)


# ---------------------------------------------------------------- Lab 2: one robot, two measures
CRITERIA = [("time", BLUE), ("battery", GOLD), ("safety", GREEN), ("accuracy", VIOLET), ("cost", "#e4572e")]
ROUTES = {"Main road": (10, 8, 3, 6, 7), "Park path": (6, 5, 7, 10, 8), "Service tunnel": (4, 7, 10, 8, 4)}


def spring(x, y, length, turns=9):
    d = f"M{x} {y}v8"
    for i in range(turns):
        a = y + 8 + (length - 16) * (i + .25) / turns
        b = y + 8 + (length - 16) * (i + .75) / turns
        d += f"L{x + 11} {a:.1f}L{x - 11} {b:.1f}"
    return path(d + f"L{x} {y + length - 8:.1f}v8", "#8593aa", 3.4)


def scales():
    out, pw = "", 498
    for n, (name, rule, weights) in enumerate((("Speed counts three times", "time × 3, all others × 1", (3, 1, 1, 1, 1)), ("Safety counts four times", "safety × 4, all others × 1", (1, 1, 4, 1, 1)))):
        x0 = 44 + n * (pw + 16)
        totals = {r: sum(w * v for w, v in zip(weights, values)) for r, values in ROUTES.items()}
        best = max(totals, key=totals.get)
        out += rect(x0, 122, pw, 470, 18, "#fff", LINE, 1.4, "filter='url(#soft)'")
        out += t(x0 + 24, 160, name, 23, 900) + t(x0 + 24, 186, rule, 17.5, 400, MUTED, family=MONO)
        out += rect(x0 + 24, 208, pw - 48, 12, 6, "#56657f")
        floor = 556
        out += path(f"M{x0 + 20} {floor}H{x0 + pw - 20}", "#c9bfa8", 4)
        for q, (route, values) in enumerate(ROUTES.items()):
            x, total, win = x0 + 92 + q * 157, totals[route], route == best
            length = 24 + (total - 40) * 4.2
            top = 220 + length
            out += spring(x, 220, length)
            hgt = 2.05
            out += rect(x - 46, top, 92, total * hgt + 10, 9, "#fff", INK if win else "#9aa8bd", 3 if win else 2)
            yy = top + 5
            for (_, colour), w, v in zip(CRITERIA, weights, values):
                out += rect(x - 41, yy, 82, w * v * hgt - 1.5, 3, colour, extra="" if win else "opacity='.62'")
                yy += w * v * hgt
            out += circle(x, top + total * hgt / 2 + 5, 24, "#fff", INK if win else "#9aa8bd", 2.5) + t(x, top + total * hgt / 2 + 13, total, 23, 900, INK, "middle")
            if win:
                out += bot(x, floor - 22, TEAL, "", 1.15, 270)
            out += t(x, floor + 25, route, 17.5, 800 if win else 500, INK if win else MUTED, "middle")
    lx = 44
    for name, colour in CRITERIA:
        out += rect(lx, 618, 17, 17, 4, colour) + t(lx + 25, 633, name, 18, 600)
        lx += 48 + len(name) * 9.6 + 12
    out += lines(44, 672, ["The heaviest route hangs lowest, and the robot takes it. Nothing in the robot changed, only the weights.",
                           "Whoever chooses the weights decides what “good” means."], 18.5, fill=MUTED)
    return page(716, "One robot, two measures, two decisions", "The same three routes, weighed twice. Every colour is one criterion, and its size is weight × score.", out)


# ---------------------------------------------------------------- Lab 4: the four components at work
def components():
    out = ""
    # the campus on the left
    x0, y0 = 44, 190
    board = tiles(4, 5, [(2, 1), (2, 2), (1, 4)], [(3, 3)]) + arrows({(0, 2): (270, .12), (0, 1): (270, .2), (0, 0): (0, .3), (1, 0): (0, .4), (2, 0): (0, .5)}) + group(world["FLAG"], *mid((3, 0))) + bot(*mid((1, 2)), GOLD, "L", 1.1, 270)
    out += rect(x0 - 6, y0 - 6, 4 * S + 12, 5 * S + 12, 15, "#fff", LINE, 1.5, "filter='url(#soft)'")
    out += f"<clipPath id='cmp'><rect x='{x0}' y='{y0}' width='{4 * S}' height='{5 * S}' rx='10'/></clipPath><g clip-path='url(#cmp)'>{group(board, x0, y0)}</g>"
    out += t(x0, 172, "Environment", 20, 900) + t(x0, y0 + 5 * S + 34, "env.step(action)", 16.5, 600, MUTED, family=MONO)
    # the robot
    rx, ry, rw, rh = 330, 130, 726, 392
    out += rect(rx, ry, rw, rh, 44, GOLD, "#fff", 5, "filter='url(#soft)'") + rect(rx + 12, ry + 12, rw - 24, rh - 24, 34, "#fffaf0")
    for dx in (70, rw - 130):
        out += rect(rx + dx, ry - 13, 60, 18, 6, "#27365a") + rect(rx + dx, ry + rh - 5, 60, 18, 6, "#27365a")

    def station(x, y, n, name, what, code, colour):
        return (rect(x, y, 214, 148, 14, "#fff", colour, 2.6) + circle(x + 24, y + 26, 14, colour) + t(x + 24, y + 32, n, 17, 900, "#fff", "middle") + t(x + 46, y + 32, name, 18.5, 900, colour)
                + lines(x + 16, y + 64, what, 17, 23, fill=INK) + rect(x + 10, y + 108, 194, 30, 7, "#f1f4f9") + t(x + 107, y + 128, code, 14.6 if len(code) < 22 else 13, 600, INK, "middle", MONO))

    perf = station(370, 164, "1", "Performance", ["takes the move with", "the highest guess"], "np.argmax(Q[state])", BLUE)
    crit = station(370, 344, "2", "Critic", ["says how good the", "result was: −1"], "reward", RED)
    learn = station(808, 344, "3", "Learning element", ["corrects the guess:", "4 becomes 6.25"], "guess + alpha * surprise", GREEN)
    prob = station(808, 164, "4", "Problem generator", ["asks for a new move", "from time to time"], "random.randrange(4)", VIOLET)
    # memory in the middle
    mx, my = 634, 252
    out += rect(mx, my, 124, 152, 12, "#27365a") + t(mx + 62, my + 25, "table Q", 16.5, 800, "#fff", "middle")
    for i, (d, v) in enumerate((("N", "6.25"), ("E", "−5"), ("S", "1.5"), ("W", "0"))):
        top = i == 0
        out += rect(mx + 10, my + 36 + i * 28, 104, 25, 5, "#ffe9b0" if top else "#3b4c72") + t(mx + 22, my + 54 + i * 28, d, 15.5, 800, INK if top else "#cfd9ea", family=MONO) + t(mx + 104, my + 54 + i * 28, v, 15.5, 700, INK if top else "#cfd9ea", "end", MONO)
    # flows
    out += path(f"M{mx} {my + 22}H604", BLUE, 5) + head(588, my + 22, 180, 14, BLUE)
    out += path("M808 392H776", GREEN, 5) + head(762, 392, 180, 14, GREEN)
    out += path("M584 470H790", RED, 5) + head(806, 470, 0, 14, RED) + capsule(696, 470, 118, "feedback", RED, 16, 30)
    out += path("M808 190H604", VIOLET, 5, extra="stroke-dasharray='3 11'") + head(588, 190, 180, 14, VIOLET) + capsule(696, 190, 128, "try this one", VIOLET, 16, 30)
    out += path("M370 226H244", BLUE, 6) + head(226, 226, 180, 16, BLUE) + capsule(292, 226, 84, "action", BLUE, 16, 30)
    out += path("M226 392H352", TEAL, 6) + head(369, 392, 0, 16, TEAL) + capsule(290, 392, 124, "new square", TEAL, 16, 30)
    out += perf + crit + learn + prob
    out += lines(44, 562, ["The numbers are the example of Task 2: the guess for north was 4, the robot got −1, and the next square promises 10.",
                           "The critic’s standard is fixed and comes from outside. The robot may change its guesses, but not the points."], 18.5, fill=MUTED)
    return page(612, "Inside the robot that learns", "Four components with four jobs. Under each one stands its line from your program.", out)


PICTURES = {**{f"journey{n}": (lambda n=n: road(n)) for n in range(1, 6)}, "loop": loop, "scales": scales, "components": components, "slide_road": lambda: road(0, whole=True)}

if __name__ == "__main__":
    render(sys.argv[1:], PICTURES, OUT)

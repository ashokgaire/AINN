"""The infographics of the labs of Chapters 3 to 7, one for each lab, with the robot and the campus of Chapter 2.

Uses the drawing kit of the Chapter 2 pictures and saves PNG files in scripts/chapters3to7/art/. Run this script only after
changing a picture. It needs Chrome or Chromium, Pillow and IPython.

    python chapters3to7_labs_art.py              draws all pictures
    python chapters3to7_labs_art.py queue_stack  draws one
"""
import math
import sys
from collections import deque
from pathlib import Path

from chapter2_lab90_art import AMBER, INK, LINE, MONO, MUTED, RED, TEAL, capsule, circle, group, head, lines, page, path, rect, render, t
from chapter2_robot_labs_art import BLUE, GOLD, GREEN, S, VIOLET, bot, label, mid, tiles, trail, world

OUT = Path(__file__).resolve().parent / "chapters3to7" / "art"
ORANGE = "#e4572e"


def frame(x, y, w, h, inner, name, r=14, scale=1.0):
    """A piece of the campus with a white border."""
    return (rect(x - 6, y - 6, w * scale + 12, h * scale + 12, r + 4, "#fff", LINE, 1.5, "filter='url(#soft)'")
            + f"<clipPath id='{name}'><rect x='0' y='0' width='{w}' height='{h}' rx='{r - 2}'/></clipPath>"
            + group(f"<g clip-path='url(#{name})'>{inner}</g>", x, y, 0, scale))


def number(square, text, fill, ink="#0b5256", opacity=.5, size=17):
    x, y = square[0] * S, square[1] * S
    return rect(x + 2, y + 2, S - 4, S - 4, 7, fill, extra=f"opacity='{opacity}'") + t(x + S / 2, y + S / 2 + size * .36, text, size, 900, ink, "middle")


# ---------------------------------------------------------------- Chapter 3, Lab 1: queue and stack
def explore(newest, rounds, cols=9, rows=5, start=(4, 2)):
    frontier, known, visited = deque([start]), {start}, []
    while len(visited) < rounds:
        here = frontier.pop() if newest else frontier.popleft()
        visited.append(here)
        for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            there = here[0] + dx, here[1] + dy
            if 0 <= there[0] < cols and 0 <= there[1] < rows and there not in known:
                known.add(there)
                frontier.append(there)
    return visited, list(frontier)


def queue_stack():
    out = ""
    for n, (newest, name, colour, code) in enumerate(((False, "BFS: the oldest square leaves first", BLUE, "popleft()"), (True, "DFS: the newest square leaves first", VIOLET, "pop()"))):
        x0 = 50 + n * 514
        visited, frontier = explore(newest, 13)
        board = tiles(9, 5) + "".join(number(q, "", "#f2b632", opacity=.55) for q in frontier)
        board += "".join(number(q, i + 1, colour, "#fff", .45 + .4 * i / 13) for i, q in enumerate(visited))
        out += t(x0 - 6, 144, name, 22, 900, colour) + frame(x0, 166, 9 * S, 5 * S, board, f"m{n}", scale=1.2)
    # the queue: people would call it a line. New squares join on the right, the oldest one leaves on the left.
    y = 486
    _, frontier = explore(False, 13)
    out += path(f"M56 {y}H520M56 {y + 70}H520", "#b7c4d6", 5)
    for i, q in enumerate(frontier[:6]):
        x = 78 + i * 72
        out += rect(x, y + 12, 58, 46, 9, "#f2b632" if i else BLUE, "#fff", 2) + t(x + 29, y + 41, f"{q[0]},{q[1]}", 18, 800, INK if i else "#fff", "middle", MONO)
    out += path(f"M66 {y + 92}H150", BLUE, 5) + head(50, y + 92, 180, 15, BLUE) + t(160, y + 99, "out: popleft()", 18.5, 700, BLUE, family=MONO)
    out += path(f"M506 {y + 92}H478", AMBER, 5) + head(462, y + 92, 180, 15, AMBER) + t(448, y + 99, "in", 18.5, 700, AMBER, "end", MONO)
    # the stack: plates. The newest one lies on top and leaves first.
    _, frontier = explore(True, 13)
    x = 664
    top = frontier[-4:]
    for i, q in enumerate(top):
        py = y + 78 - i * 27
        last = i == len(top) - 1
        out += f"<ellipse cx='{x}' cy='{py + 5}' rx='88' ry='17' fill='#1c2b4b' opacity='.15'/><ellipse cx='{x}' cy='{py}' rx='88' ry='17' fill='{VIOLET if last else '#f2b632'}' stroke='#fff' stroke-width='2.5'/>" + t(x, py + 6, f"{q[0]},{q[1]}", 18, 800, "#fff" if last else INK, "middle", MONO)
    out += path(f"M770 {y - 4}C 812 {y - 10} 822 {y - 18} 838 {y - 18}", VIOLET, 5) + head(856, y - 18, 0, 15, VIOLET) + t(868, y - 11, "out: pop()", 18.5, 700, VIOLET, family=MONO)
    out += lines(800, y + 36, ["New plates go on top,", "so the old ones wait", "at the bottom."], 18, 24, fill=MUTED)
    out += t(44, 624, "Numbers: the order of the visits. Yellow: the frontier, squares that are known and wait. Both searches started in the middle.", 18.5, 400, MUTED)
    return page(652, "One word apart", "The same campus and the same program. Only the rule for the next square is different.", out)


# ---------------------------------------------------------------- Chapter 3, Lab 2: look back (g) and look ahead (h)
def gauge(x, y, name, rule, parts, result, colour):
    """A card for one search with the number it reads. The results are not shown, because students predict them."""
    out = rect(x, y, 356, 118, 14, "#fff", LINE, 1.5, "filter='url(#soft)'") + rect(x, y, 9, 118, 4, colour)
    out += t(x + 28, y + 34, name, 21, 900, colour) + t(x + 338, y + 34, rule, 20, 700, INK, "end", MONO)
    at = x + 28
    for value, fill, word in parts:                  # one block for each unit, so that the length is the number
        out += rect(at, y + 49, value * 30 - 3, 24, 6, fill) + t(at + value * 15 - 1.5, y + 66.5, word, 16, 800, "#fff", "middle", MONO)
        at += value * 30
    return out + t(x + 28, y + 101, result, 17.5, 400, MUTED)


def back_and_ahead():
    walls, water = [(6, 2), (7, 2), (7, 3), (7, 4), (6, 6), (7, 6)], [(6, 3), (6, 4), (6, 5), (7, 5)]
    here, goal = (5, 4), (12, 4)
    x0, y0, w, h = 50, 136, 14 * S, 9 * S
    board = tiles(14, 9, walls, water)
    board += trail([(x, 4) for x in range(2, 6)], GOLD, sw=9, opacity=.95)
    hx, hy = mid(here)
    gx, gy = mid(goal)
    board += path(f"M{hx + 20} {hy}H{gx - 24}", ORANGE, 7, extra="stroke-dasharray='3 13'")
    board += circle(*mid((2, 4)), 9, "#fff", GOLD, 5) + group(world["FLAG"], gx, gy) + bot(hx, hy, GREEN, "", 1.15)
    board += capsule(mid((3, 4))[0] + 2, hy - 42, 92, "g = 3", GOLD, 18, 34) + capsule(mid((10, 4))[0], hy - 42, 92, "h = 7", ORANGE, 18, 34)
    out = frame(x0, y0, w, h, board, "river")
    out += t(x0 + 14, y0 + h + 40, "g: look back", 20, 900, GOLD) + lines(x0 + 14, y0 + h + 66, ["What did the way", "from the start cost?"], 18, 23, fill=MUTED)
    out += t(x0 + 318, y0 + h + 40, "h: look ahead", 20, 900, ORANGE) + lines(x0 + 318, y0 + h + 66, ["How far does the goal seem to be?", "This guess ignores walls and water."], 18, 23, fill=MUTED)
    x = 700
    out += t(x, y0 + 12, "Which number does each search read?", 19, 800, INK)
    out += gauge(x, y0 + 32, "Lowest cost first", "g", [(3, GOLD, "3")], "It looks only back: what did we pay?", GOLD)
    out += gauge(x, y0 + 168, "Greedy", "h", [(7, ORANGE, "7")], "It looks only ahead: is the goal near?", ORANGE)
    out += gauge(x, y0 + 304, "A*", "g + h", [(3, GOLD, "3"), (7, ORANGE, "7")], "It looks back and ahead.", GREEN)
    out += lines(x, y0 + 452, ["The square with the smallest number", "is visited next."], 18, 23, fill=MUTED)
    return page(656, "Look back and look ahead", "A step costs 1, a step into water costs 5. The robot has many squares to choose from. Which one is next?", out)


# ---------------------------------------------------------------- Chapter 3, Lab 3: three ways to make a plan better
HOT = "#c0412b"


def card(x, y, w, h, name, colour):
    return rect(x, y, w, h, 14, "#fff", LINE, 1.5, "filter='url(#soft)'") + rect(x, y, w, 9, 4, colour) + t(x + 22, y + 44, name, 22, 900, colour)


def cost_curve(u):
    """A cost landscape for u from 0 to 1: a shallow hollow on the left and a deep one on the right."""
    return 96 - 46 * math.exp(-((u - .26) / .13) ** 2) - 84 * math.exp(-((u - .74) / .15) ** 2)


def local_search():
    w, h, y0, out = 324, 420, 128, ""
    spot = lambda x, u: (x + 22 + u * (w - 44), y0 + 232 - cost_curve(u) * 1.35)
    for n, (name, colour) in enumerate((("Hill climbing", BLUE), ("Simulated annealing", HOT))):
        x = 44 + n * 344
        out += card(x, y0, w, h, name, colour)
        line = " L".join(f"{a:.1f} {b:.1f}" for a, b in (spot(x, i / 60) for i in range(61)))
        out += path(f"M{line} V{y0 + 262} H{x + 22} Z", "none", 0, "#dfe8f2") + path(f"M{line}", INK, 4)
        out += t(x + 24, y0 + 78, "cost", 16, 700, MUTED)
        places = (.06, .12, .18) if not n else (.06, .16, .26, .36, .46, .56, .66)
        for u in places:
            a, b = spot(x, u)
            out += circle(a, b - 12, 10, colour, "#fff", 2, "opacity='.38'")
        a, b = spot(x, .26 if not n else .74)
        out += circle(a, b - 14, 14, colour, "#fff", 3)
        rows = ["Take the best neighbour.", "Stop if nothing is better."] if not n else ["Take a random neighbour.", "While it is hot, a worse plan", "is sometimes accepted."]
        out += lines(x + 22, y0 + 298, rows, 18.5, 26) + t(x + 22, y0 + h - 22, "Stuck in the first hollow." if not n else "Over the hill, into the deep one.", 17.5, 700, colour)
    x = 44 + 2 * 344
    out += card(x, y0, w, h, "Genetic algorithm", GREEN)
    mother, father, cut = "SMTWSMTW", "MMWSTTSW", 3
    for row, (who, plan) in enumerate((("mother", mother), ("father", father), ("child", mother[:cut] + father[cut:]))):
        y = y0 + 84 + row * 62 + (14 if row == 2 else 0)
        out += t(x + 22, y, who, 16, 700, MUTED)
        for i, day in enumerate(plan):
            first = who == "mother" or who == "child" and i < cut
            used = who == "child" or (i < cut) == (who == "mother")
            changed = who == "child" and i == 6
            out += (rect(x + 22 + i * 35, y + 7, 31, 31, 6, GOLD if changed else BLUE if first else ORANGE, INK if changed else "none", 2.5 if changed else 0, "" if used else "opacity='.3'")
                    + t(x + 37.5 + i * 35, y + 29, "M" if changed else day, 17, 800, "#fff", "middle", MONO))
        if who != "child":
            out += path(f"M{x + 20 + cut * 35} {y + 1}V{y + 44}", INK, 3, extra="stroke-dasharray='1 7'")
    out += lines(x + 22, y0 + 298, ["Cut two good plans and join", "the pieces. Then change one", "entry by chance (yellow)."], 18.5, 26)
    out += t(x + 22, y0 + h - 22, "One letter is the day of one exam.", 17.5, 700, GREEN)
    return page(578, "Three ways to make a plan better", "Nobody asks for the way. Only the finished plan counts, and a low cost is good.", out)


# ---------------------------------------------------------------- Chapter 3, Lab 4: think about the answer
def grid(x, y, signs, new=None, size=84):
    """A tic-tac-toe board with its centre at (x, y). new: the square of the last move."""
    k, out = size / 3, rect(x - size / 2 - 5, y - size / 2 - 5, size + 10, size + 10, 10, "#fff", LINE, 1.5, "filter='url(#soft)'")
    if new is not None:
        out += rect(x - size / 2 + new % 3 * k + 1, y - size / 2 + new // 3 * k + 1, k - 2, k - 2, 4, "#ffe9b0")
    for i in (1, 2):
        out += path(f"M{x - size / 2 + i * k} {y - size / 2 + 2}v{size - 4}M{x - size / 2 + 2} {y - size / 2 + i * k}h{size - 4}", "#b7c4d6", 2.5)
    for i, sign in enumerate(signs):
        if sign != ".":
            out += t(x - size / 2 + (i % 3 + .5) * k, y - size / 2 + (i // 3 + .5) * k + k * .27, sign, k * .78, 900, BLUE if sign == "X" else ORANGE, "middle")
    return out


def value(x, y, v):
    return capsule(x, y, 52, v, {"+1": GREEN, "0": MUTED, "−1": "#cb3347"}[v], 17, 31)


def think_twice():
    out, start = "", "XOXOOX..."
    put = lambda board, square, sign: board[:square] + sign + board[square + 1:]
    top, second, third = 182, 338, 500
    tree = ((196, 6, "−1", ((112, 7, "−1", "O wins"), (280, 8, "0", "a draw"))), (560, 7, "0", ((476, 6, "+1", "X wins next"), (644, 8, "0", "a draw"))), (880, 8, "+1", ()))
    out += t(44, top - 10, "X moves.", 20, 900, BLUE) + t(44, top + 15, "X wants +1.", 17.5, 400, MUTED)
    out += t(44, second - 62, "O answers.", 20, 900, ORANGE) + t(44, second - 38, "O wants −1.", 17.5, 400, MUTED)
    links = boards = ""
    for x, square, v, answers in tree:
        board = put(start, square, "X")
        links += path(f"M538 {top + 50}L{x} {second - 50}", GREEN if v == "+1" else "#b7c4d6", 7 if v == "+1" else 3.5)
        for ax, reply, av, word in answers:
            links += path(f"M{x} {second + 50}L{ax} {third - 50}", ORANGE if av == v else "#b7c4d6", 6 if av == v else 3.5)
            boards += grid(ax, third, put(board, reply, "O"), reply) + value(ax, third + 64, av) + t(ax, third + 100, word, 16.5, 400, MUTED, "middle")
        boards += grid(x, second, board, square) + value(x + 76, second, v)
    out += links + boards + grid(538, top, start) + value(614, top, "+1")
    out += lines(800, second + 92, ["X has three in a column.", "The game is over."], 17.5, 24, fill=MUTED)
    out += rect(764, third - 8, 292, 92, 14, "#fff", LINE, 1.5) + lines(784, third + 24, ["X takes the largest value,", "O takes the smallest one."], 19, 30, weight=700)
    return page(626, "Think about the answer of the other side", "Three squares are free. Read the values from the bottom to the top.", out)


PICTURES = {"queue_stack": queue_stack, "back_and_ahead": back_and_ahead, "local_search": local_search, "think_twice": think_twice}

if __name__ == "__main__":
    render(sys.argv[1:], PICTURES, OUT)

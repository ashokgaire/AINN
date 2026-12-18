"""Chapter 3, §3.4: the minimax slides that are computed here, not typed in.

zero_sum_slide()  : utilities of both players add up to 0, so one number per end is enough;
                    worked on a tic-tac-toe position (the tree is generated and evaluated below).
minimax_slide()   : the exam answer on a three-level tree (MAX, MIN, MAX), with a step-through
                    diagram (chapter3/js/75_minimaxstep.js). The static figure inside is the fallback.
Every value, the order of the trace and the tic-tac-toe tree are calculated by the functions in this file.
"""

import json

from chapter2_deck import note
from chapter3_algorithms import BLUE, GREEN, INK, ORANGE, _svg, _t

# ---------------------------------------------------------------- the three-level tree
LEAVES = [4, 8, 9, 3, 2, -2, 9, -1]
NAMES = ["root", "A", "B", "C", "D", "E", "F"]          # level by level: root (MAX), A B (MIN), C D E F (MAX)


def _tree():
    """Nodes 0-6 inner, 7-14 leaves. Returns the node list with positions, kind and children."""
    nodes = []
    for i, name in enumerate(NAMES):
        depth = 0 if i == 0 else 1 if i < 3 else 2
        nodes.append({"id": i, "name": name, "kind": "max" if depth % 2 == 0 else "min", "kids": [2 * i + 1, 2 * i + 2], "depth": depth})
    for j, v in enumerate(LEAVES):
        nodes.append({"id": 7 + j, "name": "", "kind": "leaf", "kids": [], "value": v, "depth": 3})
    for n in nodes:
        n["y"] = 52 + 104 * n["depth"]
    for j in range(8):
        nodes[7 + j]["x"] = 110 + 112 * j
    for i in range(6, -1, -1):
        nodes[i]["x"] = (nodes[nodes[i]["kids"][0]]["x"] + nodes[nodes[i]["kids"][1]]["x"]) / 2
    return nodes


def _solve(nodes):
    """Minimax with the order of completion: [(id, child values, value)]."""
    order = []

    def value(i):
        n = nodes[i]
        if n["kind"] == "leaf":
            return n["value"]
        got = [value(k) for k in n["kids"]]
        v = max(got) if n["kind"] == "max" else min(got)
        n["value"] = v
        order.append((i, got, v))
        return v
    value(0)
    return order


def _show(v):
    return str(v).replace("-", "−")


def _calc(kind, got, v):
    return f"{kind}({', '.join(map(_show, got))}) = {_show(v)}"


def _triangle(x, y, kind, text, colour, size=30):
    if kind == "max":
        pts, ty = f"{x},{y - size} {x - size * 1.15},{y + size * 0.72} {x + size * 1.15},{y + size * 0.72}", y + 12
    else:
        pts, ty = f"{x - size * 1.15},{y - size * 0.72} {x + size * 1.15},{y - size * 0.72} {x},{y + size}", y + 2
    return (f'<polygon points="{pts}" fill="{colour}22" stroke="{colour}" stroke-width="3" stroke-linejoin="round"/>'
            + _t(x, ty, text, "h", f"font-size:19px;fill:{colour};"))


def _figure(nodes, order):
    """The finished tree: every value, the calculation beside every triangle, the line of best play."""
    best = set()
    i = 0
    while nodes[i]["kind"] != "leaf":
        n = nodes[i]
        kid = max(n["kids"], key=lambda k: nodes[k]["value"]) if n["kind"] == "max" else min(n["kids"], key=lambda k: nodes[k]["value"])
        best.add((i, kid))
        i = kid
    calc = {i: _calc(nodes[i]["kind"], got, v) for i, got, v in order}
    out = []
    for n in nodes:
        for k in n["kids"]:
            on = (n["id"], k) in best
            out.append(f'<line x1="{n["x"]}" y1="{n["y"] + 22}" x2="{nodes[k]["x"]}" y2="{nodes[k]["y"] - 22}" '
                       f'stroke="{GREEN if on else "#9fb3c4"}" stroke-width="{6 if on else 2.5}" stroke-linecap="round"/>')
    for n in nodes:
        x, y = n["x"], n["y"]
        if n["kind"] == "leaf":
            on = any(k == n["id"] for _, k in best)
            out.append(f'<rect x="{x - 22}" y="{y - 19}" width="44" height="38" rx="7" fill="#fff" stroke="{GREEN if on else INK}" stroke-width="{4 if on else 2.5}"/>')
            out.append(_t(x, y + 7, _show(n["value"]), "h"))
            continue
        colour = BLUE if n["kind"] == "max" else ORANGE
        out.append(_triangle(x, y, n["kind"], _show(n["value"]), colour))
        out.append(_t(x - 40, y + 5, n["name"] if n["id"] else "", "h", f"fill:{INK};", "end"))
        if n["depth"] == 2:      # little room beside: write it under the two leaves
            out.append(_t(x, 410, calc[n["id"]], "s", f"fill:{colour};font-weight:700;"))
        else:
            out.append(_t(x + 40, y + (10 if n["kind"] == "max" else 0), calc[n["id"]], "s", f"fill:{colour};font-weight:700;", "start"))
    for d, (who, colour) in enumerate([("MAX", BLUE), ("MIN", ORANGE), ("MAX", BLUE), ("end", INK)]):
        out.append(_t(4, 58 + 104 * d, who, "h", f"fill:{colour};font-size:15px;", "start"))
    return "".join(out)


def minimax_slide():
    nodes = _tree()
    order = _solve(nodes)
    root_move = nodes[max(nodes[0]["kids"], key=lambda k: nodes[k]["value"])]["name"]
    fallback = _svg(1000, 425, "A game tree with three levels: MAX at the root, MIN nodes A and B, MAX nodes C, D, E, F and eight leaves "
                    "4, 8, 9, 3, 2, −2, 9, −1. C = 8, D = 9, E = 2, F = 9, A = 8, B = 2, root = 8: MAX plays A.", _figure(nodes, order))
    data = {"nodes": [{k: n[k] for k in ("id", "name", "kind", "kids", "x", "y", "depth") if k in n} | ({"value": n["value"]} if n["kind"] == "leaf" else {})
                      for n in nodes]}
    sim = (f'<div class="demo c2-sim k3-pq" data-demo="k3-minimax"><script type="application/json" data-tree>{json.dumps(data)}</script>'
           f'{fallback}</div>')
    steps = [
        "If the state is terminal, return its <strong>utility</strong>.",
        "Otherwise call minimax on every child, from left to right (a depth-first search).",
        "If MAX is to move, return the <strong>largest</strong> child value.",
        "If MIN is to move, return the <strong>smallest</strong> child value.",
        "At the root: play the move whose child has the largest value.",
    ]
    rows = [[f"{i + 1}", NAMES[n] + (" (MAX)" if nodes[n]["kind"] == "max" else " (MIN)"), ", ".join(map(_show, got)),
             f"<strong>{_calc(nodes[n]['kind'], got, v)}</strong>"] for i, (n, got, v) in enumerate(order)]
    rows[-1][-1] += f" → play <strong>{root_move}</strong>"
    lead = ("<strong>Minimax</strong> on three levels: MAX moves, MIN answers, MAX moves again, then the game ends. "
            "Press <strong>Next step</strong>: the values travel up, one node at a time, in the order of a depth-first search.")
    body = (f'<p class="c2-lead">{lead}</p>{sim}'
            f'<div class="c2-split"><div><h3>Algorithm</h3><ol class="k3-steps k3-algo">{"".join(f"<li>{s}</li>" for s in steps)}</ol>'
            f'<div class="c2-callout tip"><strong>In the exam:</strong> draw the tree, write the value in every triangle, '
            f'write the min(…) or max(…) beside it, mark the line of best play, and <em>name the move</em>.</div></div>'
            f'<div><h3>Trace: the order in which values are known</h3><div class="table-wrap k3-fit"><table class="k3-roomy k3-trace">'
            f'<thead><tr><th>#</th><th>Node</th><th>Child values</th><th>Value</th></tr></thead><tbody>'
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + '</tbody></table></div></div></div>')
    notes = note(
        "This is the exam answer, now on a tree with three levels, so that MAX chooses twice. Press Next step and follow the yellow ring.\n\nMinimax is a depth-first search. It goes down on the left: root, A, C, and reads the leaf 4, then the leaf 8. Now C is finished: MAX takes the larger, max of 4 and 8 is 8. Write it beside C. Then D: max of 9 and 3 is 9. Now A is finished: MIN takes the smaller, min of 8 and 9 is 8.\n\nThe right half: E is max of 2 and minus 2, which is 2. F is max of 9 and minus 1, 9. B is min of 2 and 9, 2. MIN can hold MAX down to 2 on this side, although there are two 9s.\n\nThe root: max of 8 and 2 is 8. MAX plays A, and the green line is the game when both play perfectly: A, then C, then the leaf 8.\n\nThe trace table on the right is in the same order as the steps. That is the order of completion in a depth-first search, and it is the order the exam wants.",
        "A chess engine thinking three half-moves ahead calculates exactly this: my move, the answer, my move, then a score.",
        "Planning a negotiation: what I offer, what they answer, what I then offer, and only then the result.",
        "Under B there are two leaves with 9. Why can MAX not get a 9 there?",
        "Because MIN chooses at B. MIN compares E (2) with F (9) and goes to E. On that side MAX gets only 2.",
        "“MAX takes the largest leaf of the whole tree.” No: every level alternates, and each value comes from the level below it.",
        "Now it is your turn, with pen and paper.",
        moves=["Before pressing Next, ask the class to predict the first number that becomes known (C, 8).",
               "Stop at A = 8 and ask: do we already know the root? No, B is still open.",
               "At the end, read the trace rows aloud in order, and name the move: A."],
    )
    return "§3.4.1 Minimax • Algorithm and diagram", body, notes, "k3-minimax"


# ---------------------------------------------------------------- zero-sum, with tic-tac-toe
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
START = "..OOX.XXO"                    # X to move; the empty squares are 0, 1 and 5


def _winner(b):
    for a, c, d in LINES:
        if b[a] != "." and b[a] == b[c] == b[d]:
            return b[a]
    return None


def _game(b, turn, placed=None):
    """The whole tree from b, as nested dicts with the value for MAX (= X)."""
    w = _winner(b)
    if w or "." not in b:
        u = 1 if w == "X" else -1 if w == "O" else 0
        return {"board": b, "placed": placed, "turn": turn, "end": True, "value": u, "kids": [],
                "why": "X wins" if w == "X" else "O wins" if w == "O" else "draw"}
    nxt = "O" if turn == "X" else "X"
    kids = [_game(b[:i] + turn + b[i + 1:], nxt, i) for i in range(9) if b[i] == "."]
    vals = [k["value"] for k in kids]
    return {"board": b, "placed": placed, "turn": turn, "end": False, "kids": kids,
            "value": max(vals) if turn == "X" else min(vals)}


def _board(x, y, node, cell=21):
    out = [f'<rect x="{x - 1.5 * cell - 4}" y="{y - 1.5 * cell - 4}" width="{3 * cell + 8}" height="{3 * cell + 8}" rx="8" fill="#fff" stroke="#c5d4e0" stroke-width="1.5"/>']
    for i, ch in enumerate(node["board"]):
        cx, cy = x + (i % 3 - 1) * cell, y + (i // 3 - 1) * cell
        if i == node["placed"]:
            out.append(f'<rect x="{cx - cell / 2 + 1}" y="{cy - cell / 2 + 1}" width="{cell - 2}" height="{cell - 2}" rx="3" fill="#ffe3a3"/>')
        if ch != ".":
            out.append(_t(cx, cy + 6, ch, "", f"font-size:{cell - 3}px;font-weight:900;fill:{BLUE if ch == 'X' else ORANGE};"))
    for k in (1, 2):
        out.append(f'<line x1="{x - 1.5 * cell + k * cell}" y1="{y - 1.5 * cell}" x2="{x - 1.5 * cell + k * cell}" y2="{y + 1.5 * cell}" stroke="#d6e0e8"/>'
                   f'<line x1="{x - 1.5 * cell}" y1="{y - 1.5 * cell + k * cell}" x2="{x + 1.5 * cell}" y2="{y - 1.5 * cell + k * cell}" stroke="#d6e0e8"/>')
    return "".join(out)


def _game_figure(tree):
    levels, out = [], []

    def collect(n, d):
        while len(levels) <= d:
            levels.append([])
        levels[d].append(n)
        for k in n["kids"]:
            collect(k, d + 1)
    collect(tree, 0)
    # leaves get evenly spaced x by order; parents sit above their children
    width, rows = 960, len(levels)
    leaves = []

    def place_leaves(n):
        if not n["kids"]:
            leaves.append(n)
        for k in n["kids"]:
            place_leaves(k)
    place_leaves(tree)
    for i, leaf in enumerate(leaves):
        leaf["x"] = 70 + (width - 140) * i / max(1, len(leaves) - 1)

    def place(n):
        if n["kids"]:
            for k in n["kids"]:
                place(k)
            n["x"] = sum(k["x"] for k in n["kids"]) / len(n["kids"])
    place(tree)
    for d, level in enumerate(levels):
        for n in level:
            n["y"] = 52 + d * 118
    for d, level in enumerate(levels):
        for n in level:
            for k in n["kids"]:
                on = k["value"] == n["value"]
                out.append(f'<line x1="{n["x"]}" y1="{n["y"] + 38}" x2="{k["x"]}" y2="{k["y"] - 38}" stroke="{GREEN if on else "#b9c8d5"}" stroke-width="{4 if on else 2}"/>')
    for d, level in enumerate(levels):
        for n in level:
            out.append(_board(n["x"], n["y"], n))
            v = _show(n["value"]) if n["value"] <= 0 else f"+{n['value']}"
            if n["end"]:
                colour = GREEN if n["value"] > 0 else ORANGE if n["value"] < 0 else INK
                out.append(_t(n["x"], n["y"] + 52, f"{n['why']}: {v}", "s", f"fill:{colour};font-weight:800;"))
            else:
                colour = BLUE if n["turn"] == "X" else ORANGE
                word = "max" if n["turn"] == "X" else "min"
                left = n["x"] > 840          # near the right edge: write the label on the left of the board
                lx, anchor = (n["x"] - 44, "end") if left else (n["x"] + 44, "start")
                out.append(_t(lx, n["y"] - 10, f"{'X' if n['turn'] == 'X' else 'O'} to move", "s", f"fill:{colour};", anchor))
                out.append(_t(lx, n["y"] + 10, f"{word} = {v}", "s", f"fill:{colour};font-weight:800;", anchor))
    height = 52 + (rows - 1) * 118 + 70
    return _svg(960, height, "Tic-tac-toe, X to move with three empty squares. The top middle square wins at once (+1). "
                "The right middle square leads to a draw (0). The top left square lets O win (−1). The value of the position is +1.", "".join(out))


def zero_sum_slide():
    tree = _game(START, "X")
    vals = {k["placed"]: k["value"] for k in tree["kids"]}
    assert vals == {0: -1, 1: 1, 5: 0} and tree["value"] == 1, vals
    table = ('<div class="table-wrap k3-fit"><table class="k3-roomy"><thead><tr><th>End of the game</th><th>Utility for X (MAX)</th>'
             '<th>Utility for O (MIN)</th><th>Sum</th></tr></thead><tbody>'
             '<tr><td>X wins</td><td class="c2-good">+1</td><td class="c2-bad">−1</td><td><strong>0</strong></td></tr>'
             '<tr><td>draw</td><td>0</td><td>0</td><td><strong>0</strong></td></tr>'
             '<tr><td>O wins</td><td class="c2-bad">−1</td><td class="c2-good">+1</td><td><strong>0</strong></td></tr>'
             '</tbody></table></div>')
    body = (f'<p class="c2-lead"><strong>Zero-sum</strong>: at every end of the game, the utilities of the two players <strong>add up to 0</strong> '
            f'(or to the same constant). What one wins, the other loses.</p>'
            f'<div class="c2-split"><div><h3>The utilities of tic-tac-toe</h3>{table}</div>'
            f'<div><div class="c2-callout tip"><strong>So one number is enough.</strong> U<sub>O</sub> = −U<sub>X</sub>. '
            f'O maximising its own utility is the same as O <strong>minimising</strong> X\'s utility. We write only X\'s number: '
            f'X is <span style="color:{BLUE};font-weight:800">MAX</span>, O is <span style="color:{ORANGE};font-weight:800">MIN</span>.</div>'
            f'<div class="c2-callout"><strong>Not zero-sum?</strong> If both can lose (a deal that fails) or both can win, '
            f'one number is not enough, and plain minimax does not apply.</div></div></div>'
            f'<h3>Worked: X to move, three empty squares</h3>{_game_figure(tree)}'
            f'<p class="c2-small">Yellow square: the move just made. Green edges: what each player chooses. '
            f'The ends carry X\'s utility; every board above them takes the max (X to move) or the min (O to move) of its children.</p>')
    notes = note(
        "Before we calculate, we need one agreement: whose number do we write at the end of the game? In tic-tac-toe, when X wins, X gets plus 1 and O gets minus 1. A draw gives both 0. When O wins, it is the other way. Look at the last column: the sum is always 0. This is what zero-sum means.\n\nBecause the sum is 0, O's number is always minus X's number. So we write only X's number. X wants it large, so X is MAX. O wants its own number large, which is the same as wanting X's number small, so O is MIN. That is the whole reason why one number per leaf is enough.\n\nNow the board. X is to move, and three squares are free. Follow the tree with me.\n\nTop middle: X has three in the middle column and wins at once, plus 1.\n\nRight middle: O is to move, so O takes the minimum. If O plays the top left, X completes the middle column and wins. So O blocks in the top middle, and the game ends in a draw. The minimum is 0.\n\nTop left: O answers in the right middle square and completes the right column. O wins, minus 1. The other answer would give a draw, but MIN takes the minus 1.\n\nAt the top, X takes the max of minus 1, plus 1 and 0: plus 1, the top middle square.",
        "Chess, Go and tic-tac-toe are zero-sum. A trade between two companies is usually not: a good deal can be good for both.",
        "Splitting a fixed pizza is zero-sum: every slice I take, you do not get. Baking a bigger pizza together is not.",
        "A game gives the winner 3 points and the loser 1 point (a participation point). Is it zero-sum?",
        "It is constant-sum: the two always add up to 4. That is enough for minimax: use U = (my points − 2), which is +1 or −1.",
        "“Zero-sum means the score is 0 at the end.” No: it means that the two players' scores always add up to the same number.",
        "With one number per leaf, the whole calculation is two rules: max for MAX, min for MIN.",
        moves=["Write the three rows of the table on the board and ask the class to fill in the last column.",
               "Cover the tree and let the class find X's best move first. Most will see the winning move; ask what happens after the top-left square."],
    )
    return "§3.4 Zero-sum • One number for both players", body, notes

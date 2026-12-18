"""Chapter 3, §3.2.2.1: four slides on the heuristic values of A*.

1. How to get h values: relax the problem, compute, round down, check (worked on one map).
2. Underestimation: h <= true cost. A* stays optimal; the smaller h, the more visits.
3. Overestimation: one value too large. A* returns a dearer path.
4. Under vs over side by side, and a pen-and-paper classwork (solution in the notes).

All traces were calculated with a program (ties never occur on this map):
  straight-line h (rounded down)  S 10, A 8, B 7, C 3, D 5, G 0; true cost S 14, A 11, B 9, C 4, D 6
  A* with it:          visits S, B, C, G       -> S-B-C-G = 14
  A* with h = 0:       visits S, B, A, C, D, G -> 14
  A* with h = h*:      visits S, B, C, G, f stays 14
  A* with h(B) = 14:   visits S, A, D, G       -> S-A-D-G = 18 (B waits with f = 19)
Classwork: S-X 3, S-Y 4, X-G 6, Y-G 3. True cost S 7, X 6, Y 3.
  table 1 (S 6, X 5, Y 2): visits S, Y, G -> 7.   table 2 (Y = 6): visits S, X, G -> 9.
"""

from chapter2_deck import note
from chapter3_algorithms import GREEN, INK, ORANGE, RED, _badge, _edge, _node, _svg, _t

COORD = {"S": (0, 0), "A": (3, 4), "B": (3, -3), "C": (7, -2), "D": (7, 4), "G": (10, 0)}
ROADS = [("S", "A", 7), ("S", "B", 5), ("A", "D", 5), ("D", "G", 6), ("B", "C", 5), ("C", "G", 4)]
H_LINE = {"S": 10, "A": 8, "B": 7, "C": 3, "D": 5, "G": 0}
H_TRUE = {"S": 14, "A": 11, "B": 9, "C": 4, "D": 6, "G": 0}
CALC = {"S": "√(10² + 0²) = 10", "A": "√(7² + 4²) = 8.06", "B": "√(7² + 3²) = 7.62",
        "C": "√(3² + 2²) = 3.61", "D": "√(3² + 4²) = 5", "G": "0"}


def _xy(node):
    x, y = COORD[node]
    return 120 + 68 * x, 205 - 40 * y


def _map(h, kinds=None, order=(), path=(), path_colour=GREEN, red=(), grid=False, extra="", height=380):
    """The map: roads with costs, places with their h. red: places whose h is too large."""
    kinds = kinds or {}
    out = []
    if grid:
        for gx in range(0, 11):
            x = 120 + 68 * gx
            out.append(f'<line x1="{x}" y1="25" x2="{x}" y2="345" stroke="#e6edf3"/>'
                       + _t(x, 365, str(gx), "s", "fill:#8a9aaa;"))
        for gy in range(-3, 5):
            y = 205 - 40 * gy
            out.append(f'<line x1="120" y1="{y}" x2="800" y2="{y}" stroke="#e6edf3"/>'
                       + _t(105, y + 5, str(gy), "s", "fill:#8a9aaa;", "end"))
        out.append(_t(820, 365, "x (km)", "s", "fill:#8a9aaa;", "start"))
    on = {frozenset(p) for p in zip(path, path[1:])}
    for a, b, c in ROADS:
        hit = frozenset((a, b)) in on
        out.append(_edge(_xy(a), _xy(b), path_colour if hit else "#9fb3c4", 7 if hit else 3))
    out.append(extra)
    for a, b, c in ROADS:
        pa, pb = _xy(a), _xy(b)
        mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
        out.append(f'<rect x="{mx - 15:g}" y="{my - 14:g}" width="30" height="26" rx="6" fill="#fff" stroke="#c5d4e0"/>')
        out.append(_t(mx, my + 5, str(c), "", "font-weight:800;"))
    for k in COORD:
        x, y = _xy(k)
        out.append(_node(x, y, k, kinds.get(k, "goal" if k == "G" else "plain"), 24, 19))
        if k in order:
            out.append(_badge(x + 24, y - 22, str(order.index(k) + 1)))
        if h is not None:
            bad = k in red
            hy = y + (40 if COORD[k][1] >= 0 and k not in ("S", "G") else -40) if k not in ("S", "G") else y + 42
            colour, fill, stroke = (RED, "#fde3dc", RED) if bad else (ORANGE, "#fdf1e6", "#e7b48c")
            out.append(f'<rect x="{x - 34:g}" y="{hy - 14:g}" width="68" height="24" rx="12" fill="{fill}" stroke="{stroke}"/>')
            out.append(_t(x, hy + 4, f"h = {h[k]}", "s", f"fill:{colour};font-weight:700;"))
    return "".join(out)


def _table(head, rows, cls="k3-roomy k3-trace"):
    h = "".join(f"<th>{c}</th>" for c in head)
    r = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
    return f'<div class="table-wrap k3-fit"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{r}</tbody></table></div>'


# ---------------------------------------------------------------- 1. how to get the values
def values_slide():
    ax, ay = _xy("A")
    gx, gy = _xy("G")
    bird = (f'<line x1="{ax}" y1="{ay}" x2="{gx}" y2="{gy}" stroke="{GREEN}" stroke-width="3" stroke-dasharray="9 7"/>'
            f'<line x1="{ax}" y1="{gy}" x2="{gx}" y2="{gy}" stroke="{GREEN}" stroke-width="1.5" stroke-dasharray="3 4" opacity=".7"/>'
            f'<line x1="{ax}" y1="{ay}" x2="{ax}" y2="{gy}" stroke="{GREEN}" stroke-width="1.5" stroke-dasharray="3 4" opacity=".7"/>'
            + _t(ax + 18, gy - 14, "A → G as a bird flies: √(7² + 4²) = 8.06 km", "s", f"fill:{GREEN};font-weight:700;", "start"))
    fig = _svg(960, 380, "A map on a grid in km. S at (0,0), A (3,4), B (3,-3), C (7,-2), D (7,4), goal G (10,0). Roads S-A 7, S-B 5, A-D 5, D-G 6, B-C 5, C-G 4. "
                         "A dashed straight line from A to G is 8.06 km long.",
               _map(H_LINE, grid=True, extra=bird))
    steps = [
        "<strong>Relax</strong> the problem: drop one rule. Here: <em>you must follow the roads</em>. Now you may fly straight.",
        "<strong>Solve</strong> the easy problem with a formula, for every place n: h(n) = √((x − x<sub>G</sub>)² + (y − y<sub>G</sub>)²).",
        "<strong>Round down</strong>, never up: 8.06 → 8. Rounding up could make the guess too large.",
        "<strong>Check</strong>: h(G) = 0, and h(n) ≤ the true cost h*(n) for every n.",
    ]
    rows = [[k, f"({COORD[k][0]}, {COORD[k][1]})", CALC[k], f"<strong>{H_LINE[k]}</strong>", str(H_TRUE[k]), '<span class="c2-good">✓</span>']
            for k in COORD]
    body = (f'<p class="c2-lead">Where do the numbers h(n) come from? Nobody types them in by feeling. They are <strong>calculated</strong>, '
            f'with one recipe that always gives a guess that is <strong>never too large</strong>.</p>{fig}'
            f'<div class="c2-split"><div><h3>The recipe</h3><ol class="k3-steps k3-algo">{"".join(f"<li>{s}</li>" for s in steps)}</ol>'
            f'<div class="c2-callout tip"><strong>Other relaxations.</strong> Grid without diagonals: |dx| + |dy|. '
            f'Travel <em>time</em>: distance ÷ top speed. 8-puzzle: tiles may jump or slide over each other. Two good guesses: take max(h₁, h₂).</div></div>'
            f'<div><h3>Trace: every place</h3>{_table(["n", "(x, y)", "straight line to G", "h(n)", "true h*(n)", "h ≤ h*"], rows)}</div></div>')
    notes = note(
        "So far the h values were simply given. In the exam and in real programs you must make them yourself. Here is the recipe, and it has four steps.\n\nStep one, relax: we drop a rule of the problem. The rule here is: you must drive on the roads. Without it you could fly straight to the goal.\n\nStep two: in the easy problem the answer is a formula. The straight line from A at 3, 4 to G at 10, 0 is the square root of 7 squared plus 4 squared, 8.06.\n\nStep three: round down. 8.06 becomes 8. If we rounded up, a guess could become larger than the truth.\n\nStep four: check. h of the goal is 0, and each guess is at most the true cost. The last two columns show it: 10 is less than 14, 8 less than 11, and so on.\n\nWhy does it always work? The easy problem has fewer rules, so its answer can never be larger than the answer of the real problem. No road is shorter than flying.",
        "A navigation app shows “at least 25 minutes” before it knows the traffic: the distance divided by the speed limit. The trip is never faster.",
        "Ask a friend how far it is to the market. They point and say “about 500 metres as the crow flies”. Walking through the lanes is always more.",
        "In a city grid where cars only drive east-west and north-south, which formula is better than the straight line, and is it still admissible?",
        "|dx| + |dy|, the Manhattan distance. Cars cannot drive shorter than that, so it is admissible, and it is larger than the straight line, so it is better.",
        "“The heuristic is the real distance.” No: the real distance is h*, which we do not know before the search. h is a cheap guess from an easier problem.",
        "The same recipe works for a puzzle, where there is no map: drop a rule of the game.",
        moves=["Let the class compute h(A) and h(C) with a calculator before you show the table.",
               "Ask why we round 7.62 down to 7 and not up to 8. Then: is 8 still ≤ 9? Yes, here it would be lucky, but rounding up is never safe in general."],
    )
    return "§3.2.2.1 Heuristics • How to calculate h", body, notes


# ---------------------------------------------------------------- 2. underestimation
def under_slide():
    order = ["S", "B", "C", "G"]
    kinds = {k: "visited" for k in order}
    kinds.update({"G": "goal", "A": "frontier"})
    fig = _svg(960, 380, "The same map with the straight-line guesses. A* visits S, B, C and G and finds S-B-C-G with cost 14. A waits with f = 15.",
               _map(H_LINE, kinds, order, ["S", "B", "C", "G"]) + _t(840, 160, "cost 14", "h", f"fill:{GREEN};"))
    steps = [
        "Every guess is too small or exact: h(n) ≤ h*(n).",
        "Then for a node n on the best path: f(n) = g(n) + h(n) ≤ g(n) + h*(n) = 14, the best cost C*.",
        "A goal reached on a worse path has f = its cost &gt; 14.",
        "So all nodes of the best path leave the queue <strong>before</strong> any worse goal: A* returns 14.",
    ]
    rows = [["S: 0 + 10 = 10", "B 5 + 7 = 12, A 7 + 8 = 15"], ["B: 12", "C 10 + 3 = 13, A 15"],
            ["C: 13", "G 14 + 0 = 14, A 15"], ["<strong>G: 14</strong>", "goal: <strong>S → B → C → G = 14</strong>"]]
    compare = _table(["h", "visits", "cost"], [["h = 0 (lowest cost first)", "6: S B A C D G", "14 ✓"],
                                              ["straight line (under)", "4: S B C G", "14 ✓"],
                                              ["h = h* (exact)", "4: S B C G, f stays 14", "14 ✓"]], "k3-roomy")
    body = (f'<p class="c2-lead"><strong>Underestimation</strong>: every guess is at most the truth. The guess is an <strong>optimist</strong>: '
            f'“from here it is at least … km”. A* stays <strong>optimal</strong>. The price is only extra visits.</p>{fig}'
            f'<div class="c2-split"><div><h3>Why it is safe</h3><ol class="k3-steps k3-algo">{"".join(f"<li>{s}</li>" for s in steps)}</ol>'
            f'<h3>The smaller h, the more work</h3>{compare}</div>'
            f'<div><h3>Trace (f = g + h)</h3>{_table(["Visit (f)", "Queue after it"], rows)}'
            f'<div class="c2-callout tip"><strong>A is never opened.</strong> f(A) = 15 &gt; 14: every way through A costs at least 15, '
            f'and since the guess is an optimist, A* can trust this.</div></div></div>')
    notes = note(
        "These are the straight-line values from the last slide. All of them are smaller than the truth. Watch A*.\n\nS has f 10. B gets 5 plus 7, 12. A gets 7 plus 8, 15. B is smaller. Through B we reach C with 10 plus 3, 13. C is next. Through C we reach G with 14 plus 0, 14. Now the queue holds G with 14 and A with 15. G leaves, and the answer is 14, the best.\n\nWhy can A* trust this? Look at the steps. For a place on the best path, f can never be more than the best cost, because the guess is not larger than the truth. A wrong goal has an f equal to its real, larger cost. So the best path always comes out first.\n\nNow the small table. With h = 0, A* is lowest cost first and opens six places. With our guesses it opens four. With the perfect guess, f stays 14 the whole time and A* walks straight along the best path. All three are correct. Underestimating costs time, never correctness. The closer to the truth, the less work.",
        "Route planners precompute better lower bounds overnight (landmarks), so the guess is closer to h* and fewer roads are opened during the day.",
        "A careful buyer who thinks every shop is cheap might visit more shops than needed, but will never miss the cheapest one.",
        "With h = 0 every guess is an underestimate. Which algorithm is A* then, and how many places does it open here?",
        "Lowest cost first (uniform cost search). It opens 6 places: S, B, A, C, D, G.",
        "“An underestimate makes A* wrong a bit.” No. Any underestimate keeps the answer exactly optimal; it only costs visits.",
        "And if one guess is too large? Change only h(B).",
        moves=["Write the four lines of the trace on the board while the class calls out f = g + h.",
               "Point at A in the queue with 15: “is it worth opening?” No, 15 > 14."],
    )
    return "§3.2.2.1 Heuristics • Underestimation: h ≤ h*", body, notes


# ---------------------------------------------------------------- 3. overestimation
def over_slide():
    h = dict(H_LINE, B=14)
    order = ["S", "A", "D", "G"]
    kinds = {k: "visited" for k in order}
    kinds.update({"G": "goal", "B": "frontier"})
    best = "".join(_edge(_xy(a), _xy(b), GREEN, 4, "8 8") for a, b in [("S", "B"), ("B", "C"), ("C", "G")])
    fig = _svg(960, 380, "The same map, but h(B) = 14 although the true cost from B is 9. A* visits S, A, D and G and returns S-A-D-G with cost 18. "
                         "B waits with f = 19. The best path S-B-C-G with cost 14 is dashed.",
               _map(h, kinds, order, ["S", "A", "D", "G"], RED, red={"B"}, extra=best)
               + _t(840, 150, "cost 18 ✗", "h", f"fill:{RED};") + _t(700, 330, "best: 14 (dashed)", "s", f"fill:{GREEN};font-weight:700;"))
    steps = [
        "One guess is <strong>too large</strong>: h(B) = 14, but the true rest from B is 9.",
        "f(B) = 5 + 14 = 19 tells A*: “every way through B costs at least 19”. That is false: it is 14.",
        "The goal on the path through A has f = 18 &lt; 19, so it leaves the queue first.",
        "A* stops and returns <strong>18</strong>, 4 km more than the best. B is never opened.",
    ]
    rows = [["S: 0 + 10 = 10", "A 7 + 8 = 15, <span class=\"c2-bad\">B 5 + 14 = 19</span>"], ["A: 15", "D 12 + 5 = 17, B 19"],
            ["D: 17", "G 18 + 0 = 18, B 19"], ["<strong>G: 18</strong>", "goal: <strong class=\"c2-bad\">S → A → D → G = 18</strong>"]]
    body = (f'<p class="c2-lead"><strong>Overestimation</strong>: a guess larger than the truth. The guess is a <strong>pessimist</strong>: '
            f'it scares A* away from a good place. Change only <strong>one</strong> number, h(B) = 7 → 14.</p>{fig}'
            f'<div class="c2-split"><div><h3>What went wrong</h3><ol class="k3-steps k3-algo">{"".join(f"<li>{s}</li>" for s in steps)}</ol></div>'
            f'<div><h3>Trace (f = g + h)</h3>{_table(["Visit (f)", "Queue after it"], rows)}'
            f'<div class="c2-callout warn"><strong>One value is enough.</strong> h is admissible only if <em>every</em> h(n) ≤ h*(n). '
            f'An overestimate on a place <em>off</em> the best path (try h(A) = 20) does no harm here, but that is luck, not a guarantee.</div></div></div>')
    notes = note(
        "Everything stays the same, except one number. Somebody says the way from B is 14. The truth is 9. This guess is too large.\n\nS has f 10. A gets 15. B now gets 5 plus 14, 19. A is smaller, so A* goes north. D gets 12 plus 5, 17. Then G through D with 18. The queue holds G with 18 and B with 19. G leaves. A* returns 18.\n\nThe best way is 14, through B, and A* never looked there. The false 19 told it: through B it is at least 19. A* believed it, because the proof of the last slide trusts h.\n\nNote the callout. An overestimate on A, which is not on the best path, does not hurt here: A* simply ignores A even more. But we cannot know in advance which place is on the best path. So the rule is strict: every value must be at most the truth.",
        "A map app that thinks a bridge is closed, although it is open, sends you around the long way. It is fast to answer, and wrong.",
        "A friend tells you that the short lane is always blocked. You never try it, and you always walk the long way.",
        "What is the largest value h(B) can have, so that A* still returns 14 on this map?",
        "Up to h(B) = 11: then f(B) ≤ 16 is smaller than f(D) = 17, B is opened before D, and A* finds 14. Above that it is a tie or a wrong answer. Admissible, and safe on every map, is only h(B) ≤ 9.",
        "“A* checks the answer at the end and corrects it.” No. A* stops when the first goal leaves the queue. It never comes back.",
        "Let us put under and over side by side, and then you try one yourself.",
        moves=["Change only h(B) on the board and let the class redo the trace.",
               "Ask: “Would A* have found 14 if we had not stopped at G?” Yes, B would come next with 19 and lead to 14. But A* stops."],
    )
    return "§3.2.2.1 Heuristics • Overestimation: h > h*", body, notes


# ---------------------------------------------------------------- 4. side by side, and a classwork
CW_POS = {"S": (90, 120), "X": (300, 40), "Y": (300, 200), "G": (510, 120)}
CW_ROADS = [("S", "X", 3), ("S", "Y", 4), ("X", "G", 6), ("Y", "G", 3)]


def _cw_figure():
    out = []
    for a, b, c in CW_ROADS:
        pa, pb = CW_POS[a], CW_POS[b]
        out.append(_edge(pa, pb))
        mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
        out.append(f'<rect x="{mx - 15:g}" y="{my - 14:g}" width="30" height="26" rx="6" fill="#fff" stroke="#c5d4e0"/>')
        out.append(_t(mx, my + 5, str(c), "", "font-weight:800;"))
    for k, (x, y) in CW_POS.items():
        out.append(_node(x, y, k, "goal" if k == "G" else "plain", 22, 18))
    rows = [("", "S", "X", "Y", "G"), ("table 1", "6", "5", "2", "0"), ("table 2", "6", "5", "6", "0")]
    for r, row in enumerate(rows):
        for c, cell in enumerate(row):
            x, y = (600 if c == 0 else 690 + (c - 1) * 62), 70 + r * 44
            style = "font-weight:800;" + (f"fill:{RED};" if (r, c) == (2, 3) else f"fill:{ORANGE};" if r and c else f"fill:{INK};")
            out.append(_t(x, y, cell, "s" if c == 0 else "", style, "middle" if c else "start"))
    out.append(f'<line x1="595" y1="80" x2="900" y2="80" stroke="#c5d4e0"/>')
    out.append(_t(780, 200, "two tables of h (table 2: only h(Y) changed)", "s", "fill:#5b6b7b;", "middle"))
    return _svg(960, 240, "Classwork graph: S-X 3, S-Y 4, X-G 6, Y-G 3. Table 1: h(S) 6, h(X) 5, h(Y) 2, h(G) 0. Table 2: the same but h(Y) = 6.", "".join(out))


def compare_slide():
    spectrum = _table(["h compared with the truth h*", "A* is …", "Answer", "Work", "On our map"], [
        ["h = 0", "lowest cost first", '<span class="c2-good">optimal</span>', "most visits", "14, 6 visits"],
        ["0 ≤ h ≤ h* (<strong>under</strong>, admissible)", "A*", '<span class="c2-good">optimal</span>', "fewer visits, the closer to h*", "14, 4 visits"],
        ["h = h* (exact)", "a straight walk", '<span class="c2-good">optimal</span>', "only the best path", "14, 4 visits"],
        ["h &gt; h* somewhere (<strong>over</strong>)", "no guarantee", '<span class="c2-bad">may be dearer</span>', "often fewer visits", "18, 4 visits"],
        ["w · h with w &gt; 1 (weighted A*)", "a deliberate overestimate", "at most w × best", "much faster on big maps", "—"],
    ], "k3-roomy")
    tasks = [
        "Write the <strong>true cost h*</strong> from S, X and Y to G.",
        "Which table is <strong>admissible</strong>? Circle every value that is too large.",
        "Run A* with <strong>table 2</strong>: write each visit with f = g + h, the path and its cost.",
        "Run A* with <strong>table 1</strong>. Which answer is the cheapest way, and why did the other one miss it?",
    ]
    body = (f'<p class="c2-lead">Under or over: the whole picture in one table. <strong>Under</strong> costs time, never correctness. '
            f'<strong>Over</strong> can save time, but can cost the best answer.</p>{spectrum}'
            f'<div class="k3-cw-bar" style="margin-top:12px"><span>✎ Classwork</span><span>pen and paper</span><span>about 8 minutes</span><span>then compare with your neighbour</span></div>'
            f'<div class="k3-cw-fig">{_cw_figure()}</div>'
            f'<h3>Your tasks</h3><ol class="k3-steps">{"".join(f"<li>{t}</li>" for t in tasks)}</ol>')
    notes = note(
        "Here is the summary. Read the table from top to bottom: the guess grows. h = 0 is the safe extreme, it is lowest cost first. Between 0 and the truth, A* is optimal, and the closer the guess comes to the truth, the less it opens. At the truth itself, A* walks straight along the best path. Beyond the truth, the guarantee is gone.\n\nThe last row is a practical trick. Games and robots sometimes multiply h by a factor w, for example 1.5, on purpose. The answer is then at most 1.5 times the best, but it comes much faster. That is a deliberate, controlled overestimate. The pond simulation will show it.\n\nNow the classwork. Eight minutes. Two tables for the same small graph. Find the true costs first, then check each table, then run A* twice.",
        "Game engines often use weighted A*: a character that takes a slightly longer path is fine if it starts walking without delay.",
        "A pessimistic guide is faster to follow but may skip the best shortcut. An optimistic guide makes you check more, but you end up on the best path.",
        "In the classwork, which single change makes table 2 admissible again?",
        "Lower h(Y) from 6 to at most 3, the true cost from Y.",
        "“A larger h is always better.” Only while it stays ≤ h*. Past the truth, larger is faster but may be wrong.",
        "Now watch a guess that is too large on purpose, with a factor, in the pond.",
        moves=["Give 8 minutes. Walk around and look at the f values of Y: 4 + 6 = 10 in table 2.",
               "Board result: table 1 → S, Y, G = 7. Table 2 → S, X, G = 9."],
    )
    solution = [
        ("p", "1. True costs: h*(S) = 7 (S → Y → G), h*(X) = 6, h*(Y) = 3, h*(G) = 0."),
        ("p", "2. Table 1 is admissible: 6 ≤ 7, 5 ≤ 6, 2 ≤ 3. Table 2 is not: h(Y) = 6 > 3."),
        ("table", ["Table 2: visit (f)", "Queue after it"], [["S: 0 + 6 = 6", "X 3 + 5 = 8, Y 4 + 6 = 10"],
                                                            ["X: 8", "G 9 + 0 = 9, Y 10"], ["G: 9", "goal: S → X → G = 9 (not optimal)"]]),
        ("table", ["Table 1: visit (f)", "Queue after it"], [["S: 0 + 6 = 6", "Y 4 + 2 = 6, X 3 + 5 = 8"],
                                                            ["Y: 6", "G 7 + 0 = 7, X 8"], ["G: 7", "goal: S → Y → G = 7 (optimal)"]]),
        ("p", "4. The cheapest way is S → Y → G = 7. With table 2, f(Y) = 10 > 9, so the goal through X (f = 9) left the queue before Y was opened."),
    ]
    return "§3.2.2.1 Heuristics • Under vs over, and a classwork", body, notes, solution


SLIDES = (values_slide, under_slide, over_slide, compare_slide)

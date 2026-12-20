"""Chapter 3: one pen-and-paper classwork for every search algorithm.

The problem is on the slide. The full solution is in the lecturer notes, in a block
that the lecturer opens only after the students have tried. All solutions were
calculated with a program (see the trace tables below).
"""

from html import escape

from chapter2_deck import note
from chapter3_algorithms import (BLUE, FRONTIER, GOAL, GREEN, INK, ORANGE, RED, _badge, _edge, _node, _svg, _t)


# ---------------------------------------------------------------- helpers
def solution_html(blocks):
    """blocks: ("p", text) or ("table", head, rows). Everything is escaped."""
    out = []
    for b in blocks:
        if b[0] == "p":
            out.append(f"<p>{escape(b[1])}</p>")
        else:
            head = "".join(f"<th>{escape(h)}</th>" for h in b[1])
            rows = "".join("<tr>" + "".join(f"<td>{escape(str(c))}</td>" for c in r) + "</tr>" for r in b[2])
            out.append(f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>')
    return ('<div class="k3-solution"><h6>Solution of the classwork: open it only after the students have tried</h6>'
            + "".join(out) + "</div>")


def _sheet(minutes, figure, tasks, copy_head=None, extra=""):
    items = "".join(f"<li>{t}</li>" for t in tasks)
    table = ""
    if copy_head:
        head = "".join(f"<th>{h}</th>" for h in copy_head)
        blank = "<tr>" + "".join("<td>&nbsp;</td>" for _ in copy_head) + "</tr>"
        table = (f'<div><h3>Copy this table</h3><div class="table-wrap k3-fit"><table class="k3-roomy k3-blank"><thead><tr>{head}</tr></thead>'
                 f"<tbody>{blank * 3}<tr><td colspan=\"{len(copy_head)}\">…</td></tr></tbody></table></div></div>")
    return (f'<div class="k3-cw-bar"><span>✎ Classwork</span><span>pen and paper</span><span>about {minutes} minutes</span><span>then compare with your neighbour</span></div>'
            f'<div class="k3-cw-fig">{figure}</div>'
            + (f'<div class="c2-split"><div><h3>Your tasks</h3><ol class="k3-steps">{items}</ol></div>{table}</div>' if table
               else f'<h3>Your tasks</h3><ol class="k3-steps">{items}</ol>') + extra)


# ---------------------------------------------------------------- the tree for BFS, DFS, IDS
CW_TREE = {"A": ["B", "C", "D"], "B": ["E", "F"], "C": ["G"], "D": ["H", "I"], "E": ["J"], "F": ["K"],
           "G": ["L"], "H": [], "I": ["M"], "J": [], "K": [], "L": [], "M": []}
CW_POS = {"A": (480, 40), "B": (240, 118), "C": (480, 118), "D": (720, 118), "E": (150, 196), "F": (330, 196),
          "G": (480, 196), "H": (650, 196), "I": (790, 196), "J": (150, 274), "K": (330, 274), "L": (480, 274), "M": (790, 274)}


def _cw_tree():
    out = []
    for a, kids in CW_TREE.items():
        for b in kids:
            out.append(_edge(CW_POS[a], CW_POS[b]))
    for k, (x, y) in CW_POS.items():
        out.append(_node(x, y, k, "goal" if k == "K" else "plain", 21, 17))
    out.append(_t(330, 316, "goal", "h", f"fill:{GREEN};font-size:15px;"))
    out.append(_t(940, 316, "Children are written from left to right.", "s", "text-anchor:end;"))
    return _svg(960, 326, "A tree. A has the children B, C and D. B has E and F, C has G, D has H and I. E has J, F has K, G has L, I has M. The goal is K.", "".join(out))


def bfs_classwork():
    body = _sheet(8, _cw_tree(), [
        "Run <strong>breadth-first search</strong> from A. The goal is <strong>K</strong>.",
        "After each visit, write the content of the <strong>queue</strong> (front … back).",
        "Write the order of all visits and the path that BFS returns.",
        "How many nodes are still in the queue when K leaves it?",
    ], ["Step", "Visit", "Queue after it"])
    sol = [("table", ["Step", "Visit", "Queue after it (front … back)"], [
        [1, "A", "B C D"], [2, "B", "C D E F"], [3, "C", "D E F G"], [4, "D", "E F G H I"], [5, "E", "F G H I J"],
        [6, "F", "G H I J K"], [7, "G", "H I J K L"], [8, "H", "I J K L"], [9, "I", "J K L M"], [10, "J", "K L M"],
        [11, "K", "goal"]]),
        ("p", "Order: A B C D E F G H I J K (11 visits). Path: A → B → F → K. Two nodes are still in the queue: L and M."),
        ("p", "K enters the queue at step 6, but BFS stops only at step 11, when K leaves it.")]
    return ("Classwork • Breadth-first search", body, note(
        "Give the class eight minutes. Everybody works alone for five minutes, then compares with a neighbour. Draw the empty table on the board while they work.\n\nWalk around and look at the queue column. The most frequent mistake is to put the children at the front of the queue. Ask: who came first?\n\nThen ask one student to read the queue column aloud, row by row, and write it on the board. Compare with the solution above.",
        "Exam papers often give a tree of exactly this size, with 10 to 15 nodes, and ask for the order of visits and the queue.",
        "Students waiting at the bank counter: new people join at the end of the line.",
        "Which search would reach K with fewer visits here, BFS or DFS? Do not calculate yet, only guess.",
        "DFS, because K is in the left part of the tree. We check this guess on the next classwork.",
        "Students stop at step 6, when K is added. The goal test is done when the node leaves the queue.",
        "", moves=["5 minutes alone, 2 minutes with a neighbour, 3 minutes to compare on the board."],
    ), sol)


def dfs_classwork():
    body = _sheet(7, _cw_tree(), [
        "Run <strong>depth-first search</strong> from A on the same tree. The goal is <strong>K</strong>.",
        "After each visit, write the <strong>stack</strong> (top first). Push the children so that the left child is on top.",
        "Write the order of visits and the path.",
        "Compare with your BFS result: which search was faster <em>here</em>? Can you say that DFS is always faster?",
    ], ["Step", "Visit", "Stack after it (top first)"])
    sol = [("table", ["Step", "Visit", "Stack after it (top first)"], [
        [1, "A", "B C D"], [2, "B", "E F C D"], [3, "E", "J F C D"], [4, "J", "F C D"], [5, "F", "K C D"], [6, "K", "goal"]]),
        ("p", "Order: A B E J F K (6 visits). Path: A → B → F → K, the same path as BFS."),
        ("p", "DFS was faster here (6 visits instead of 11) only because K is in the left part of the tree. If the goal were M, DFS would visit almost the whole tree first. The largest stack had 4 nodes; the largest BFS queue had 5.")]
    return ("Classwork • Depth-first search", body, note(
        "Same tree, new search. Seven minutes. The students already have the tree on paper from the BFS classwork.\n\nThe mistake to watch for: students push the children in the wrong order and visit D before B. Remind them: the left child must be on top, so it is pushed last.\n\nWhen they are done, put the two results side by side on the board: 11 visits for BFS, 6 for DFS. Then ask the last question. It is the most important one.",
        "Solving a maze in a game by always taking the first open way and going back at dead ends is depth-first search.",
        "Reading a book with footnotes: you follow each footnote to its end before you go back to the main text.",
        "Which goal in this tree would be the worst case for DFS?",
        "M. DFS visits A B E J F K C G L D H I M: 13 visits, the whole tree. BFS needs 13 as well, because M is on the last level.",
        "DFS is faster, so it is better. It was lucky here. In general it can be much slower, and its path is not always the shortest.",
        "", moves=["Ask two students with different answers to write their stacks on the board. Let the class find the mistake."],
    ), sol)


def ids_classwork():
    body = _sheet(8, _cw_tree(), [
        "Run <strong>iterative deepening</strong> on the same tree. The goal is <strong>K</strong>.",
        "For each limit 0, 1, 2, … write the nodes in the order of their visits, and the result: <em>cutoff</em> or <em>found</em>.",
        "How many visits are there in all rounds together?",
        "Which node is visited most often, and how often?",
    ], ["Limit", "Visits in this round", "Result"])
    sol = [("table", ["Limit", "Visits in this round", "Result"], [
        [0, "A", "cutoff"], [1, "A B C D", "cutoff"], [2, "A B E F C G D H I", "cutoff"], [3, "A B E J F K", "found: A → B → F → K"]]),
        ("p", "Total: 1 + 4 + 9 + 6 = 20 visits (BFS: 11, DFS: 6)."),
        ("p", "A is visited most often: 4 times, once in each round. B is visited 3 times."),
        ("p", "In round 3 the search stops at K, so C, D and their subtrees are not visited again.")]
    return ("Classwork • Iterative deepening", body, note(
        "Eight minutes. Many students find this one difficult, because they must restart from A in every round. Say this clearly before they begin: each round forgets everything.\n\nA useful trick: draw a horizontal line under the level of the limit, and cover everything below it with a sheet of paper.\n\nCompare the 20 visits with the 11 of BFS. In this small tree the repeated work is large. Remind them of the calculation for b = 10, where it was only 11 percent.",
        "Chess programs run exactly these rounds: depth 1, depth 2, depth 3, until the time is over.",
        "Searching your bag for your phone: first the top pocket, then the top and middle pockets, then everything.",
        "Round 2 returned cutoff. Why not failure?",
        "Because nodes at the limit still had children: E, F, G and I. A deeper round may find the goal.",
        "In round 3 students continue after K and visit C and D again. The search stops as soon as the goal is found.",
        "", moves=["Ask: how much memory did the largest round need? Answer: one path and its brothers, at most about 6 nodes."],
    ), sol)


# ---------------------------------------------------------------- the weighted graph
CW_GPOS = {"S": (80, 180), "A": (290, 70), "B": (290, 290), "C": (520, 70), "D": (520, 290), "E": (690, 180), "G": (890, 180)}
CW_GEDGES = [("S", "A", 3), ("S", "B", 1), ("A", "B", 1), ("A", "C", 2), ("B", "D", 5), ("C", "G", 6), ("D", "G", 5),
             ("C", "E", 1), ("E", "G", 3), ("D", "E", 3)]
CW_H = {"S": 6, "A": 4, "B": 5, "C": 3, "D": 5, "E": 3, "G": 0}
CW_HSIDE = {"S": (0, 46), "A": (0, -40), "B": (0, 44), "C": (0, -40), "D": (0, 44), "E": (-64, 0), "G": (0, 46)}


def _cw_graph(show_h, greedy=False):
    """greedy=True: bold h tags and a legend that explains the two numbers (h sorts, g is only recorded)."""
    out = []
    cost_box = 'fill="#fff" stroke="#c5d4e0"'
    cost_txt = "font-weight:800;"
    for a, b, c in CW_GEDGES:
        pa, pb = CW_GPOS[a], CW_GPOS[b]
        out.append(_edge(pa, pb, "#9fb3c4"))
        mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
        out.append(f'<rect x="{mx - 15:g}" y="{my - 14:g}" width="30" height="26" rx="6" {cost_box}/>')
        out.append(_t(mx, my + 5, str(c), "", cost_txt))
    for k, (x, y) in CW_GPOS.items():
        out.append(_node(x, y, k, "goal" if k == "G" else "plain", 24, 19))
        if show_h:
            hx, hy = x + CW_HSIDE[k][0], y + CW_HSIDE[k][1]
            if greedy:
                out.append(f'<rect x="{hx - 32:g}" y="{hy - 14:g}" width="64" height="26" rx="13" fill="#fdf1e6" stroke="#e4572e" stroke-width="2"/>')
                out.append(_t(hx, hy + 5, f"h = {CW_H[k]}", "s", f"fill:{ORANGE};font-weight:800;font-size:16px;"))
            else:
                out.append(f'<rect x="{hx - 28:g}" y="{hy - 14:g}" width="56" height="24" rx="12" fill="#fdf1e6" stroke="#e7b48c"/>')
                out.append(_t(hx, hy + 4, f"h = {CW_H[k]}", "s", f"fill:{ORANGE};font-weight:700;"))
    out.append(_t(80, 140, "start", "s", f"fill:{RED};font-weight:700;"))
    if greedy:   # legend, top right
        out.append('<rect x="580" y="8" width="56" height="24" rx="12" fill="#fdf1e6" stroke="#e4572e" stroke-width="2"/>')
        out.append(_t(608, 25, "h = 3", "s", f"fill:{ORANGE};font-weight:800;"))
        out.append(_t(646, 25, "guess of the cost still to G: sort by this", "s", "text-anchor:start;fill:#21374e;"))
        out.append('<rect x="593" y="40" width="30" height="24" rx="6" fill="#fff" stroke="#c5d4e0"/>')
        out.append(_t(608, 57, "6", "", "font-weight:800;"))
        out.append(_t(646, 57, "road cost: add up for g (write it, do not sort by it)", "s", "text-anchor:start;fill:#60748a;"))
    label = "A graph with seven places S, A, B, C, D, E and G and ten roads with costs."
    if greedy:
        label += (" Each place has an estimate h of the cost still to G: S 6, A 4, B 5, C 3, D 5, E 3, G 0."
                  " The road costs give g, which greedy records but does not use to sort.")
    elif show_h:
        label += " Each place has an estimate h."
    return _svg(980, 356, label, "".join(out))


def ucs_classwork():
    body = _sheet(10, _cw_graph(False), [
        "Run <strong>lowest cost first</strong> (uniform-cost search) from S to G. The numbers are the costs of the roads.",
        "After each visit, write the priority queue with the g of every node, smallest first.",
        "Mark every moment when a node gets a <strong>smaller g</strong> than before.",
        "Write the path that is returned and its cost. How many visits were needed?",
    ], ["Visit (g)", "Priority queue after it"])
    sol = [("table", ["Visit (g)", "Priority queue after it"], [
        ["S (0)", "B 1, A 3"], ["B (1)", "A 2 (was 3), D 6"], ["A (2)", "C 4, D 6"], ["C (4)", "E 5, D 6, G 10"],
        ["E (5)", "D 6, G 8 (was 10)"], ["D (6)", "G 8 (through D it would be 11, so no change)"], ["G (8)", "goal"]]),
        ("p", "Path: S → B → A → C → E → G, cost 1 + 1 + 2 + 1 + 3 = 8. Seven visits."),
        ("p", "Two improvements: A from 3 to 2 (through B) and G from 10 to 8 (through E). The direct road S → A and the road C → G look short but are not on the best way.")]
    return ("Classwork • Lowest cost first", body, note(
        "Ten minutes, because this graph has ten roads. Tell the students to keep a small list g of the best known cost for each place, and to cross out and correct it.\n\nThe two places where most students go wrong are A and G. A is first reached for 3, but through B it costs only 2. G is first reached for 10 through C, but through E it costs only 8.\n\nLet the class say the queue aloud row by row. Then compare with the solution above.",
        "Bus and train apps that look for the cheapest ticket do this calculation with prices instead of kilometres.",
        "Water from a tap that spreads over an uneven floor: it reaches the low places first.",
        "Why is D visited although it is not on the best path?",
        "Its g is 6, smaller than the 8 of G. Lowest cost first does not know where the goal is.",
        "Students stop when G enters the queue with 10. The search stops only when G leaves the queue, with 8.",
        "", moves=["After the solution, ask: which road could get a smaller cost so that S → A becomes part of the best way? Answer: S → A with cost 1."],
    ), sol)


GREEDY_VS = (
    '<div class="k3-vs">'
    '<div class="k3-vs-card k3-vs-ucs"><span class="k3-vs-tag">Last classwork · lowest cost first</span>'
    '<p class="k3-vs-q">“What has the way <em>cost so far</em>?”</p>'
    '<p>Sorts the queue by <code>g(n)</code>: the sum of the road costs <strong>behind</strong> n.</p>'
    '<p>From S it took <strong>B</strong>, because the road costs 1 &lt; 3.</p>'
    '<p class="k3-vs-res">Knows no direction: 7 visits, even D. Cost 8, the best.</p></div>'
    '<div class="k3-vs-mid" aria-hidden="true"><b>same graph</b><span>→</span><b>new number</b></div>'
    '<div class="k3-vs-card k3-vs-greedy"><span class="k3-vs-tag">This classwork · greedy best-first</span>'
    '<p class="k3-vs-q">“How far does G <em>still seem</em>?”</p>'
    '<p>Sorts the queue by <code>f(n) = h(n)</code>: the orange guess of the cost <strong>ahead</strong> of n. It still writes down <code>g(n)</code>, but only to know the path cost at the end.</p>'
    '<p>From S it takes <strong>A</strong>, because h 4 &lt; 5.</p>'
    '<p class="k3-vs-res">Visits? Cost? You find out.</p></div>'
    '</div>'
    '<div class="c2-callout tip k3-vs-why"><strong>Why h?</strong> g knows only the way behind, so the search spreads out in every direction. '
    'h is extra knowledge about the goal (on a map: the straight line to G). It points the search toward G, so it needs fewer visits. '
    'But h is only a guess, and greedy never lets g decide.</div>'
)


def greedy_classwork():
    body = _sheet(6, GREEDY_VS + _cw_graph(True, greedy=True), [
        "Run <strong>greedy best-first search</strong> from S to G. Sort the queue by the orange <strong>h</strong> only: f(n) = h(n).",
        "Keep <strong>g</strong> as well: g(child) = g(node) + road cost. Write it next to each node, but never use it to choose.",
        "After each visit, write the priority queue, smallest h first, with g in brackets.",
        "Write the path that is returned and its cost: g(G), the sum of its road costs.",
        "Compare with lowest cost first (cost 8). Which roads made the path expensive, and why did greedy not notice them?",
    ], ["Visit (h, g)", "Priority queue after it: by h, (g) not used to sort"])
    sol = [("table", ["Visit (h, g)", "Priority queue after it: by h, (g) not used to sort"], [
        ["S (h 6, g 0)", "A 4 (g 3), B 5 (g 1)"], ["A (h 4, g 3)", "C 3 (g 5), B 5 (g 1)"],
        ["C (h 3, g 5)", "G 0 (g 11), E 3 (g 6), B 5 (g 1)"], ["G (h 0, g 11)", "goal"]]),
        ("p", "Path: S → A → C → G, cost g(G) = 3 + 2 + 6 = 11. Only 4 visits. B had the smallest g (1) the whole time, but greedy never took it: g does not decide."),
        ("p", "The best cost is 8 (S → B → A → C → E → G). Greedy took the direct road S → A (3 instead of 1 + 1) and the long road C → G (6 instead of 1 + 3), because it never looks at the cost behind it.")]
    return ("Classwork • Greedy best-first search", body, note(
        "Start with the two cards at the top. It is the same graph as the last classwork. Only the number that sorts the queue changes. Lowest cost first asked: what has the way cost so far? This is g, and it looks back. Greedy asks: how far does the goal still seem? This is h, and it looks ahead.\n\nWhy do we want h at all? Remember the last classwork. Lowest cost first visited seven places, D included, because g says nothing about where G is. It spreads out like water. h is knowledge about the goal that comes with the problem, like the straight-line distance on a map. With it the search walks toward G.\n\nShow the first step on the cards: from S, lowest cost first takes B because the road is cheap. Greedy takes A because A looks nearer. Already the first choice is different.\n\nSix minutes: this one is short, and that is the point. Students are happy that they are finished so quickly. Then ask them to add the real road costs.\n\nThe estimates here are admissible and even consistent. So greedy fails although the guesses are good. The reason is that it ignores g, not that h is bad.",
        "A delivery driver who always takes the road that points towards the customer can end up on a slow road.",
        "Choosing the queue at the shop that looks shortest, without counting how full the baskets are.",
        "If h(A) were 6 instead of 4, which path would greedy return?",
        "S → B first (h 5 < 6). From B: A 6, D 5, so D. From D: G 0. Path S → B → D → G, cost 1 + 5 + 5 = 11 again.",
        "Students add the h values instead of the road costs. The cost of a path is always the sum of the road costs.",
        "", moves=["Ask for a show of hands: who found cost 11? Who found 8? The ones with 8 have used g by mistake: they ran A* or lowest cost first."],
    ), sol)


def astar_classwork():
    body = _sheet(10, _cw_graph(True), [
        "Run <strong>A*</strong> from S to G with <strong>f = g + h</strong>.",
        "After each visit, write the queue with f = g + h for every node. Replace a node when you find a smaller f.",
        "Write the path, its cost and the number of visits.",
        "Compare with lowest cost first (7 visits) and greedy (cost 11). Which node does A* never visit?",
    ], ["Visit (f)", "Priority queue after it (f = g + h)"])
    sol = [("table", ["Visit (f)", "Priority queue after it (f = g + h)"], [
        ["S: 0 + 6 = 6", "B 1 + 5 = 6, A 3 + 4 = 7"], ["B: 6", "A 2 + 4 = 6 (was 7), D 6 + 5 = 11"],
        ["A: 6", "C 4 + 3 = 7, D 11"], ["C: 7", "E 5 + 3 = 8, G 10 + 0 = 10, D 11"], ["E: 8", "G 8 + 0 = 8 (was 10), D 11"],
        ["G: 8", "goal"]]),
        ("p", "Path: S → B → A → C → E → G, cost 8, the optimal cost. Six visits."),
        ("p", "A* never visits D: its f is 11, larger than 8. Lowest cost first visited D (7 visits). Greedy found only cost 11."),
        ("p", "The estimates are admissible: the true costs to G are S 8, A 6, B 7, C 4, D 5, E 3.")]
    return ("Classwork • A*", body, note(
        "Ten minutes. Students should write g and h separately for each node, for example “A 2 + 4 = 6”. This makes mistakes easy to find.\n\nThe important moments: at B, A improves from 7 to 6. At E, G improves from 10 to 8. And D with f = 11 is never expanded.\n\nWhen everybody is done, write the three results on the board in a small table: cost and visits for lowest cost first, greedy and A*. This is the summary of the informed searches.",
        "Route planners in phones use A* or a faster relative of it with the same idea: the cost so far plus a safe estimate of the rest.",
        "Planning a trip with a budget: the money already spent plus an honest estimate of what is still to come.",
        "Is h consistent here? Check the road A–C: h(A) = 4, cost 2, h(C) = 3.",
        "Yes, 4 ≤ 2 + 3. All ten roads pass this test, so A* never has to open a node a second time.",
        "Students stop when G first enters the queue with f = 10. A* stops when G leaves the queue, and then f = 8.",
        "", moves=["Board summary: lowest cost first 8 / 7 visits, greedy 11 / 4 visits, A* 8 / 6 visits."],
    ), sol)


# ---------------------------------------------------------------- local search
CW_GRID = [[1, 3, 4, 2], [2, 5, 8, 3], [4, 7, 6, 9], [3, 6, 10, 12]]


def hill_classwork():
    out = []
    size, x0, y0 = 70, 300, 20
    for r in range(4):
        for c in range(4):
            v = CW_GRID[r][c]
            shade = 245 - v * 14
            fill = f"rgb({shade - 40},{min(255, shade + 20)},{shade - 10})"
            out.append(f'<rect x="{x0 + c * size}" y="{y0 + r * size}" width="{size - 4}" height="{size - 4}" rx="10" fill="{fill}" stroke="#7fa58a"/>')
            out.append(_t(x0 + c * size + 33, y0 + r * size + 42, str(v), "h", f"font-size:24px;fill:{'#fff' if v >= 8 else '#16351f'};"))
    for (r, c, label, col) in [(0, 0, "start 1", RED), (3, 1, "start 2", BLUE)]:
        out.append(f'<rect x="{x0 + c * size - 3}" y="{y0 + r * size - 3}" width="{size + 2}" height="{size + 2}" rx="12" fill="none" stroke="{col}" stroke-width="5"/>')
    out.append(_t(x0 - 14, y0 + 40, "start 1 →", "h", f"fill:{RED};text-anchor:end;font-size:17px;"))
    out.append(_t(x0 - 14, y0 + 3 * size + 40, "start 2 →", "h", f"fill:{BLUE};text-anchor:end;font-size:17px;"))
    out.append(_t(x0 + 4 * size + 20, y0 + 30, "Neighbours: north, east,", "s l"))
    out.append(_t(x0 + 4 * size + 20, y0 + 52, "south and west (no diagonals).", "s l"))
    out.append(_t(x0 + 4 * size + 20, y0 + 84, "Higher numbers are better.", "s l"))
    fig = _svg(980, 310, "A 4 by 4 grid of values. Row 1: 1, 3, 4, 2. Row 2: 2, 5, 8, 3. Row 3: 4, 7, 6, 9. Row 4: 3, 6, 10, 12. Start 1 is the top left square, start 2 the second square of the bottom row.", "".join(out))
    body = _sheet(7, fig, [
        "Run <strong>steepest-ascent hill climbing</strong> from <strong>start 1</strong> (value 1). In each step, list the neighbours and move to the best one if it is better.",
        "Where does it stop? Is this the highest value of the grid?",
        "Now restart from <strong>start 2</strong> (value 6). Where does it stop?",
        "Find all <strong>local maxima</strong> of the grid: squares whose neighbours are all lower.",
    ], ["Current", "Neighbours", "Move to"])
    sol = [("table", ["Run", "Current", "Neighbours", "Decision"], [
        [1, "1 (row 1, col 1)", "2, 3", "go to 3"], [1, "3", "1, 5, 4", "go to 5"], [1, "5", "3, 7, 2, 8", "go to 8"],
        [1, "8", "4, 6, 5, 3", "stop: 8, a local maximum"], [2, "6 (row 4, col 2)", "7, 3, 10", "go to 10"],
        [2, "10", "6, 6, 12", "go to 12"], [2, "12", "9, 10", "stop: 12, the global maximum"]]),
        ("p", "Local maxima of the grid: 8 (row 2, col 3), 7 (row 3, col 2) and 12 (row 4, col 4). Only 12 is the global maximum."),
        ("p", "From start 1 steepest ascent prefers 5 over 4, and from 5 it prefers 8 over 7. So it ends on 8, not on 12.")]
    return ("Classwork • Hill climbing", body, note(
        "Seven minutes. The grid is small, so every student can finish. Make sure they look at all four neighbours and take the best, not the first better one.\n\nThe nice moment is the restart. Start 1 ends on 8, which looks like a good result if you do not know the grid. Start 2 reaches 12. Ask: how could the algorithm know that 8 is not the best? It can not. That is why we restart.\n\nThe last question shows that this small grid has three peaks.",
        "Tuning the settings of a machine one knob at a time works like this, and gets stuck in the same way.",
        "Walking up in fog: you only feel the ground around your feet.",
        "With first-choice hill climbing (take the first better neighbour, in the order north, east, south, west), where does start 1 end?",
        "From 1: east 3. From 3: east 4. From 4: south 8. From 8: no better neighbour. It also ends on 8, but by another way.",
        "Students move diagonally. The neighbours here are only north, east, south and west.",
        "", moves=["Let three students each pick their own start square, and write on the board where they end."],
    ), sol)


CW_LAND = [5, 9, 6, 4, 8, 13, 10]


def anneal_classwork():
    out = ['<line x1="40" y1="250" x2="700" y2="250" stroke="#21374e" stroke-width="2"/>']
    for i, v in enumerate(CW_LAND):
        x = 70 + i * 90
        fill = "#e4572e" if i == 1 else "#c9dccf"
        out.append(f'<rect x="{x}" y="{250 - v * 15}" width="64" height="{v * 15}" rx="6" fill="{fill}"/>')
        out.append(_t(x + 32, 250 - v * 15 + 24, str(v), "h", "fill:#fff;" if i == 1 else "fill:#16351f;"))
        out.append(_t(x + 32, 272, f"x{i}", "s"))
    out.append(_t(70 + 90 + 32, 294, "start", "s", f"fill:{RED};font-weight:700;"))
    rows = [("1", "8", "x2", "0.50"), ("2", "4", "x3", "0.40"), ("3", "2", "x4", "0.90"), ("4", "1", "x5", "0.10"), ("5", "0.5", "x6", "0.20"), ("6", "0.25", "x4", "0.60")]
    out.append(_t(740, 30, "Given: the random choices", "h l", "font-size:16px;"))
    heads = ["Step", "T", "Next", "r"]
    for j, h in enumerate(heads):
        out.append(_t(760 + j * 52, 62, h, "h", "font-size:15px;"))
    for i, row in enumerate(rows):
        for j, cell in enumerate(row):
            out.append(_t(760 + j * 52, 90 + i * 30, cell, "s", "fill:#21374e;"))
    fig = _svg(980, 300, "Seven states with values 5, 9, 6, 4, 8, 13 and 10. The start is x1 with value 9. A table gives the temperature, the chosen neighbour and the random number for six steps.", "".join(out))
    body = _sheet(10, fig, [
        "Start at <strong>x1</strong> (value 9). Hill climbing would stop here. Why?",
        "Run six steps of <strong>simulated annealing</strong>. The temperature T, the chosen neighbour and the random number r are given on the right.",
        "For each step compute ΔE = value(next) − value(current) and, for a worse step, P = e<sup>ΔE / T</sup>. Accept a worse step if r &lt; P.",
        "Where does the search end? Use a calculator for e<sup>x</sup>.",
    ], ["Step", "Move", "ΔE", "P", "Accept?"])
    sol = [("table", ["Step", "T", "Move", "ΔE", "P", "r", "Decision"], [
        [1, 8, "x1 → x2", "−3", "e^(−0.375) = 0.69", 0.50, "accept"], [2, 4, "x2 → x3", "−2", "e^(−0.5) = 0.61", 0.40, "accept"],
        [3, 2, "x3 → x4", "+4", "1 (better)", 0.90, "accept"], [4, 1, "x4 → x5", "+5", "1 (better)", 0.10, "accept"],
        [5, 0.5, "x5 → x6", "−3", "e^(−6) = 0.002", 0.20, "reject"], [6, 0.25, "x5 → x4", "−5", "e^(−20) ≈ 0", 0.60, "reject"]]),
        ("p", "Hill climbing stops at x1 because both neighbours (5 and 6) are lower: a local maximum."),
        ("p", "Annealing accepts two worse steps while it is hot, crosses the valley and ends at x5 with value 13, the global maximum. When it is cold, it rejects every worse step.")]
    return ("Classwork • Simulated annealing", body, note(
        "Ten minutes, with calculators or phones for e to the power x. If calculators are missing, give the four values on the board: e^−0.375 = 0.69, e^−0.5 = 0.61, e^−6 = 0.002, e^−20 is almost 0.\n\nIn a real run the computer chooses the neighbour and the random number. We give them, so that everybody gets the same answer.\n\nAfter the solution, ask what would happen in step 1 with r = 0.80. Then the bad step is rejected, and the search stays on 9 for now.",
        "Annealing was used to plan the routes of drilling machines for circuit boards and the layout of chips.",
        "Shaking a bowl of rice to make it flat: strong shakes first, gentle shakes at the end.",
        "In step 5, is the step rejected because it is worse, or because it is cold?",
        "Both together. At T = 8 the same step down by 3 would have P = 0.69 and would be accepted with r = 0.20.",
        "Students compute e^(T/ΔE) or forget the minus sign. ΔE is negative for a worse step, so P is smaller than 1.",
        "", moves=["Before the solution, ask for a show of hands: who ended at 13? Who stayed at 9?"],
    ), sol)


def genetic_classwork():
    table = ('<div class="table-wrap"><table class="k3-roomy"><thead><tr><th>Individual</th><th>String</th><th>x</th><th>Fitness f(x) = x²</th><th>Chance</th></tr></thead><tbody>'
             + "".join(f"<tr><td>{i}</td><td><code>{s}</code></td><td></td><td></td><td></td></tr>" for i, s in enumerate(["01101", "11000", "01000", "10011"], 1))
             + "</tbody></table></div>"
             '<div class="c2-split"><div class="c2-callout"><strong>Given pairs and cut points.</strong> Pair 1: individuals 1 and 2, cut after bit 4. Pair 2: individuals 2 and 4, cut after bit 2.</div>'
             '<div class="c2-callout warn"><strong>Given mutation.</strong> In the last child of pair 2, the last bit flips. No other mutation.</div></div>')
    body = _sheet(10, table, [
        "Each string is a number x in binary (5 bits). Compute <strong>x</strong> and the <strong>fitness x²</strong> of each individual.",
        "Compute the <strong>chance</strong> of each individual to be selected: fitness ÷ sum of all fitness values.",
        "Do the two <strong>crossovers</strong> and the <strong>mutation</strong>. Write the four children with their x and fitness.",
        "Compare the best and the average fitness before and after this generation.",
    ], None)
    sol = [("table", ["Individual", "String", "x", "Fitness", "Chance"], [
        [1, "01101", 13, 169, "14.4%"], [2, "11000", 24, 576, "49.2%"], [3, "01000", 8, 64, "5.5%"], [4, "10011", 19, 361, "30.9%"],
        ["sum", "", "", 1170, "100%"]]),
        ("table", ["Child", "Made from", "String", "x", "Fitness"], [
            [1, "0110|1 + 1100|0", "01100", 12, 144], [2, "1100|0 + 0110|1", "11001", 25, 625],
            [3, "11|000 + 10|011", "11011", 27, 729], [4, "10|011 + 11|000, then last bit flips", "10000 → 10001", 17, 289]]),
        ("p", "Before: best 576, average 1170 ÷ 4 = 292.5. After: best 729, average (144 + 625 + 729 + 289) ÷ 4 = 1787 ÷ 4 = 446.75."),
        ("p", "Individual 2, the fittest, was chosen twice. Individual 3, the weakest, was not chosen. The best possible string is 11111 (x = 31, fitness 961).")]
    return ("Classwork • Genetic algorithm", body, note(
        "Ten minutes. This is the classic example from Goldberg's book on genetic algorithms: maximise x squared for x between 0 and 31.\n\nFirst check that everybody can read binary: 01101 is 8 + 4 + 1 = 13. Then the students fill the table. The sum is 1170.\n\nThe pairs are given, so that everybody gets the same children. Make sure they cut after the right bit: after bit 4 for pair 1, after bit 2 for pair 2.\n\nThe main lesson is in the last question. The best fitness rises from 576 to 729, and the average from 292.5 to almost 447, in one generation.",
        "The same steps are used to evolve timetables, antenna shapes and the settings of other algorithms.",
        "Two good recipes are combined: the starter of one cook and the main course of the other.",
        "Can crossover alone, without mutation, ever create the best string 11111 from these four parents?",
        "In principle yes: every bit position has a 1 in some parent. But bit 3 is 1 only in 01101 and bit 4 only in 10011. If these strings die out, the 1s are lost for ever, and only mutation can bring them back.",
        "Students compute the chance with x instead of x². The selection uses the fitness, not the string value.",
        "", moves=["Write the binary place values 16 8 4 2 1 on the board before they start."],
    ), sol)


# ---------------------------------------------------------------- games
CW_LEAVES = [3, 5, 6, 9, 1, 2, 0, -1]


def _cw_game_tree():
    out = []
    root = (480, 46)
    mins = [(250, 130), (710, 130)]
    maxs = [(130, 214), (370, 214), (590, 214), (830, 214)]
    leaves = [(70 + i * 120 + (i // 2) * 0, 300) for i in range(8)]
    leaves = [(m[0] + (j * 2 - 1) * 46, 300) for m in maxs for j in (0, 1)]

    def tri(x, y, up, colour, label):
        if up:
            pts = f"{x},{y - 26} {x - 30},{y + 18} {x + 30},{y + 18}"
        else:
            pts = f"{x - 30},{y - 18} {x + 30},{y - 18} {x},{y + 26}"
        return (f'<polygon points="{pts}" fill="#fff" stroke="{colour}" stroke-width="3" stroke-linejoin="round"/>'
                + _t(x, y + (8 if up else 2), label, "h", f"fill:{colour};font-size:15px;"))
    for m in mins:
        out.append(_edge((root[0], root[1] + 18), (m[0], m[1] - 18)))
    for i, m in enumerate(maxs):
        out.append(_edge((mins[i // 2][0], mins[i // 2][1] + 26), (m[0], m[1] - 26)))
    for i, l in enumerate(leaves):
        out.append(_edge((maxs[i // 2][0], maxs[i // 2][1] + 18), (l[0], l[1] - 20)))
    out.append(tri(*root, True, BLUE, "?"))
    for k, m in enumerate(mins):
        out.append(tri(*m, False, ORANGE, "?"))
        out.append(_t(m[0] + (-50 if k == 0 else 50), m[1] - 18, "LR"[k], "h", "font-size:17px;"))
    for m in maxs:
        out.append(tri(*m, True, BLUE, "?"))
    for i, (l, v) in enumerate(zip(leaves, CW_LEAVES)):
        out.append(f'<rect x="{l[0] - 22}" y="{l[1] - 20}" width="44" height="40" rx="6" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
        out.append(_t(l[0], l[1] + 7, str(v), "h"))
        out.append(_t(l[0], l[1] + 40, "abcdefgh"[i], "s"))
    for y, text, col in [(52, "MAX", BLUE), (136, "MIN", ORANGE), (220, "MAX", BLUE), (306, "end", INK)]:
        out.append(_t(6, y, text, "h l", f"fill:{col};font-size:16px;"))
    return _svg(960, 350, "A game tree with three levels of players: MAX at the root, two MIN nodes L and R, four MAX nodes, and eight leaves a to h with the values 3, 5, 6, 9, 1, 2, 0 and −1.", "".join(out))


def minimax_classwork():
    body = _sheet(7, _cw_game_tree(), [
        "Copy the tree. MAX moves, then MIN, then MAX again, then the game ends.",
        "Write the <strong>minimax value</strong> into every triangle, from the bottom to the top.",
        "Which move, <strong>L</strong> or <strong>R</strong>, should MAX play at the root? What is the value?",
        "Leaf b becomes 4. Does the decision change?",
    ], None)
    sol = [("table", ["Node", "Children", "Value"], [
        ["MAX over a, b", "3, 5", 5], ["MAX over c, d", "6, 9", 9], ["MAX over e, f", "1, 2", 2], ["MAX over g, h", "0, −1", 0],
        ["MIN L", "5, 9", 5], ["MIN R", "2, 0", 0], ["root MAX", "5, 0", "5, play L"]]),
        ("p", "MAX plays L and gets 5 if both sides play perfectly."),
        ("p", "If leaf b becomes 4: the first MAX node is 4, L = min(4, 9) = 4, R = 0, root = 4. The value changes, but the move is still L.")]
    return ("Classwork • Minimax", body, note(
        "Seven minutes. This tree has one level more than the example, so the students must switch between max and min three times. Tell them to write MAX or MIN beside each level before they start.\n\nThe typical mistake is to take the maximum everywhere. Ask: who chooses at this level, and what does this player want?\n\nCompare on the board level by level: 5, 9, 2, 0, then 5 and 0, then 5.",
        "Every chess and checkers program is built on this calculation, with a depth limit.",
        "Planning a move in a board game: what will my friend answer, and what will I answer then?",
        "Leaf d (9) is the largest number in the tree. Why does MAX not get 9?",
        "Because MIN decides at L. MIN chooses the MAX node worth 5, not the one worth 9.",
        "Students compute from the top down. Values can only be computed from the bottom up, because only the leaves are known.",
        "", moves=["Let a student who finished early write the values into the tree on the board."],
    ), sol)


def alphabeta_classwork():
    body = _sheet(8, _cw_game_tree(), [
        "Run <strong>alpha–beta</strong> on the same tree, from left to right, starting with α = −∞ and β = +∞.",
        "Write α and β beside each node when the search leaves it.",
        "Which leaves are <strong>never looked at</strong>? Cross them out.",
        "Check: is the value at the root the same as with minimax?",
    ], ["Node", "α, β", "What happens"])
    sol = [("table", ["Step", "Node", "What happens"], [
        [1, "MAX over a, b (α −∞, β +∞)", "a = 3, b = 5, value 5"], [2, "MIN L", "β = 5"],
        [3, "MAX over c, d (α −∞, β 5)", "c = 6, v = 6 ≥ β 5: cut, d (9) is never looked at. Value ≥ 6"],
        [4, "MIN L", "min(5, ≥ 6) = 5. At the root α = 5"], [5, "MAX over e, f (α 5, β +∞)", "e = 1, f = 2, value 2"],
        [6, "MIN R", "β = 2 ≤ α 5: cut, the whole MAX node over g, h is skipped"], [7, "root", "max(5, ≤ 2) = 5, play L"]]),
        ("p", "Leaves never looked at: d (9), g (0) and h (−1). Five of eight leaves are looked at: a, b, c, e, f."),
        ("p", "The root value is 5 and the move is L, the same as with minimax.")]
    return ("Classwork • Alpha–beta pruning", body, note(
        "Eight minutes. Students who did the minimax classwork know the values already. Ask them to forget them and to look at the leaves only in the order a, b, c and so on.\n\nThere are two cuts. The first is under L: the second MAX node sees 6 and knows it is worth at least 6, but MIN already has 5. So the 9 is never needed. The second cut is larger: under R, after 1 and 2, MIN has at most 2, while MAX already has 5 from L. So the whole right part, g and h, is skipped.\n\nCompare the counts: 5 of 8 leaves.",
        "Chess engines skip most of the tree in this way. With a good move order they look about twice as deep in the same time.",
        "You already have a good offer. The second shop shows a worse price for the first item; you do not ask about the rest.",
        "What happens if the leaves g and h come first, that is, if R is searched before L?",
        "Then only d is cut: 7 of 8 leaves are looked at, instead of 5. R gives 0 and α = 0 is too small to cut anything under L. Good moves first means more cuts.",
        "Students think a pruned leaf is a bad leaf. The 9 is a good leaf for MAX, but MIN will never allow it.",
        "", moves=["Ask the class to say “cut!” aloud at the two moments of pruning while you trace on the board."],
    ), sol)


CLASSWORK = {
    "bfs": bfs_classwork, "dfs": dfs_classwork, "ids": ids_classwork, "ucs": ucs_classwork, "greedy": greedy_classwork,
    "astar": astar_classwork, "hill": hill_classwork, "anneal": anneal_classwork, "genetic": genetic_classwork,
    "minimax": minimax_classwork, "alphabeta": alphabeta_classwork,
}

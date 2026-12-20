"""Chapter 3: one "Algorithm and diagram" slide for every search algorithm.

Each slide has a drawing of a small worked example, the algorithm as numbered
steps (the form students write in the exam) and a trace table. All numbers were
calculated with a program; see the notes in each function.
"""

from chapter2_deck import note

# Colours of the deck: yellow = frontier, teal = visited, green = goal.
VISITED = ("#8fcfcb", "#2f8f89")
FRONTIER = ("#f2b632", "#9c6509")
GOAL = ("#bfe8cf", "#1d8a5b")
PLAIN = ("#ffffff", "#9fb3c4")
SKIP = ("#eef2f5", "#c5d0da")
INK = "#21374e"
RED = "#e4572e"
GREEN = "#1d8a5b"
BLUE = "#1f63ad"
ORANGE = "#b34a14"


def _t(x, y, text, cls="", style="", anchor=None):
    a = f' class="{cls}"' if cls else ""
    st = style + (f"text-anchor:{anchor};" if anchor else "")
    st = f' style="{st}"' if st else ""
    return f'<text{a} x="{x:g}" y="{y:g}"{st}>{text}</text>'


def _node(x, y, label, kind, r=22, size=18):
    fill, stroke = {"visited": VISITED, "frontier": FRONTIER, "goal": GOAL,
                    "plain": PLAIN, "skip": SKIP}[kind]
    dash = ' stroke-dasharray="5 4"' if kind == "skip" else ""
    width = 4 if kind == "goal" else 3
    colour = "#9aa8b5" if kind == "skip" else INK
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"{dash}/>'
            + _t(x, y + size * 0.36, label, "h", f"font-size:{size}px;fill:{colour};"))


def _badge(x, y, n, r=11, colour=RED):
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{colour}"/>'
            + _t(x, y + r * 0.42, n, "", f"font-size:{r * 1.15:.0f}px;font-weight:800;fill:#fff;"))


def _edge(a, b, colour="#9fb3c4", width=3, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{a[0]:g}" y1="{a[1]:g}" x2="{b[0]:g}" y2="{b[1]:g}" stroke="{colour}" stroke-width="{width}" stroke-linecap="round"{d}/>'


def _legend(x, y, items):
    out = []
    for i, (kind, text) in enumerate(items):
        fill, stroke = {"visited": VISITED, "frontier": FRONTIER, "goal": GOAL,
                        "plain": PLAIN, "skip": SKIP}[kind]
        yy = y + i * 26
        out.append(f'<circle cx="{x}" cy="{yy}" r="9" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>')
        out.append(_t(x + 18, yy + 5, text, "s l"))
    return "".join(out)


def _svg(width, height, label, inner):
    return (f'<div class="k3-scroll"><svg class="k3-fig" viewBox="0 0 {width} {height}" role="img" '
            f'aria-label="{label}">{inner}</svg></div>')


def _body(lead, figure, steps, trace_head, trace_rows, extra="", steps_title="Algorithm", code=""):
    items = "".join(f"<li>{s}</li>" for s in steps)
    head = "".join(f"<th>{h}</th>" for h in trace_head)
    rows = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in trace_rows)
    code_html = f'<pre class="k3-code">{code}</pre>' if code else ""
    return (f'<p class="c2-lead">{lead}</p>{figure}'
            f'<div class="c2-split"><div><h3>{steps_title}</h3><ol class="k3-steps k3-algo">{items}</ol>{code_html}</div>'
            f'<div><h3>Trace</h3><div class="table-wrap k3-fit"><table class="k3-roomy k3-trace"><thead><tr>{head}</tr></thead>'
            f'<tbody>{rows}</tbody></table></div></div></div>{extra}')


# ---------------------------------------------------------------- uninformed
# The example tree:  S -> A, B;  A -> C, D;  B -> E, G;  C -> H, I.  Goal: G.
TREE_EDGES = [("S", "A"), ("S", "B"), ("A", "C"), ("A", "D"), ("B", "E"), ("B", "G"), ("C", "H"), ("C", "I")]
TREE_POS = {"S": (490, 52), "A": (290, 140), "B": (690, 140), "C": (190, 228), "D": (390, 228),
            "E": (590, 228), "G": (790, 228), "H": (120, 316), "I": (260, 316)}


def _tree(kinds, badges, bold=(), dx=0, scale=1.0, r=22, size=18, badge_r=11, skip_edges=()):
    pos = {k: (dx + x * scale, 18 + (y - 18) * scale) for k, (x, y) in TREE_POS.items()}
    out = []
    for a, b in TREE_EDGES:
        on = (a, b) in bold
        faded = (a, b) in skip_edges
        out.append(_edge(pos[a], pos[b], GREEN if on else ("#d5dde5" if faded else "#9fb3c4"),
                         6 if on else 3, "5 5" if faded else ""))
    for k, (x, y) in pos.items():
        out.append(_node(x, y, k, kinds.get(k, "plain"), r, size))
        if k in badges:
            out.append(_badge(x + r * 0.95, y - r * 0.95, badges[k], badge_r))
    return "".join(out)


def bfs_slide():
    order = ["S", "A", "B", "C", "D", "E", "G"]
    kinds = {k: "visited" for k in order}
    kinds.update({"G": "goal", "H": "frontier", "I": "frontier"})
    bands = "".join(
        f'<rect x="20" y="{y - 40}" width="900" height="80" rx="12" fill="{c}"/>'
        + _t(36, y + 5, f"level {i}", "s l")
        for i, (y, c) in enumerate([(52, "#f3f8fb"), (140, "#e9f3f8"), (228, "#f3f8fb"), (316, "#e9f3f8")]))
    inner = (bands + _tree(kinds, {k: i + 1 for i, k in enumerate(order)}, bold=[("S", "B"), ("B", "G")])
             + _legend(760, 290, [("visited", "visited"), ("frontier", "still in the queue")])
             + _t(560, 52, "the number = order of the visit", "s l"))
    fig = _svg(940, 360, "A tree with root S. BFS visits S, A, B, C, D, E and then the goal G, level by level. H and I are still in the queue.", inner)
    steps = [
        "Put the start node into a <strong>queue</strong> (first in, first out). Mark it as reached.",
        "If the queue is empty, return <em>failure</em>.",
        "Remove the node at the <strong>front</strong> of the queue: the oldest one.",
        "If it is the goal, return the path to it and stop.",
        "Otherwise expand it. Mark every child that is not reached yet, and add it at the <strong>back</strong> of the queue.",
        "Go to step 2.",
    ]
    rows = [["1", "S", "A B"], ["2", "A", "B C D"], ["3", "B", "C D E G"], ["4", "C", "D E G H I"],
            ["5", "D", "E G H I"], ["6", "E", "G H I"], ["7", "<strong>G</strong>", "goal: <strong>S → B → G</strong>"]]
    body = _body(
        "Run breadth-first search by hand on a small tree. The goal is <strong>G</strong>. Children are added from left to right.",
        fig, steps, ["Step", "Visit", "Queue after it (front … back)"], rows,
        '<div class="c2-callout tip"><strong>Level by level:</strong> the queue holds the nodes of one level before the nodes of the next. G is found at depth 2 after 7 visits. H and I are never visited.</div>')
    return ("§3.2.1.1 BFS • Algorithm and diagram", body, note(
        "Here is the same algorithm as numbered steps. This is the form you write in the exam, and the tree is the kind of question you get.\n\nLet's go through it together. The queue starts with S. We take S out and add its children A and B. Now the front is A. We take A out and add C and D at the back. The front is B. We take B out and add E and G. Please notice: G is in the queue now, but we do not stop. We stop only when G is taken out.\n\nThen C, D and E leave the queue, and C adds H and I at the back. At step 7 G leaves the queue, and we are finished. The way is S, B, G.\n\nLook at the picture. The numbers go level by level: 1 on level 0, 2 and 3 on level 1, then 4 to 7 on level 2. H and I are on level 3, and BFS never needs them.",
        "Exam papers of Pokhara University often give a tree like this one and ask for the order of the visits and the content of the queue. A table like this one gives full marks.",
        "A queue at the bank: the person who came first is served first.",
        "Which nodes are in the queue at the moment when G is added?",
        "C, D, E and G. G is added in step 3, but it leaves the queue only in step 7.",
        "BFS stops when the goal is added to the queue. Our version tests the goal when the node leaves the queue, as all searches in this chapter do.",
        "Can we search with nearly no memory? Yes, with one changed word.",
        moves=["Draw the tree on the board and let students fill the queue column row by row before you show the table."],
    ))


def dfs_slide():
    order = ["S", "A", "C", "H", "I", "D", "B", "E", "G"]
    kinds = {k: "visited" for k in order}
    kinds["G"] = "goal"
    tree = _tree(kinds, {k: i + 1 for i, k in enumerate(order)}, bold=[("S", "B"), ("B", "G")])
    stack = [_t(890, 36, "stack after C", "h"), _t(890, 58, "top = next out", "s")]
    for i, k in enumerate(["H", "I", "D", "B"]):
        y = 76 + i * 50
        stack.append(f'<rect x="845" y="{y}" width="90" height="42" rx="8" fill="{FRONTIER[0]}" stroke="{FRONTIER[1]}" stroke-width="2.5"/>')
        stack.append(_t(890, y + 28, k, "h"))
    fig = _svg(960, 360, "The same tree. DFS visits S, A, C, H, I, D, B, E and then the goal G. Beside the tree a stack with H on top, then I, D and B.",
               tree + "".join(stack))
    steps = [
        "Put the start node on a <strong>stack</strong> (last in, first out).",
        "If the stack is empty, return <em>failure</em>.",
        "Pop the node on <strong>top</strong> of the stack: the newest one.",
        "If it is the goal, return the path to it and stop.",
        "Otherwise push its children that are not reached yet. Push the <strong>right child first</strong>, so that the left child is on top.",
        "Go to step 2.",
    ]
    rows = [["1", "S", "A B"], ["2", "A", "C D B"], ["3", "C", "H I D B"], ["4", "H", "I D B"], ["5", "I", "D B"],
            ["6", "D", "B"], ["7", "B", "E G"], ["8", "E", "G"], ["9", "<strong>G</strong>", "goal: <strong>S → B → G</strong>"]]
    body = _body(
        "Depth-first search on the same tree. It goes down the left side to the end, comes back, and tries the next branch.",
        fig, steps, ["Step", "Visit", "Stack after it (top first)"], rows,
        '<div class="c2-callout"><strong>9 visits instead of 7.</strong> The whole left branch is searched before B. The stack never holds more than 4 nodes: the open children beside the current path.</div>')
    return ("§3.2.1.2 DFS • Algorithm and diagram", body, note(
        "The steps are the same as for BFS. Only the container is different: a stack instead of a queue. The newest node is taken out first.\n\nLet's trace it. S is popped, and we push B, then A, so A is on top. A is popped, and we push D, then C. C is popped, and we push I, then H. Look at the stack on the right: this is the moment after visit 3. H is on top, then I, D and B.\n\nH and I are leaves, so they are popped and nothing new comes. Then D, also a leaf. Now B, and at last E and G. Nine visits. The way is again S, B, G, but only because there is just one goal in this tree.\n\nWhy do we push the right child first? Because the stack turns the order around. If we want to visit the left child first, as most exam answers do, it must be pushed last.",
        "The undo function in an editor is a stack. The last change is taken back first.",
        "A pile of plates. You take the plate from the top, which is the one that was put down last.",
        "If there were a second goal at H, which goal would DFS return? Which one would BFS return?",
        "DFS returns H at visit 4, with a path of length 3. BFS returns G at visit 7, with a path of length 2.",
        "DFS uses a different loop from BFS. It is the same loop with a stack instead of a queue.",
        "The memory of depth-first and the guarantees of breadth-first: can we have both?",
        moves=["Use a real pile of paper cards with the letters on them as the stack. Students see the order turn around."],
    ))


def ids_slide():
    rounds = [
        (0, ["S"], "cutoff"),
        (1, ["S", "A", "B"], "cutoff"),
        (2, ["S", "A", "C", "D", "B", "E", "G"], "found"),
    ]
    depth = {"S": 0, "A": 1, "B": 1, "C": 2, "D": 2, "E": 2, "G": 2, "H": 3, "I": 3}
    parts = []
    for i, (limit, order, result) in enumerate(rounds):
        dx = 12 + i * 318
        kinds = {k: ("visited" if k in order else "skip") for k in TREE_POS}
        if result == "found":
            kinds["G"] = "goal"
        skip_edges = [(a, b) for a, b in TREE_EDGES if depth[b] > limit]
        bold = [("S", "B"), ("B", "G")] if result == "found" else []
        parts.append(f'<rect x="{dx - 4}" y="8" width="306" height="244" rx="14" fill="#f3f8fb" stroke="#d6e2ec"/>')
        parts.append(_tree(kinds, {k: j + 1 for j, k in enumerate(order)}, bold, dx=dx - 14, scale=0.34,
                           r=12, size=12, badge_r=8, skip_edges=skip_edges))
        parts.append(f'<line x1="{dx + 6}" y1="{18 + (TREE_POS["S"][1] + 88 * limit + 44 - 18) * 0.34:g}" x2="{dx + 290}" y2="{18 + (TREE_POS["S"][1] + 88 * limit + 44 - 18) * 0.34:g}" stroke="{RED}" stroke-width="2" stroke-dasharray="6 4"/>')
        parts.append(_t(dx + 149, 186, f"limit {limit}", "h"))
        parts.append(_t(dx + 149, 210, f"{len(order)} visits", "s"))
        parts.append(_t(dx + 149, 234, "goal found" if result == "found" else "cutoff: try a deeper limit", "s",
                        f"fill:{GREEN if result == 'found' else ORANGE};font-weight:700;"))
    fig = _svg(966, 262, "Three copies of the tree for the limits 0, 1 and 2. Nodes below the limit are grey. With limit 2 the goal G is found.", "".join(parts))
    steps = [
        "Set <strong>limit = 0</strong>.",
        "Run depth-limited search from the start with this limit.",
        "If it returns a path, return the path. If it returns <em>failure</em> (no cutoff happened), return failure.",
        "If it returns <em>cutoff</em>, set limit = limit + 1 and go to step 2.",
    ]
    code = ("def dls(node, limit):     <b># depth-limited</b>\n"
            "    if is_goal(node): return [node]\n"
            "    if limit == 0: return <b>CUTOFF</b>\n"
            "    cut = False\n"
            "    for child in expand(node):\n"
            "        r = dls(child, <b>limit - 1</b>)\n"
            "        if r is CUTOFF: cut = True\n"
            "        elif r is not FAILURE:\n"
            "            return [node] + r\n"
            "    return CUTOFF if cut else FAILURE")
    rows = [["0", "S", "cutoff"], ["1", "S A B", "cutoff"], ["2", "S A C D B E <strong>G</strong>", "path <strong>S → B → G</strong>"],
            ["sum", "1 + 3 + 7 = <strong>11 visits</strong>", "BFS: 7, DFS: 9"]]
    import json
    tree = {"pos": TREE_POS, "edges": TREE_EDGES, "root": "S", "goal": "G"}
    sim = (f'<div class="demo c2-sim k3-pq" data-demo="k3-ids"><script type="application/json" data-tree>{json.dumps(tree)}</script>'
           f'{fig}</div>')
    kinds = ('<div class="table-wrap"><table class="k3-roomy k3-gvh"><thead><tr><th>What kind of search?</th>'
             '<th><i class="k3-dot" style="background:#2f7fd6"></i>BFS</th><th><i class="k3-dot" style="background:#8e5bd8"></i>DFS</th>'
             '<th><i class="k3-dot" style="background:#d6336c"></i>Iterative deepening</th></tr></thead><tbody>'
             '<tr><td>Group</td><td>uninformed</td><td>uninformed</td><td>uninformed</td></tr>'
             '<tr><td>Frontier</td><td>queue: oldest first</td><td>stack: newest first</td><td>stack, but only down to the limit</td></tr>'
             '<tr><td>Order</td><td>level by level</td><td>one branch to the bottom</td><td>DFS inside a round; the rounds go level by level</td></tr>'
             '<tr><td>Shortest way (equal step costs)?</td><td>yes</td><td class="c2-bad">no</td><td>yes</td></tr>'
             '<tr><td>Memory</td><td>a whole level: O(b<sup>d</sup>)</td><td>one path: O(b·m)</td><td>one path: O(b·d)</td></tr>'
             '<tr><td>On this tree</td><td>7 visits</td><td>9 visits, path S→B→G</td><td>1 + 3 + 7 = 11 visits</td></tr>'
             '</tbody></table></div>')
    body = _body(
        "<strong>Iterative deepening</strong> is an <strong>uninformed</strong> search built from two parts: <strong>depth-limited search</strong> (a DFS that may not go below a limit) and a <strong>loop</strong> that runs it again with limit 0, 1, 2, … Press <strong>Next step</strong> and watch the pink limit line move down.",
        sim, steps, ["Limit", "Visits in this round", "Result"], rows,
        kinds + '<div class="c2-callout tip"><strong>Cutoff and failure are different answers.</strong> Cutoff means: the limit stopped me, a deeper search may succeed. Failure means: there is no goal at all.</div>',
        steps_title="Algorithm (iterative deepening)", code=code)
    return ("§3.2.1.3 Depth-limited and iterative deepening • Algorithm and diagram", body, note(
        "Here are both algorithms. On the left, below the steps, you see depth-limited search. It is DFS that calls itself, and every call gives the child one level less. When the limit reaches zero, it returns cutoff and does not look at the children.\n\nIterative deepening is only a loop around it: limit 0, 1, 2, and so on.\n\nLook at the three trees. With limit 0 only S is visited. With limit 1, S, A and B. Both rounds return cutoff, because there were children below the line. With limit 2 the search reaches G after 7 visits. All three rounds together need 11 visits.\n\n11 is more than the 7 of BFS. In this small tree the repeated work is large. In a big tree with b = 10 it is only about 11 percent, as we calculated on the last slide.\n\nPlease learn the difference between cutoff and failure. If DLS returns failure, a deeper limit will not help, so we can stop.",
        "Chess programs search like this: depth 1, then 2, then 3, until the time is over.",
        "You look for your phone first on the desk, then in the room, then in the whole house. Each round starts again, a bit larger.",
        "What would iterative deepening return if the tree had no goal at all?",
        "Failure, after the round with limit 4. With limit 3 the leaves H and I are reached with limit 0, and the algorithm returns cutoff there without looking for children. With limit 4 nothing is cut off any more.",
        "Depth-limited search is complete if the limit is large. It is complete only if the limit is at least the depth of the goal, and we usually do not know this depth.",
        "Now the three searches leave the tree and go to a campus.",
        moves=["Step through round 1 and 2 with Next step. Before each press, ask: which node is on top of the stack?",
               "At A in round 2 (limit 1), stop: A has children, but depth 1 = limit. Ask: why are C and D not pushed? This is the cutoff.",
               "At the end, read the three rows of visit orders aloud: BFS 7, DFS 9, IDS 11. IDS finds the same path as BFS with the memory of DFS.",
               "Ask: how many visits for limit 3? Answer: 9, the same as DFS."],
    ))


# ---------------------------------------------------------------- informed
# The example graph (undirected). Step costs and h. Best way S-A-B-C-G = 8.
GRAPH_POS = {"S": (90, 170), "A": (330, 74), "B": (330, 270), "D": (610, 60), "C": (610, 250), "G": (870, 160)}
GRAPH_EDGES = [("S", "A", 1), ("S", "B", 4), ("A", "B", 2), ("A", "C", 5), ("B", "C", 2), ("A", "D", 3), ("D", "G", 9), ("C", "G", 3)]
H = {"S": 7, "A": 6, "B": 4, "C": 2, "D": 5, "G": 0}
H_SIDE = {"S": (0, 46), "A": (-64, 0), "B": (0, 46), "D": (72, 0), "C": (0, 46), "G": (0, 46)}


CHECK_SIDE = {"S": (0, -44), "A": (0, -42), "B": (-84, 0), "D": (0, -42), "C": (0, -42), "G": (0, -44)}
SMALL = {"pos": GRAPH_POS, "edges": GRAPH_EDGES, "h": H, "side": H_SIDE, "check": CHECK_SIDE, "start": "S", "goal": "G", "height": 340}

# The larger graph of the greedy slide: 10 places, a dead end (D) and a node met twice (B).
# h is admissible and consistent (true costs to G: S 12, A 14, B 11, C 9, D 17, E 11, F 7, J 5, K 4).
# Greedy: S A D E J G, 6 visits, cost 17. Lowest cost first: 10 visits, cost 12 (S C F K G). A*: 8 visits, cost 12.
GREEDY_GRAPH = {
    "pos": {"S": (70, 200), "A": (250, 90), "B": (250, 210), "C": (250, 330), "D": (470, 50), "E": (470, 190),
            "F": (470, 330), "J": (690, 110), "K": (690, 290), "G": (890, 200)},
    "edges": [("S", "A", 2), ("S", "B", 5), ("S", "C", 3), ("A", "D", 3), ("A", "E", 4), ("B", "E", 2), ("B", "F", 4),
              ("C", "F", 2), ("E", "J", 6), ("E", "K", 7), ("F", "K", 3), ("J", "G", 5), ("K", "G", 4)],
    "h": {"S": 9, "A": 7, "B": 8, "C": 8, "D": 4, "E": 6, "F": 6, "J": 3, "K": 4, "G": 0},
    "side": {"S": (0, 48), "A": (0, -46), "B": (0, 46), "C": (0, 46), "D": (72, 0), "E": (0, -46), "F": (0, 46),
             "J": (76, 0), "K": (76, 0), "G": (0, 48)},
    "check": {"S": (-6, -54), "A": (-122, 0), "B": (0, -48), "C": (102, 30), "D": (0, 48), "E": (112, 6), "F": (118, 34),
              "J": (0, -46), "K": (0, 48), "G": (0, -46)},
    "start": "S", "goal": "G", "height": 400,
}


def _stepper(mode, fallback, graph=SMALL):
    """The step-by-step simulation (55_pqstep.js). The static figure stays inside as the fallback without JavaScript."""
    import json
    data = graph
    return (f'<div class="demo c2-sim k3-pq" data-demo="k3-{mode}"><script type="application/json" data-graph>{json.dumps(data)}</script>'
            f'{fallback}</div>')


def _graph(kinds, badges, path, path_colour=GREEN, show_h=True, extra="", graph=SMALL):
    out = []
    on = {frozenset(p) for p in zip(path, path[1:])}
    for a, b, c in graph["edges"]:
        pa, pb = graph["pos"][a], graph["pos"][b]
        hit = frozenset((a, b)) in on
        out.append(_edge(pa, pb, path_colour if hit else "#9fb3c4", 7 if hit else 3))
        mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
        out.append(f'<rect x="{mx - 15:g}" y="{my - 14:g}" width="30" height="26" rx="6" fill="#fff" stroke="#c5d4e0"/>')
        out.append(_t(mx, my + 5, str(c), "", "font-weight:800;"))
    for k, (x, y) in graph["pos"].items():
        out.append(_node(x, y, k, kinds.get(k, "plain"), 24, 19))
        if k in badges:
            out.append(_badge(x + 24, y - 22, badges[k]))
        if show_h:
            hx, hy = x + graph["side"][k][0], y + graph["side"][k][1]
            out.append(f'<rect x="{hx - 28:g}" y="{hy - 14:g}" width="56" height="24" rx="12" fill="#fdf1e6" stroke="#e7b48c"/>')
            out.append(_t(hx, hy + 4, f"h = {graph['h'][k]}", "s", f"fill:{ORANGE};font-weight:700;"))
    return "".join(out) + extra


def ucs_slide():
    order = ["S", "A", "B", "D", "C", "G"]
    kinds = {k: "visited" for k in order}
    kinds["G"] = "goal"
    fig = _svg(960, 330, "A graph with six places S, A, B, C, D and G and the cost of each road. Lowest cost first visits S, A, B, D, C and G and finds the way S, A, B, C, G with cost 8.",
               _graph(kinds, {k: i + 1 for i, k in enumerate(order)}, ["S", "A", "B", "C", "G"], show_h=False)
               + _t(870, 252, "cost 8", "h", f"fill:{GREEN};"))
    steps = [
        "Put the start into a <strong>priority queue</strong> with g = 0.",
        "If the queue is empty, return <em>failure</em>.",
        "Remove the node with the <strong>smallest g</strong>, the cost of the way so far.",
        "If it is the goal, return the path and stop.",
        "Mark it as explored. For every child: g(child) = g(node) + step cost. Add the child if it is new. If it is already in the queue with a <strong>larger g</strong>, replace it.",
        "Go to step 2.",
    ]
    rows = [["S (0)", "A 1, B 4"], ["A (1)", "B 3 <em>(was 4)</em>, D 4, C 6"], ["B (3)", "D 4, C 5 <em>(was 6)</em>"],
            ["D (4)", "C 5, G 13"], ["C (5)", "G 8 <em>(was 13)</em>"], ["<strong>G (8)</strong>", "goal: <strong>S → A → B → C → G = 8</strong>"]]
    body = _body(
        "<strong>Lowest cost first</strong> (uniform-cost search, Dijkstra) asks one question at every step: <em>which known place is cheapest to reach?</em> It takes the node with the smallest <strong>g</strong>, the sum of the road costs <strong>behind</strong> it. Press <strong>Next step</strong> and watch g grow outward from S like water.",
        _stepper("ucs", fig), steps, ["Visit (g)", "Priority queue after it, smallest first"], rows,
        '<div class="c2-callout warn"><strong>G entered the queue with 13 and later got 8.</strong> If the search had stopped when G was added, the answer would be wrong. Test the goal when the node leaves the queue.</div>')
    return ("§3.2.2 Lowest cost first • Algorithm and diagram", body, note(
        "Before we add a guess, let's look at the search that uses only g. It is called lowest cost first, uniform-cost search, or Dijkstra's algorithm. You know the loop. The queue now sorts the nodes by g.\n\nPress Next step and go slowly. Every press is one line that the students write on paper. The ring shows the node that we work on. Yellow means: in the queue. Teal means: explored. The gold tag at each place is its g, the cheapest way that we know so far. The algorithm step and the trace row below light up at the same time.\n\nLet's trace it. From S we reach A with 1 and B with 4. A is cheapest, so A is next. Through A, B costs only 3, so we replace the 4. C costs 6 and D costs 4. Now B with 3 is cheapest. Through B, C costs 5 instead of 6. Then D with 4. D gives G with 13. Then C with 5, and through C, G costs only 8. Now G with 8 leaves the queue, and we are finished.\n\nTwo things to notice. First, the values in the queue can become smaller. This happens when we find a cheaper way to a place that we know already. Second, G was in the queue for a while with 13. If we had stopped then, we would have the wrong answer.\n\nThe search visited six places, including D, which is not on the way. It does not know in which direction the goal is.",
        "The routing protocol OSPF, which runs in the routers of many networks, calculates its routes with Dijkstra's algorithm.",
        "Water that flows out from the start: it reaches the cheap places first and the expensive ones later.",
        "Why is D visited although it is not on the best way?",
        "Its g is 4, smaller than the 5 of C. The search does not know that D leads away from the goal.",
        "Lowest cost first is an informed search because it uses the costs. It uses only the costs behind it. It has no idea where the goal is, so it is uninformed.",
        "The whole question is now: where do we get a good h?",
        moves=["Before each Next step, ask the class: which node comes out now? Then press.",
               "Stop at visit 2 (A). The dark label at B says 1 + 2 = 3 < 4. Ask why the 4 is crossed out in the queue.",
               "Stop when G enters the queue with 13. Ask: are we finished? No. Press on until G comes out with 8."],
    ))


def greedy_slide():
    order = ["S", "A", "D", "E", "J", "G"]
    kinds = {k: "visited" for k in order}
    kinds.update({"G": "goal", "B": "frontier", "C": "frontier", "K": "frontier"})
    fig = _svg(960, 400, "A graph with ten places S, A, B, C, D, E, F, J, K and G, road costs and an estimate h for every place. Greedy visits S, A, D, E, J and G and finds the way S, A, E, J, G with cost 17. The cheapest way, S, C, F, K, G, costs 12. B, C and K are still in the queue.",
               _graph(kinds, {k: i + 1 for i, k in enumerate(order)}, ["S", "A", "E", "J", "G"], RED, graph=GREEDY_GRAPH)
               + _t(890, 292, "cost 17", "h", f"fill:{RED};"), )
    steps = [
        "Put the start into a priority queue with <strong>g = 0</strong>, ordered by <strong>f(n) = h(n)</strong>.",
        "If the queue is empty, return <em>failure</em>.",
        "Remove the node with the <strong>smallest h</strong>: the one that seems nearest to the goal. Its g plays <strong>no part</strong> in this choice.",
        "If it is the goal, return the path and its cost g(goal), and stop.",
        "Mark it as explored. For every child that is not explored and not in the queue: <strong>g(child) = g(node) + step cost</strong>, then add it with its h.",
        "Go to step 2.",
    ]
    rows = [["S (h 9, g 0)", "A 7 (g 2), B 8 (g 5), C 8 (g 3)"],
            ["A (h 7, g 2)", "D 4 (g 5), E 6 (g 6), B 8 (g 5), C 8 (g 3)"],
            ["D (h 4, g 5)", "E 6 (g 6), B 8 (g 5), C 8 (g 3) <em>(dead end: nothing new)</em>"],
            ["E (h 6, g 6)", "J 3 (g 12), K 4 (g 13), B 8 (g 5), C 8 (g 3) <em>(B is already in the queue: skip)</em>"],
            ["J (h 3, g 12)", "G 0 (g 17), K 4 (g 13), B 8 (g 5), C 8 (g 3)"],
            ["<strong>G (h 0, g 17)</strong>", "goal: <strong>S → A → E → J → G = 2 + 4 + 6 + 5 = 17</strong> = g(G)"]]
    body = _body(
        "<strong>Greedy best-first</strong> asks: <em>which place looks nearest to the goal?</em> It takes the node with the smallest <strong>h</strong>, a guess of the cost <strong>ahead</strong>: <strong>f(n) = h(n)</strong>. It still keeps <strong>g</strong>, the cost of the way so far, but only to report what the path costs: g never decides which node comes out. A larger graph with a trap: press <strong>Next step</strong>, then switch to lowest cost first and compare.",
        _stepper("greedy", fig, GREEDY_GRAPH), steps, ["Visit (h, g)", "Priority queue after it: sorted by h; (g) is recorded, not used to sort"], rows,
        '<div class="table-wrap"><table class="k3-roomy k3-gvh"><thead><tr><th></th><th><i class="k3-dot" style="background:#c98a06"></i>Lowest cost first</th><th><i class="k3-dot" style="background:#e4572e"></i>Greedy best-first</th></tr></thead><tbody>'
        '<tr><td>Sorts the queue by</td><td><strong>g(n)</strong>: cost of the way behind, exact</td><td><strong>h(n)</strong>: guess of the way ahead</td></tr>'
        '<tr><td>Uses g for</td><td>choosing the next node</td><td>only the cost of the path at the end</td></tr>'
        '<tr><td>Where they split</td><td>after A it takes <strong>C</strong> (g 3): cheap so far</td><td>after A it takes <strong>D</strong> (h 4): looks near, but is a dead end</td></tr>'
        '<tr><td>Changes a value in the queue?</td><td>yes, when a cheaper way is found</td><td>no, it skips known nodes (B at visit 4)</td></tr>'
        '<tr><td>Result here</td><td>10 visits, cost <strong>12</strong> (optimal: S → C → F → K → G)</td><td>6 visits, cost <strong>17</strong> (not optimal)</td></tr>'
        '</tbody></table></div>'
        '<div class="c2-callout warn"><strong>Fast, but not optimal, even with a good h.</strong> Every h here is admissible and consistent. Greedy still pays 17 instead of 12: it knows g at every node, but never uses it to choose. C, the start of the best way, is still waiting in the queue with h 8. A* will use both numbers: f = g + h.</div>')
    return ("§3.2.2.2 Greedy best-first • Algorithm and diagram", body, note(
        "This graph is larger than the last one: ten places, and it has two traps. The steps are the same as for lowest cost first. Only the sorting is different: the smallest h comes out first.\n\nThe road costs are grey and faded, because greedy never adds them up. The orange tags are the only numbers it uses. Press Next step.\n\nFrom S, the children are A with h 7, B with 8 and C with 8. A looks nearest, so A comes out. A gives D with h 4 and E with h 6. D looks very close, so D comes out next. But D is a dead end: its only road goes back to A. Nothing new is added. Greedy does not panic. It simply takes the next smallest h from the queue, which is E. This is how a best-first search goes back: through the queue, not by walking.\n\nFrom E, B is a neighbour, but B is already in the queue, so greedy skips it. It adds J with h 3 and K with h 4. J comes out, and J gives G with h 0. G comes out. Six visits.\n\nNow add the real road costs: 2 plus 4 plus 6 plus 5 is 17. The best way is S, C, F, K, G, which costs 12. C was in the queue the whole time, waiting with h 8.",
        "A navigation app that always takes the road pointing most directly to the destination can end up on a slow mountain road, or in a dead-end street.",
        "A tourist who always walks in the direction of the temple tower above the roofs. Usually this works. Sometimes the street ends at a river, and the tourist has to try another street.",
        "Is this h admissible? The cheapest real costs to G are: S 12, A 14, B 11, C 9, D 17, E 11, F 7, J 5, K 4.",
        "Yes. Every h is smaller than or equal to the real cost, and it is even consistent. So greedy can fail with a good estimate. Only A* turns admissible into optimal.",
        "Greedy gets stuck in a dead end. It does not: the other nodes are still in the queue, and it continues with the next smallest h. It is complete on a finite graph when it does not visit a place twice.",
        "Let's see the same idea on the map of Nepal.",
        moves=["Before each Next step, ask: which node has the smallest h now?",
               "At visit 3 (D), stop. Ask: where does greedy go now? Answer: E, the next in the queue.",
               "At visit 4 (E), point at B: already in the queue, skipped.",
               "Run greedy to the goal: 6 visits, cost 17. Then switch to Lowest cost first and run it: 10 visits, cost 12. Both results stand side by side in the score box."],
    ))


def astar_slide():
    order = ["S", "A", "B", "C", "G"]
    kinds = {k: "visited" for k in order}
    kinds.update({"G": "goal", "D": "frontier"})
    fig = _svg(960, 330, "The same graph. A* visits S, A, B, C and G and finds the way S, A, B, C, G with cost 8. D waits in the queue with f = 9 and is never expanded.",
               _graph(kinds, {k: i + 1 for i, k in enumerate(order)}, ["S", "A", "B", "C", "G"])
               + _t(870, 252, "cost 8", "h", f"fill:{GREEN};"))
    steps = [
        "Put the start into a priority queue with g = 0 and <strong>f = g + h</strong>.",
        "If the queue is empty, return <em>failure</em>.",
        "Remove the node with the <strong>smallest f</strong>.",
        "If it is the goal, return the path and stop.",
        "Mark it as explored. For every child: g(child) = g(node) + step cost, f(child) = g(child) + h(child). Add the child if it is new. If it is in the queue with a <strong>larger f</strong>, replace it.",
        "Go to step 2.",
    ]
    rows = [["S: 0 + 7 = 7", "A 1 + 6 = 7, B 4 + 4 = 8"], ["A: 7", "B 3 + 4 = 7 <em>(was 8)</em>, C 6 + 2 = 8, D 4 + 5 = 9"],
            ["B: 7", "C 5 + 2 = 7 <em>(was 8)</em>, D 9"], ["C: 7", "G 8 + 0 = 8, D 9"],
            ["<strong>G: 8</strong>", "goal: <strong>S → A → B → C → G = 8</strong>"]]
    body = _body(
        "<strong>A*</strong> sorts the queue by <strong>f = g + h</strong>: the cost behind plus the guess ahead. Same graph, same estimates. Press <strong>▶ Play</strong> (or <strong>Next step</strong> to go one step at a time), then switch to lowest cost first or greedy and compare.",
        _stepper("astar", fig), steps, ["Visit (f)", "Priority queue after it (f = g + h)"], rows,
        '<div class="c2-callout tip"><strong>Optimal and with fewer visits.</strong> A* finds the cost 8 like lowest cost first, but with 5 visits instead of 6. D waits with f = 9 &gt; 8 and is never expanded.</div>')
    return ("§3.2.2.3 A* • Algorithm and diagram", body, note(
        "Now A* on the same graph. Each node gets two numbers, g and h, and the queue is sorted by their sum.\n\nS has f 7. Its children: A with 1 plus 6, which is 7, and B with 4 plus 4, which is 8. A is first. Through A we find B for 3, so its f falls to 7. C gets 8 and D gets 4 plus 5, which is 9. B is next, and through B, C falls to 7. C is next, and it gives G with 8 plus 0. Now G has 8 and D has 9. G leaves the queue with cost 8, and we are finished.\n\nCompare the three searches on this graph. Lowest cost first: cost 8, six visits. Greedy: cost 9, four visits. A*: cost 8, five visits. A* has the guarantee of the first and part of the speed of the second.\n\nD was never expanded. Its f is 9, and A* knows that every way through D costs at least 9. Because h is admissible, this knowledge is reliable.",
        "Robots in warehouses and characters in computer games plan their way with A* many times in a second.",
        "Planning a trip with a budget: you count the money already spent and a careful estimate of what is still to come.",
        "Suppose h(D) were 1 instead of 5. Would A* still return cost 8?",
        "Yes. D gets f = 5, it is expanded early and gives G with 13. But G with 8 is found later and replaces it. Only one visit more. h(D) = 1 is still admissible.",
        "A* stops as soon as the goal is in the queue. It stops when the goal leaves the queue. Here G was in the queue with 8 while D still had 9, and only then it was safe to stop.",
        "Now all four searches on one campus with water.",
        moves=["Press ▶ Play and let it run; press ❚❚ Pause at visit 2 (A). The green tag at B shows f 8 → 7. Ask why B is replaced.",
               "Pause again when G enters the queue with f 8 while D waits with 9. Ask: are we finished? No, G must come out first.",
               "At the end, switch to Lowest cost first and to Greedy and run both. The score box shows cost 8 / 6 visits, cost 9 / 4 visits and cost 8 / 5 visits side by side."],
    ))


# ---------------------------------------------------------------- local
LAND = [2, 4, 6, 8, 5, 3, 6, 9, 12, 10, 7]


def _bars(highlight):
    out = ['<line x1="40" y1="300" x2="940" y2="300" stroke="#21374e" stroke-width="2"/>']
    for i, v in enumerate(LAND):
        x = 60 + i * 80
        fill = highlight.get(i, "#c9dccf")
        out.append(f'<rect x="{x}" y="{300 - v * 18}" width="56" height="{v * 18}" rx="6" fill="{fill}"/>')
        out.append(_t(x + 28, 300 - v * 18 + 24, str(v), "h", "fill:#16351f;" if fill == "#c9dccf" else "fill:#fff;"))
        out.append(_t(x + 28, 322, f"x{i}", "s"))
    out.append(_t(40, 30, "value of the state", "s l"))
    return "".join(out)


def _arc(i, j, colour, dash="", label="", lift=30, cross=False):
    x1, x2 = 88 + i * 80, 88 + j * 80
    y1, y2 = 300 - LAND[i] * 18 - 8, 300 - LAND[j] * 18 - 8
    top = min(y1, y2) - lift
    d = f' stroke-dasharray="{dash}"' if dash else ""
    out = [f'<path d="M{x1} {y1}Q{(x1 + x2) / 2:g} {top} {x2} {y2}" fill="none" stroke="{colour}" stroke-width="4"{d}/>',
           f'<circle cx="{x2}" cy="{y2}" r="5" fill="{colour}"/>']
    if cross:
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2 - lift / 2
        out.append(f'<path d="M{cx - 9:g} {cy - 9:g}l18 18M{cx + 9:g} {cy - 9:g}l-18 18" stroke="{colour}" stroke-width="4"/>')
    if label:
        out.append(_t((x1 + x2) / 2, top - 6, label, "s", f"fill:{colour};font-weight:700;"))
    return "".join(out)


def hill_slide():
    hi = {1: "#e9a28d", 2: "#e9a28d", 3: RED, 6: "#7fc3bf", 7: "#7fc3bf", 8: "#0b858c"}
    arcs = (_arc(1, 2, RED) + _arc(2, 3, RED)
            + _arc(6, 7, "#0b858c") + _arc(7, 8, "#0b858c")
            + _t(88 + 80, 344, "start", "s", f"fill:{RED};font-weight:700;")
            + _t(328, 100, "stop: local maximum", "h", f"fill:{RED};")
            + _t(568, 344, "restart", "s", "fill:#0b858c;font-weight:700;")
            + _t(728, 50, "stop: global maximum", "h", "fill:#0b858c;"))
    fig = _svg(960, 352, "Eleven states with values 2, 4, 6, 8, 5, 3, 6, 9, 12, 10 and 7. Run 1 starts at x1 and stops at x3 with value 8. A restart at x6 climbs to x8 with value 12.",
               _bars(hi) + arcs)
    steps = [
        "Set current = a start state (often a random one).",
        "Look at <strong>all neighbours</strong> of current and take the best one, <em>next</em>.",
        "If value(next) ≤ value(current), return current and stop: no neighbour is better.",
        "Otherwise set current = next and go to step 2.",
    ]
    code = ("current = start\n"
            "while True:\n"
            "    best = best_neighbour(current)\n"
            "    if value(best) <b><=</b> value(current):\n"
            "        return current   <b># a peak</b>\n"
            "    current = best")
    rows = [["1", "x1 (4)", "x0 2, x2 6", "go to x2"], ["1", "x2 (6)", "x1 4, x3 8", "go to x3"],
            ["1", "x3 (8)", "x2 6, x4 5", "<strong>stop at 8</strong>, a local maximum"],
            ["2", "x6 (6)", "x5 3, x7 9", "go to x7"], ["2", "x7 (9)", "x6 6, x8 12", "go to x8"],
            ["2", "x8 (12)", "x7 9, x9 10", "<strong>stop at 12</strong>, the global maximum"]]
    body = _body(
        "<strong>Steepest-ascent hill climbing</strong> on eleven states in a row. Each state has two neighbours, one on the left and one on the right.",
        fig, steps, ["Run", "Current", "Neighbours", "Decision"], rows,
        '<div class="c2-callout tip"><strong>Random restart</strong> is just a loop around this algorithm: climb, remember the best peak, start again somewhere else.</div>',
        code=code)
    return ("§3.3.1 Hill climbing • Algorithm and diagram", body, note(
        "Here is hill climbing as an algorithm. It is very short. Look at all neighbours, take the best one. If it is not better than where you are, stop.\n\nOur landscape has eleven states in a row. Each bar is the value of one state. Run 1 starts at x1 with the value 4. The neighbours have 2 and 6, so we go to x2. Then 8 at x3. Now the neighbours have 6 and 5. Both are lower, so we stop. The algorithm reports 8, and it does not know that 12 exists.\n\nRun 2 starts at x6. It goes up to 9 and then to 12, and stops there. This is the global maximum.\n\nPlease notice the condition: smaller or equal. On a plateau, where the neighbour has the same value, the algorithm also stops. If we allow sideways steps, we must also limit their number, or it walks around forever.",
        "Mobile network operators tune the angles of their antennas by small changes. Each change is kept only if the measured signal gets better.",
        "You tune an old radio. You turn the knob a little as long as the sound gets clearer, and you stop when it gets worse.",
        "From which start states does hill climbing reach the 12 here?",
        "From x5, x6, x7, x8, x9 and x10. At x5 (value 3) both neighbours are better, and the better one is x6 with 6. From x0 to x4 it ends at 8.",
        "Hill climbing finds the best state if you are patient. It stops at the first peak, and more time does not help. Only a new start helps.",
        "How often does this happen in a real problem? Let's test it with eight queens.",
    ))


def anneal_slide():
    hi = {3: "#c9a089", 4: "#e9a28d", 5: "#e9a28d", 6: "#7fc3bf", 7: "#7fc3bf", 8: "#0b858c"}
    arcs = (_arc(3, 4, RED, "7 6", "P 0.74 ✓", 26) + _arc(4, 5, RED, "7 6", "P 0.78 ✓", 26)
            + _arc(5, 6, GREEN, "", "", 26) + _arc(6, 7, GREEN, "", "", 26) + _arc(7, 8, GREEN, "", "", 26)
            + _arc(8, 9, "#7a8896", "4 5", "P 0.54 ✗", 26, cross=True)
            + _t(328, 344, "start", "s", f"fill:{RED};font-weight:700;")
            + _t(448, 344, "worse steps accepted", "s", f"fill:{RED};font-weight:700;"))
    fig = _svg(960, 352, "The same eleven states. Annealing starts at the local maximum x3, accepts two worse steps down to x5, climbs to x8 with value 12 and rejects a worse step to x9.",
               _bars(hi) + arcs + _t(40, 54, "T falls as the trekker gets tired: 10 → 8 → 6.4 → …", "s l"))
    steps = [
        "Set current = start and T = a high start temperature.",
        "If T is very small, return current and stop.",
        "Choose a <strong>random neighbour</strong>, <em>next</em>.",
        "Compute ΔE = value(next) − value(current).",
        "If ΔE &gt; 0, set current = next. Otherwise set current = next only <strong>with probability e<sup>ΔE / T</sup></strong>.",
        "Lower the temperature, for example T = 0.8 · T, and go to step 2.",
    ]
    rows = [["10", "x3 → x4", "−3", "0.74", "0.42", "accept"], ["8", "x4 → x5", "−2", "0.78", "0.65", "accept"],
            ["6.4", "x5 → x6", "+3", "1", "", "accept"], ["5.1", "x6 → x7", "+3", "1", "", "accept"],
            ["4.1", "x7 → x8", "+3", "1", "", "accept"], ["3.3", "x8 → x9", "−2", "0.54", "0.93", "<strong>reject</strong>"],
            ["2.6", "x8 → x7", "−3", "0.32", "0.88", "<strong>reject</strong>"]]
    body = _body(
        "<strong>Simulated annealing</strong> on the same eleven states. Read the bars as <strong>hilltops on a foggy ridge</strong> (height in hundreds of metres). The trekker starts on the small hill x3 (800 m), where hill climbing stopped. r is the random number between 0 and 1: a worse (downhill) step is taken if r &lt; P.",
        fig, steps, ["T", "Move", "ΔE", "P", "r", "Decision"], rows,
        '<div class="c2-callout"><strong>Fresh in the morning, the trekker walks down into the valley. Tired in the evening, they stay on the highest top (1200 m).</strong> At T = 10 a step down by 3 has a chance of 74%. At T = 2.6 the same step has only 32%, and it gets smaller every round.</div>')
    return ("§3.3.2 Simulated annealing • Algorithm and diagram", body, note(
        "Here is annealing as steps. Compared with hill climbing there are three differences. The neighbour is random. A worse neighbour is sometimes accepted. And there is a temperature that falls in every round.\n\nWe start where hill climbing was stuck, at 8 on x3. The temperature is 10. The random neighbour is x4 with 5, so delta E is minus 3. The chance is e to the minus 0.3, which is 0.74. Our random number is 0.42, smaller than 0.74, so we accept the worse step. Then x5, also worse, and it is accepted again with 0.78.\n\nNow we are in the valley. The next steps go up: 6, 9, 12. Better steps are always accepted.\n\nAt x8 the temperature is only 3.3. The step to x9 has a chance of 0.54, and the random number is 0.93, so it is rejected. One round later the chance is only 0.32. The search stays on 12.\n\nIn a real run the neighbours and the random numbers come from a random generator. We fixed them here so that we can calculate by hand.",
        "Engineers used annealing to place the parts of computer chips so that the wires are short, and it is still used for such layout problems.",
        "Shaking a jar of rice and lentils: strong shaking first mixes everything, gentle shaking at the end lets everything settle into a good place.",
        "What happens if the temperature is always 0.1?",
        "A worse step has almost no chance, so the search behaves like hill climbing with random neighbours. It stays at x3.",
        "Annealing always accepts worse steps. Only with a probability, and the probability falls with the temperature and with the size of the step.",
        "Let's look at the climber again. Now it has a temperature.",
        moves=["Give each student a number between 0 and 1 from a list, and let the class decide row by row whether the step is accepted."],
    ))


def _string(x, y, text, colours, size=21):
    """A monospace string; colours is one colour per character."""
    spans = "".join(f'<tspan style="fill:{c}">{ch}</tspan>' for ch, c in zip(text, colours))
    return f'<text x="{x}" y="{y}" style="font:800 {size}px ui-monospace,Consolas,monospace;letter-spacing:2px;text-anchor:start">{spans}</text>'


def genetic_slide():
    cols = [(30, "Population", "fitness · chance"), (270, "Selection", "pairs, cut |"),
            (510, "Crossover", "children"), (750, "Mutation", "fitness")]
    out = []
    for x, title, sub in cols:
        out.append(_t(x + 95, 28, title, "h"))
        out.append(_t(x + 95, 48, sub, "s"))
    for i in range(3):
        x = cols[i][0] + 204
        out.append(f'<path d="M{x} 190h22m0 0l-9-8m9 8l-9 8" stroke="#21374e" stroke-width="3" fill="none"/>')
    pop = [("24748552", 24, 31), ("32752411", 23, 29), ("24415124", 20, 26), ("32543213", 11, 14)]
    sel = [("32752411", 3, BLUE), ("24748552", 3, ORANGE), ("32752411", 5, BLUE), ("24415124", 5, ORANGE)]
    kids = [("32748552", 3, BLUE, ORANGE), ("24752411", 3, ORANGE, BLUE), ("32752124", 5, BLUE, ORANGE), ("24415411", 5, ORANGE, BLUE)]
    mut = [("32748152", 5, 24), ("24752411", None, 22), ("32252124", 2, 18), ("24415417", 7, 22)]
    for r in range(4):
        y = 70 + r * 62
        for x, _, _ in cols:
            out.append(f'<rect x="{x}" y="{y}" width="190" height="48" rx="9" fill="#fff" stroke="#c5d4e0" stroke-width="2"/>')
        s, f, p = pop[r]
        out.append(_string(42, y + 32, s, [INK] * 8, 19))
        out.append(_t(186, y + 31, f"{f} · {p}%", "s", "font-weight:700;"))
        s, cut, col = sel[r]
        out.append(_string(292, y + 32, s[:cut] + "|" + s[cut:], [col] * cut + [RED] + [col] * (8 - cut), 19))
        s, cut, c1, c2 = kids[r]
        out.append(_string(540, y + 32, s, [c1] * cut + [c2] * (8 - cut), 19))
        s, at, f = mut[r]
        colours = [INK] * 8
        if at is not None:
            colours[at] = RED
        out.append(_string(762, y + 32, s, colours, 19))
        out.append(_t(912, y + 31, str(f), "s", "font-weight:700;"))
    out.append('<path d="M462 74h6v104h-6M462 198h6v104h-6" stroke="#9fb3c4" stroke-width="3" fill="none"/>')
    out.append(_t(480, 340, "8 queens: digit i = row of the queen in column i. Fitness = pairs of queens that do not attack each other (best 28).", "s"))
    fig = _svg(960, 352, "Four columns. Population with fitness 24, 23, 20 and 11. Selection of two pairs with a cut. Crossover gives four children. Mutation changes one digit in three of them.", "".join(out))
    steps = [
        "Create a <strong>population</strong> of k random states, each written as a string.",
        "Compute the <strong>fitness</strong> of every state.",
        "<strong>Select</strong> two parents. The chance of a state is its fitness ÷ the sum of all fitness values.",
        "<strong>Crossover:</strong> choose a random cut point and swap the tails. This gives two children.",
        "<strong>Mutation:</strong> with a small probability, change one random digit of each child.",
        "Repeat steps 3–5 until there are k children. They are the new population.",
        "If a state is good enough or the time is over, return the best state. Otherwise go to step 2.",
    ]
    rows = [["24748552", "24", "24 ÷ 78 = 31%"], ["32752411", "23", "29%"], ["24415124", "20", "26%"], ["32543213", "11", "14%"],
            ["<em>after one generation</em>", "24, 22, 18, 22", "best is still 24"]]
    body = _body(
        "One generation of a <strong>genetic algorithm</strong> for eight queens, in the four stages. Blue and orange show which parent each digit comes from.",
        fig, steps, ["State", "Fitness", "Chance to be selected"], rows,
        '<div class="c2-callout warn"><strong>Not every child is better.</strong> 32752124 had fitness 21, and the mutation made it 18. Selection in the next generation will make such children rare parents.</div>')
    return ("§3.3.3 Genetic algorithm • Algorithm and diagram", body, note(
        "Here is one full generation. Read the picture from left to right.\n\nThe population has four boards. Each digit is the row of the queen in one column. The fitness counts the pairs of queens that do not attack each other, 28 at most. The sum of all four is 78, so the first board is selected with 24 divided by 78, about 31 percent. The weakest board has only 14 percent, and in our run it was not selected at all.\n\nThe second board was selected twice. Each pair gets a random cut point, after the third digit for the first pair and after the fifth digit for the second pair. The children take the head of one parent and the tail of the other. You see it in the colours.\n\nThen mutation. In three children one digit changes, the red one. The first child gets better, from 23 to 24. The third one gets worse, from 21 to 18. Mutation is random. Selection in the next round decides what survives.\n\nThis is the algorithm on the left: fitness, selection, crossover, mutation, and again.",
        "Genetic algorithms are used to plan school and university timetables and to design parts, such as the NASA antenna of 2006.",
        "Two good cooks write one recipe: the starter from one and the main course from the other. Sometimes somebody adds a new spice.",
        "Why does the weakest board still get a chance of 14 percent?",
        "So that the population stays different. A weak board can contain a useful piece, for example a good left half.",
        "The best state always survives into the next generation. In the simple algorithm it does not. Many programs therefore copy the best states unchanged, which is called elitism.",
        "Let's watch many generations.",
        moves=["Write the four strings on the board, let students cut them with a pen line at the given places and write the children."],
    ))


# ---------------------------------------------------------------- games
GAME_LEAVES = [[3, 12, 8], [2, 4, 6], [14, 5, 2]]


def _tri(x, y, up, value, colour, size=34, faded=False):
    if up:
        pts = f"{x},{y - size} {x - size * 1.1},{y + size * 0.7} {x + size * 1.1},{y + size * 0.7}"
        ty = y + 12
    else:
        pts = f"{x - size * 1.1},{y - size * 0.7} {x + size * 1.1},{y - size * 0.7} {x},{y + size}"
        ty = y + 2
    fill = "#eef2f5" if faded else colour + "22"
    return (f'<polygon points="{pts}" fill="{fill}" stroke="{colour}" stroke-width="3" stroke-linejoin="round"/>'
            + _t(x, ty, value, "h", f"font-size:21px;fill:{colour};"))


def _game_tree(values, pruned=(), best=0, labels=None, badges=None):
    root = (480, 62)
    mins = [(180, 200), (480, 200), (780, 200)]
    out = []
    for i, (mx, my) in enumerate(mins):
        on = i == best
        out.append(_edge((root[0], root[1] + 24), (mx, my - 24), BLUE if on else "#9fb3c4", 6 if on else 3))
        out.append(_t((root[0] + mx) / 2 + (-22 if i == 0 else 22 if i == 2 else 18), (root[1] + my) / 2, "ABC"[i], "h"))
        for j, leaf in enumerate(GAME_LEAVES[i]):
            lx, ly = mx + (j - 1) * 84, 320
            cut = (i, j) in pruned
            low = j == GAME_LEAVES[i].index(min(GAME_LEAVES[i]))
            col = "#c5d0da" if cut else (ORANGE if low else "#9fb3c4")
            out.append(_edge((mx, my + 34), (lx, ly - 22), col, 5 if (low and not cut) else 3, "5 5" if cut else ""))
            out.append(f'<rect x="{lx - 24}" y="{ly - 22}" width="48" height="44" rx="6" fill="{"#f2f5f7" if cut else "#fff"}" stroke="{"#c5d0da" if cut else INK}" stroke-width="2.5"/>')
            out.append(_t(lx, ly + 7, str(leaf), "h", "fill:#a7b3bf;" if cut else ""))
            if cut:
                out.append(f'<path d="M{lx - 18} {ly - 16}l36 32M{lx + 18} {ly - 16}l-36 32" stroke="{RED}" stroke-width="3"/>')
            if badges and (i, j) in badges:
                out.append(_badge(lx + 24, ly - 22, badges[(i, j)], 10))
        out.append(_tri(mx, my, False, values[i + 1], ORANGE))
        if labels:
            out.append(_t(mx, 374, labels[i], "s", f"fill:{ORANGE};font-weight:700;"))
    out.append(_tri(root[0], root[1], True, values[0], BLUE))
    out.append(_t(6, 68, "MAX", "h l", f"fill:{BLUE};"))
    out.append(_t(6, 206, "MIN", "h l", f"fill:{ORANGE};"))
    out.append(_t(6, 326, "end", "h l"))
    return "".join(out)


def alphabeta_slide():
    pruned = {(1, 1), (1, 2)}
    badges = {(0, 0): 1, (0, 1): 2, (0, 2): 3, (1, 0): 4, (2, 0): 5, (2, 1): 6, (2, 2): 7}
    labels = ["β: +∞ → 3", "α 3 ≥ β 2: cut!", "β: 14 → 5 → 2"]
    inner = (_game_tree([3, 3, "≤2", 2], pruned=pruned, labels=labels, badges=badges)
             + _t(640, 40, "α = 3 after A, value 3 → play A", "h l", f"fill:{BLUE};")
             + _t(480, 404, "The numbers on the leaves show the order of the visits: 7 of 9 leaves.", "s"))
    fig = _svg(960, 414, "The same game tree. Alpha-beta looks at 7 of the 9 leaves. Under B, after the leaf 2, the leaves 4 and 6 are cut. The root value is still 3.", inner)
    steps = [
        "Call value(root, α = −∞, β = +∞).",
        "At a terminal state return its utility.",
        "At a <strong>MAX</strong> node: v = −∞. For each child: v = max(v, value(child, α, β)), then α = max(α, v). If <strong>α ≥ β</strong>, stop: skip the other children. Return v.",
        "At a <strong>MIN</strong> node: v = +∞. For each child: v = min(v, value(child, α, β)), then β = min(β, v). If <strong>α ≥ β</strong>, stop. Return v.",
        "At the root: play the action with the largest value. It is the same as with minimax.",
    ]
    rows = [["A", "−∞, +∞", "3, 12, 8; β = 3", "3, so root α = 3"], ["B", "3, +∞", "2; β = 2 ≤ α", "<strong>≤ 2, cut 4, 6</strong>"],
            ["C", "3, +∞", "14, 5, 2; β = 2", "2"], ["root", "", "max(3, ≤ 2, 2)", "<strong>3</strong>, move A"]]
    body = _body(
        "<strong>Alpha–beta</strong> on the same tree. The answer is the same as with minimax, but two leaves are never looked at.",
        fig, steps, ["Node", "α, β at start", "Leaves seen", "Value"], rows,
        '<div class="c2-callout tip"><strong>Why may B stop after the 2?</strong> MAX already has 3 from A. B is worth at most 2, whatever the other leaves are. So the 4 and the 6 can not change the decision.</div>')
    return ("§3.4.2 Alpha–beta • Algorithm and diagram", body, note(
        "This is the cut that we just saw in the simulation, now written as an exam answer. The small red numbers show the order in which the leaves are looked at.\n\nWe start with alpha minus infinity and beta plus infinity. Under A, MIN sees 3, so beta becomes 3. Then 12 and 8 change nothing. A is worth 3, and back at the root alpha becomes 3. MAX has 3 for sure.\n\nNow B. It starts with alpha 3. The first leaf is 2, so beta becomes 2. Now alpha 3 is greater than or equal to beta 2, and we cut. Why is this safe? B can only become smaller than 2, because MIN chooses. And MAX has 3 already. So 4 and 6 do not matter. We write the value of B as at most 2.\n\nUnder C, beta falls from 14 to 5 to 2. Here the cut comes only after the last leaf, so nothing is saved. If the 2 had been the first leaf of C, we would have saved two more leaves. This is why the order of the moves is so important.\n\nResult: value 3, move A, the same as minimax, with 7 of 9 leaves.",
        "Chess programs such as Stockfish use alpha–beta with a very good move order, so they can look much deeper in the same time.",
        "You compare two flats. The first one costs 20,000 a month. The second costs 25,000 for the rent alone. You do not need to ask about its electricity bill.",
        "Why is the value of B written as “≤ 2” and not simply as 2?",
        "Because the leaves 4 and 6 were never looked at. We only know that MIN can get 2 or less there. For the decision at the root this is enough.",
        "Alpha–beta can give a different move than minimax. The value at the root is always the same. Only the work is smaller.",
        "Even half of the exponent is too much for a whole chess game. What do we do?",
        moves=["Cover the leaves of B with a sheet of paper, show only the first one, and ask: do we need to see the others?"],
    ))


SLIDES = {
    "bfs": bfs_slide, "dfs": dfs_slide, "ids": lambda: (*ids_slide(), "k3-ids"), "ucs": lambda: (*ucs_slide(), "k3-ucs"), "greedy": lambda: (*greedy_slide(), "k3-greedy"),
    "astar": lambda: (*astar_slide(), "k3-astar"), "hill": hill_slide, "anneal": anneal_slide, "genetic": genetic_slide,
    "alphabeta": alphabeta_slide,   # "minimax" is in chapter3_games.py (step-through on a deeper tree)
}

"""Chapter 3: step-by-step walkthroughs for every classwork (played by chapter3/js/47_cwstep.js).

Each walkthrough is a list of frames. A frame redraws the figure of the classwork in one state, says in one or two
sentences what happened, and tells how many rows of each solution table are visible. The tables are the solution
tables of chapter3_classwork.py, so the walkthrough and the lecturer notes can never disagree. The searches are run
again here, and every run is checked against those tables (assert), so a changed graph fails the build.
"""

import heapq
import json
import math
from html import escape

from chapter3_algorithms import BLUE, GREEN, INK, ORANGE, RED, _badge, _edge, _node, _svg, _t
from chapter3_classwork import (CW_GEDGES, CW_GPOS, CW_GRID, CW_H, CW_HSIDE, CW_LAND, CW_LEAVES, CW_POS, CW_TREE)

PINK = "#d6336c"
GOLD = "#c98a06"


# ---------------------------------------------------------------- helpers
def _ring(x, y, r=31, colour=RED):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{colour}" stroke-width="5" class="pq-pulse"/>'


def _pill(x, y, text, fill, stroke, colour, w=None, size=15):
    w = w or (len(text) * size * 0.58 + 18)
    return (f'<rect x="{x - w / 2:g}" y="{y - 14:g}" width="{w:g}" height="27" rx="13" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            + _t(x, y + 5, escape(text), "", f"font-weight:800;font-size:{size}px;fill:{colour};"))


def frame(svg, say, reveal, hl=None):
    return {"svg": svg, "say": say, "reveal": reveal, "hl": hl}


def walk(sol, frames):
    """The data for the player: the solution tables (escaped) and the frames."""
    tables = [{"head": [escape(h) for h in b[1]], "rows": [[escape(str(c)) for c in r] for r in b[2]]} for b in sol if b[0] == "table"]
    summary = " ".join(f"<p>{escape(b[1])}</p>" for b in sol if b[0] == "p")
    full = [len(t["rows"]) for t in tables]
    first = frame(None, "The problem as the students see it. Let them work first. Then press <b>Next</b> to reveal one step at a time.", [0] * len(tables))
    last = frame(frames[-1]["svg"] if frames else None, "<b>Summary.</b> " + summary, full)
    return {"tables": tables, "frames": [first, *frames, last]}


def player(key, data):
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return (f'<div class="demo c2-sim k3-cwsim" data-demo="k3-cw-{key}"><script type="application/json" data-cw>{payload}</script>'
            '<p class="c2-small">The step-by-step walkthrough needs JavaScript. The full solution is in the lecturer notes.</p></div>')


def rows_of(sol, i=0):
    return [b[2] for b in sol if b[0] == "table"][i]


# ---------------------------------------------------------------- the tree: BFS, DFS, IDS
TREE_DEPTH = {"A": 0}
for _a, _kids in CW_TREE.items():
    for _b in _kids:
        TREE_DEPTH[_b] = TREE_DEPTH[_a] + 1
TREE_PARENT = {b: a for a, kids in CW_TREE.items() for b in kids}


def tree_svg(visited=(), frontier=(), cur=None, goal_found=False, limit=None, colour=BLUE, note=""):
    order = list(visited)
    path = set()
    if goal_found:
        n = "K"
        while n in TREE_PARENT:
            path.add((TREE_PARENT[n], n))
            n = TREE_PARENT[n]
    out = []
    if limit is not None:
        ly = 40 + 78 * limit + 39
        out.append(f'<rect x="0" y="{ly}" width="960" height="{326 - ly}" fill="#fbe7ee" opacity=".5"/>')
        out.append(f'<line x1="10" y1="{ly}" x2="950" y2="{ly}" stroke="{PINK}" stroke-width="3" stroke-dasharray="10 7"/>')
        out.append(_t(16, ly - 8, f"limit {limit}", "h l", f"fill:{PINK};font-size:16px;"))
    for a, kids in CW_TREE.items():
        for b in kids:
            on = (a, b) in path
            below = limit is not None and TREE_DEPTH[b] > limit
            out.append(_edge(CW_POS[a], CW_POS[b], GREEN if on else ("#dfe5eb" if below else "#9fb3c4"), 7 if on else 3, "5 6" if below else ""))
    for k, (x, y) in CW_POS.items():
        if k == cur:
            out.append(_ring(x, y, 29, colour))
        kind = "plain"
        if limit is not None and TREE_DEPTH[k] > limit:
            kind = "skip"
        if k in frontier:
            kind = "frontier"
        if k in order:
            kind = "visited"
        if k == "K" and (goal_found or kind == "plain"):
            kind = "goal" if goal_found or kind == "plain" else kind
        out.append(_node(x, y, k, kind, 21, 17))
        if k in order:
            out.append(_badge(x + 20, y - 19, str(order.index(k) + 1), 10, colour))
    out.append(_t(330, 316, "goal", "h", f"fill:{GREEN};font-size:15px;"))
    if note:
        out.append(_t(950, 24, note, "h", f"fill:{colour};font-size:16px;text-anchor:end;"))
    return _svg(960, 326, "The tree of the classwork in the current step.", "".join(out))


def bfs_walk(sol):
    rows = rows_of(sol)
    queue, visited, frames = ["A"], [], []
    while queue:
        n = queue.pop(0)
        visited.append(n)
        i = len(visited)
        if n == "K":
            assert rows[i - 1][1] == n and rows[i - 1][2] == "goal"
            frames.append(frame(tree_svg(visited, queue, n, True), f"Take <b>K</b> from the <b>front</b> of the queue. It is the goal: stop. Path A → B → F → K. L and M are still waiting in the queue.", [i], [0, i - 1]))
            break
        kids = CW_TREE[n]
        queue += kids
        assert rows[i - 1][1] == n and rows[i - 1][2] == " ".join(queue), (n, queue)
        add = f"Add its children <b>{', '.join(kids)}</b> at the <b>back</b>." if kids else "It has no children."
        extra = " K is now in the queue, but we test the goal only when a node <b>leaves</b> the queue." if "K" in kids else ""
        frames.append(frame(tree_svg(visited, queue, n), f"Step {i}: take <b>{n}</b> from the <b>front</b> of the queue (it waited longest). {add}{extra}", [i], [0, i - 1]))
    return frames


def dfs_walk(sol):
    rows = rows_of(sol)
    stack, visited, frames = ["A"], [], []
    while stack:
        n = stack.pop(0)
        visited.append(n)
        i = len(visited)
        if n == "K":
            assert rows[i - 1][1] == n
            frames.append(frame(tree_svg(visited, stack, n, True, colour="#8e5bd8"), "Pop <b>K</b> from the top of the stack: the goal. Path A → B → F → K, after only 6 visits, because K is on the left.", [i], [0, i - 1]))
            break
        kids = CW_TREE[n]
        stack = kids + stack
        assert rows[i - 1][1] == n and rows[i - 1][2] == " ".join(stack), (n, stack)
        add = f"Push its children so that the left one, <b>{kids[0]}</b>, is on top." if kids else "It has no children, so the search <b>backs up</b> to the next node on the stack."
        frames.append(frame(tree_svg(visited, stack, n, colour="#8e5bd8"), f"Step {i}: pop <b>{n}</b> from the <b>top</b> of the stack (the newest). {add}", [i], [0, i - 1]))
    return frames


def ids_walk(sol):
    rows = rows_of(sol)
    frames = []
    for limit in range(6):
        order, stack, cut = [], [("A", 0)], False
        frames.append(frame(tree_svg([], ["A"], None, limit=limit, colour=PINK, note=f"round {limit + 1}"),
                            f"<b>Round {limit + 1}, limit {limit}.</b> " + ("Start at A. The search may not go below the pink line." if limit == 0 else "Forget everything and <b>start again at A</b>. The line moved one level down."),
                            [limit], [0, limit - 1] if limit else None))
        while stack:
            n, d = stack.pop()
            order.append(n)
            if n == "K":
                assert rows[limit][1] == " ".join(order)
                frames.append(frame(tree_svg(order, [s for s, _ in stack], n, True, limit, PINK, f"round {limit + 1}"),
                                    f"Visit <b>K</b>: the goal. Stop. All rounds: 1 + 4 + 9 + 6 = <b>20 visits</b>. A was visited 4 times, once per round.", [limit + 1], [0, limit]))
                return frames
            kids = CW_TREE[n]
            if kids and d >= limit:
                cut = True
                say = f"Visit <b>{n}</b> at depth {d} = limit: <b>cutoff</b>. Its children stay below the line."
            elif kids:
                stack += [(k, d + 1) for k in reversed(kids)]
                say = f"Visit <b>{n}</b> at depth {d}. Push its children {', '.join(kids)}."
            else:
                say = f"Visit <b>{n}</b>: a leaf, no children."
            frames.append(frame(tree_svg(order, [s for s, _ in stack], n, False, limit, PINK, f"round {limit + 1}"),
                                f"Round {limit + 1}: {say} Visits in this round: {' '.join(order)}.", [limit], None))
        assert rows[limit][1] == " ".join(order) and cut
        frames.append(frame(frames[-1]["svg"], f"Round {limit + 1} is over with a <b>cutoff</b>: the limit stopped us, so try limit {limit + 1}.", [limit + 1], [0, limit]))
    return frames


# ---------------------------------------------------------------- the weighted graph: UCS, greedy, A*
VAL_SIDE = {"S": (0, -46), "A": (54, 38), "B": (54, -38), "C": (-54, 38), "D": (-54, -38), "E": (-30, -84), "G": (0, -46)}
ADJ = {}
for _a, _b, _c in CW_GEDGES:
    ADJ.setdefault(_a, []).append((_b, _c))
    ADJ.setdefault(_b, []).append((_a, _c))


def graph_svg(show_h, visited, frontier, cur, vals, path=(), colour=GOLD, greedy=False):
    on = {frozenset(p) for p in zip(path, path[1:])}
    out = []
    for a, b, c in CW_GEDGES:
        pa, pb = CW_GPOS[a], CW_GPOS[b]
        hit = frozenset((a, b)) in on
        out.append(_edge(pa, pb, colour if hit else ("#c9d5df" if greedy else "#9fb3c4"), 8 if hit else 3))
        mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
        out.append(f'<rect x="{mx - 15:g}" y="{my - 14:g}" width="30" height="26" rx="6" fill="#fff" stroke="#c5d4e0"/>')
        out.append(_t(mx, my + 5, str(c), "", "font-weight:800;" + ("fill:#8a9bab;" if greedy else "")))
    for k, (x, y) in CW_GPOS.items():
        if k == cur:
            out.append(_ring(x, y, 32, colour))
        kind = "visited" if k in visited else "frontier" if k in frontier else "plain"
        if k == "G" and (kind == "plain" or (path and path[-1] == "G")):
            kind = "goal"
        out.append(_node(x, y, k, kind, 24, 19))
        if show_h:
            hx, hy = x + CW_HSIDE[k][0], y + CW_HSIDE[k][1]
            out.append(f'<rect x="{hx - 28:g}" y="{hy - 14:g}" width="56" height="24" rx="12" fill="#fdf1e6" stroke="#e7b48c"/>')
            out.append(_t(hx, hy + 4, f"h = {CW_H[k]}", "s", f"fill:{ORANGE};font-weight:700;"))
        if k in vals:
            vx, vy = x + VAL_SIDE[k][0], y + VAL_SIDE[k][1]
            text, fresh = vals[k]
            if k == "E":
                out.append(f'<line x1="{vx:g}" y1="{vy + 13:g}" x2="{x - 8:g}" y2="{y - 24:g}" stroke="#8a9bab" stroke-width="2" stroke-dasharray="3 3"/>')
            out.append(_pill(vx, vy, text, "#e5f6ec" if fresh else "#fff8e6", GREEN if fresh else colour, "#0b6f50" if fresh else INK))
    return _svg(980, 356, "The graph of the classwork in the current step.", "".join(out))


def best_first(mode):
    """Run lowest cost first (g), greedy (h) or A* (g + h) and yield one record per visit."""
    pri = {"ucs": lambda g, n: g, "greedy": lambda g, n: CW_H[n], "astar": lambda g, n: g + CW_H[n]}[mode]
    g, parent, closed = {"S": 0}, {"S": None}, set()
    heap, tick = [(pri(0, "S"), 0, "S")], 1
    while heap:
        p, _, n = heapq.heappop(heap)
        if n in closed or p != pri(g[n], n):
            continue
        closed.add(n)
        changes = []
        if n != "G":
            for m, c in ADJ[n]:
                if m in closed:
                    continue
                ng = g[n] + c
                if m not in g:
                    changes.append((m, "new", None))
                elif mode != "greedy" and ng < g[m]:
                    changes.append((m, "better", pri(g[m], m)))
                else:
                    continue
                g[m], parent[m] = ng, n
                heapq.heappush(heap, (pri(ng, m), tick, m))
                tick += 1
        queue = {m: pri(g[m], m) for _, _, m in heap if m not in closed}
        yield n, dict(g), dict(parent), set(closed), queue, changes
        if n == "G":
            return


def graph_walk(sol, mode):
    rows = rows_of(sol)
    colour = {"ucs": GOLD, "greedy": RED, "astar": "#0f9d76"}[mode]
    key = {"ucs": "g", "greedy": "h", "astar": "f"}[mode]
    frames = []
    for i, (n, g, parent, closed, queue, changes) in enumerate(best_first(mode)):
        assert rows[i][0].startswith(n), (mode, i, n, rows[i][0])
        fresh = {m for m, _, _ in changes}

        def text(m):
            if mode == "ucs":
                return f"g {g[m]}"
            if mode == "greedy":
                return f"h {CW_H[m]} · g {g[m]}"
            return f"f {g[m]}+{CW_H[m]}={g[m] + CW_H[m]}"
        vals = {m: (text(m), m in fresh) for m in list(queue) + [n]}
        path = []
        if n == "G":
            m = "G"
            while m:
                path.insert(0, m)
                m = parent[m]
        svg = graph_svg(mode != "ucs", closed, queue, n, vals, path, colour)
        pv = {"ucs": g[n], "greedy": CW_H[n], "astar": g[n] + CW_H[n]}[mode]
        if n == "G":
            cost = " + ".join(str(next(c for b, c in ADJ[a] if b == bb)) for a, bb in zip(path, path[1:]))
            say = (f"<b>G</b> leaves the queue with {key} = {pv}: stop. Path <b>{' → '.join(path)}</b>, real cost {cost} = <b>{g['G']}</b>, after {i + 1} visits."
                   + (" Greedy knew g at every step but never used it to choose, so it did not see that 8 was possible." if mode == "greedy" else ""))
        else:
            parts = []
            for m, kind, old in changes:
                if kind == "better":
                    parts.append(f"<b>{m}</b> gets a smaller {key}: {old} → {text(m).split(' ', 1)[1].split('=')[-1]}")
                else:
                    parts.append(f"<b>{m}</b> is new with {text(m)}")
            rest = "; ".join(parts) if parts else "no new node and no smaller value"
            say = f"Visit {i + 1}: take <b>{n}</b>, the smallest {key} in the queue ({pv}). Then: {rest}."
            if mode == "ucs" and n == "D":
                say += " Through D, G would cost 11: not better than 8, no change."
            if mode == "astar" and "G" in fresh and g["G"] > 8:
                say += " G is in the queue, but we stop only when it <b>leaves</b> the queue."
        frames.append(frame(svg, say, [i + 1], [0, i]))
    assert len(frames) == len(rows), (mode, len(frames), len(rows))
    return frames


# ---------------------------------------------------------------- hill climbing on the grid
def grid_svg(trail, cur, neigh=(), colour=RED, stop=False):
    out = []
    size, x0, y0 = 70, 300, 20
    centre = lambda r, c: (x0 + c * size + 33, y0 + r * size + 33)
    for r in range(4):
        for c in range(4):
            v = CW_GRID[r][c]
            shade = 245 - v * 14
            fill = f"rgb({shade - 40},{min(255, shade + 20)},{shade - 10})"
            out.append(f'<rect x="{x0 + c * size}" y="{y0 + r * size}" width="{size - 4}" height="{size - 4}" rx="10" fill="{fill}" stroke="#7fa58a"/>')
            out.append(_t(x0 + c * size + 33, y0 + r * size + 42, str(v), "h", f"font-size:24px;fill:{'#fff' if v >= 8 else '#16351f'};"))
    for (r, c) in neigh:
        out.append(f'<rect x="{x0 + c * size + 1}" y="{y0 + r * size + 1}" width="{size - 6}" height="{size - 6}" rx="9" fill="none" stroke="#f2b632" stroke-width="4" stroke-dasharray="6 4"/>')
    if len(trail) > 1:
        pts = " ".join(f"{x:g},{y:g}" for x, y in (centre(*p) for p in trail))
        out.append(f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" opacity=".75"/>')
    r, c = cur
    out.append(f'<rect x="{x0 + c * size - 4}" y="{y0 + r * size - 4}" width="{size + 4}" height="{size + 4}" rx="12" fill="none" stroke="{colour}" stroke-width="6"/>')
    out.append(_t(x0 + 4 * size + 20, y0 + 30, "Dashed yellow: the neighbours", "s l"))
    out.append(_t(x0 + 4 * size + 20, y0 + 52, "that are compared now.", "s l"))
    if stop:
        out.append(_t(x0 + 4 * size + 20, y0 + 100, f"stop on {CW_GRID[r][c]}", "h l", f"fill:{colour};font-size:22px;"))
    return _svg(980, 310, "The grid of the classwork with the current square and the way so far.", "".join(out))


def hill_walk(sol):
    rows = rows_of(sol)
    frames, i = [], 0
    for run, start, colour in [(1, (0, 0), RED), (2, (3, 1), BLUE)]:
        cur, trail = start, [start]
        while True:
            r, c = cur
            neigh = [(r + dr, c + dc) for dr, dc in [(-1, 0), (0, 1), (1, 0), (0, -1)] if 0 <= r + dr < 4 and 0 <= c + dc < 4]
            best = max(neigh, key=lambda p: CW_GRID[p[0]][p[1]])
            vals = ", ".join(str(CW_GRID[p[0]][p[1]]) for p in neigh)
            here = CW_GRID[r][c]
            assert str(rows[i][1]).startswith(str(here)) and sorted(rows[i][2].split(", ")) == sorted(vals.split(", ")), (rows[i], here, vals)
            if CW_GRID[best[0]][best[1]] <= here:
                say = f"Run {run}: on <b>{here}</b>. Neighbours {vals}: none is higher. <b>Stop.</b> " + ("This is only a <b>local maximum</b>: 12 exists, but hill climbing cannot see it." if here != 12 else "This is the <b>global maximum</b>.")
                frames.append(frame(grid_svg(trail, cur, neigh, colour, True), say, [i + 1], [0, i]))
                i += 1
                break
            say = f"Run {run}: on <b>{here}</b>. Neighbours {vals}. The best is <b>{CW_GRID[best[0]][best[1]]}</b>, higher than {here}: go there."
            frames.append(frame(grid_svg(trail, cur, neigh, colour), say, [i + 1], [0, i]))
            i += 1
            cur = best
            trail.append(cur)
    assert i == len(rows)
    return frames


# ---------------------------------------------------------------- simulated annealing on the bars
ANNEAL_STEPS = [(8, 1, 2, 0.50), (4, 2, 3, 0.40), (2, 3, 4, 0.90), (1, 4, 5, 0.10), (0.5, 5, 6, 0.20), (0.25, 5, 4, 0.60)]


def bars_svg(cur, nxt=None, ok=None, row=None):
    out = ['<line x1="40" y1="250" x2="700" y2="250" stroke="#21374e" stroke-width="2"/>']
    for i, v in enumerate(CW_LAND):
        x = 70 + i * 90
        fill = "#e4572e" if i == cur else "#f2b632" if i == nxt else "#c9dccf"
        out.append(f'<rect x="{x}" y="{250 - v * 15}" width="64" height="{v * 15}" rx="6" fill="{fill}"/>')
        out.append(_t(x + 32, 250 - v * 15 + 24, str(v), "h", "fill:#fff;" if i == cur else "fill:#16351f;"))
        out.append(_t(x + 32, 272, f"x{i}", "s"))
    if nxt is not None:
        x1, x2 = 70 + cur * 90 + 32, 70 + nxt * 90 + 32
        top = 250 - max(CW_LAND[cur], CW_LAND[nxt]) * 15 - 26
        col = GREEN if ok else RED
        dash = "" if ok else 'stroke-dasharray="7 5"'
        out.append(f'<path d="M{x1} {top + 10} Q{(x1 + x2) / 2} {top - 28} {x2} {top + 10}" fill="none" stroke="{col}" stroke-width="4" {dash}/>')
        out.append(_t((x1 + x2) / 2, top - 22, "accept" if ok else "reject", "h", f"fill:{col};font-size:15px;"))
    out.append(_t(740, 30, "Given: the random choices", "h l", "font-size:16px;"))
    for j, h in enumerate(["Step", "T", "Next", "r"]):
        out.append(_t(760 + j * 52, 62, h, "h", "font-size:15px;"))
    for i, (t, a, b, r) in enumerate(ANNEAL_STEPS):
        if row == i:
            out.append(f'<rect x="732" y="{72 + i * 30}" width="214" height="26" rx="6" fill="#fff3d1" stroke="#f0d49a"/>')
        for j, cell in enumerate([str(i + 1), f"{t:g}", f"x{b}", f"{r:.2f}"]):
            out.append(_t(760 + j * 52, 90 + i * 30, cell, "s", "fill:#21374e;"))
    return _svg(980, 300, "The seven states with the current one in red and the proposed step.", "".join(out))


def anneal_walk(sol):
    rows = rows_of(sol)
    frames, cur = [], 1
    for i, (t, a, b, r) in enumerate(ANNEAL_STEPS):
        assert a == cur and rows[i][2] == f"x{a} → x{b}"
        de = CW_LAND[b] - CW_LAND[a]
        p = 1 if de > 0 else math.exp(de / t)
        ok = de > 0 or r < p
        if de > 0:
            say = f"T = {t:g}. Try x{a} → x{b}: ΔE = {CW_LAND[b]} − {CW_LAND[a]} = +{de}, a better step: <b>always accept</b>."
        else:
            say = (f"T = {t:g}. Try x{a} → x{b}: ΔE = {CW_LAND[b]} − {CW_LAND[a]} = {de}, a worse step. P = e<sup>{de}/{t:g}</sup> = {p:.3g}. "
                   f"r = {r:.2f} {'&lt;' if ok else '≥'} P: <b>{'accept' if ok else 'reject'}</b>.")
            say += " While it is hot, bad steps are often accepted." if ok else " Now it is cold: a bad step has almost no chance."
        frames.append(frame(bars_svg(cur, b, ok, i), say, [i + 1], [0, i]))
        if ok:
            cur = b
    assert cur == 5
    frames.append(frame(bars_svg(cur, None, None, None), "The search ends on <b>x5 = 13</b>, the global maximum. Hill climbing would have stayed on 9.", [len(rows)], None))
    return frames


# ---------------------------------------------------------------- genetic algorithm (the figure is a table, it stays)
def genetic_walk(sol):
    says = [
        "Individual 1: <code>01101</code> = 8 + 4 + 1 = <b>13</b>. Fitness 13² = 169. Chance 169 ÷ 1170 = 14.4%.",
        "Individual 2: <code>11000</code> = 16 + 8 = <b>24</b>. Fitness 576: almost half of all fitness.",
        "Individual 3: <code>01000</code> = <b>8</b>. Fitness 64, the weakest: only 5.5%.",
        "Individual 4: <code>10011</code> = 16 + 2 + 1 = <b>19</b>. Fitness 361.",
        "The sum of all fitness values is <b>1170</b>. The chances add up to 100%.",
        "Pair 1 (individuals 1 and 2), cut after bit 4: <code>0110|1</code> and <code>1100|0</code> swap their tails. Child 1: <code>01100</code> = 12.",
        "Child 2 is the other half: <code>1100</code> + <code>1</code> = <code>11001</code> = 25, fitness 625.",
        "Pair 2 (individuals 2 and 4), cut after bit 2: <code>11|000</code> + <code>10|011</code>. Child 3: <code>11011</code> = 27, fitness 729, the new best.",
        "Child 4: <code>10|000</code>, then the <b>mutation</b> flips the last bit: <code>10001</code> = 17, fitness 289.",
    ]
    return [frame(None, s, [min(i + 1, 5), max(0, i - 4)], [0, i] if i < 5 else [1, i - 5]) for i, s in enumerate(says)]


# ---------------------------------------------------------------- games: minimax and alpha-beta
GROOT = (480, 46)
GMINS = [(250, 130), (710, 130)]
GMAXS = [(130, 214), (370, 214), (590, 214), (830, 214)]
GLEAVES = [(m[0] + (j * 2 - 1) * 46, 300) for m in GMAXS for j in (0, 1)]


def game_svg(values, cur=None, pruned=(), notes=None, best=()):
    """values: node id -> text in the triangle. ids: root, L, R, m0..m3. pruned: leaf indexes and m ids. best: edges."""
    notes = notes or {}
    out = []

    def tri(node, x, y, up, colour):
        label = values.get(node, "?")
        if node in pruned:
            colour = "#b8c4cf"
        pts = f"{x},{y - 26} {x - 30},{y + 18} {x + 30},{y + 18}" if up else f"{x - 30},{y - 18} {x + 30},{y - 18} {x},{y + 26}"
        filled = node in values
        return ((_ring(x, y + (0 if up else -2), 36, PINK) if node == cur else "")
                + f'<polygon points="{pts}" fill="{"#fff8e6" if filled else "#fff"}" stroke="{colour}" stroke-width="3" stroke-linejoin="round"/>'
                + _t(x, y + (8 if up else 2), escape(label), "h", f"fill:{colour};font-size:{15 if len(label) < 4 else 12}px;"))
    edges = [("root", "L", GROOT, GMINS[0]), ("root", "R", GROOT, GMINS[1])]
    edges += [(["L", "R"][i // 2], f"m{i}", GMINS[i // 2], m) for i, m in enumerate(GMAXS)]
    edges += [(f"m{i // 2}", i, GMAXS[i // 2], l) for i, l in enumerate(GLEAVES)]
    for a, b, pa, pb in edges:
        cut = b in pruned
        on = (a, b) in best
        out.append(_edge((pa[0], pa[1] + 20), (pb[0], pb[1] - 22), GREEN if on else ("#dfe5eb" if cut else "#9fb3c4"), 6 if on else 3, "5 6" if cut else ""))
    out.append(tri("root", *GROOT, True, BLUE))
    for k, m in enumerate(GMINS):
        out.append(tri("LR"[k], *m, False, ORANGE))
        out.append(_t(m[0] + (-50 if k == 0 else 50), m[1] - 18, "LR"[k], "h", "font-size:17px;"))
    for i, m in enumerate(GMAXS):
        out.append(tri(f"m{i}", *m, True, BLUE))
    for i, (l, v) in enumerate(zip(GLEAVES, CW_LEAVES)):
        cut = i in pruned
        out.append(f'<rect x="{l[0] - 22}" y="{l[1] - 20}" width="44" height="40" rx="6" fill="{"#f1f4f7" if cut else "#fff"}" stroke="{"#c5d0da" if cut else INK}" stroke-width="2.5"/>')
        out.append(_t(l[0], l[1] + 7, str(v), "h", "fill:#a7b3bf;" if cut else ""))
        if cut:
            out.append(f'<path d="M{l[0] - 18} {l[1] - 16}L{l[0] + 18} {l[1] + 16}M{l[0] + 18} {l[1] - 16}L{l[0] - 18} {l[1] + 16}" stroke="{RED}" stroke-width="3"/>')
        out.append(_t(l[0], l[1] + 40, "abcdefgh"[i], "s"))
    pos = {"root": GROOT, "L": GMINS[0], "R": GMINS[1], **{f"m{i}": m for i, m in enumerate(GMAXS)}}
    for node, text in notes.items():
        x, y = pos[node]
        out.append(_pill(x + (62 if node != "R" else 70), y - 30, text, "#fbe7ee", PINK, "#9c1f4e", size=13))
    for y, text, col in [(52, "MAX", BLUE), (136, "MIN", ORANGE), (220, "MAX", BLUE), (306, "end", INK)]:
        out.append(_t(6, y, text, "h l", f"fill:{col};font-size:16px;"))
    return _svg(960, 350, "The game tree of the classwork in the current step.", "".join(out))


def minimax_walk(sol):
    rows = rows_of(sol)
    v = {}
    leaves = CW_LEAVES
    steps = []
    for i in range(4):
        v[f"m{i}"] = max(leaves[2 * i], leaves[2 * i + 1])
        steps.append((f"m{i}", f"MAX chooses the larger leaf: max({leaves[2 * i]}, {leaves[2 * i + 1]}) = <b>{v[f'm{i}']}</b>."))
    v["L"], v["R"] = min(v["m0"], v["m1"]), min(v["m2"], v["m3"])
    steps.append(("L", f"MIN at L chooses the smaller: min({v['m0']}, {v['m1']}) = <b>{v['L']}</b>. MIN would never allow the 9."))
    steps.append(("R", f"MIN at R: min({v['m2']}, {v['m3']}) = <b>{v['R']}</b>."))
    v["root"] = max(v["L"], v["R"])
    steps.append(("root", f"The root is MAX: max({v['L']}, {v['R']}) = <b>{v['root']}</b>. MAX plays <b>L</b> and gets 5 with perfect play on both sides."))
    frames, shown = [], {}
    for i, (node, say) in enumerate(steps):
        assert str(rows[i][2]).startswith(str(v[node])), (rows[i], v[node])
        shown[node] = str(v[node])
        best = {("root", "L"), ("L", "m0"), ("m0", 1)} if node == "root" else set()
        frames.append(frame(game_svg(dict(shown), node, best=best), f"Bottom up, step {i + 1}: {say}", [i + 1], [0, i]))
    return frames


def alphabeta_walk(sol):
    rows = rows_of(sol)
    assert len(rows) == 7
    plan = [
        ({"m0": "5"}, "m0", (), {"m0": "α−∞ β+∞"}, "Under L, the first MAX node looks at a = 3 and b = 5. Value <b>5</b>. Nothing can be cut yet."),
        ({"m0": "5", "L": "≤5"}, "L", (), {"L": "β = 5"}, "Back at MIN L: MIN can get 5 for sure, so <b>β = 5</b>. L is worth at most 5."),
        ({"m0": "5", "L": "≤5", "m1": "≥6"}, "m1", (3,), {"m1": "α−∞ β 5"}, "The second MAX node sees c = 6, so it is worth <b>at least 6</b>. But MIN already has 5 ≤ 6: <b>cut!</b> Leaf d (9) is never looked at."),
        ({"m0": "5", "L": "5", "m1": "≥6", "root": "≥5"}, "root", (3,), {"root": "α = 5"}, "L = min(5, ≥6) = <b>5</b>. At the root MAX now has 5 for sure: <b>α = 5</b>."),
        ({"m0": "5", "L": "5", "m1": "≥6", "root": "≥5", "m2": "2"}, "m2", (3,), {"m2": "α 5 β+∞"}, "Under R, the MAX node looks at e = 1 and f = 2. Value <b>2</b>."),
        ({"m0": "5", "L": "5", "m1": "≥6", "root": "≥5", "m2": "2", "R": "≤2"}, "R", (3, "m3", 6, 7), {"R": "β 2 ≤ α 5"}, "MIN at R can force 2 or less, but MAX already has 5 from L: <b>cut!</b> The whole MAX node over g and h is skipped."),
        ({"m0": "5", "L": "5", "m1": "≥6", "root": "5", "m2": "2", "R": "≤2"}, "root", (3, "m3", 6, 7), {}, "Root: max(5, ≤2) = <b>5</b>, play <b>L</b>. The same answer as minimax, but only 5 of the 8 leaves were looked at."),
    ]
    return [frame(game_svg(vals, cur, pruned, notes, {("root", "L"), ("L", "m0"), ("m0", 1)} if i == 6 else set()), say, [i + 1], [0, i])
            for i, (vals, cur, pruned, notes, say) in enumerate(plan)]


WALKS = {
    "bfs": bfs_walk, "dfs": dfs_walk, "ids": ids_walk,
    "ucs": lambda s: graph_walk(s, "ucs"), "greedy": lambda s: graph_walk(s, "greedy"), "astar": lambda s: graph_walk(s, "astar"),
    "hill": hill_walk, "anneal": anneal_walk, "genetic": genetic_walk, "minimax": minimax_walk, "alphabeta": alphabeta_walk,
}


def walkthrough(key, sol):
    return player(key, walk(sol, WALKS[key](sol)))

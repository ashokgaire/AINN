# ------------------------------------------------------------------ the maze: a search problem that remembers what your code asked
_MAZES = {
    "lab": """
#################
#...#.......#...#
#.#.#.#####.#.#.#
#.#...#...#...#.#
#.#####.#.#####.#
#S......#......G#
#################""",
    "small": """
#######
#S..#.#
#.#...#
#...#G#
#######""",
    "no way": """
#########
#S..#...#
#.#.#.#.#
#...#..G#
#########""",
    "start is goal": """
#####
#.*.#
#####""",
    "open": """
#############
#...........#
#...........#
#.S.........#
#...........#
#.........G.#
#############""",
    "mud": """
###################
#S......~~~.......#
#.#####.~~~.#####.#
#.#...#.~~~.#...#.#
#.#.#.#.~~~.#.#.#.#
#...#...~~~...#...#
#####.#######.#####
#.................#
#.###########.###.#
#.............#..G#
###################""",
    "wall": """
###############
#.............#
#......#......#
#..S...#...G..#
#......#......#
#.............#
###############""",
    "trap": """
###############
#.............#
#.....####....#
#........#....#
#..S.....#..G.#
#........#....#
#.....####....#
#.............#
###############""",
}
MUD_COST = 5


class Maze:
    """A maze as a search problem. A state is a square (row, column).

    problem.start               the start state
    problem.is_goal(state)      True if state is the goal
    problem.neighbours(state)   the squares one step away, in the order up, right, down, left
    problem.cost(state, next)   the price of the step from state to next: 1, or 5 into mud ~   (Lab 2)
    problem.h(state)            the estimate: rows + columns to the goal                       (Lab 2)
    """

    def __init__(self, name="lab", heuristic="manhattan"):
        text = _MAZES.get(name, name)
        self.name = name if name in _MAZES else "your maze"
        lines = [line for line in text.strip("\n").splitlines()]
        self.rows, self.cols = len(lines), max(len(line) for line in lines)
        self.walls, self.mud = set(), set()
        self.start = self._goal = None
        for r, line in enumerate(lines):
            for c, ch in enumerate(line.ljust(self.cols, "#")):
                if ch == "#":
                    self.walls.add((r, c))
                elif ch == "~":
                    self.mud.add((r, c))
                elif ch == "S":
                    self.start = (r, c)
                elif ch == "G":
                    self._goal = (r, c)
                elif ch == "*":                     # start and goal on the same square
                    self.start = self._goal = (r, c)
        if self.start is None or self._goal is None:
            raise ValueError("A maze needs one S and one G.")
        self._heuristic = heuristic
        self._fresh()

    def _fresh(self, limit=60_000):
        self._log, self._budget = [], _Budget(limit)

    def __repr__(self):
        return f"Maze({self.name!r}): {self.rows} x {self.cols}, start {self.start}"

    # -------- what a search may ask
    def is_goal(self, state):
        self._budget.tick()
        self._log.append(("visit", state))
        return state == self._goal

    def neighbours(self, state):
        self._budget.tick()
        r, c = state
        out = [(r + dr, c + dc) for dr, dc in ((-1, 0), (0, 1), (1, 0), (0, -1))]
        out = [s for s in out if 0 <= s[0] < self.rows and 0 <= s[1] < self.cols and s not in self.walls]
        self._log.append(("expand", state, list(out)))
        return out

    def cost(self, state, next_state):
        return MUD_COST if next_state in self.mud else 1

    def h(self, state):
        if self._heuristic == "zero":
            return 0
        return abs(state[0] - self._goal[0]) + abs(state[1] - self._goal[1])

    # -------- for the checks
    def _visits(self):
        return [e[1] for e in self._log if e[0] == "visit"]

    def _free(self):
        return [(r, c) for r in range(self.rows) for c in range(self.cols) if (r, c) not in self.walls]

    def _adjacent(self, a, b):
        return b not in self.walls and abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1 and 0 <= b[0] < self.rows and 0 <= b[1] < self.cols

    def _path_cost(self, path):
        return sum(self.cost(a, b) for a, b in zip(path, path[1:]))

    def _best(self):
        """The true cheapest cost g*(s) from the start to every square, and of the goal (Dijkstra)."""
        import heapq
        g, todo = {self.start: 0}, [(0, self.start)]
        while todo:
            d, s = heapq.heappop(todo)
            if d > g[s]:
                continue
            r, c = s
            for t in ((r - 1, c), (r, c + 1), (r + 1, c), (r, c - 1)):
                if self._adjacent(s, t) and d + self.cost(s, t) < g.get(t, 1e9):
                    g[t] = d + self.cost(s, t)
                    heapq.heappush(todo, (g[t], t))
        return g

    def _frames(self, path, title):
        """The data for the animation: every visit, and the squares that became known after it."""
        visits, known = [], []
        for e in self._log:
            if e[0] == "visit":
                visits.append(list(e[1]))
                known.append([])
            elif known:
                known[-1].extend(list(s) for s in e[2])
        return {"view": "grid", "title": title, "rows": self.rows, "cols": self.cols,
                "walls": [list(s) for s in self.walls], "mud": [list(s) for s in self.mud],
                "start": list(self.start), "goal": list(self._goal), "visits": visits, "known": known,
                "path": [list(s) for s in path] if isinstance(path, list) else [],
                "cost": self._path_cost(path) if isinstance(path, list) and path else None,
                "ids": False, "text": f"{title}: {len(visits)} visits"}


@_quiet
def maze(name="lab"):
    """Show a maze. S is the start, G the goal, ~ is mud (Lab 2)."""
    m = Maze(name)
    data = m._frames([], f"Maze '{m.name}'")
    data["text"] = f"Maze {m.name}: start {m.start}"
    _player(data)


# ------------------------------------------------------------------ the reference searches (used only by the checks)
_REF_SOURCE = "REF_SOURCE"
_REF = {}
exec(_REF_SOURCE, _REF)


def _ref_visits(name, maze_name, *args, heuristic="manhattan"):
    m = Maze(maze_name, heuristic)
    result = _REF[name](m, *args)
    return m._visits(), result


def _path_problem(m, path):
    """None if path is a correct way from the start to the goal of m, otherwise what is wrong with it."""
    if not isinstance(path, list):
        return f"Return the path as a list of states, not {type(path).__name__} <code>{_esc(repr(path)[:60])}</code>."
    if not path:
        return "You returned an empty list. Return the list of states from the start to the goal, or None if there is no way."
    if path[0] != m.start:
        return f"The path must begin with the start {m.start}, but it begins with {_esc(path[0])}."
    if path[-1] != m._goal:
        return f"The path must end at the goal, but it ends at {_esc(path[-1])}."
    for a, b in zip(path, path[1:]):
        if not m._adjacent(a, b):
            return f"The path jumps from {_esc(a)} to {_esc(b)}: they are not neighbours. Is your parent dictionary right?"
    return None


def _first_difference(mine, ref):
    for i, (a, b) in enumerate(zip(mine, ref)):
        if a != b:
            return i
    return None if len(mine) == len(ref) else min(len(mine), len(ref))


# ------------------------------------------------------------------ one check for every search
def _check_search(fn, title, kind, mazes, show_on="lab"):
    report = _Report(title)
    shown = None
    for name in mazes:
        m = Maze(name)
        ok, path = _run(report, lambda: fn(m))
        if not ok:
            if name == show_on and m._log:
                shown = (m, None)
            break
        visits = m._visits()
        if not visits:
            report.fail(f"Maze '{name}': your code never called <code>problem.is_goal(state)</code>. "
                        "Call it every time you take a state out of the frontier: this is the moment of the visit.")
            break
        problem = _judge(kind, m, path, visits, name)
        if problem:
            report.fail(f"Maze '{name}': {problem}")
            if name == show_on:
                shown = (m, path)
            break
        report.ok(f"Maze '{name}': {_summary(m, path, visits)}")
        if name == show_on:
            shown = (m, path)
    done = report.show()
    if shown:
        m, path = shown
        _player(m._frames(path if isinstance(path, list) else [], f"{title} on maze '{m.name}': what your code did"))
    return done


def _summary(m, path, visits):
    if path is None:
        return f"no way, returned None after {_n(len(visits), 'visit')}"
    cost = m._path_cost(path)
    extra = f", cost {cost}" if m.mud else ""
    return f"path of {_n(len(path) - 1, 'step')}{extra}, {_n(len(visits), 'visit')}"


def _judge(kind, m, path, visits, name):
    """What is wrong with this run of the search, or None."""
    best = m._best()
    reachable = m._goal in best
    if path is None and reachable:
        return "you returned None, but there is a way to the goal."
    if path is not None and not reachable:
        return "there is no way to the goal, so return None."
    if path is not None:
        wrong = _path_problem(m, path)
        if wrong:
            return wrong
    if kind in ("bfs", "dfs"):
        return _judge_order(kind, m, visits, name)
    if kind == "greedy":
        return _judge_greedy(m, visits)
    if kind == "astar":
        return _judge_astar(m, path, visits, best)
    return None


def _judge_order(kind, m, visits, name):
    ref, _ = _ref_visits({"bfs": "breadth_first_search", "dfs": "depth_first_search"}[kind], name)
    i = _first_difference(visits, ref)
    if i is None:
        return None
    if kind == "bfs":
        for variant in ("depth_first_search", "_dfs_unreversed"):
            dfs, _ = _ref_visits(variant, name)
            if visits[:len(dfs)] == dfs[:len(visits)]:
                return ("this is the order of DFS: your search takes the <b>newest</b> state. BFS takes the <b>oldest</b> one: "
                        "use a deque and <code>frontier.popleft()</code>.")
    if kind == "dfs":
        other, _ = _ref_visits("_dfs_mark_when_popped", name)
        if visits == other:
            return None  # also a correct DFS: it marks a state when it is popped
        unreversed, _ = _ref_visits("_dfs_unreversed", name)
        if visits == unreversed:
            return ("your DFS is right, but it goes <b>left</b> first. The steps say: push the children in reverse order, "
                    "so that the first neighbour (up) ends on top of the stack. Use <code>reversed(problem.neighbours(state))</code>.")
        bfs, _ = _ref_visits("breadth_first_search", name)
        if visits[:len(bfs)] == bfs[:len(visits)]:
            return "this is the order of BFS. DFS takes the <b>newest</b> state: use a list as a stack and <code>frontier.pop()</code>."
    n = i + 1
    if i >= len(visits):
        return f"your search stopped after {len(visits)} visits, but {len(ref)} were expected. Do you stop only when is_goal is True?"
    if i >= len(ref):
        return f"the search should stop at visit {len(ref)}, the goal, but yours went on. Return the path as soon as is_goal is True."
    if visits[i] in visits[:i]:
        return (f"visit {n} is {visits[i]}, but you visited it before. Mark a state as reached when you put it into the "
                "frontier (for example in the parent dictionary), and never put a reached state in again.")
    if kind == "bfs":
        depth = m._best()
        if depth.get(visits[i], 0) > depth.get(ref[i], 0):
            return (f"visit {n} is {visits[i]}, {depth[visits[i]]} steps from the start, but {ref[i]}, only {depth[ref[i]]} steps away, "
                    "was still waiting. BFS takes the <b>oldest</b> state: <code>frontier.popleft()</code> from a deque.")
    return (f"visit {n} is {visits[i]}, but {ref[i]} was expected. Put the children into the frontier in the order that "
            f"problem.neighbours gives them{' (reversed for DFS)' if kind == 'dfs' else ''}, and only children that are not reached yet.")


def _frontier_before_each_visit(m, visits):
    """The frontier as a set, just before each visit: every known square that is not visited yet."""
    known, seen, out = {m.start}, set(), []
    for e in m._log:
        if e[0] == "visit":
            out.append(known - seen)
            seen.add(e[1])
        else:
            known.update(e[2])
    return out


def _judge_greedy(m, visits):
    if len(set(visits)) < len(visits):
        twice = next(s for i, s in enumerate(visits) if s in visits[:i])
        return f"you visited {twice} twice. Add a child only if it is not explored and not already in the queue."
    g = m._best()
    for i, (s, frontier) in enumerate(zip(visits, _frontier_before_each_visit(m, visits))):
        low = min(m.h(t) for t in frontier) if frontier else m.h(s)
        if m.h(s) > low:
            better = min(frontier, key=m.h)
            hint = ("Do you sort by g + h? That is A*. Greedy sorts by h only."
                    if g.get(s, 0) + m.h(s) <= g.get(better, 0) + m.h(better) else
                    "Use a priority queue with h as the priority: <code>heapq.heappush(frontier, (problem.h(child), child))</code>.")
            return (f"visit {i + 1} is {s} with h = {m.h(s)}, but {better} with h = {m.h(better)} was waiting in the queue. "
                    f"Greedy takes the smallest h. {hint}")
    return None


def _judge_astar(m, path, visits, best):
    if path is None:
        return None
    c_star = best[m._goal]
    if m._path_cost(path) > c_star:
        return (f"your path costs {m._path_cost(path)}, but the cheapest way costs {c_star}. Sort by f = g + h, keep the "
                "smallest g of every state, and test for the goal when you take a state <b>out</b> of the queue.")
    twice = [s for i, s in enumerate(visits) if s in visits[:i]]
    if twice:
        return (f"you visited {twice[0]} twice. When you take a state out of the queue that is already explored, "
                "skip it before you call is_goal.")
    for i, s in enumerate(visits):
        if best.get(s, 0) + m.h(s) > c_star:
            return (f"visit {i + 1} is {s} with g + h = {best[s]} + {m.h(s)} = {best[s] + m.h(s)}, more than {c_star}, the cost of the "
                    "best way. A* never visits such a state. Does your priority include h?")
    return None


# ------------------------------------------------------------------ the checks of the labs
@_quiet
def check_bfs(breadth_first_search):
    """Runs your BFS on four mazes and animates the run on the lab maze."""
    return _check_search(breadth_first_search, "Breadth-first search", "bfs", ["lab", "small", "no way", "start is goal"])


@_quiet
def check_dfs(depth_first_search):
    """Runs your DFS on four mazes and animates the run on the lab maze."""
    return _check_search(depth_first_search, "Depth-first search", "dfs", ["lab", "small", "no way", "start is goal"])


@_quiet
def check_greedy(greedy_best_first_search):
    return _check_search(greedy_best_first_search, "Greedy best-first search", "greedy", ["mud", "small", "no way", "start is goal"], "mud")


@_quiet
def check_astar(a_star_search):
    return _check_search(a_star_search, "A* search", "astar", ["mud", "small", "no way", "start is goal", "trap"], "mud")


@_quiet
def check_dls(depth_limited_search):
    """Tests depth-limited search alone, with small and large limits."""
    report = _Report("Depth-limited search")
    tests = [("small", 0, "cutoff"), ("small", 3, "cutoff"), ("small", 6, "path"), ("no way", 30, None), ("start is goal", 0, "path")]
    for name, limit, expected in tests:
        m = Maze(name)
        ok, result = _run(report, lambda: depth_limited_search(m, m.start, limit, [m.start]))
        if not ok:
            break
        visits = m._visits()
        ref_visits, _ = _ref_visits("depth_limited_search", name, m.start, limit, [m.start])
        call = f"maze '{name}', limit {limit}"
        if not visits:
            report.fail(f"{call}: call <code>problem.is_goal(state)</code> first, before you look at the limit.")
            break
        if expected == "path":
            wrong = _path_problem(m, result)
            if wrong:
                report.fail(f"{call}: {wrong}")
                break
            if len(result) - 1 > limit:
                report.fail(f"{call}: the path has {len(result) - 1} steps, more than the limit {limit}.")
                break
        elif result != expected:
            why = ("the limit was reached somewhere, so return the word 'cutoff'." if expected == "cutoff" else
                   "there is no way at all and the limit was never reached, so return None. Return 'cutoff' only if a call stopped at limit 0.")
            report.fail(f"{call}: you returned <code>{_esc(repr(result)[:50])}</code>, but {why}")
            break
        if visits != ref_visits:
            i = _first_difference(visits, ref_visits)
            more = ("" if i is None or i >= len(visits) or i >= len(ref_visits) else f" Visit {i + 1} is {visits[i]}, but {ref_visits[i]} was expected.")
            report.fail(f"{call}: {len(visits)} visits, but {len(ref_visits)} were expected.{more} Skip a child that is already "
                        "on the path, call the search again with limit − 1 and path + [child], and stop at the first path.")
            break
        report.ok(f"{call}: returned {'a path of ' + _n(len(result) - 1, 'step') if expected == 'path' else repr(result)}, {_n(len(visits), 'visit')}")
    return report.show()


@_quiet
def check_ids(iterative_deepening_search):
    """Runs your iterative deepening on mazes and animates every round."""
    report = _Report("Iterative deepening search")
    shown = None
    for name in ["lab", "small", "start is goal"]:
        m = Maze(name)
        ok, path = _run(report, lambda: iterative_deepening_search(m))
        if not ok:
            break
        visits = m._visits()
        ref, _ = _ref_visits("iterative_deepening_search", name)
        rounds = _rounds(m, visits)
        ref_rounds = _rounds(m, ref)
        if name == "lab":
            shown = (m, path)
        if path == "cutoff":
            report.fail(f"Maze '{name}': you returned 'cutoff'. Iterative deepening must try the next limit, and return the path at the end.")
            break
        wrong = _path_problem(m, path)
        if wrong:
            report.fail(f"Maze '{name}': {wrong}")
            break
        if len(path) - 1 != m._best()[m._goal]:
            report.fail(f"Maze '{name}': your path has {len(path) - 1} steps, but the shortest has {m._best()[m._goal]}. Begin with limit 0 and add 1 each round.")
            break
        if len(rounds) == 1 and len(ref_rounds) > 1:
            report.fail(f"Maze '{name}': there was only one round. Call depth_limited_search again with limit 0, 1, 2, ... until it does not return 'cutoff'.")
            break
        if visits != ref:
            if len(ref_rounds) > 1 and rounds and rounds[0] == ref_rounds[1]:
                report.fail(f"Maze '{name}': your first round looks like the round with limit 1. Begin with limit 0.")
            else:
                report.fail(f"Maze '{name}': {len(rounds)} rounds and {len(visits)} visits, but {len(ref_rounds)} rounds and {len(ref)} visits were expected.")
            break
        report.ok(f"Maze '{name}': path of {_n(len(path) - 1, 'step')} after {_n(len(rounds), 'round')} (limits 0 to {len(rounds) - 1}), {_n(len(visits), 'visit')} in all")
    done = report.show()
    if shown:
        m, path = shown
        data = m._frames(path if isinstance(path, list) else [], "Iterative deepening on maze 'lab': what your code did")
        data["ids"] = True
        _player(data)
    return done


def _rounds(m, visits):
    out = []
    for s in visits:
        if s == m.start:
            out.append([])
        if out:
            out[-1].append(s)
    return out


# ------------------------------------------------------------------ to look and to compare
@_quiet
def show(search, maze_name="lab", heuristic="manhattan"):
    """Animate any search on any maze: show(breadth_first_search, "open"). heuristic="zero" makes h(state) = 0."""
    m = Maze(maze_name, heuristic)
    report = _Report(search.__name__)
    ok, path = _run(report, lambda: search(m))
    if not ok:
        report.show()
        return
    data = m._frames(path if isinstance(path, list) else [], f"{search.__name__} on maze '{m.name}'")
    data["ids"] = "deepening" in search.__name__
    _player(data)


@_quiet
def compare(searches, maze_names=("lab",), heuristic="manhattan"):
    """A table: for each search and maze, the visits, the length (and cost) of the path, and the memory it needed."""
    rows, mud = [], False
    for name in maze_names:
        for search in searches:
            m = Maze(name, heuristic)
            mud = mud or bool(m.mud)
            report = _Report(search.__name__)
            ok, path = _run(report, lambda: search(m))
            if not ok:
                report.show()
                return
            visits = m._visits()
            found = isinstance(path, list) and bool(path)
            if "deepening" in search.__name__:
                memory = f"{len(_rounds(m, visits)) - 1} (one path)"
            else:
                memory = max((len(f) for f in _frontier_before_each_visit(m, visits)), default=0)
            rows.append([name, search.__name__, len(visits), len(path) - 1 if found else "no way",
                         m._path_cost(path) if found else "", m._best().get(m._goal, ""), memory])
    if not mud:
        rows = [r[:4] + r[6:] for r in rows]
    head = ["maze", "search", "visits", "steps"] + (["cost", "cheapest cost"] if mud else []) + ["largest frontier"]
    cells = "".join("<tr>" + "".join(f"<td style='padding:3px 12px;text-align:{'left' if j < 2 else 'right'}'>{_esc(v)}</td>"
                                     for j, v in enumerate(r)) + "</tr>" for r in rows)
    _show_html(f"<table style='border-collapse:collapse;font:14px system-ui,sans-serif'><tr>"
               + "".join(f"<th style='padding:3px 12px;border-bottom:2px solid #9fb3c4'>{h}</th>" for h in head)
               + f"</tr>{cells}</table>", "\n".join("  ".join(str(v) for v in r) for r in [head, *rows]))

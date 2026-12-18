# ------------------------------------------------------------------ Chapter 3: search
from collections import deque
from heapq import heappop, heappush

MAPS.update({
    "free": """
..........
..........
..........
.S......G.
..........
..........
..........""",
    "court": """
..............
...#######....
.........#....
.........#....
..S......#..G.
.........#....
.........#....
...#######....
..............""",
    "blocks": """
..............
.##.##.##.##..
.##.##.##.##..
..............
.S#.##.##.#G..
.##.##.##.##..
..............
.##.##.##.##..
..............""",
    "closed": """
..........
......###.
......#.#.
.S....#G#.
......#.#.
......###.
..........""",
    "river": """
..............
..............
......##......
......~#......
..S...~#....G.
......~~......
......##......
..............
..............""",
})
WATER = 5          # what it costs to drive onto a square with water. All other squares cost 1.
SEARCH = {"bread": "#2f7fd6", "bfs": "#2f7fd6", "depth": "#8e5bd8", "dfs": "#8e5bd8", "low": "#c98a06", "cost": "#c98a06", "greed": "#e4572e", "a*": "#0f9d76", "star": "#0f9d76"}


def _look(name):
    return next((colour for key, colour in SEARCH.items() if key in name.lower()), TEAL)


def _search(search, problem, limit=5000):
    """Run a search, but stop it when it walks in circles or when a loop never ends."""
    asked, neighbours = [0], problem.neighbours

    def counted(state):
        asked[0] += 1
        if asked[0] > limit:
            raise _Endless("the search never ends, because it visits the same states again and again. Does it skip the states that it knows already?")
        return neighbours(state)

    problem.neighbours = counted
    try:
        answer = _guarded(lambda: search(problem))
    finally:
        problem.neighbours = neighbours
    if not isinstance(answer, tuple) or len(answer) != 2:
        raise TypeError("the search must return the way and the list of visited states")
    return answer


def _parts(function):
    """A search and the student's functions that it calls, so that open TODO lines are found in all of them."""
    space = getattr(function, "__globals__", {})
    called = [space.get(name) for name in getattr(getattr(function, "__code__", None), "co_names", ())]
    return [function] + [f for f in called if inspect.isfunction(f) and f.__module__ == function.__module__ and f is not function]


def _message(error):
    return str(error) if isinstance(error, _Endless) else f"your code stopped with {type(error).__name__}: {error}"


def _price(campus, square):
    return WATER if square in campus.hazards else 1


def _cost(campus, way):
    return sum(_price(campus, square) for square in way[1:])


def _picture(campus, way, visited, name, size=44):
    """The campus with the visited squares, numbered in their order, and the robot that drives along the way."""
    directions = [next(d for d in MOVES if next_square(a, d) == b) for a, b in zip(way, way[1:])]
    for direction in directions:
        campus.do(direction)
    floor = "".join(f"<rect x='{x * S + 2}' y='{y * S + 2}' width='40' height='40' rx='7' fill='#3fb1ab' opacity='{.3 + .34 * i / max(1, len(visited)):.2f}'/>"
                    f"<text x='{x * S + 22}' y='{y * S + 27}' text-anchor='middle' font-size='13' font-weight='800' fill='#0b5256'>{i + 1}</text>" for i, (x, y) in enumerate(visited))
    return board(campus, size, "", _look(name), fog=False, floor=floor)


def _plural(number, word):
    return f"{number} {word}{'' if number == 1 else 's'}"


def show(search, problem, name=""):
    """One search on one campus: a picture with the numbers of the visited squares."""
    waiting = _open(*_parts(search), type(problem))
    if waiting:
        return print(f"TODO     {waiting} Then run this cell again.")
    name = name or search.__name__.replace("_", " ")
    try:
        way, visited = _search(search, problem)
    except Exception as error:
        return print(f"The search could not finish: {_message(error)}")
    campus = Campus(problem.map, limit=999)
    facts = f"{_plural(len(way) - 1, 'step')}, cost {_cost(campus, way)}" if way else "no way found"
    _card(f"<div style='margin:-4px 0 8px;font-size:14px;color:{SOFT}'><b>{facts}</b> &nbsp;·&nbsp; {_plural(len(visited), 'visited square')} (the number is the order) &nbsp;·&nbsp; click the picture to play it again</div>"
          + _picture(campus, way, visited, name, min(48, 640 // campus.size[0])), _esc(name))


def compare(searches, maps, problem, prices=False, pictures=False):
    """The same campuses for every search. Draws one table."""
    waiting = {name: _open(*_parts(search), problem) for name, search in searches.items()}
    for name in [name for name in searches if waiting[name]]:
        print(f"TODO     {name}: {waiting[name]}")
    rows = []
    for text in maps:
        for name, search in [item for item in searches.items() if not waiting[item[0]]]:
            world = problem(text)
            try:
                way, visited = _search(search, world)
            except Exception as error:
                print(f"{name}: {_message(error)}")
                continue
            dot = f"<span style='display:inline-block;width:11px;height:11px;border-radius:50%;background:{_look(name)};margin-right:8px'></span>"
            campus = Campus(world.map)
            rows.append((dot + _esc(name), _esc(text) if text in MAPS else "your campus", len(way) - 1 if way else "no way", *([f"<b>{_cost(campus, way) if way else '–'}</b>"] if prices else []), len(visited)))
            if pictures:
                show(search, world, name)
    if rows:
        table(rows, ["Campus", "Steps", *(["Cost"] if prices else []), "Visited squares"], first="Search")


# ------------------------------------------------------------------ checks of Lab 1
class _Line:
    """Four states in a circle (A, B, D, C) and the goal behind E. Enough to see in which order a search works."""
    start, goal = "A", "G"
    ways = {"A": ["B", "C"], "B": ["A", "D"], "C": ["A", "D", "E"], "D": ["B", "C"], "E": ["C", "G"], "G": ["E"]}

    def neighbours(self, state):
        return self.ways[state]


def check_1(problem):
    def test():
        world = problem("""
...
S#G
...""")
        answers = world.neighbours((0, 1)), world.neighbours((1, 0)), world.neighbours((2, 2))
        if any((1, 1) in answer for answer in answers):
            return "the robot walks through a wall. Look at the second part of line 1: there not in self.campus.walls"
        if any(not world.campus.inside(square) for answer in answers for square in answer):
            return "the robot leaves the campus. Look at the first part of line 1: self.campus.inside(there)"
        if answers != ([(0, 0), (0, 2)], [(2, 0), (0, 0)], [(2, 1), (1, 2)]):
            return f"from (0, 1) the robot can reach (0, 0) and (0, 2), but your code says {answers[0]}"
        return None
    return _check("Task 1", test, "Your class knows every legal move.", problem)


ENDLESS_ROUTE = "the loop in route() never ends, so it was stopped. Line 2 must go back by one square in every round: before[here]"


def check_2(route):
    def test():
        before = {"A": None, "B": "A", "C": "A", "D": "B", "G": "D"}
        try:
            way = _guarded(lambda: route(before, "G"), 1000)
        except _Endless:
            return ENDLESS_ROUTE
        if way == ["G"] or way and way[0] != "A":
            return "the way does not begin at the start. Look at line 2: from here, go back to before[here]"
        return None if way == ["A", "B", "D", "G"] else f"the way from A to G is A, B, D, G, but your code says {way}"
    return _check("Task 2", test, "From the goal back to the start, then turned round.", route)


def _try(search):
    """The answer of the search on the small test, or a sentence about the mistake."""
    try:
        way, visited = _search(search, _Line(), 60)
    except _Endless as error:
        if error.where == "route" and not _done.get("Task 2"):
            return None, ENDLESS_ROUTE
        return None, "the search never ends. Line 3 must take the square out of the frontier, and line 4 must ask if the new square is unknown: there not in before"
    except KeyError as error:
        if callable(error.args[0]):
            return None, f"the brackets are missing: frontier.{error.args[0].__name__}()"
        raise
    twice = next((s for s in visited if visited.count(s) > 1), None)
    if twice:
        return None, f"the search visits {twice} more than once. Line 4 must ask there not in before, and line 5 must add the new square: there"
    return (way, visited), None


def check_3(search):
    def test():
        result, problem = _try(search)
        if problem:
            return problem
        way, visited = result
        if visited == ["A"]:
            return "the search stops after the start. Look at line 4 (there not in before) and line 5 (frontier.append(there))"
        if visited[:3] == ["A", "C", "E"]:
            return "this is depth-first search: it took the newest square. Line 3 needs popleft()"
        if visited != ["A", "B", "C", "D", "E", "G"]:
            return f"on a small test the order must be A, B, C, D, E, G, but it is {', '.join(map(str, visited))}"
        return None if way == ["A", "C", "E", "G"] else f"the way must be A, C, E, G, but it is {way}"
    return _check("Task 3", test, "Breadth-first search. It opens the oldest square first.", search)


def check_4(search):
    def test():
        result, problem = _try(search)
        if problem:
            return problem
        _, visited = result
        if visited[:3] == ["A", "B", "C"]:
            return "this is still breadth-first search. The stack takes the newest square: frontier.pop()"
        return None if visited == ["A", "C", "E", "G"] else f"on a small test the order must be A, C, E, G, but it is {', '.join(map(str, visited))}"
    return _check("Task 4", test, "Depth-first search. One word is different, and the robot thinks in another order.", search)


def check_campuses(bad, good, problem, breadth, depth):
    """Campus 1: DFS finds a terrible way. Campus 2: DFS is better than BFS."""
    waiting = _open(problem, breadth, depth)
    if waiting:
        return _result("Your two campuses", "", "", waiting)
    numbers = []
    for text in (bad, good):
        try:
            (way_b, seen_b), (way_d, seen_d) = _search(breadth, problem(text)), _search(depth, problem(text))
        except Exception as error:
            return _result("Your two campuses", _message(error), "")
        if not way_b:
            return _result("Your two campuses", "no way leads to the goal on one of them. Open a square.", "")
        numbers.append((len(way_b) - 1, len(seen_b), len(way_d) - 1, len(seen_d)))
    table([("Campus 1", *numbers[0]), ("Campus 2", *numbers[1])], ["BFS steps", "BFS visited", "DFS steps", "DFS visited"], first="")
    (b1, _, d1, _), (b2, seen_b, d2, seen_d) = numbers
    if d1 < 10 * b1:
        return _result("Your two campuses", f"on campus 1 the way of DFS has {d1} steps and the way of BFS {b1}. Make it at least ten times as long. Into which direction does DFS go first?", "")
    if not (d2 == b2 and 2 * seen_d <= seen_b):
        return _result("Your two campuses", "on campus 2 both ways must have the same length, and DFS must visit less than half of the squares. Put the goal where DFS goes first.", "")
    return _result("Your two campuses", None, "The same algorithm is terrible on one campus and excellent on the other.")


# ------------------------------------------------------------------ the puzzle with the two jugs
class JugProblem:
    """Two jugs without marks. A state is (litres in the big jug, litres in the small jug)."""

    def __init__(self, big=5, small=3, goal=(4, 3)):
        self.big, self.small, self.start, self.goal = big, small, (0, 0), goal

    def neighbours(self, state):
        a, b = state
        into_small, into_big = min(a, self.small - b), min(b, self.big - a)
        return [(self.big, b), (a, self.small), (0, b), (a, 0), (a - into_small, b + into_small), (a + into_big, b - into_big)]


def show_jugs(search, problem):
    """The solution of the puzzle as a row of pictures."""
    waiting = _open(search)
    if waiting:
        return print(f"TODO     {waiting}")
    try:
        way, visited = _search(search, problem)
    except Exception as error:
        return print(f"The search could not finish: {_message(error)}")
    name = search.__name__.replace("_", " ")
    if not way:
        return _card(f"The frontier is empty after {len(visited)} states. So it is <b>impossible</b> to reach {problem.goal}.", _esc(name))

    def jug(x, litres, full, width):
        tall = full * 13
        return (f"<rect x='{x}' y='{96 - litres * 13}' width='{width}' height='{litres * 13}' fill='#4b9fc9'/><path d='M{x} {92 - tall}V96H{x + width}V{92 - tall}' fill='none' stroke='{INK}' stroke-width='2.5' stroke-linejoin='round'/>"
                f"<text x='{x + width / 2}' y='114' text-anchor='middle' font-size='14' font-weight='700' fill='{INK}'>{litres}</text>")

    pictures = "".join(f"<svg width='92' height='120' viewBox='0 0 92 120'>{jug(10, a, problem.big, 34)}{jug(54, b, problem.small, 24)}</svg>" for a, b in way)
    _card(f"<div style='margin:-4px 0 4px;font-size:14px;color:{SOFT}'>{len(way) - 1} actions, {len(visited)} visited states</div><div style='display:flex;flex-wrap:wrap'>{pictures}</div>", _esc(name))


# ------------------------------------------------------------------ checks of Lab 2
def check_price(problem):
    def test():
        world = problem("S~.G")
        got = world.price((0, 0), (1, 0)), world.price((1, 0), (2, 0))
        if got == (1, 1):
            return f"water costs {WATER}, but your price is 1 everywhere. Look at line 1"
        if got == (WATER, WATER):
            return "every square costs the same. Line 1 must ask if this square is in self.campus.hazards"
        return None if got == (WATER, 1) else f"a square with water must cost {WATER} and any other square 1, but your prices are {got[0]} and {got[1]}"
    return _check("Task 1", test, f"Water costs {WATER}, all other squares cost 1.", problem)


def check_estimate(problem):
    def test():
        world = problem("""
..G..
.....
S....
.....
....."""[1:])
        got = {s: world.estimate(s) for s in [(0, 2), (2, 0), (4, 4), (2, 3)]}
        if not all(isinstance(v, (int, float)) for v in got.values()):
            return "the method must return one number. Add the two differences with +"
        if got[(2, 3)] < 0 or got[(0, 2)] < 0:
            return "an estimate can not be negative. Use abs( ) around both differences"
        want = {(0, 2): 4, (2, 0): 0, (4, 4): 6, (2, 3): 3}
        wrong = next((s for s in want if got[s] != want[s]), None)
        return None if wrong is None else f"from {wrong} to the goal (2, 0) the estimate must be {want[wrong]}, but it is {got[wrong]:.3g}. Add both differences: columns and rows"
    return _check("Task 2", test, "The distance without walls: columns plus rows.", problem)


class _Detour:
    """A road straight to the goal that costs 9, and a way over C that costs 4 + 1. Every usual mistake takes another way.

    Only the first way to a place counts: A, G. A worse way may replace a better one: A, B, C, G, or a circle.
    """
    start, goal, map = "A", "G", None
    roads = {"A": {"C": 4, "B": 1, "G": 9}, "B": {"C": 5}, "C": {"A": 1, "G": 1}, "G": {}}
    guesses = {"A": 3, "B": 2, "C": 1, "G": 0}

    def neighbours(self, state):
        return list(self.roads[state])

    def price(self, here, there):
        return self.roads[here][there]

    def estimate(self, state):
        return self.guesses[state]


def check_best(best_first):
    lower = "Line 4 may accept a square that is known already only if the new way is cheaper: g < cost[there]"

    def test():
        seen = []
        try:
            way, visited = _search(lambda problem: best_first(problem, lambda g, h: seen.append((g, h)) or g), _Detour(), 60)
        except _Endless:
            return f"the search never ends. {lower}"
        except KeyError:
            return "cost[there] is used before this square is known. Line 3 needs cost[here], and line 4 must ask first: there not in cost or ..."
        if not seen:
            return "no square ever enters the frontier. Look at line 4: there not in cost or g < cost[there]"
        if seen[0][0] != 4:
            return f"the first step of the small test costs 0 + 4 = 4, but your g is {seen[0][0]}. Look at line 3: cost[here] + problem.price(here, there)"
        if (1, 0) in seen:
            return "g must be the price of the whole way from the start, not only of the last step. Look at line 3: cost[here] + problem.price(here, there)"
        if way == ["A", "G"]:
            return "the search keeps the first way that it finds, although a cheaper one comes later. Line 4 needs the second part too: or g < cost[there]"
        if way == ["A", "B", "C", "G"]:
            return f"a more expensive way took the place of a cheaper one. {lower}"
        return None if way == ["A", "C", "G"] else f"the cheapest way in the small test is A, C, G, but your search says {way}"
    return _check("Task 3", test, "One search that can follow any priority.", best_first)


def check_priorities(lowest_cost, greedy, a_star):
    def test():
        for name, line, rule, want, formula in (("lowest_cost", 5, lowest_cost, 4, "g"), ("greedy", 6, greedy, 3, "h"), ("a_star", 7, a_star, 7, "g + h")):
            if rule(4, 3) != want:
                return f"with g = 4 and h = 3, {name} must give {want}, but it gives {rule(4, 3)}. Line {line} is: {formula}"
        return None
    return _check("Task 4", test, "Three short rules, three different searches.", lowest_cost, greedy, a_star)


def factor_table(best_first, problem, campus="river", factors=(0, .5, 1, 1.5, 2, 3, 5)):
    """A* with an estimate that is too small or too large."""
    waiting = _open(best_first, problem)
    if waiting:
        return print(f"TODO     {waiting}")
    rows, cheapest = [], None
    for factor in factors:
        try:
            way, visited = _search(lambda world: best_first(world, lambda g, h: g + factor * h), problem(campus))
        except Exception as error:
            return print(f"The search could not finish: {_message(error)}")
        if not way:
            return print("No way leads to the goal on this campus, so there is nothing to compare.")
        cost = _cost(Campus(campus), way)
        cheapest = cost if cheapest is None else cheapest
        rows.append((f"h × {factor:g}", len(visited), cost, "yes" if cost == cheapest else f"<span style='color:{RED}'>no</span>"))
    table(rows, ["Visited squares", "Cost of the way", "Cheapest way?"], first="Estimate")


# ------------------------------------------------------------------ a real map: from the college into the city
# Positions in kilometres east and north of Balkumari. They are rounded, and the roads are simplified. Not for navigation.
PLACES = {"Balkumari": (0, 0), "Koteshwor": (.8, .8), "Tinkune": (.8, 1.7), "Gwarko": (-.8, -.5), "Satdobato": (-1.7, -1.4), "Lagankhel": (-1.9, -.5), "Jawalakhel": (-2.7, .2), "Pulchowk": (-2.5, .8),
          "Kupondole": (-2.5, 1.8), "Thapathali": (-2.1, 2.2), "Maitighar": (-2.0, 2.6), "New Baneshwor": (-.6, 1.9), "Ratna Park": (-2.6, 3.9)}
ROADS = {("Balkumari", "Koteshwor"): 1.3, ("Koteshwor", "Tinkune"): 1.0, ("Tinkune", "New Baneshwor"): 1.5, ("New Baneshwor", "Maitighar"): 1.7, ("Balkumari", "Gwarko"): 1.1, ("Gwarko", "Satdobato"): 1.4,
         ("Gwarko", "Lagankhel"): 1.4, ("Satdobato", "Lagankhel"): 1.0, ("Lagankhel", "Jawalakhel"): 1.2, ("Jawalakhel", "Pulchowk"): .7, ("Lagankhel", "Pulchowk"): 1.6, ("Pulchowk", "Kupondole"): 1.1,
         ("Kupondole", "Thapathali"): .7, ("Thapathali", "Maitighar"): .5, ("Maitighar", "Ratna Park"): 1.6}


LEFT, UNDER = {"Kupondole", "Pulchowk", "Lagankhel"}, {"Jawalakhel", "New Baneshwor"}            # where the names stand, all others on the right
OUTSIDE = {frozenset(("Jawalakhel", "Lagankhel")), frozenset(("Gwarko", "Satdobato")), frozenset(("Balkumari", "Koteshwor"))}       # the number stands below the road


def draw_city(way=(), visited=(), title="", roads=None):
    """The simplified road map with the visited places and the way."""
    spot = {p: (75 + (east + 2.7) * 150, 36 + (3.9 - north) * 84) for p, (east, north) in PLACES.items()}
    lanes, numbers, drawn = [], [], set()
    for (a, b), km in (roads or ROADS).items():
        road = frozenset((a, b))
        if road in drawn:                            # every road is in the table twice, once for each direction
            continue
        drawn.add(road)
        (x1, y1), (x2, y2) = spot[a], spot[b]
        on = any({a, b} == {p, q} for p, q in zip(way, way[1:]))
        lanes.append((on, f"<path d='M{x1:.0f} {y1:.0f}L{x2:.0f} {y2:.0f}' stroke='{'#0f9d76' if on else '#b9c6d8'}' stroke-width='{8 if on else 5}' stroke-linecap='round'/>"))
        nx, ny = (y2 - y1) / math.dist(spot[a], spot[b]), (x1 - x2) / math.dist(spot[a], spot[b])       # at a right angle to the road
        steep = abs(y2 - y1) > 1.5 * abs(x2 - x1)
        side = -1 if (nx > 0 if steep else ny > 0) else 1
        side = -side if road in OUTSIDE else side
        numbers.append(f"<text x='{(x1 + x2) / 2 + side * nx * 18:.0f}' y='{(y1 + y2) / 2 + side * ny * 16 + 4.5:.0f}' text-anchor='middle' font-size='13' font-weight='700' fill='{SOFT}'>{km}</text>")
    out = [lane for _, lane in sorted(lanes)] + numbers
    for p, (x, y) in spot.items():
        number = f"{list(visited).index(p) + 1}" if p in visited else ""
        tx, ty, anchor = (x - 18, y + 5, "end") if p in LEFT else (x, y + 29, "middle") if p in UNDER else (x + 18, y + 5, "start")
        if p in ("Balkumari", "Gwarko", "Lagankhel", "Maitighar"):                # a road leaves on this side, so the name moves away from it
            ty += {"Balkumari": 12, "Gwarko": 13, "Lagankhel": 13, "Maitighar": -13}[p]
        out.append(f"<circle cx='{x:.0f}' cy='{y:.0f}' r='12' fill='{'#3fb1ab' if number else '#fff'}' stroke='{INK}' stroke-width='2'/><text x='{x:.0f}' y='{y + 4.5:.0f}' text-anchor='middle' font-size='12.5' font-weight='800' fill='#fff'>{number}</text>"
                   f"<text x='{tx:.0f}' y='{ty:.0f}' text-anchor='{anchor}' font-size='13.5' font-weight='600' fill='{INK}'>{_esc(p)}</text>")
    line = f"<div style='margin:-4px 0 8px;font-size:14px;color:{SOFT}'>{_esc(' → '.join(way))}</div>" if way else ""
    _card(f"{line}<svg width='720' height='510' viewBox='0 0 720 510' style='max-width:100%;height:auto'>{''.join(out)}</svg>", title)


def changed(roads, a, b, km):
    """The same roads, but the one between a and b has another length. With None it is closed."""
    if (a, b) not in roads and (b, a) not in roads:
        raise ValueError(f"there is no road between {a} and {b}")
    rest = {road: length for road, length in roads.items() if set(road) != {a, b}}
    return rest if km is None else {**rest, (a, b): km}


def check_city(problem):
    def test():
        world = problem("Balkumari", "Ratna Park")
        for place, want in (("Ratna Park", 0), ("Koteshwor", 4.6), ("Maitighar", 1.43)):
            got = world.estimate(place)
            if not isinstance(got, (int, float)):
                return "the method must return a number"
            if abs(got - want) > .01:
                return f"from {place} the straight line to Ratna Park is {want:.1f} km, but your estimate is {got:.1f}. Use the position of place and the position of self.goal"
        return None
    return _check("Task 5", test, "The straight line. No road can be shorter.", problem)


def _unknown(problem):
    """A sentence if the start or the goal is not on the map, else an empty text."""
    missing = [str(place) for place in (problem.start, problem.goal) if place not in PLACES]
    return f"{missing[0]} is not on the map. The places are: {', '.join(PLACES)}." if missing else ""


def race_city(best_first, rules, problem):
    """The same trip for several rules. Draws one table."""
    waiting = _open(best_first, *rules.values(), type(problem))
    if waiting or _unknown(problem):
        return print(f"TODO     {waiting}" if waiting else _unknown(problem))
    rows = []
    for name, rule in rules.items():
        try:
            way, visited = _search(lambda p: best_first(p, rule), problem)
        except Exception as error:
            return print(f"The search could not finish: {_message(error)}")
        km = sum(problem.roads[a, b] for a, b in zip(way, way[1:]))
        rows.append((_esc(name), f"<b>{km:.1f}</b>" if way else "no way", len(visited), f"<div style='text-align:left'>{' → '.join(way)}</div>"))
    table(rows, ["km", "Visited", "<div style='text-align:left'>Way</div>"], first="Search", title=f"From {problem.start} to {problem.goal}")


def show_city(best_first, priority, problem, name="A*"):
    """Run the student's search on the roads."""
    waiting = _open(best_first, priority, type(problem))
    if waiting or _unknown(problem):
        return print(f"TODO     {waiting}" if waiting else _unknown(problem))
    try:
        way, visited = _search(lambda p: best_first(p, priority), problem)
    except Exception as error:
        return print(f"The search could not finish: {_message(error)}")
    if not way:
        return draw_city((), visited, f"{_esc(name)}: no way to {problem.goal}", problem.roads)
    km = sum(problem.roads[a, b] for a, b in zip(way, way[1:]))
    draw_city(way, visited, f"{_esc(name)}: {km:.1f} km, {len(visited)} visited places", problem.roads)

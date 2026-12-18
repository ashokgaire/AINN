import base64
import html
import inspect
import io
import random
import textwrap
import tokenize
import uuid
import zlib
from collections import Counter
from dataclasses import dataclass

from IPython.display import HTML, display

# ------------------------------------------------------------------ the campus
# The rules, the points and the maps are the ones of Simulation 4 in the lecture slides.
MOVES = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
NAMES = {"N": "north", "E": "east", "S": "south", "W": "west"}
SIGNS = {".": "free", "#": "wall", "?": "glass wall, not seen by the sensors", "~": "hazard", "o": "coin", "S": "start", "G": "goal"}
COIN, GOAL, BUMP, HAZARD, FALL = 15, 50, 5, 4, 20

MAPS = {
    "trap": """
..........
...###....
.....#....
.S...#..G.
.....#....
...###....
..........""",
    "coins": """
....o.....
..........
...#..#...
S..#..#..G
...#..#...
..........
.......o..""",
    "hazard": """
..........
..........
...####...
S...~~...G
...####...
..........
..........""",
    "maze": """
S#...#o...
.#.#.#....
.#.#.#.##.
.#.#.#.#..
...#.#.#..
...#..~#..
..o#~..#.G""",
    "open": """
S.........
........o.
....#.....
....#.....
....#..~..
..o...~...
.........G""",
}


def next_square(square, direction):
    """The square you reach when you go one step in this direction."""
    return square[0] + MOVES[direction][0], square[1] + MOVES[direction][1]


def distance(a, b):
    """Steps between two squares if nothing were in the way."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def towards(square, goal):
    """All four directions, the most promising first: straight at the goal, then its second direction, then clockwise."""
    dx, dy = goal[0] - square[0], goal[1] - square[1]
    across, down = ("E" if dx > 0 else "W" if dx < 0 else None), ("S" if dy > 0 else "N" if dy < 0 else None)
    first, second = (across, down) if abs(dx) >= abs(dy) else (down, across)
    first = first or "N"
    turn = "NESW"
    order = [first, second] + [turn[(turn.index(first) + i) % 4] for i in (1, 2, 3)]
    return list(dict.fromkeys(d for d in order if d))


@dataclass(frozen=True)
class Percept:
    """What the robot knows from its sensors at this moment."""
    place: tuple          # (column, row) of the robot
    goal: tuple           # the address of the delivery
    free: tuple           # directions that look open
    coins: tuple = ()     # directions with a coin on the next square
    hazards: tuple = ()   # directions with a hazard on the next square
    bump: bool = False    # did the last move hit something?
    taken: frozenset = frozenset()   # coins it already has
    view: object = None   # the squares it can see now

    def __repr__(self):
        return f"Percept(place={self.place}, goal={self.goal}, free={self.free}, coins={self.coins}, hazards={self.hazards}, bump={self.bump})"


class Map:
    """The robot's own map. It is not the campus: it holds only what the robot has seen."""

    def __init__(self, size=(10, 7), walls=(), hazards=(), coins=(), seen=()):
        self.size, self.walls, self.hazards, self.coins, self.seen = size, set(walls), set(hazards), set(coins), set(seen)

    def add(self, percept):
        """Put everything the robot sees now on the map."""
        view = percept.view
        self.walls |= view.walls
        self.hazards |= view.hazards
        self.coins = (self.coins | view.coins) - percept.taken
        self.seen |= view.seen


class Campus:
    """The environment. A robot may ask for a percept and do an action, nothing else."""

    def __init__(self, map="trap", cost=1, slip=0.0, sees="map", seed=1, limit=60):
        rows = [row for row in MAPS.get(map, map).strip("\n").split("\n")]
        if len({len(row) for row in rows}) != 1:
            raise ValueError("every row of the map needs the same number of signs")
        signs = {(x, y): sign for y, row in enumerate(rows) for x, sign in enumerate(row)}
        strange = sorted({s for s in signs.values() if s not in SIGNS})
        if strange or list(signs.values()).count("S") != 1 or list(signs.values()).count("G") != 1:
            raise ValueError(f"a map has one S, one G and the signs . # ~ o ? only{', but here is ' + str(strange) if strange else ''}")
        pick = lambda sign: {sq for sq, s in signs.items() if s == sign}
        self.size = (len(rows[0]), len(rows))
        self.walls, self.glass, self.hazards, self.all_coins = pick("#"), pick("?"), pick("~"), pick("o")
        (self.start,), (self.goal,) = pick("S"), pick("G")
        self.cost, self.slip, self.sees, self.limit = cost, slip, sees, limit
        self._random = random.Random(seed)
        self.place, self.taken, self.bumped = self.start, frozenset(), False
        self.score = self.steps = self.bumps = self.hazards_hit = self.falls = 0
        self.reached = self.finished = False
        self.history = []          # (percept, action, what happened) for every step

    @property
    def coins(self):
        return len(self.taken)

    def inside(self, square):
        return 0 <= square[0] < self.size[0] and 0 <= square[1] < self.size[1]

    def _view(self):
        w, h = self.size
        x, y = self.place
        seen = ({(i, j) for i in range(w) for j in range(h)} if self.sees == "map"
                else {(i, j) for i in (x - 1, x, x + 1) for j in (y - 1, y, y + 1) if self.inside((i, j))})
        return Map(self.size, self.walls & seen, self.hazards & seen, (self.all_coins - self.taken) & seen, seen)

    def percept(self):
        around = {d: next_square(self.place, d) for d in MOVES}
        return Percept(self.place, self.goal,
                       tuple(d for d, sq in around.items() if self.inside(sq) and sq not in self.walls),
                       tuple(d for d, sq in around.items() if sq in self.all_coins - self.taken),
                       tuple(d for d, sq in around.items() if sq in self.hazards), self.bumped, self.taken, self._view())

    def do(self, action):
        """Carry out one action and return the points for it."""
        if action not in MOVES and action != "STOP":
            raise ValueError(f"{action!r} is not an action. The actions are N, E, S, W and STOP. Did you replace every ... ?")
        if self.finished:
            return 0
        before, points, events = self.percept(), -self.cost, []
        slips, side, falls = self._random.random(), self._random.random(), self._random.random()
        way = action
        if action in MOVES and slips < self.slip:
            way = ("E", "W")[side >= .5] if action in "NS" else ("N", "S")[side >= .5]
            events.append("slip")
        self.bumped = False
        if way in MOVES:
            square = next_square(self.place, way)
            if not self.inside(square) or square in self.walls | self.glass:
                points -= BUMP
                self.bumps += 1
                self.bumped = True
                events.append("bump")
            else:
                self.place = square
                if square in self.hazards:
                    points -= HAZARD
                    self.hazards_hit += 1
                    events.append("hazard")
                    if falls < min(.9, 2 * self.slip):
                        points -= FALL
                        self.falls += 1
                        events.append("fall")
                if square in self.all_coins - self.taken:
                    points += COIN
                    self.taken |= {square}
                    events.append("coin")
                if square == self.goal:
                    points += GOAL
                    self.reached = True
                    events.append("goal")
        self.steps += 1
        self.score += points
        self.history.append((before, action, way, events))
        self.finished = self.reached or action == "STOP" or self.steps >= self.limit
        return points

    def trace(self, lines=8):
        """Print the first steps: percept, action, result."""
        for i, (p, action, _, events) in enumerate(self.history[:lines], 1):
            print(f"{i:>3}.  at {p.place}  free: {' '.join(p.free):<8} ->  {action:<5} {', '.join(events)}")
        if len(self.history) > lines:
            print(f"     ... and {len(self.history) - lines} more steps")


# ------------------------------------------------------------------ ready-made thinking (Chapter 3 explains how search works)
def cheapest_path(map, start, goal, price=lambda square: 1):
    """The cheapest way as a list of directions. price(square) says what one square costs. Unknown squares count as free."""
    w, h = map.size
    best, before, done = {start: 0}, {}, set()
    while True:
        open_squares = [s for s in best if s not in done]
        if not open_squares:
            return []
        here = min(open_squares, key=lambda s: (best[s], s[1] * w + s[0]))
        if here == goal:
            break
        done.add(here)
        for d in MOVES:
            there = next_square(here, d)
            if not (0 <= there[0] < w and 0 <= there[1] < h) or there in map.walls:
                continue
            total = best[here] + price(there)
            if total < best.get(there, float("inf")):
                best[there], before[there] = total, (here, d)
    way = []
    while here != start:
        here, d = before[here]
        way.append(d)
    return way[::-1]


def shortest_path(map, start, goal):
    """The way with the fewest steps, as a list of directions (breadth-first search)."""
    w, h = map.size
    before, queue = {start: None}, [start]
    for here in queue:
        if here == goal:
            way = []
            while before[here]:
                here, d = before[here]
                way.append(d)
            return way[::-1]
        for d in MOVES:
            there = next_square(here, d)
            if 0 <= there[0] < w and 0 <= there[1] < h and there not in before and there not in map.walls:
                before[there] = (here, d)
                queue.append(there)
    return []


@dataclass
class Plan:
    stops: tuple    # the coins it visits on the way
    value: float    # points it will collect: 50 for the goal, 15 for each coin
    cost: float     # points it expects to pay: steps and hazards
    path: list      # directions


def make_plans(map, percept, cost=1, slip=0.0):
    """Every plan worth a thought: go straight to the goal, or visit some coins first."""
    step, danger = cost / (1 - slip), HAZARD + FALL * min(.9, 2 * slip)
    price = lambda square: step + (danger if square in map.hazards else 0)
    coins, ways, plans = sorted(map.coins)[:4], {}, []

    def way(a, b):
        if (a, b) not in ways:
            path, here, total = cheapest_path(map, a, b, price), a, 0
            for d in path:
                here = next_square(here, d)
                total += price(here)
            ways[a, b] = (path, total) if path or a == b else None
        return ways[a, b]

    def build(stops, left):
        points = [percept.place, *stops, percept.goal]
        legs = [way(a, b) for a, b in zip(points, points[1:])]
        if all(legs):
            plans.append(Plan(tuple(stops), GOAL + COIN * len(stops), sum(c for _, c in legs), [d for p, _ in legs for d in p]))
        for i, coin in enumerate(left):
            build([*stops, coin], left[:i] + left[i + 1:])

    build([], coins)
    return plans


# ------------------------------------------------------------------ pictures
INK, SOFT, RULE, TEAL, RED, AMBER = "#1c2b4b", "#5c6c86", "#d5deea", "#0d8b8f", "#cb3347", "#b26a00"
FACE = "font-family:Segoe UI,Roboto,Noto Sans,system-ui,sans-serif"
COLOURS = {"reflex": ("R", "#e4572e"), "model": ("M", "#8e5bd8"), "memory": ("M", "#8e5bd8"), "goal": ("G", "#2f7fd6"), "utility": ("U", "#0f9d76"), "learn": ("L", "#c98a06")}
_esc = lambda text: html.escape(str(text), quote=True)


def _card(inner, title="", width=760):
    head = f"<div style='font-size:17px;font-weight:700;margin:0 0 8px'>{title}</div>" if title else ""
    display(HTML(f"<div style=\"{FACE};box-sizing:border-box;max-width:{width}px;color:{INK};background:#f4f7fb;border:1px solid {RULE};border-radius:14px;padding:14px 18px;margin:6px 0;line-height:1.45;font-size:15px\">{head}{inner}</div>"))


# The drawings are the ones of the simulations in the slides. One square is 44 units wide.
S = 44


def _robot(letter, colour, turns="", run=""):
    """The wheeled robot of Simulation 4, seen from above. It faces the way it goes."""
    r = 13
    body = (f"<rect x='{-r * .72:.1f}' y='{-r * 1.18:.1f}' width='{r * 1.44:.1f}' height='{r * .5:.1f}' rx='3' fill='#27365a'/><rect x='{-r * .72:.1f}' y='{r * .68:.1f}' width='{r * 1.44:.1f}' height='{r * .5:.1f}' rx='3' fill='#27365a'/>"
            f"<path d='M{-r} {-r * .6:.1f}Q{-r} {-r * .95:.1f} {-r * .6:.1f} {-r * .95:.1f}H{r * .5:.1f}Q{r * 1.25:.1f} {-r * .8:.1f} {r * 1.25:.1f} 0Q{r * 1.25:.1f} {r * .8:.1f} {r * .5:.1f} {r * .95:.1f}H{-r * .6:.1f}Q{-r} {r * .95:.1f} {-r} {r * .6:.1f}Z' fill='{colour}' stroke='#fff' stroke-width='1.6'/>"
            f"<path d='M{r * .76:.1f} {-r * .5:.1f}Q{r * 1.08:.1f} 0 {r * .76:.1f} {r * .5:.1f}' fill='none' stroke='#eaf7ff' stroke-width='3' stroke-linecap='round'/>")
    last = turns.split(";")[-1] if turns else "0"
    spin = f"<animateTransform attributeName='transform' type='rotate' calcMode='discrete' values='{turns}' {run}/>" if turns else ""
    return (f"<ellipse cx='2' cy='4' rx='19' ry='16' fill='#1c2b4b' opacity='.18'/><circle r='18' fill='{colour}' opacity='.2'/><g transform='rotate({last})'>{body}{spin}</g>"
            f"<text x='-1' y='5' text-anchor='middle' font-size='14' font-weight='800' fill='#fff'>{letter}</text>")


def _wall(x, y):
    return (f"<g transform='translate({x} {y})'><rect x='4' y='5' width='42' height='41' rx='4' fill='#1c2b4b' opacity='.16'/><rect x='1' y='24' width='42' height='19' rx='4' fill='#56657f'/><rect x='1' y='-5' width='42' height='35' rx='4' fill='#8b9ab0'/>"
            "<path d='M15 31v11M30 31v11' stroke='#44526b' stroke-width='1.5'/><path d='M5 -1.5H38' stroke='#b4c0d0' stroke-width='2' stroke-linecap='round'/></g>")


def _glass(x, y):
    return (f"<g transform='translate({x} {y})'><rect x='4' y='1' width='36' height='39' rx='3' fill='#a9def0' opacity='.5'/><path d='M10.6 27.3L24.6 7M18.5 32.6L33.4 11.4' stroke='#fff' stroke-width='3' stroke-linecap='round'/>"
            "<rect x='4' y='1' width='36' height='39' rx='3' fill='none' stroke='#c0412b' stroke-width='2' stroke-dasharray='5 4'/></g>")


def _water(x, y):
    return (f"<g transform='translate({x} {y})'><ellipse cx='20' cy='23' rx='16.7' ry='12' fill='#4b9fc9'/><ellipse cx='28' cy='27.3' rx='12' ry='8.8' fill='#4b9fc9'/><ellipse cx='16' cy='19' rx='6.6' ry='2.6' fill='#c6e8f6'/><ellipse cx='29' cy='26.4' rx='4' ry='1.6' fill='#c6e8f6'/></g>")


FLAG = ("<ellipse cx='1' cy='14' rx='10' ry='3.5' fill='#1c2b4b' opacity='.2'/><path d='M-7 14V-15' stroke='#33415f' stroke-width='3' stroke-linecap='round'/><path d='M-6 -15L15 -9L-6 1Z' fill='#1d8a5b'/>"
        "<path d='M0 -12.5l1.4 2.8 3 .4-2.2 2.1.6 3L0 -5.6l-2.8 1.4.6-3-2.2-2.1 3-.4z' fill='#ffe08a'/>")
HOME = "<rect x='-14' y='-12' width='28' height='24' rx='6' fill='none' stroke='#7f8ea6' stroke-width='2' stroke-dasharray='5 4'/><path d='M-7 3V-2L0 -8L7 -2V3Z' fill='#7f8ea6'/>"
MONEY = "<ellipse cx='0' cy='6.5' rx='9' ry='4' fill='#1c2b4b' opacity='.18'/><circle cy='1' r='8.5' fill='#b27a17'/><circle cy='-1' r='8.5' fill='#f4c542'/><circle cy='-1' r='5.6' fill='none' stroke='#d39a1f' stroke-width='1.6'/>"


def board(campus, size=48, letter="", colour=TEAL, speed=.28, fog=None, floor="", robot=True):
    """The campus from above, with a replay of the run. Click the picture to see it again."""
    w, h = campus.size
    n, key = len(campus.history), "b" + uuid.uuid4().hex[:8]
    fog = campus.sees != "map" if fog is None else fog
    run = f"dur='{max(1, n) * speed:.2f}s' begin='0s;{key}.click' fill='freeze'"
    centre = lambda sq: (sq[0] * S + S / 2, sq[1] * S + S / 2)
    put = lambda sq, drawing: "<g transform='translate({:.0f} {:.0f})'>{}</g>".format(*centre(sq), drawing)
    out = [f"<svg id='{key}' width='{w * size}' height='{h * size}' viewBox='0 0 {w * S} {h * S}' style='border-radius:10px;cursor:pointer;max-width:100%;height:auto'>"]
    out += [f"<rect x='{x * S}' y='{y * S}' width='{S}' height='{S}' fill='{'#ebe4d4' if (x + y) % 2 else '#f2ecdf'}'/>" for y in range(h) for x in range(w)]
    out += [_water(x * S, y * S) for x, y in campus.hazards] + [put(campus.start, HOME)]
    got, first_seen = {}, {}
    for i, (p, _, _, events) in enumerate(campus.history):
        for sq in (p.view.seen if p.view else ()):
            first_seen.setdefault(sq, i)
        if "coin" in events:
            got[(campus.history[i + 1][0].place if i + 1 < n else campus.place)] = i + 1
    for sq in campus.all_coins:
        fade = f"<animate attributeName='opacity' calcMode='discrete' values='1;0' keyTimes='0;{got[sq] / n:.4f}' {run}/>" if sq in got else ""
        out.append(put(sq, f"<g opacity='{0 if sq in got else 1}'>{MONEY}{fade}</g>"))
    out += [_wall(x * S, y * S) for x, y in sorted(campus.walls, key=lambda sq: sq[1])] + [_glass(x * S, y * S) for x, y in campus.glass]
    last = campus.percept().view.seen
    if fog:
        cover, hatch = [], []
        for sq in ((x, y) for y in range(h) for x in range(w)):
            seen = first_seen.get(sq, n if sq in last else None)
            if seen == 0 or (seen is not None and not n):
                continue
            fade = f"<animate attributeName='opacity' calcMode='discrete' values='1;0' keyTimes='0;{seen / n:.4f}' {run}/>" if seen else ""
            x, y, veil = sq[0] * S, sq[1] * S, f"<g opacity='{0 if seen is not None else 1}'>"
            cover.append(f"{veil}<rect x='{x}' y='{y - 5}' width='{S + .5}' height='{S + 5.5}' fill='#dbe3ed'/>{fade}</g>")
            hatch.append(f"{veil}<path d='M{x} {y + 22}L{x + 22} {y}M{x} {y + 44}L{x + 44} {y}M{x + 22} {y + 44}L{x + 44} {y + 22}' stroke='#b9c6d8' stroke-width='1.3'/>{fade}</g>")
        out += cover + hatch
    out.append(put(campus.goal, FLAG))                # the address is known, also when the square is still unseen
    out.append(floor)                                 # Lab 4 draws the learned directions here
    way = [centre(p.place) for p, *_ in campus.history] + [centre(campus.place)]
    if n:
        out.append(f"<polyline fill='none' stroke='{colour}' stroke-width='4' stroke-opacity='.5' stroke-linejoin='round' stroke-linecap='round' points='" + " ".join(f"{x:.0f},{y:.0f}" for x, y in way) + "'/>")
    for i, (p, _, went, events) in enumerate(campus.history):
        if "bump" in events and i < 200:
            (x, y), (dx, dy) = centre(p.place), MOVES[went]
            x, y = min(max(x + dx * S * .5, 8), w * S - 8), min(max(y + dy * S * .5, 8), h * S - 8)
            out.append(f"<g opacity='1'><path d='M{x - 5:.0f} {y - 5:.0f} l10 10 m0 -10 l-10 10' stroke='{RED}' stroke-width='4' stroke-linecap='round'/><animate attributeName='opacity' calcMode='discrete' values='0;1' keyTimes='0;{(i + 1) / n:.4f}' {run}/></g>")
    move, turns = "", ""
    if n:
        angle = {"E": 0, "S": 90, "W": 180, "N": 270}
        turns = ";".join(str(angle.get(went, 0)) for _, _, went, _ in campus.history)
        move = f"<animateTransform attributeName='transform' type='translate' values='{';'.join(f'{x:.0f},{y:.0f}' for x, y in way)}' {run}/>"
    x, y = way[-1]
    out.append(f"<g transform='translate({x:.0f},{y:.0f})'>{_robot(letter, colour, turns, run)}{move}</g></svg>" if robot else "</svg>")
    return "".join(out)


def _style(name):
    for key, look in COLOURS.items():
        if key in name.lower():
            return look
    return (name[:1].upper() or "•"), TEAL


def _ending(campus):
    return "reached the goal" if campus.reached else "stopped before the goal" if campus.steps < campus.limit and campus.finished else "not started" if not campus.steps else f"still on the way after {campus.steps} steps"


def _numbers(campus):
    return f"{campus.steps} steps &nbsp;·&nbsp; {campus.bumps} bump{'' if campus.bumps == 1 else 's'} &nbsp;·&nbsp; score <b>{campus.score:g}</b>"


def look(map="trap", title="The campus", **settings):
    """Show a campus before the robot starts."""
    _card(board(Campus(map, **settings)), title)


def _new(robot, campus):
    """A fresh robot for every run. A class is built, a function is used as it is."""
    if not inspect.isclass(robot):
        return robot
    known = inspect.signature(robot.__init__).parameters
    return robot(**{k: v for k, v in (("cost", campus.cost), ("slip", campus.slip)) if k in known})


def drive(robot, map="trap", **settings):
    """One run: sense, decide, act, until the campus says it is finished."""
    campus = Campus(map, **settings)
    mind = _new(robot, campus)
    while not campus.finished:
        campus.do(mind(campus.percept()))
    return campus


def watch(robot, map="trap", title="", **settings):
    """Run a robot and replay what it did."""
    waiting = _open(robot)
    if waiting:
        return print(f"TODO     {waiting} Then run this cell again.")
    try:
        campus = drive(robot, map, **settings)
    except Exception as error:
        return print(f"The robot could not drive. {type(error).__name__}: {error}")
    name = title or getattr(robot, "__name__", "robot").replace("_", " ")
    letter, colour = _style(name)
    _card(f"<div style='margin:-4px 0 8px;font-size:14px;color:{SOFT}'>{_ending(campus)} &nbsp;·&nbsp; {_numbers(campus)} &nbsp;·&nbsp; click the picture to play it again</div>" + board(campus, letter=letter, colour=colour), _esc(name))
    return campus


def table(rows, head, first="Agent", title="", width=760, note=""):
    """A plain table. rows: (name, value, value, ...)."""
    cell = f"padding:6px 12px;border-top:1px solid {RULE}"
    top = "".join(f"<td style='padding:4px 12px;color:{SOFT};font-size:13.5px;text-align:{'left' if not i else 'right'}'>{h}</td>" for i, h in enumerate([first, *head]))
    body = "".join("<tr style='background:none'>" + "".join(f"<td style='{cell};text-align:{'left' if not i else 'right'};{'font-weight:700;white-space:nowrap' if not i else ''}'>{v}</td>" for i, v in enumerate(row)) + "</tr>" for row in rows)
    foot = f"<div style='color:{SOFT};font-size:14px;margin-top:8px'>{note}</div>" if note else ""
    _card(f"<div style='overflow-x:auto'><table style='border-collapse:collapse;font-size:15px;color:{INK};background:none;margin:0'><tr style='background:none'>{top}</tr>{body}</table></div>{foot}", title, width)


def _dot(name):
    return f"<span style='display:inline-block;width:11px;height:11px;border-radius:50%;background:{_style(name)[1]};margin-right:8px'></span>{_esc(name)}"


def race(robots, map="trap", title="", pictures=True, **settings):
    """All robots get the same campus. Draws every run and one table, with the same columns as Simulation 4."""
    runs, rows = {}, []
    for name, robot in robots.items():
        waiting = _open(robot)
        if waiting:
            print(f"TODO     {name}: {waiting}")
            continue
        try:
            runs[name] = drive(robot, map, **settings)
        except Exception as error:
            print(f"{name}: not ready yet. {type(error).__name__}: {error}")
    if not runs:
        return None
    if pictures:
        small = "".join(f"<figure style='margin:0;width:264px'><figcaption style='font-size:14px;margin:0 0 4px'><b>{_dot(name)}</b><br><span style='color:{SOFT}'>{_ending(c)}</span></figcaption>{board(c, 26.4, *_style(name))}</figure>" for name, c in runs.items())
        _card(f"<div style='display:flex;flex-wrap:wrap;gap:14px 16px'>{small}</div><div style='color:{SOFT};font-size:13.5px;margin-top:8px'>Click a picture to play it again.</div>", title or "The same campus for every robot", 900)
    for name, c in runs.items():
        rows.append((_dot(name), "yes" if c.reached else "<span style='color:#cb3347'>no</span>", c.steps, c.coins, c.hazards_hit, c.bumps, f"<b>{c.score:g}</b>"))
    table(rows, ["Reached goal", "Steps", "Coins", "Hazards", "Bumps", "Score"], title="" if pictures else title)
    return runs


def average(robots, map="trap", runs=20, title="", **settings):
    """The same robots, many runs. With slippery ground every run is a little different."""
    rows = []
    for name, robot in robots.items():
        waiting = _open(robot)
        if waiting:
            print(f"TODO     {name}: {waiting}")
            continue
        done = [drive(robot, map, seed=seed, **settings) for seed in range(runs)]
        mean = lambda value: sum(value(campus) for campus in done) / runs
        rows.append((_dot(name), f"{sum(c.reached for c in done)} of {runs}", f"{mean(lambda c: c.steps):.1f}", f"{mean(lambda c: c.hazards_hit):.1f}", f"{mean(lambda c: c.bumps):.1f}", f"<b>{mean(lambda c: c.score):.1f}</b>"))
    table(rows, ["Reached goal", "Steps", "Hazards", "Bumps", "Average score"], title=title or f"The average of {runs} runs")


# ------------------------------------------------------------------ the simulations of the slides, inside the notebook
_PAGES = {}        # filled at the end of this file


def _page(key):
    return zlib.decompress(base64.b64decode(_PAGES[key])).decode()


def _frame(page, title, height):
    display(HTML(f"<iframe title='{title}' style='width:100%;min-width:320px;height:{height}px;border:1px solid #d4e4ee;border-radius:14px;background:#f0f7fa' allow='clipboard-write' srcdoc=\"" + html.escape(page, quote=True) + "\"></iframe>"
                 "<script>try{google.colab.output.setIframeHeight(0,true,{maxHeight:4000})}catch(e){}</script>"))


def simulator(number, mode=""):
    """Open a simulation from the lecture slides right here. It runs in your browser and needs no internet."""
    page = _page(number)
    if mode:
        page = page.replace("data-demo=", f"data-mode='{mode}' data-demo=", 1)
    _frame(page, f"Simulation {number}", 1100)


_QUESTIONS = ""    # the four questions of this lab, filled at the end of this file


def checkpoint(number):
    """The four questions at the end of the lab, the same ones as in the slides."""
    _frame(_page("quiz").replace(">QUESTIONS<", ">" + _QUESTIONS + "<", 1), f"Checkpoint of Lab {number}", 900)


# ------------------------------------------------------------------ checks
_done = {}


def _open(*parts):
    """A sentence when the student's code still has three dots in it, else an empty text."""
    count = 0
    for part in parts:
        for function in ([f for f in vars(part).values() if inspect.isfunction(f)] if inspect.isclass(part) else [part]):
            try:
                source = textwrap.dedent(inspect.getsource(function))
                count += sum(k.type == tokenize.OP and k.string == "..." for k in tokenize.generate_tokens(io.StringIO(source).readline))
            except Exception:              # no source to read: the test itself still finds the mistake
                pass
    return f"{count} TODO {'line is' if count == 1 else 'lines are'} still open. Replace the three dots." if count else ""


def _result(task, problem, praise, waiting=""):
    _done[task] = not problem and not waiting
    mark, colour, text = ("TODO", AMBER, waiting) if waiting else ("Not yet", RED, problem) if problem else ("Done", TEAL, praise)
    _card(f"<div style='display:flex;gap:12px;align-items:flex-start'><span style='flex:none;background:{colour};color:#fff;font-weight:700;font-size:14px;border-radius:20px;padding:2px 13px'>{mark}</span><span><b>{task}.</b> {_esc(text)}</span></div>")


def _check(task, test, praise, *parts):
    waiting = _open(*parts)
    problem = None
    if not waiting:
        try:
            problem = test()
        except NameError as error:
            name = getattr(error, "name", "") or ""
            problem = f'an action is text, so write it in quotes: "{name}"' if name in MOVES or name == "STOP" else f"your code stopped with {type(error).__name__}: {error}"
        except Exception as error:
            problem = f"your code stopped with {type(error).__name__}: {error}"
    return _result(task, problem, praise, waiting)


def report(lab, tasks):
    """The last cell of every lab: which code tasks are finished?"""
    table([(task, "done" if _done.get(task) else "<span style='color:#b26a00'>open</span>") for task in tasks], ["Status"], "Code task", f"Report: {lab}", 520,
          "The table shows only the code. Your marks also depend on your predictions, observations and explanations.")

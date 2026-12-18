# ------------------------------------------------------------------ Lab 5
def new_campus(number, walls=18, glass=0, size=(10, 7)):
    """A campus that nobody has seen before. A way to the goal always exists, and it is never a straight line."""
    dice, (w, h) = random.Random(number), size
    while True:
        signs = [["."] * w for _ in range(h)]
        start, goal = (0, dice.randrange(h)), (w - 1, dice.randrange(h))
        free = [(x, y) for x in range(w) for y in range(h) if (x, y) not in (start, goal)]
        dice.shuffle(free)
        for i, (x, y) in enumerate(free[:walls + glass]):
            signs[y][x] = "#" if i < walls else "?"
        signs[start[1]][start[0]], signs[goal[1]][goal[0]] = "S", "G"
        text = "\n".join("".join(row) for row in signs)
        if len(_best_way(text)) >= w + 3:
            return text


def _best_way(text):
    campus = Campus(text)
    return shortest_path(Map(campus.size, campus.walls | campus.glass), campus.start, campus.goal)


PRACTICE = [new_campus(i) for i in range(20)]
NEW = {
    "glass": [new_campus(500 + i, glass=2) for i in range(20)],
    "large": [new_campus(900 + i, walls=60, size=(16, 11)) for i in range(20)],
}
GLASS = [new_campus(700 + i, walls=15, glass=5) for i in range(20)]
WET = """
..........
.##.##.##.
.#......#.
S..~~.~~.G
.#.####.#.
.#......#.
.########."""
SCHOOL = """
S....#....
.###.#.##.
...#...#..
##.#.###.#
...#...#..
.#####.##.
.......#.G"""
REBUILT = """
S....#....
.###...##.
...#.#.#..
##.#.###.#
...#...#..
.###.#.##.
.......#.G"""


def _trips(robot, maps, **settings):
    return [drive(robot, m, seed=i, **settings) for i, m in enumerate(maps)]


def _trial(robot, tests, title):
    """Rows: the condition, how often the robot arrives, how many steps it walks. Then one trip that failed."""
    waiting = _open(robot)
    if waiting:
        return print(f"TODO     {waiting} Then run this cell again.")
    rows, failed = [], None
    for name, maps, settings in tests:
        try:
            trips = _trips(robot, maps, **settings)
        except Exception as error:
            return print(f"The robot could not drive. {type(error).__name__}: {error}")
        good = [(t, len(_best_way(m))) for t, m in zip(trips, maps) if t.reached]
        mean = lambda values: f"{sum(values) / len(values):.1f}" if values else "–"
        rows.append((name, f"<b>{len(good)} of {len(trips)}</b>", mean([t.steps for t, _ in good]), mean([t.steps - best for t, best in good]), mean([t.bumps for t in trips])))
        failed = failed or next(((name, t) for t in trips if not t.reached), None)
    table(rows, ["Arrives", "Steps", "Longer than the best way", "Bumps"], "Condition", title, 820, "Steps count only the trips that arrive.")
    if failed:
        name, trip = failed
        _card(f"<div style='margin:-4px 0 8px;font-size:14px;color:{SOFT}'>{_esc(name)}: {_ending(trip)} &nbsp;·&nbsp; {trip.bumps} bump{'' if trip.bumps == 1 else 's'} &nbsp;·&nbsp; click the picture to play it again</div>"
              + board(trip, 48 if trip.size[0] < 12 else 32, letter="?", colour=RED, speed=.2), "One trip that failed")


def test_1(architectures):
    """Twenty unknown mazes, and the robot sees only the next squares."""
    if not isinstance(architectures, (list, tuple)) or not architectures or ... in architectures:
        return print("TODO     Write the architectures in square brackets, for example [ReflexRobot, ModelRobot].")
    for robot in architectures:
        _trial(robot, [("20 unknown mazes", PRACTICE, {"sees": "near"}), ("NEW: 20 mazes with 2 glass walls", NEW["glass"], {"sees": "near"})], _dot(robot.__name__))


def test_2(Robot, my_measure, danger):
    """The same robot with different prices for a hazard square, on wet, dry and very wet ground."""
    waiting = _open(my_measure)
    if waiting:
        return print(f"TODO     {waiting}")
    weather = {"wet (slips 20%)": .2, "NEW: dry": 0, "NEW: ice (slips 35%)": .35}
    results = {}
    for price in danger:
        robot = type("Robot", (Robot,), {"danger": price})
        for name, slip in weather.items():
            trips = [drive(robot, WET, seed=i, slip=slip) for i in range(100)]
            results[price, name] = [sum(value) / 100 for value in ([t.steps for t in trips], [t.falls for t in trips], [my_measure(t) for t in trips])]
    top = {name: max(results[price, name][2] for price in danger) for name in weather}
    cell = lambda price, name: f"<b style='color:{TEAL}'>{results[price, name][2]:.1f} ★</b>" if results[price, name][2] == top[name] else f"{results[price, name][2]:.1f}"
    table([(f"danger = {price}", f"{results[price, 'wet (slips 20%)'][0]:.1f}", f"{results[price, 'wet (slips 20%)'][1]:.2f}", *(cell(price, name) for name in weather)) for price in danger],
          ["Steps, wet", "Falls, wet", *(f"My measure, {name}" for name in weather)], "The robot", "100 trips for every number", 900, "★ the best value of danger for this weather")
    best = max(danger, key=lambda price: results[price, "wet (slips 20%)"][2])
    watch(type("Robot", (Robot,), {"danger": best}), WET, f"One trip on wet ground with danger = {best}", slip=.2, seed=3)


def test_3(Robot):
    """Campuses with dead ends, then larger ones."""
    _trial(Robot, [("20 campuses with dead ends", PRACTICE, {}), ("NEW: 20 larger campuses", NEW["large"], {"limit": 100})], "The robot that loops")


def test_4(Robot):
    """Glass walls that the sensors do not see, then glass walls on slippery ground."""
    _trial(Robot, [("20 campuses with 5 glass walls", GLASS, {}), ("NEW: the same, but slippery (20%)", GLASS, {"slip": .2})], "The robot and the glass walls")


def _by_experience(Q):
    def robot(percept):
        guesses = Q.get((percept.place, percept.taken), dict.fromkeys(MOVES, 0))
        return max(guesses, key=guesses.get)
    return robot


def test_5(settings):
    """Train ten robots on one campus. Then the campus is rebuilt."""
    if any(value is ... for value in settings.values()):
        return print("TODO     Replace the three dots with numbers.")
    if settings["tries"] > 100:
        return print("Not yet  Practice is expensive: 100 practice runs are the limit.")
    count = lambda tables, map: f"<b>{sum(drive(_by_experience(Q), map).reached for Q in tables)} of 10</b>"
    trained = [practise(SCHOOL, seed=seed, **settings) for seed in range(1, 11)]
    again = [practise(REBUILT, seed=seed, Q=Q, **{**settings, "tries": 20}) for seed, Q in enumerate(trained, 1)]
    fresh = [practise(REBUILT, seed=seed, **{**settings, "tries": 20}) for seed in range(1, 11)]
    table([(f"After {settings['tries']} practice runs", count(trained, SCHOOL)), ("NEW: the campus is rebuilt, no new practice", count(trained, REBUILT)),
           ("NEW: rebuilt, then 20 more practice runs", count(again, REBUILT)), ("For comparison: a beginner after 20 runs there", count(fresh, REBUILT))], ["Robots that arrive"], "Test", "Ten learning robots", 640)
    watch(_by_experience(trained[0]), SCHOOL, "Learning robot 1 after the practice")


def poster(group=..., challenge=..., architecture=..., measure=..., result=..., limitation=...):
    """The card for the presentation."""
    fields = {"Our problem": challenge, "Our architecture, and why": architecture, "How we measure success": measure, "What we measured": result, "Where it still fails": limitation}
    if group is ... or any(v is ... or not str(v).strip() for v in fields.values()):
        return print("TODO     Replace all three dots with a short text in quotes.")
    colours = ["#e4572e", "#8e5bd8", "#2f7fd6", "#0f9d76", "#c98a06"]
    body = "".join(f"<div style='border-left:5px solid {c};padding:4px 14px;margin:10px 0'><div style='font-size:13.5px;color:{SOFT}'>{k}</div><div style='font-size:18px'>{_esc(v)}</div></div>" for (k, v), c in zip(fields.items(), colours))
    _card(body, _esc(group), 860)

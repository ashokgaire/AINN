# ------------------------------------------------------------------ Lab 4
import gymnasium as gym
import matplotlib.pyplot as plt
import numpy as np

ACTIONS = list(MOVES)                       # 0 = N, 1 = E, 2 = S, 3 = W
UNKNOWN = """
..#..#....
..#..#.##.
.....#..#.
S.#..#...G
..##.#.#..
.#...#~#..
.#.#......"""
WITH_DOOR = UNKNOWN.replace("S.#..#...G", "S.#......G")


class UnknownCampus(gym.Env):
    """The campus as a Gymnasium environment. The robot gets the number of its square and points, nothing else."""

    def __init__(self, goal=50, step=-1, bump=-5, hazard=-4, door=False, limit=100):
        self.campus = Campus(WITH_DOOR if door else UNKNOWN)
        self.points = {"goal": goal, "step": step, "bump": bump, "hazard": hazard}
        self.limit = limit
        self.width, height = self.campus.size
        self.observation_space = gym.spaces.Discrete(self.width * height)
        self.action_space = gym.spaces.Discrete(4)
        self.reset()

    def _state(self):
        return self.square[1] * self.width + self.square[0]

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.square, self.moves = self.campus.start, 0
        return self._state(), {}

    def step(self, action):
        there, reward, event = next_square(self.square, ACTIONS[int(action)]), self.points["step"], "step"
        if self.campus.inside(there) and there not in self.campus.walls:
            self.square = there
            if there in self.campus.hazards:
                reward, event = reward + self.points["hazard"], "hazard"
        else:
            reward, event = reward + self.points["bump"], "bump"
        self.moves += 1
        ended = self.square == self.campus.goal
        if ended:
            reward, event = reward + self.points["goal"], "goal"
        return self._state(), reward, ended, self.moves >= self.limit and not ended, {"event": event}


def _best(Q, state):
    """The best known action. If several are equally good, take one of them at random."""
    return int(random.choice(np.flatnonzero(Q[state] == Q[state].max())))


def _run(Q, env):
    state, _ = env.reset()
    points, finished, ended = 0, False, False
    while not finished:
        state, reward, ended, cut_off, _ = env.step(_best(Q, state))
        points, finished = points + reward, ended or cut_off
    return ended, env.moves, points


def test_robot(tables, runs=100):
    """Test trained robots: no curiosity, no learning, 100 trips each. tables: {name: Q}"""
    rows = []
    for name, Q in tables.items():
        trips = [_run(Q, UnknownCampus()) for _ in range(runs)]
        rows.append((_esc(name), f"{sum(t[0] for t in trips)} of {runs}", f"{np.mean([t[1] for t in trips]):.1f}", f"<b>{np.mean([t[2] for t in trips]):.1f}</b>"))
    table(rows, ["Parcels delivered", "Steps per trip", "Points per trip"], "Robot", f"{runs} test trips: only the best known move, no practice", 640)


def show_route(Q, title="One trip after the practice", door=False):
    """Drive one trip with the best known moves, and draw the direction that the robot prefers on every square."""
    campus = Campus(WITH_DOOR if door else UNKNOWN, limit=60)
    while not campus.finished:
        x, y = campus.place
        campus.do(ACTIONS[_best(Q, y * 10 + x)])
    turn, marks, top = {0: 270, 1: 0, 2: 90, 3: 180}, "", max(1.0, float(Q.max()))
    for state in np.flatnonzero(Q.any(axis=1)):
        sq = (int(state) % 10, int(state) // 10)
        if sq in campus.walls or sq == campus.goal:
            continue
        marks += (f"<rect x='{sq[0] * S}' y='{sq[1] * S}' width='{S}' height='{S}' fill='#c98a06' opacity='{.42 * max(0, float(Q[state].max())) / top:.2f}'/>"
                  f"<path d='M-9 0H5M-1 -6L6 0L-1 6' fill='none' stroke='#8a5a00' stroke-width='3' stroke-linecap='round' stroke-linejoin='round' opacity='.75' transform='translate({sq[0] * S + S / 2} {sq[1] * S + S / 2}) rotate({turn[int(Q[state].argmax())]})'/>")
    _card(f"<div style='margin:-4px 0 8px;font-size:14px;color:{SOFT}'>{_ending(campus)} &nbsp;·&nbsp; {_numbers(campus)} &nbsp;·&nbsp; arrows: its favourite move on each square, darker means more points ahead</div>"
          + board(campus, letter="L", colour="#c98a06", floor=marks), _esc(title))


def smooth(values, window=10):
    """The average of the last 10 values, so that the curve is easier to read."""
    return [float(np.mean(values[max(0, i - window + 1):i + 1])) for i in range(len(values))]


def _first_five(steps, limit=100):
    """The first practice run that starts five deliveries in a row."""
    good = [s < limit for s in steps]
    return next((i + 1 for i in range(len(good) - 4) if all(good[i:i + 5])), None)


SETTINGS = {"alpha": (0.5, "learning rate"), "curiosity": (0.2, "curiosity"), "goal": (50, "points for the goal"), "bump": (-5, "points for a bump"), "episodes": (300, "practice runs")}


def experiment(name, values, robots=10):
    """Train 10 new robots for every value with the student's train(), and compare them with measures that stay fair."""
    import __main__ as notebook
    train = getattr(notebook, "train", None)
    if train is None or _open(train, notebook.choose, notebook.learn) or not all(_done.get(f"Task {n}") for n in (1, 2, 3)):
        return print("Finish the Tasks 1, 2 and 3 first (the checks must show Done), then run this cell again.")
    if name not in SETTINGS:
        return print(f"{name} is not a setting. Use {', '.join(SETTINGS)}.")
    colours, rows = ["#2f7fd6", "#c98a06", "#8e5bd8", "#0f9d76", "#e4572e"], []
    figure, axis = plt.subplots(figsize=(8.6, 3.2))
    for value, colour in zip(values, colours):
        world = {name: value} if name in ("goal", "bump") else {}
        how = {name: value} if name in ("alpha", "curiosity", "episodes") else {}
        runs, trips = [], []
        for seed in range(robots):
            random.seed(seed)
            Q, _, steps = train(UnknownCampus(**world), **{"episodes": 300, **how})
            runs.append(steps)
            trips.append(_run(Q, UnknownCampus(**world)))
        firsts = [_first_five(s) for s in runs]
        found = sorted(f for f in firsts if f)
        good = [t for t in trips if t[0]]
        rows.append((f"<span style='display:inline-block;width:14px;height:4px;border-radius:2px;background:{colour};margin-right:8px;vertical-align:middle'></span>{name} = {value}",
                     f"run {found[len(found) // 2]}" if len(found) > robots // 2 else "never", f"{np.mean([s[-20:] for s in runs]):.0f}", f"{len(good)} of {robots}", f"{np.mean([t[1] for t in good]):.0f}" if good else "no arrival", f"{np.mean([t[2] for t in trips]):.0f}"))
        axis.plot(smooth(np.mean(runs, axis=0)), color=colour, linewidth=2, label=f"{name} = {value}")
    axis.set(title=f"Steps per practice run, average of {robots} robots", xlabel="practice run", ylabel="steps (100 = gave up)", ylim=(0, 105))
    axis.spines[["top", "right"]].set_visible(False)
    axis.grid(axis="y", alpha=.25)
    axis.legend(frameon=False)
    plt.show()
    table(rows, ["Five deliveries in a row, from", "Steps per run at the end of practice", "Test: robots that arrive", "Test: steps", "Test: points"], "Setting", f"Experiment: {SETTINGS[name][1]}", 900, "The test uses only the best known moves. The points are counted with the setting of the same row. If a line is missing in the picture, it lies under another one.")


def door_experiment(values=(0, 0.2, 0.5), robots=20):
    """Robots that know the campus. Then a door opens on a shorter way, and they practise 300 runs more."""
    import __main__ as notebook
    if not all(_done.get(f"Task {n}") for n in (1, 2, 3)):
        return print("Finish the Tasks 1, 2 and 3 first, then run this cell again.")
    rows = []
    for value in values:
        short = 0
        for seed in range(robots):
            random.seed(seed)
            Q, _, _ = notebook.train(UnknownCampus(), 300)
            Q, _, _ = notebook.train(UnknownCampus(door=True), 300, curiosity=value, Q=Q)
            short += _run(Q, UnknownCampus(door=True))[1] == 11
        rows.append((f"curiosity = {value}", f"{short} of {robots}"))
    table(rows, ["Robots that use the door (11 steps, not 17)"], "Setting", "A door opens", 560)


def check_1(choose):
    def test():
        Q = np.zeros((70, 4))
        Q[12] = [1, 5, 2, 0]
        if any(choose(Q, 12, 0) != 1 for _ in range(50)):
            return "without curiosity it must take the action with the highest guess. Line 2: np.argmax(Q[state])"
        seen = {int(choose(Q, 12, 1)) for _ in range(300)}
        if seen != {0, 1, 2, 3}:
            return f"with full curiosity all four actions 0, 1, 2 and 3 must appear, but I saw {sorted(seen)}. Line 1: random.randrange(4)"
        return None
    return _check("Task 1", test, "Mostly the best known action, sometimes a new one.", choose)


def check_2(learn):
    def test():
        Q = np.zeros((70, 4))
        Q[5] = [0, 0, 10, 0]
        Q[4, 1] = 4
        learn(Q, 4, 1, -1, 5, 0.5)
        want = 4 + .5 * (-1 + .95 * 10 - 4)
        if Q[4, 1] == 4:
            return "the guess did not change. Line 2 must write into Q[state, action]"
        if abs(Q[4, 1] - want) > 1e-9:
            return f"guess 4, reward -1, best next guess 10 and alpha 0.5 should give {want}, but your table has {Q[4, 1]:g}. Line 1: got - guess. Line 2: guess + alpha * surprise"
        return None
    return _check("Task 2", test, "Guess 4, got 8.5: the new guess is 6.25.", learn)


def check_3(train):
    def test():
        random.seed(0)
        Q, points, steps = train(UnknownCampus(), 120)
        if not Q.any():
            return "the table Q is still empty after the practice. Line 2 must call learn( ) in every step"
        if len(points) != 120:
            return "there must be one number of points for every practice run"
        ended, moves, _ = _run(Q, UnknownCampus())
        return None if ended else "after 120 practice runs the robot still does not arrive. Line 1: choose(Q, state, curiosity)"
    return _check("Task 3", test, "After 120 practice runs the robot delivers.", train)

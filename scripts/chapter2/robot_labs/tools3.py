# ------------------------------------------------------------------ Lab 3
def practise(map="trap", tries=300, seed=1, alpha=.5, curiosity=.2, Q=None, **settings):
    """Let the learning robot try a campus many times. Lab 4 shows how this works."""
    dice, Q = random.Random(seed), {square: dict(guesses) for square, guesses in (Q or {}).items()}
    row = lambda campus: Q.setdefault((campus.place, campus.taken), dict.fromkeys(MOVES, 0.0))
    for n in range(tries):
        campus = Campus(map, seed=seed * 1000 + n, **settings)
        while not campus.finished:
            here = row(campus)
            top = max(here.values())
            move = dice.choice(list(MOVES)) if dice.random() < curiosity else dice.choice([d for d in here if here[d] == top])
            points = campus.do(move)
            later = 0 if campus.reached else max(row(campus).values())
            here[move] += alpha * (points + .95 * later - here[move])
    return Q


def race_all(robots, map="trap", tries=300, pictures=True, title="", **settings):
    """All five robots on the same campus. The learning robot may practise there first."""
    for robot in robots.values():
        if inspect.isclass(robot) and hasattr(robot, "Q"):
            robot.Q = practise(map, tries, **{k: v for k, v in settings.items() if k in ("cost", "slip")})
    return race(robots, map, title or f"Campus: {map if map in MAPS else 'your own'}, after {tries} practice runs of the learning robot", pictures, **settings)


def _on(robot, want, map, hint):
    """Does the robot drive like the one in Simulation 4?"""
    campus = drive(robot, map)
    return None if (campus.reached, campus.steps, campus.score) == want else f"on the campus '{map}' it needs {campus.steps} steps and gets {campus.score:g} points. In Simulation 4 it is {want[1]} steps and {want[2]} points. {hint}"


def check_1(robot):
    def test():
        if robot(Percept((0, 0), (5, 0), ("E", "S"), coins=("S",))) != "S":
            return "a coin lies in the south, but the robot does not go there. percept.coins is a list of directions: take the first one, percept.coins[0]"
        return _on(robot, (True, 9, 33), "hazard", "")
    return _check("Reflex robot", test, "Coin first, otherwise the first open direction.", robot)


def check_2(Robot):
    def test():
        robot = Robot()
        robot.visits[(1, 0)] = 2
        if robot(Percept((0, 0), (5, 0), ("E", "S"))) != "S":
            return "east was visited twice, so south should win. The line needs 3 * self.visits[square]"
        return _on(Robot, (True, 17, 33), "trap", "The line must add up the visits and the distance.")
    return _check("Memory robot", test, "It leaves the trap in 17 steps, like M in Simulation 4.", Robot)


def check_3(Robot):
    return _check("Goal robot", lambda: _on(Robot, (True, 13, 37), "trap", "The robot needs the first step of the path: path[0]."), "It plans around the trap in 13 steps, like G in Simulation 4.", Robot)


def check_4(Robot):
    return _check("Utility robot", lambda: _on(Robot, (True, 21, 59), "coins", "Utility is what a plan earns minus what it costs: plan.value - plan.cost."), "It brings both coins and gets 59 points, like U in Simulation 4.", Robot)


def check_5(Robot):
    def test():
        robot = Robot()
        robot.Q = {((0, 0), frozenset()): {"N": -4.0, "E": 7.5, "S": 2.0, "W": -1.0}}
        if robot(Percept((0, 0), (5, 0), ("E", "S"))) != "E":
            return "the guess for east is the highest (7.5), so it must go east. The line needs guesses[direction]"
        return None
    return _check("Learning robot", test, "It takes the direction with the highest guess.", Robot)

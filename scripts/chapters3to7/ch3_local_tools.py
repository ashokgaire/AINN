# ------------------------------------------------------------------ Chapter 3, Lab 3: the exam week
# The names are real subjects, the numbers are invented. Both weeks have at least one plan without any clash.
# Each entry: (number of one exam, number of the other exam): students who must write both.
WEEKS = {
    "small": (['AI', 'Networks', 'Databases', 'Web', 'Security', 'Statistics', 'Graphics', 'Design', 'Economics', 'Cloud', 'Robotics', 'Ethics'],
              ["Sunday", "Monday", "Tuesday", "Wednesday"],
              {
              (0, 2): 5, (0, 3): 3, (0, 4): 2, (0, 7): 4, (0, 10): 3, (0, 11): 12, (1, 2): 2, (1, 4): 5, (1, 7): 4,
              (1, 8): 5, (1, 9): 5, (1, 10): 5, (2, 6): 8, (2, 7): 4, (2, 8): 8, (2, 9): 2, (2, 10): 8, (2, 11): 8,
              (3, 6): 8, (3, 7): 12, (3, 9): 2, (3, 11): 10, (4, 5): 10, (4, 6): 2, (4, 7): 4, (4, 8): 5, (4, 10): 5,
              (5, 8): 8, (5, 10): 12, (5, 11): 8, (6, 8): 3, (6, 9): 15, (6, 10): 4, (6, 11): 15, (7, 9): 8,
              (7, 11): 3, (8, 9): 6, (9, 10): 2, (10, 11): 15,}),
    "large": ([f"E{n}" for n in range(1, 31)],
              ["Sun 8:00", "Sun 13:00", "Mon 8:00", "Mon 13:00", "Tue 8:00", "Tue 13:00"],
              {
              (0, 1): 15, (0, 2): 10, (0, 6): 12, (0, 8): 8, (0, 10): 5, (0, 14): 15, (0, 16): 6, (0, 17): 8,
              (0, 21): 10, (0, 22): 5, (0, 25): 12, (0, 27): 2, (0, 28): 10, (0, 29): 4, (1, 2): 8, (1, 4): 15,
              (1, 5): 4, (1, 6): 10, (1, 7): 2, (1, 8): 6, (1, 12): 10, (1, 14): 5, (1, 18): 15, (1, 19): 15,
              (1, 20): 8, (1, 21): 6, (1, 25): 15, (1, 27): 15, (1, 28): 2, (2, 3): 8, (2, 5): 5, (2, 9): 8,
              (2, 10): 2, (2, 11): 8, (2, 13): 2, (2, 16): 4, (2, 21): 3, (2, 22): 2, (2, 23): 6, (2, 24): 3,
              (2, 26): 6, (2, 27): 4, (2, 28): 4, (3, 5): 8, (3, 6): 3, (3, 7): 10, (3, 8): 5, (3, 9): 6, (3, 12): 5,
              (3, 14): 2, (3, 15): 10, (3, 17): 4, (3, 18): 15, (3, 20): 5, (3, 24): 15, (3, 26): 8, (3, 28): 6,
              (4, 5): 5, (4, 9): 3, (4, 10): 6, (4, 13): 6, (4, 14): 15, (4, 16): 5, (4, 18): 4, (4, 23): 5,
              (4, 24): 5, (4, 25): 10, (4, 26): 12, (4, 27): 10, (4, 28): 12, (4, 29): 10, (5, 7): 5, (5, 11): 4,
              (5, 12): 5, (5, 14): 3, (5, 18): 15, (5, 19): 15, (5, 20): 2, (5, 21): 4, (5, 22): 15, (5, 23): 8,
              (5, 27): 8, (5, 28): 5, (6, 11): 15, (6, 14): 10, (6, 15): 4, (6, 17): 10, (6, 18): 15, (6, 19): 3,
              (6, 21): 6, (6, 22): 3, (6, 23): 6, (6, 24): 2, (6, 26): 2, (6, 27): 3, (7, 8): 10, (7, 9): 12,
              (7, 10): 5, (7, 11): 3, (7, 13): 10, (7, 15): 6, (7, 16): 12, (7, 17): 5, (7, 19): 2, (7, 23): 10,
              (7, 24): 3, (7, 25): 8, (7, 28): 5, (8, 12): 8, (8, 14): 15, (8, 16): 5, (8, 17): 3, (8, 19): 12,
              (8, 20): 8, (8, 22): 6, (8, 23): 4, (8, 24): 6, (8, 25): 3, (8, 27): 3, (8, 28): 2, (9, 10): 6,
              (9, 11): 3, (9, 13): 2, (9, 14): 8, (9, 15): 4, (9, 16): 8, (9, 17): 4, (9, 18): 4, (9, 22): 3,
              (9, 28): 5, (9, 29): 2, (10, 15): 5, (10, 16): 10, (10, 17): 2, (10, 23): 3, (10, 25): 10, (10, 26): 15,
              (10, 28): 15, (10, 29): 10, (11, 13): 12, (11, 14): 10, (11, 17): 8, (11, 18): 4, (11, 19): 6,
              (11, 20): 10, (11, 21): 3, (11, 22): 2, (11, 23): 8, (11, 24): 12, (11, 27): 8, (11, 28): 12,
              (12, 15): 6, (12, 17): 3, (12, 20): 15, (12, 23): 6, (12, 25): 12, (12, 26): 3, (12, 29): 4,
              (13, 14): 10, (13, 16): 2, (13, 17): 10, (13, 19): 15, (13, 21): 2, (13, 22): 3, (13, 25): 3,
              (13, 28): 3, (13, 29): 5, (14, 16): 10, (14, 19): 8, (14, 20): 12, (14, 22): 15, (14, 23): 3,
              (14, 26): 10, (14, 29): 5, (15, 16): 2, (15, 17): 5, (15, 19): 6, (15, 20): 5, (15, 21): 6, (15, 23): 4,
              (15, 24): 12, (15, 25): 3, (15, 28): 10, (15, 29): 3, (16, 18): 2, (16, 19): 4, (16, 20): 8, (16, 21): 6,
              (16, 22): 8, (16, 24): 3, (16, 25): 12, (16, 26): 15, (16, 27): 12, (16, 28): 10, (17, 19): 15,
              (17, 20): 6, (17, 26): 12, (17, 29): 6, (18, 20): 15, (18, 21): 15, (18, 22): 10, (18, 23): 10,
              (18, 24): 3, (18, 26): 5, (19, 23): 4, (20, 25): 6, (20, 27): 15, (20, 28): 12, (21, 23): 12,
              (21, 24): 6, (21, 25): 10, (21, 26): 3, (21, 29): 15, (22, 24): 3, (22, 25): 6, (22, 28): 5, (22, 29): 8,
              (23, 25): 3, (23, 29): 15, (24, 26): 15, (24, 27): 5, (24, 28): 10, (24, 29): 6, (25, 27): 5,
              (25, 29): 5, (26, 28): 10, (26, 29): 10, (27, 29): 6, (28, 29): 4,}),
    "tiny": (["A", "B", "C"], ["morning", "evening"], {(0, 1): 5, (1, 2): 3}),
    "flat": (["A", "B", "C"], ["morning", "evening"], {(0, 1): 4, (1, 2): 4, (0, 2): 4}),
}

CLIMB, HEAT, GENES = "#2f7fd6", "#c0412b", "#0f9d76"


def _local_colour(name):
    name = name.lower()
    return GENES if "gene" in name else HEAT if "anneal" in name or "×" in name else CLIMB


def _numbers(problem, plan):
    """A plan as a list of slot numbers. The student may also write {"AI": "Sunday", ...}."""
    if not isinstance(plan, dict):
        return list(plan)
    missing = [name for name in problem.names if name not in plan]
    wrong = [f"{name}: {day}" for name, day in plan.items() if name not in problem.names or day not in problem.slots]
    if missing or wrong:
        raise ValueError(f"no day for {missing[0]}" if missing else f"{wrong[0]} is not possible. The days are {', '.join(problem.slots)}")
    return [problem.slots.index(plan[name]) for name in problem.names]


def _clashes(problem, plan):
    return sorted(((n, a, b) for (a, b), n in problem.shared.items() if plan[a] == plan[b]), reverse=True)


def show_plan(problem, plan, title=""):
    """The timetable: one column for each slot. Exams with a clash are red."""
    waiting = _open(type(problem))
    if waiting:
        return print(f"TODO     {waiting}")
    try:
        plan = _numbers(problem, plan)
    except ValueError as error:
        return print(f"Please correct your plan: {error}")
    clash = _clashes(problem, plan)
    hurt = {exam for _, a, b in clash for exam in (a, b)}
    columns = []
    for slot, name in enumerate(problem.slots):
        cards = "".join(f"<div style='background:{'#fdeceb' if e in hurt else '#e9f6f1'};border-left:5px solid {RED if e in hurt else '#0f9d76'};border-radius:7px;padding:4px 9px;margin:5px 0;font-weight:600'>{_esc(problem.names[e])}</div>"
                        for e in range(len(plan)) if plan[e] == slot)
        columns.append(f"<div style='flex:1 1 100px;min-width:92px;background:#fff;border:1px solid {RULE};border-radius:10px;padding:8px 10px'><div style='color:{SOFT};font-size:13.5px;font-weight:700'>{_esc(name)}</div>{cards}</div>")
    total = problem.cost(plan)
    text = "; ".join(f"{_esc(problem.names[a])} + {_esc(problem.names[b])}: {n}" for n, a, b in clash[:8]) + (" …" if len(clash) > 8 else "")
    _card(f"<div style='margin:-4px 0 8px'><b style='font-size:22px;color:{RED if total else '#0f9d76'}'>{total}</b> students have two exams at the same time</div>"
          f"<div style='display:flex;flex-wrap:wrap;gap:8px'>{''.join(columns)}</div><div style='color:{SOFT};font-size:14px;margin-top:8px'>{'Clashes: ' + text if clash else 'No clash. This plan is perfect.'}</div>", _esc(title))


class _Counter:
    """Counts how many plans an algorithm calculates, and stops it if it never ends."""

    def __init__(self, problem, limit=400_000):
        self.problem, self.n, self.best, self.limit = problem, 0, math.inf, limit
        self.old = problem.cost

    def __enter__(self):
        def cost(plan):
            self.n += 1
            if self.n > self.limit:
                raise _Endless("the algorithm never ends, so it was stopped. Look at the line that ends the loop, and at T = T * cooling")
            value = self.old(plan)
            self.best = min(self.best, value)
            return value

        self.problem.cost = cost
        return self

    def __exit__(self, *_):
        del self.problem.cost


def _local(search, problem, plan=None, limit=400_000):
    """Run one of the three algorithms. Returns the plan, the costs on the way and the number of calculated plans."""
    with _Counter(problem, limit) as counter:
        answer = search(problem) if plan is None else search(problem, plan)
    if not isinstance(answer, tuple) or len(answer) != 2:
        raise TypeError("the function must return the plan and the list of costs")
    return answer[0], answer[1], counter.n


def run_once(search, problem, plan=None, name="", seed=3):
    """One run: the curve of the cost and the timetable at the end."""
    waiting = _open(*_parts(search), type(problem), *type(problem).__mro__[1:-1])
    if waiting:
        return print(f"TODO     {waiting}")
    random.seed(seed)                                # the same start for everybody, so that the class can compare
    if plan is None and len([p for p in inspect.signature(search).parameters.values() if p.default is p.empty]) > 1:
        plan = problem.random_plan()
    name = name or search.__name__.replace("_", " ").capitalize()
    try:
        best, way, n = _local(search, problem, plan)
    except Exception as error:
        return print(f"The algorithm could not finish: {_message(error)}")
    if len(way) == 1:
        way = way * 2
    chart({"cost of the current plan": (way, _local_colour(name))}, f"{_esc(name)}: from {way[0]} to {problem.cost(best)} students with a clash", "step", low=0, height=200, start=0,
          note=f"{len(way) - 1} steps, {n:,} calculated plans")
    show_plan(problem, best)


def many(searches, problem, runs=100):
    """Every algorithm starts from the same random plans. Draws one table."""
    rows = []
    for name, search in searches.items():
        waiting = _open(*_parts(search), type(problem), *type(problem).__mro__[1:-1])
        if waiting:
            print(f"TODO     {name}: {waiting}")
            continue
        random.seed(342)
        ends, total = [], 0
        try:
            for _ in range(runs):
                plan, _, n = _local(search, problem, problem.random_plan())
                ends.append(problem.cost(plan))
                total += n
        except Exception as error:
            print(f"{name}: {_message(error)}")
            continue
        rows.append((f"<span style='color:{_local_colour(name)}'>●</span> {_esc(name)}", f"<b>{ends.count(0)} of {runs}</b>", f"{sum(ends) / runs:.1f}", max(ends), f"{total // runs:,}"))
    if rows:
        table(rows, ["Perfect plans", "Average cost", "Worst", "Calculated plans per run"], first="Algorithm")


def race_weeks(hill_climbing, annealing, genetic, problem, budget=2000, races=20):
    """The same number of calculated plans for all three. Hill climbing starts again and again until its budget is used."""
    waiting = _open(*_parts(hill_climbing), *_parts(annealing), *_parts(genetic), type(problem), *type(problem).__mro__[1:-1])
    if waiting:
        return print(f"TODO     {waiting}")

    def restarts():
        used, best = 0, math.inf
        while used < budget and best:
            plan, _, n = _local(hill_climbing, problem, problem.random_plan())
            used, best = used + n, min(best, problem.cost(plan))
        return best, used

    def heat():
        start, steps = 20, max(10, budget)               # one step calculates one new plan
        plan, _, n = _local(lambda p, x: annealing(p, x, start, (0.5 / start) ** (1 / steps)), problem, problem.random_plan(), 12 * budget)
        return problem.cost(plan), n

    def genes():
        size = 40
        plan, _, n = _local(lambda p: genetic(p, size, max(2, budget // (2 * size + 2))), problem, limit=12 * budget)
        return problem.cost(plan), n

    rows = []
    for name, work in (("Hill climbing with restarts", restarts), ("Simulated annealing", heat), ("Genetic algorithm", genes)):
        random.seed(7)
        try:
            results = [work() for _ in range(races)]
        except Exception as error:
            print(f"{name}: {_message(error)}")
            continue
        ends = [cost for cost, _ in results]
        rows.append((f"<span style='color:{_local_colour(name)}'>●</span> {name}", f"<b>{ends.count(0)} of {races}</b>", f"{sum(ends) / races:.1f}", max(ends), f"{sum(n for _, n in results) // races:,}"))
    table(rows, ["Perfect plans", "Average cost", "Worst", "Calculated plans"], first="Algorithm",
          title=f"{len(problem.names)} exams, {len(problem.slots)} slots, about {budget:,} plans for each race")


def chance_table(accept, temperatures=(20, 5, 1), steps=(1, 5, 15)):
    """How often does the student's rule accept a worse plan?"""
    waiting = _open(accept)
    if waiting:
        return print(f"TODO     {waiting}")
    random.seed(3)
    share = lambda worse, t: sum(bool(accept(worse, t)) for _ in range(4000)) / 40
    table([(f"{worse} more student{'s' if worse > 1 else ''} with a clash", *(f"{share(worse, t):.0f}%" for t in temperatures)) for worse in steps], [f"T = {t}" for t in temperatures],
          first="The new plan is worse by", title="How often is the worse plan accepted? (4000 trials each)")


# ------------------------------------------------------------------ checks of Lab 3
def check_cost(problem):
    def test():
        world = problem("tiny")
        got = [world.cost(plan) for plan in ([0, 1, 0], [0, 0, 1], [0, 0, 0])]
        if got == [8, 3, 0]:
            return "your code counts the exams that are in different slots. A clash means the same slot: =="
        if got == [8, 8, 8]:
            return "your code counts every pair. Line 1 must compare the slot of a with the slot of b"
        if got == [0, 0, 0]:
            return "your code never finds a clash. Compare plan[a] with plan[b], not a with b"
        return None if got == [0, 5, 8] else f"three small plans must cost 0, 5 and 8, but your costs are {got[0]}, {got[1]} and {got[2]}"
    return _check("Task 1", test, "The cost counts the students with two exams at the same time.", problem)


def check_neighbours(problem):
    def test():
        world, plan = problem("small"), [0, 1, 2, 3] * 3
        before = list(plan)
        got = world.neighbours(plan)
        if plan != before:
            return "your line changes the plan itself. Build a new list from three pieces: plan[:exam] + [slot] + plan[exam + 1:]"
        if any(not isinstance(p, list) for p in got):
            return "every neighbour must be a list. Put the slot in square brackets: [slot]"
        if any(len(p) == 11 for p in got):
            return "an exam got lost. The last piece begins behind the exam that moves: plan[exam + 1:]"
        if any(len(p) == 13 for p in got):
            return "one exam is there twice. The last piece must begin at exam + 1, not at exam"
        if any(sum(a != b for a, b in zip(p, plan)) != 1 for p in got):
            return "a neighbour must differ from the plan in exactly one exam"
        return None if len({tuple(p) for p in got}) == 36 else f"12 exams can move to 3 other slots, so there are 36 neighbours, but your code makes {len({tuple(p) for p in got})} different ones"
    return _check("Task 2", test, "12 exams × 3 other days = 36 neighbours.", problem)


def check_climbing(hill_climbing, problem):
    def test():
        for week, start in (("flat", [0, 0, 0]), ("small", [0] * 12), ("small", [0, 1, 2, 3] * 3)):
            world = problem(week)
            try:
                plan, way = _guarded(lambda: hill_climbing(world, list(start)), 400_000)
            except _Endless:
                return "the climber never stops. Line 4 must also stop if the best neighbour is only equally good: >="
            if len(way) == 1 and min(map(world.cost, world.neighbours(start))) < world.cost(start):
                return "the climber stops at once, although a better neighbour exists. Line 4 stops only if best is NOT better: problem.cost(best) >= problem.cost(plan)"
            if any(b > a for a, b in zip(way, way[1:])):
                return "the cost goes up. Line 3 needs the neighbour with the smallest cost: min( ) and key=problem.cost"
            if min(map(world.cost, world.neighbours(plan))) < world.cost(plan):
                return "the climber stops too early. Line 3 must look at all neighbours and take the best one: min(problem.neighbours(plan), key=problem.cost)"
            want, here = [world.cost(start)], list(start)
            while True:
                here = min(world.neighbours(here), key=world.cost)
                if world.cost(here) >= want[-1]:
                    break
                want.append(world.cost(here))
            if list(way) != want:
                return "your climber takes a better neighbour, but not the best one. Line 3: min(problem.neighbours(plan), key=problem.cost)"
        return None
    return _check("Task 3", test, "The climber takes the best neighbour and stops when nothing is better.", hill_climbing)


def check_annealing(accept, annealing, problem):
    def test():
        random.seed(5)
        share = lambda worse, t: sum(bool(accept(worse, t)) for _ in range(3000)) / 3000
        if not (accept(0, 5) and accept(-4, 5)):
            return "a better or equal plan must always be accepted. Do not change the given line"
        hot, cold = share(10, 20), share(10, 2)
        if hot in (0, 1) and cold in (0, 1):
            return "the answer does not depend on chance in the right way. Line 5 must compare random.random() with math.exp(-worse / T). Check the minus sign and the division"
        if abs(hot - (1 - math.exp(-.5))) < .04:
            return "the comparison is the wrong way round. A worse plan is accepted if random.random() < math.exp(-worse / T)"
        if abs(hot - math.exp(-.5)) > .04 or abs(cold - math.exp(-5)) > .04:
            return f"at T = 20 a plan that is worse by 10 must be accepted in 61% of the trials, but your rule accepts {hot:.0%}. Use math.exp(-worse / T)"
        random.seed(5)
        world = problem("small")
        try:
            plan, way = _guarded(lambda: annealing(world, [0] * 12, 20, .9), 400_000)
        except _Endless:
            return "the loop never ends, because T does not fall. Line 6: T * cooling"
        if not 30 <= len(way) <= 45:
            return f"with T = 20 and cooling 0.9 the loop must need 36 steps until T is below 0.5, but it needs {len(way) - 1}. Line 6: T * cooling"
        return None
    return _check("Task 4", test, "Bad steps are possible while T is high, and T falls in every step.", accept, annealing)


def check_genetic(crossover, fitness, problem):
    def test():
        child = crossover([1, 1, 1, 1], [2, 2, 2, 2], 1)
        if child == [2, 1, 1, 1]:
            return "the beginning must come from the mother and the end from the father: mother[:cut] + father[cut:]"
        if child != [1, 2, 2, 2]:
            return f"with the cut 1, the parents 1111 and 2222 must give 1222, but your child is {child}. Use mother[:cut] + father[cut:]"
        world = problem("tiny")
        good, bad = fitness(world, [0, 1, 0]), fitness(world, [0, 0, 0])
        if good < bad:
            return "a plan with a high cost gets a high fitness. It must be the other way round: 1 / (1 + cost)"
        return None if abs(good - 1) < 1e-9 and abs(bad - 1 / 9) < 1e-9 else f"a plan with cost 0 must have the fitness 1 and a plan with cost 8 the fitness 1/9, but yours are {good:.3g} and {bad:.3g}"
    return _check("Task 5", test, "Children mix two plans, and good plans become parents more often.", crossover, fitness)

# ------------------------------------------------------------------ the exam week: find a timetable without problems
import math

EXAMS = [("AI", "Artificial Intelligence"), ("SE", "Software Engineering"), ("DB", "Database Systems"),
         ("CN", "Computer Networks"), ("OS", "Operating Systems"), ("WT", "Web Technology"),
         ("ES", "Embedded Systems"), ("EC", "Engineering Economics"), ("PS", "Probability and Statistics"),
         ("CG", "Computer Graphics")]
GROUPS = [("BE Software, 6th sem", "AI SE WT EC"), ("BE Computer, 6th sem", "AI CN ES EC"),
          ("BE Software, 4th sem", "DB OS PS CG"), ("BE Computer, 4th sem", "DB OS PS ES"),
          ("BCA, 6th sem", "SE DB WT CG"), ("BIT, 6th sem", "CN WT CG EC"),
          ("Back paper A", "OS AI WT"), ("Back paper B", "PS SE CN"), ("Back paper C", "DB EC ES SE")]
DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu"]
SESSIONS = ["morning", "afternoon"]
SLOTS = "0123456789"          # slot s is on day s // 2, in the morning if s is even
CLASH, SAME_DAY = 5, 2        # minus points: two exams of one group at the same time / on the same day
_CODE = {code: i for i, (code, _) in enumerate(EXAMS)}
_PAIRS = [(name, _CODE[a], _CODE[b]) for name, exams in GROUPS
          for j, a in enumerate(exams.split()) for b in exams.split()[j + 1:]]


def _slot_name(s):
    return f"{DAYS[int(s) // 2]} {SESSIONS[int(s) % 2]}"


def _problems(t):
    out = []
    for group, a, b in _PAIRS:
        if t[a] == t[b]:
            out.append(("clash", group, a, b))
        elif int(t[a]) // 2 == int(t[b]) // 2:
            out.append(("same day", group, a, b))
    return out


def _score(t):
    p = _problems(t)
    clashes = sum(k == "clash" for k, *_ in p)
    return max(0, 100 - CLASH * clashes - SAME_DAY * (len(p) - clashes))


def _valid(t):
    return isinstance(t, str) and len(t) == len(EXAMS) and all(ch in SLOTS for ch in t)


class ExamWeek:
    """The exam week: 10 exams, 5 days, a morning and an afternoon session each, so 10 slots (0 to 9).

    A timetable is a string of 10 digits: digit i is the slot of exam i (AI, SE, DB, CN, OS, WT, ES, EC, PS, CG).
    "0123456789": AI on Sun morning, SE on Sun afternoon, DB on Mon morning, and so on.

    problem.value(timetable)            the score: 100, minus 5 for every clash, minus 2 for every same-day pair
    problem.neighbours(timetable)       the 90 timetables in which one exam has moved to another slot
    problem.random_neighbour(timetable) one of them, chosen at random
    problem.random_timetable()          a random timetable (Part 3)
    """

    def __init__(self, seed=None):
        self.best = 100
        self._rng = random.Random(seed)
        self._fresh()

    def _fresh(self, limit=400_000):
        self._log, self._budget, self.scored = [], _Budget(limit), 0

    def __repr__(self):
        return "ExamWeek: 10 exams, 10 slots, the best score is 100"

    def value(self, timetable):
        if not _valid(timetable):
            raise ValueError(f"{timetable!r} is not a timetable. A timetable is a string of 10 digits, for example '0123456789'.")
        self.scored += 1
        return _score(timetable)

    def _check(self, t):
        if not _valid(t):
            raise ValueError(f"{t!r} is not a timetable. A timetable is a string of 10 digits, for example '0123456789'.")

    def _around(self, t):
        return [t[:i] + s + t[i + 1:] for i in range(len(t)) for s in SLOTS if s != t[i]]

    def neighbours(self, timetable):
        self._budget.tick()
        self._check(timetable)
        self._log.append(("around", timetable))
        return self._around(timetable)

    def random_neighbour(self, timetable):
        self._budget.tick()
        self._check(timetable)
        pick = self._rng.choice(self._around(timetable))
        self._log.append(("try", timetable, pick))
        return pick

    def random_timetable(self):
        t = "".join(self._rng.choice(SLOTS) for _ in EXAMS)
        self._log.append(("born", t))
        return t

    def _picture(self, title, mode, **more):
        return {"view": "timetable", "title": title, "mode": mode, "exams": EXAMS,
                "groups": [[name, [_CODE[e] for e in exams.split()]] for name, exams in GROUPS],
                "days": DAYS, "sessions": SESSIONS, "clash": CLASH, "day": SAME_DAY, "low": 40, "text": title, **more}


_DRAFT = "0011223344"     # the first try of the exam office: two exams in every slot, in the order of the list


@_quiet
def exam_week():
    """Show the exams, the student groups and the first timetable of the exam office."""
    head = "".join(f"<th style='padding:3px 7px;border-bottom:2px solid #9fb3c4'>{c}</th>" for c, _ in EXAMS)
    rows = "".join(f"<tr><td style='padding:3px 10px 3px 0;text-align:left'>{_esc(name)}</td>" +
                   "".join(f"<td style='padding:3px 7px;text-align:center'>{'●' if c in exams.split() else ''}</td>" for c, _ in EXAMS)
                   + "</tr>" for name, exams in GROUPS)
    names = " · ".join(f"<b>{c}</b> {_esc(n)}" for c, n in EXAMS)
    _show_html(f"<div style='font:14px/1.4 system-ui,sans-serif;color:{INK};margin:6px 0'>"
               f"<div style='font-weight:700;margin-bottom:4px'>Who writes which exam (● = this group writes it)</div>"
               f"<table style='border-collapse:collapse;font:13px system-ui,sans-serif'><tr><th></th>{head}</tr>{rows}</table>"
               f"<div style='color:{SOFT};font-size:12.5px;margin-top:4px'>{names}</div></div>",
               "\n".join(f"{name}: {exams}" for name, exams in GROUPS))
    show_timetable(_DRAFT, "The first try of the exam office: " + _DRAFT)


@_quiet
def show_timetable(timetable, title=None):
    """Show any timetable, its score and its problems. Example: show_timetable("0123456789")."""
    if not _valid(timetable):
        print(f"{timetable!r} is not a timetable. A timetable is a string of 10 digits, for example '0123456789'.")
        return
    _player({**ExamWeek()._picture(title or f"Timetable {timetable}", "show", tt=timetable),
             "text": f"Timetable {timetable}: score {_score(timetable)}"})


_REF_SOURCE = "REF_SOURCE"
_REF = {}
exec(_REF_SOURCE, _REF)
# 20 random timetables, the same for every search
_STARTS = ['3562301238', '3607776793', '6173048676', '1411696105', '3178392918',
           '0732979748', '5622918557', '8934258481', '8835304534', '0646462612',
           '0324106529', '6326976619', '1410118852', '8729130256', '9145550730',
           '9092256711', '3937726119', '7278179657', '3030711309', '9056819893']


# ------------------------------------------------------------------ Part 1: hill climbing
@_quiet
def check_hill_climbing(hill_climbing):
    """Runs your hill climbing from 20 random timetables, checks every step and animates all 20 climbers."""
    report = _Report("Hill climbing")
    runs = []
    for start in _STARTS:
        week = ExamWeek()
        ok, result = _run(report, lambda: hill_climbing(week, start))
        if not ok:
            return report.show()
        trail = [e[1] for e in week._log if e[0] == "around"]
        if not trail:
            report.fail("Your code never called <code>problem.neighbours(current)</code>. Look at all neighbours in every step.")
            return report.show()
        problem = _judge_climb(start, trail, result)
        if problem:
            report.fail(f"Start {start}: {problem}")
            _player(week._picture(f"Hill climbing: what your code did from {start}", "hc", runs=[trail]))
            return report.show()
        runs.append(trail)
    top = sum(_score(t[-1]) == 100 for t in runs)
    report.ok("Every step went to the best neighbour, and every climber stopped where no neighbour is better.")
    report.info(f"{top} of {len(runs)} climbers reached a perfect timetable (score 100). "
                f"The others stopped lower, at {', '.join(str(_score(t[-1])) for t in runs if _score(t[-1]) < 100)}: "
                "each of these is a <b>local maximum</b>.")
    report.show()
    _player(ExamWeek()._picture("Hill climbing from 20 random timetables: what your code did", "hc", runs=runs, speed="slow"))
    return True


def _one_move(a, b):
    return len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1


def _judge_climb(start, trail, result):
    if trail[0] != start:
        return f"the first timetable you looked around was {trail[0]}, not the start."
    for a, b in zip(trail, trail[1:]):
        if a == b:
            return f"you looked around {a} twice. After a step, look around the new current timetable."
        if not _one_move(a, b):
            return f"you went from {a} to {b}, which is not a neighbour: a neighbour moves exactly one exam."
        best = max(_score(n) for n in ExamWeek()._around(a))
        if _score(b) <= _score(a):
            return (f"you went from {a} (score {_score(a)}) to {b} (score {_score(b)}): that is not better. "
                    "Stop when the best neighbour is not better than the current timetable.")
        if _score(b) < best:
            return (f"from {a} you went to {b} with score {_score(b)}, but a neighbour with {best} was there. "
                    "Take the <b>best</b> neighbour: <code>max(problem.neighbours(current), key=problem.value)</code>.")
    last = trail[-1]
    if result != last:
        return f"you returned {result!r}, but you stopped at {last}. Return the current timetable."
    higher = max(ExamWeek()._around(last), key=_score)
    if _score(higher) > _score(last):
        return (f"you stopped at {last} with score {_score(last)}, but its neighbour {higher} has {_score(higher)}. "
                "Go on while a neighbour is better.")
    return None


# ------------------------------------------------------------------ Part 2: simulated annealing
def _temperatures(T, cooling, T_min):
    out = []
    while T >= T_min:
        out.append(T)
        T = T * cooling
    return out


@_quiet
def check_annealing(simulated_annealing, T=5.0, cooling=0.998, T_min=0.05, runs=20):
    """Runs your annealing from the same 20 starts as hill climbing, checks the rules and animates one run."""
    report = _Report("Simulated annealing")
    temps = _temperatures(T, cooling, T_min)
    worse_seen = worse_taken = expected = 0.0
    early = [0, 0]
    late = [0, 0]
    top = 0
    shown = None
    for i in range(runs):
        start = _STARTS[i % len(_STARTS)]
        week = ExamWeek(seed=100 + i)
        random.seed(1000 + i)
        ok, result = _run(report, lambda: simulated_annealing(week, start, T=T, cooling=cooling, T_min=T_min))
        if not ok:
            return report.show()
        tries = [(e[1], e[2]) for e in week._log if e[0] == "try"]
        if not tries:
            report.fail("Your code never called <code>problem.random_neighbour(current)</code>. Annealing tries one random neighbour per step.")
            return report.show()
        if tries[0][0] != start:
            report.fail(f"The first random neighbour was asked for {tries[0][0]}, not for the start {start}.")
            return report.show()
        if abs(len(tries) - len(temps)) > 1:
            report.fail(f"Your loop made {len(tries)} steps, but from T = {T} with T = T · {cooling} down to {T_min} it must make "
                        f"{len(temps)}. Lower T once in every step, and stop when T &lt; T_min.")
            return report.show()
        currents = [a for a, _ in tries[1:]] + [result]
        for step, ((cur, new), after) in enumerate(zip(tries, currents)):
            if after not in (cur, new):
                report.fail(f"Step {step + 1}: you were at {cur} and tried {new}, but then you were at {after!r}. "
                            "The new current timetable is either the neighbour you tried, or the old one." +
                            (" Return current at the end." if step == len(tries) - 1 else ""))
                return report.show()
            delta = _score(new) - _score(cur)
            taken = after == new
            if delta > 0 and not taken:
                report.fail(f"Step {step + 1}: {new} is better than {cur} (ΔE = +{delta}), but you did not take it. A better neighbour is always accepted.")
                return report.show()
            if delta < 0:
                t = temps[min(step, len(temps) - 1)]
                worse_seen += 1
                worse_taken += taken
                expected += math.exp(delta / t)
                half = early if step < len(tries) / 2 else late
                half[0] += 1
                half[1] += taken
        top += _score(result) == 100
        if i == 0:
            shown = (week, tries, currents)
    sd = math.sqrt(max(expected * (1 - expected / max(worse_seen, 1)), 1))
    if worse_taken == 0:
        report.fail("You never accepted a worse neighbour. Then it is only hill climbing with a random neighbour. "
                    "Accept a worse one with the chance e<sup>ΔE/T</sup>: <code>random.random() &lt; math.exp(delta / T)</code>.")
    elif worse_taken > 0.97 * worse_seen:
        report.fail(f"You accepted {worse_taken:.0f} of {worse_seen:.0f} worse neighbours, nearly all. ΔE is negative for a worse "
                    "neighbour, so the chance is e<sup>ΔE/T</sup>, smaller than 1. Do you use ΔE = value(next) − value(current)?")
    elif abs(worse_taken - expected) > 5 * sd:
        report.fail(f"You accepted {worse_taken:.0f} worse neighbours, but with the chance e<sup>ΔE/T</sup> about {expected:.0f} "
                    "were expected. Use the temperature of this step, and compare <code>random.random() &lt; math.exp(delta / T)</code>.")
    else:
        report.ok(f"Better neighbours were always accepted. Worse ones: {worse_taken:.0f} of {worse_seen:.0f} accepted "
                  f"(e<sup>ΔE/T</sup> expects about {expected:.0f}).")
        report.ok(f"Hot first half: {early[1]:.0f} of {early[0]:.0f} worse steps accepted. "
                  f"Cold second half: {late[1]:.0f} of {late[0]:.0f}.")
        report.info(f"{top} of {runs} runs ended with a perfect timetable (score 100).")
    report.show()
    if shown:
        week, tries, currents = shown
        _player(week._picture(f"Simulated annealing from {tries[0][0]}: what your code did", "sa",
                              trail=[tries[0][0]] + currents, props=[b for _, b in tries],
                              acc=[int(c == b) for (a, b), c in zip(tries, currents)],
                              temps=temps[:len(tries)] + [temps[min(len(tries), len(temps)) - 1]], speed="very fast"))
    return not report.failed


@_quiet
def race(*searches, runs=20):
    """Every search from the same 20 starts: how often does it find a perfect timetable, and how much work is it?"""
    rows = []
    for fn in searches:
        top, steps, scored, values = 0, 0, 0, []
        for i, start in enumerate(_STARTS[:runs]):
            week = ExamWeek(seed=500 + i)
            random.seed(600 + i)
            report = _Report(fn.__name__)
            ok, result = _run(report, lambda: fn(week, start))
            if not ok:
                return report.show()
            top += _score(result) == 100
            steps += len(week._log)
            scored += week.scored
            values.append(_score(result))
        rows.append((fn.__name__, f"{top} of {runs}", round(sum(values) / runs, 1), round(steps / runs), f"{round(scored / runs):,}"))
    head = ("search", "perfect timetable (100)", "mean final score", "steps per run", "timetables scored per run")
    cells = "".join("<tr>" + "".join(f"<td style='padding:3px 12px'>{_esc(v)}</td>" for v in r) + "</tr>" for r in rows)
    _show_html("<table style='border-collapse:collapse;font:14px system-ui,sans-serif'><tr>" +
               "".join(f"<th style='padding:3px 12px;border-bottom:2px solid #9fb3c4'>{h}</th>" for h in head) + f"</tr>{cells}</table>",
               "\n".join("  ".join(str(v) for v in r) for r in [head, *rows]))


# ------------------------------------------------------------------ Part 3: genetic algorithm
@_quiet
def check_select(select):
    report = _Report("Selection")
    population, fitness = ["A", "B", "C", "D"], [10, 20, 30, 40]
    random.seed(7)
    count = {x: 0 for x in population}
    for _ in range(4000):
        ok, x = _run(report, lambda: select(population, fitness), guard=False)
        if not ok:
            return report.show()
        if x not in count:
            report.fail(f"select returned {_esc(repr(x))}. Return one timetable of the population.")
            return report.show()
        count[x] += 1
    share = {x: count[x] / 4000 for x in population}
    if any(abs(share[x] - f / 100) > 0.035 for x, f in zip(population, fitness)):
        report.fail("With fitness 10, 20, 30, 40 the chances must be 10 %, 20 %, 30 %, 40 %. You got " +
                    ", ".join(f"{100 * share[x]:.0f} %" for x in population) +
                    ". Use <code>random.choices(population, weights=fitness)[0]</code>.")
    else:
        report.ok("Fitness 10, 20, 30, 40 were chosen " + ", ".join(f"{100 * share[x]:.0f} %" for x in population) + " of the time.")
    return report.show()


@_quiet
def check_crossover(crossover):
    report = _Report("Crossover")
    cuts = set()
    for i in range(200):
        random.seed(i)
        a, b = "0000000000", "9999999999"
        ok, out = _run(report, lambda: crossover(a, b))
        if not ok:
            return report.show()
        if not (isinstance(out, tuple) and len(out) == 2):
            report.fail(f"Return two children as a pair: <code>return child1, child2</code>. You returned {_esc(repr(out)[:60])}.")
            return report.show()
        c1, c2 = out
        cut = len(c1) - len(c1.lstrip("0")) if isinstance(c1, str) else -1
        if not (isinstance(c1, str) and isinstance(c2, str)) or len(c1) != 10 or len(c2) != 10 or \
                c1 != a[:cut] + b[cut:] or c2 != b[:cut] + a[cut:]:
            report.fail(f"crossover('{a}', '{b}') gave {_esc(repr(out))}. The first child is the head of the mother and the tail "
                        "of the father, cut at the same place: <code>mother[:cut] + father[cut:]</code>, and the second the other way round.")
            return report.show()
        cuts.add(cut)
    if cuts - set(range(1, 10)):
        report.fail(f"A cut at {sorted(cuts - set(range(1, 10)))[0]} gives a child that is a copy of one parent. Choose the cut between 1 and len − 1: <code>random.randint(1, len(mother) - 1)</code>.")
    elif len(cuts) < 9:
        report.fail(f"In 200 tries only the cuts {sorted(cuts)} came. Choose the cut at random, from 1 to len − 1.")
    else:
        report.ok("crossover('0000000000', '9999999999'): two children, the cut at random between 1 and 9.")
    return report.show()


@_quiet
def check_mutate(mutate):
    report = _Report("Mutation")
    changed, total, new_slots = 0, 4000, set()
    for i in range(total):
        random.seed(i)
        x = "0123456789"
        ok, y = _run(report, lambda: mutate(x, 0.25), guard=False)
        if not ok:
            return report.show()
        if not _valid(y):
            report.fail(f"mutate('{x}', 0.25) returned {_esc(repr(y))}. Return a timetable: a string of 10 digits.")
            return report.show()
        diff = [j for j in range(10) if x[j] != y[j]]
        if len(diff) > 1:
            report.fail(f"mutate('{x}', 0.25) gave '{y}': {len(diff)} exams moved. Move at most <b>one</b> random exam.")
            return report.show()
        if diff:
            changed += 1
            new_slots.add(y[diff[0]])
    if not 0.18 * total < changed < 0.3 * total:
        report.fail(f"With p = 0.25, {changed} of {total} children changed, but about {total // 4} should. "
                    "Move an exam only <code>if random.random() &lt; p_mutation</code>.")
    elif len(new_slots) < 10:
        report.fail(f"The moved exams went only to the slots {', '.join(sorted(new_slots))}. Choose the new slot at random from all ten: "
                    "<code>random.choice(SLOTS)</code>.")
    else:
        report.ok(f"With p = 0.25, {changed} of {total} children had one exam moved to a random slot, and the others none.")
    return report.show()


def _from_parents(child, parents):
    """True if the child is a crossover of two parents with at most one changed digit."""
    n = len(child)
    head, tail = [n] * (n + 1), [n] * (n + 1)
    for p in parents:
        wrong = [child[j] != p[j] for j in range(n)]
        before = 0
        for c in range(n + 1):
            head[c] = min(head[c], before)
            tail[c] = min(tail[c], sum(wrong) - before)
            if c < n:
                before += wrong[c]
    return any(head[c] + tail[c] <= 1 for c in range(n + 1))


@_quiet
def check_genetic_algorithm(genetic_algorithm, k=40, generations=60, p_mutation=0.1):
    """Runs your genetic algorithm 5 times, checks every generation and animates the population of the first run."""
    report = _Report("Genetic algorithm")
    finals, firsts, tops, shown = [], [], [], None
    for i in range(5):
        week = ExamWeek(seed=200 + i)
        random.seed(300 + i)
        ok, history = _run(report, lambda: genetic_algorithm(week, k=k, generations=generations, p_mutation=p_mutation))
        if not ok:
            return report.show()
        if not isinstance(history, list) or len(history) != generations + 1:
            n = len(history) if isinstance(history, list) else type(history).__name__
            report.fail(f"Return the list of all populations: the first, random one and then one per generation, "
                        f"{generations + 1} in all. You returned {n}.")
            return report.show()
        born = [e[1] for e in week._log if e[0] == "born"]
        if list(history[0]) != born[:k]:
            report.fail(f"The first population must be {k} new timetables from <code>problem.random_timetable()</code>.")
            return report.show()
        for g, (old, new) in enumerate(zip(history, history[1:]), 1):
            if len(new) != k or not all(_valid(x) for x in new):
                report.fail(f"Generation {g} is not {k} timetables (strings of 10 digits).")
                return report.show()
            stranger = next((x for x in new if not _from_parents(x, old)), None)
            if stranger:
                report.fail(f"Generation {g} contains '{stranger}', which is not a crossover of two timetables of generation {g - 1} "
                            "with at most one moved exam. Make every child from parents of the <b>last</b> population.")
                return report.show()
        mean = lambda pop: sum(_score(x) for x in pop) / len(pop)
        firsts.append(mean(history[0]))
        finals.append(mean(history[-1]))
        tops.append(max(_score(x) for x in history[-1]))
        if i == 0:
            shown = history
    first, final = sum(firsts) / len(firsts), sum(finals) / len(finals)
    if final < first + 8:
        report.fail(f"The mean score grew only from {first:.0f} to {final:.0f}. Choose parents with a chance that grows with the fitness.")
    else:
        report.ok(f"Every generation is made of crossovers of the generation before. The mean score grew from {first:.0f} to {final:.0f}.")
        report.info(f"Best timetable of the last generation in the 5 runs: {', '.join(map(str, tops))} (perfect is 100).")
    report.show()
    if shown:
        scores = [[_score(x) for x in pop] for pop in shown]
        _player(ExamWeek()._picture("Genetic algorithm: what your code did, generation by generation", "ga", gens=shown,
                                    bestIdx=[s.index(max(s)) for s in scores], bestv=[max(s) for s in scores],
                                    meanv=[sum(s) / len(s) for s in scores], speed="slow"))
    return not report.failed

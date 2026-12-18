"""Chapter 3, §3.3.3: one genetic algorithm, four kinds of problems.

The loop of a genetic algorithm (evaluate → select → crossover → mutate → replace) never changes. What changes from
problem to problem is the chromosome and the two operators that must fit it. This module builds two slides:

cases_slide() : the four questions to design a GA, a table of four cases (bits, order, whole numbers, real numbers)
                with an example chromosome for each, and the classic mistake: one-point crossover on a route.
lab_slide()   : the case lab (chapter3/js/68_gacases.js). The same GA runs on four real problems: load the relief truck
                (bits), the vaccine round (order), the exam timetable (a day 1–4 per exam) and the place of a mobile tower
                (two real numbers). Students follow one child step by step, decoded into the picture, then run it.

Every "best possible" value is computed here: the truck by dynamic programming (chapter3_truck), the round by Held–Karp
(chapter3_applied), the timetable by branch and bound, the tower by a fine grid search.
"""

import json
import math

from chapter2_deck import note
from chapter3_applied import round_data
from chapter3_truck import CAP, ITEMS, OPT as TRUCK_OPT, PENALTY

# ---------------------------------------------------------------- exam timetable: 10 exams, 4 days
EXAMS = ["Maths", "Physics", "C programming", "Drawing", "English", "Chemistry", "Electronics", "Data structures", "Statistics", "AI"]
DAYS = 4
# (exam, exam, number of students who sit both)
SHARED = [(0, 1, 15), (0, 2, 19), (0, 6, 20), (1, 2, 12), (1, 6, 14), (2, 6, 30), (2, 3, 19), (3, 6, 23), (0, 7, 18), (6, 7, 18),
          (3, 9, 15), (1, 7, 10), (0, 4, 19), (1, 4, 5), (6, 9, 6), (0, 5, 10), (3, 8, 21), (0, 8, 18), (7, 9, 21), (4, 7, 20)]


def clashes(days, n_days):
    return sum(w for a, b, w in SHARED if days[a] == days[b])


def best_timetable(n_days):
    """Branch and bound: the fewest students with two exams on one day."""
    n, best = len(EXAMS), [10 ** 9]
    order = sorted(range(n), key=lambda i: -sum(1 for a, b, _ in SHARED if i in (a, b)))
    days = [None] * n

    def rec(k, cost):
        if cost >= best[0]:
            return
        if k == n:
            best[0] = cost
            return
        i = order[k]
        for d in range(n_days):
            add = sum(w for a, b, w in SHARED if (a == i and days[b] == d) or (b == i and days[a] == d))
            days[i] = d
            rec(k + 1, cost + add)
            days[i] = None
    rec(0, 0)
    return best[0]


assert best_timetable(4) == 0 and best_timetable(3) == 21     # 4 days are enough; with 3 days at least 21 students clash

# ---------------------------------------------------------------- mobile tower: 14 villages, signal reaches 22 km
RADIUS = 22
VILLAGES = [(57.7, 23.4, 800), (36.1, 35.2, 1200), (23.2, 15.2, 1500), (24.9, 36.9, 800), (17.8, 27.1, 2000), (8.7, 16.2, 4000),
            (10.4, 27.0, 1500), (95.0, 53.2, 1500), (60.0, 66.9, 2000), (46.2, 74.6, 1200), (84.3, 66.3, 1200), (61.0, 59.7, 4000),
            (72.6, 49.2, 2000), (69.0, 76.5, 2500)]       # x km, y km, people (an imagined valley, 100 × 100 km)


def covered(x, y):
    return sum(p for a, b, p in VILLAGES if math.dist((a, b), (x, y)) <= RADIUS)


def best_tower():
    grid = [(covered(x / 2, y / 2), x / 2, y / 2) for x in range(201) for y in range(201)]
    west = max(g for g in grid if g[1] < 45)
    return max(grid), west


TOWER_BEST, TOWER_WEST = best_tower()
assert TOWER_BEST[0] == 13200 and TOWER_WEST[0] == 11000          # the best place is in the east; the west is a trap

ROUND = round_data()


def lab_data():
    return {
        "truck": {"items": [{"name": n, "icon": p, "kg": w, "value": v} for n, p, w, v in ITEMS], "cap": CAP, "penalty": PENALTY, "opt": TRUCK_OPT},
        "round": {"pts": ROUND["pts"], "names": ROUND["names"], "km": ROUND["km"], "opt": ROUND["opt"]},
        "exam": {"exams": EXAMS, "days": DAYS, "shared": SHARED, "opt": 0},
        "tower": {"villages": VILLAGES, "radius": RADIUS, "opt": TOWER_BEST[0], "optAt": TOWER_BEST[1:], "trap": TOWER_WEST[0]},
    }


# ---------------------------------------------------------------- slide 1: four cases, side by side
def _genes(cells):
    """cells: [(text, css colour, extra class)] → a strip of gene boxes."""
    return '<span class="k3-gx">' + "".join(f'<i class="{c}" style="--g:{col}">{t}</i>' for t, col, c in cells) + "</span>"


TEAL, GREY, BLUE, ORANGE, RED = "#0f8a7e", "#e2e8ee", "#1f63ad", "#b34a14", "#b3261e"
DAY_COL = ["#1f63ad", "#1d8a5b", "#b34a14", "#8e5bd8"]


def cases_slide():
    bits = _genes([("1" if b else "0", TEAL if b else GREY, "on" if b else "") for b in [1, 1, 0, 1, 0, 0, 1, 1]])
    order = _genes([(c, "#21374e", "let") for c in "CAFHBDGE"])
    days = _genes([(str(d + 1), DAY_COL[d], "on") for d in [0, 2, 1, 3, 0, 1, 2, 0]])
    reals = _genes([("x = 61.4", "#21374e", "num"), ("y = 58.0", "#21374e", "num")])
    rows = [
        ("Bits: yes or no", "🚚 Which goods go on the truck?", bits, "1 = loaded, 0 = left behind",
         "sum of priorities; penalty for every kg too much", "one-point: cut both, swap the ends", "flip a bit: add or remove one item",
         "an overloaded child: the fitness must punish it"),
        ("Order", "🗺️ In which order does the van visit the posts?", order, "each post exactly once",
         "length of the round (shorter is better)", "<strong>order crossover</strong>: copy a piece of parent 1, fill the rest in the order of parent 2",
         "swap two posts, or reverse a piece", "one-point crossover makes <strong>invalid</strong> rounds (see below)"),
        ("Whole numbers", "📅 Which day for each exam?", days, "gene i = day of exam i (1 to 4)",
         "students with two exams on one day (fewer is better)", "<strong>uniform</strong>: each gene from parent 1 or 2, by a coin",
         "move one exam to a random day", "a good child needs both parents' good days for <em>connected</em> exams"),
        ("Real numbers", "📡 Where should the mobile tower stand?", reals, "two numbers: the position in km",
         "people within 22 km of the tower", "<strong>blend</strong>: a point between the two parents", "a small random push (a few km)",
         "steps too large: random search; too small: stuck on a local top"),
    ]
    table = ('<div class="table-wrap"><table class="k3-roomy k3-gcases"><thead><tr><th>Case</th><th>Chromosome</th><th>Fitness</th>'
             '<th>Crossover</th><th>Mutation</th><th>Watch out</th></tr></thead><tbody>'
             + "".join(f'<tr><td><strong>{k}</strong><br><small>{q}</small></td><td>{g}<br><small>{m}</small></td><td>{f}</td><td>{x}</td><td>{mu}</td><td>{w}</td></tr>'
                       for k, q, g, m, f, x, mu, w in rows) + "</tbody></table></div>")
    p1, p2 = "ABCDEFGH", "CHAGBDEF"
    bad = p1[:5] + p2[5:]
    seg = p1[2:5]
    rest = [c for c in p2 if c not in seg]
    ox = rest[:2] + list(seg) + rest[2:]
    dup = {c for c in bad if bad.count(c) > 1}
    assert sorted(ox) == sorted(p1) and len(dup) == 2
    strip = lambda s, colour, mark=set(), src=None: _genes([(c, RED if c in mark else (src[i] if src else colour), "let" + (" bad" if c in mark else "")) for i, c in enumerate(s)])
    wrong = (f'<div class="k3-gwrong"><div><h4>One-point crossover on a route: wrong</h4>'
             f'<p>parent 1 {strip(p1, BLUE)}</p><p>parent 2 {strip(p2, ORANGE)}</p>'
             f'<p>child&nbsp;&nbsp;&nbsp;&nbsp; {strip(bad, BLUE, dup, [BLUE] * 5 + [ORANGE] * 3)}</p>'
             f'<p class="k3-gnote">{" and ".join(sorted(dup))} are visited twice, {" and ".join(sorted(set(p1) - set(bad)))} never. This is not a round at all.</p></div>'
             f'<div><h4>Order crossover: right</h4><p>parent 1 {strip(p1, BLUE)}</p><p>parent 2 {strip(p2, ORANGE)}</p>'
             f'<p>child&nbsp;&nbsp;&nbsp;&nbsp; {strip("".join(ox), BLUE, set(), [ORANGE if c not in seg else BLUE for c in ox])}</p>'
             f'<p class="k3-gnote">Keep the piece {"".join(seg)} of parent 1 in its place; fill the free places with the other posts <strong>in the order of parent 2</strong>. Every post once.</p></div></div>')
    body = ('<p class="c2-lead">The loop of a genetic algorithm is always the same: <strong>evaluate, select, cross, mutate, repeat</strong>. '
            'What you must design for each new problem is the <strong>chromosome</strong> and two operators that fit it.</p>'
            '<div class="k3-g4q">'
            '<div><b>1</b><strong>What is one solution?</strong><span>→ the chromosome</span></div>'
            '<div><b>2</b><strong>How good is it?</strong><span>→ the fitness, one number</span></div>'
            '<div><b>3</b><strong>How do two good ones mix?</strong><span>→ crossover; the child must still be valid</span></div>'
            '<div><b>4</b><strong>How does one change a little?</strong><span>→ mutation; small and still valid</span></div></div>'
            + table + wrong +
            '<div class="c2-callout tip"><strong>What never changes:</strong> selection and replacement only look at fitness numbers. '
            'Tournament selection and elitism are the same lines of code for the truck, the round, the timetable and the tower.</div>')
    notes = note(
        "Students often learn the genetic algorithm only with bit strings, and then they do not know what to do with a route or a timetable. So here is the key idea: the loop is always the same. You design four things: the chromosome, the fitness, the crossover and the mutation.\n\nLook at the four rows. The truck is yes or no for each item: bits. The round is an order: each post exactly once. The timetable is a day for each exam: a whole number from 1 to 4. The tower is a position: two real numbers.\n\nNow the important mistake. Take two rounds and cut them, as with bits. The child visits D and E twice, and G and H never. It is not a round. So for orders we need a crossover that keeps every post exactly once. Order crossover keeps a piece of the first parent in place, and fills the rest in the order of the second parent.\n\nFor real numbers we do not cut at all. The child is a point between the two parents, and the mutation pushes it a little.",
        "Engineers who use genetic algorithms spend most of their time on exactly these four questions, not on the loop.",
        "Two cooks combine recipes. If you cut a list of ingredients in half, fine. If you cut the order of the cooking steps in half, you may fry the onions twice and never boil the rice.",
        "Why can we use one-point crossover for the truck but not for the round?",
        "Any string of bits is a valid load (perhaps too heavy, but the fitness handles that). A string with repeated posts is not a round at all.",
        "A genetic algorithm always works on bit strings. The chromosome can be any representation, as long as crossover and mutation keep it valid.",
        "First the bits case in depth: the relief truck. Then all four in one lab.",
        moves=["Ask the four questions for a new problem from the class: a seating plan for an exam hall. Solution: seat of each student (order), fitness: friends side by side.",
               "Draw the wrong child on the board and let the class find the duplicates."],
    )
    return "§3.3.3 Genetic algorithm • One algorithm, four kinds of chromosome", body, notes


# ---------------------------------------------------------------- slide 2: the case lab
def lab_slide():
    data = json.dumps(lab_data(), ensure_ascii=False).replace("</", "<\\/")
    lead = ("The <strong>same</strong> genetic algorithm (tournament selection, elitism, 20 individuals) on four real problems. "
            "Only the chromosome, the crossover and the mutation change. Choose a case, press <strong>Make one child</strong> and follow it "
            "on the picture, then <strong>Run</strong> and watch the population.")
    body = (f'<p class="c2-lead">{lead}</p><div class="demo c2-sim k3-gcase" data-demo="k3-gacases">'
            f'<script type="application/json" data-gacases>{data}</script></div>')
    notes = note(
        f"One program, four problems. Start with the truck: bits, as on the slide before. Make one child: two parents, a cut, a flipped bit. Then the round. Make one child with order crossover: the blue piece stays, the orange posts fill the rest. Switch on “one-point crossover” and make a child: the picture shows the red post visited twice. The program can not even measure a round like that.\n\nThe timetable: each gene is a day. Uniform crossover takes each exam's day from one parent or the other. Run it: the clashes go to zero. Zero is possible here; we checked it with an exact search.\n\nThe tower is the most visual one. Each dot is one individual, a possible place for the tower. Press Run and watch the population: at first the dots are everywhere, then they gather. There are two good areas: the west, with {TOWER_WEST[0]:,} people, and the east, with {TOWER_BEST[0]:,}. Sometimes the population gathers in the west first. Mutation and crossover between the two groups help it to jump.\n\nSo the message: the loop is the same. Design the chromosome and the operators for the problem.",
        "Telecom companies plan where to put towers with optimisers that score coverage; universities build timetables with clashes as the cost; parcel companies plan rounds. Each needs a different chromosome.",
        "The same football training for every player, but the goalkeeper trains with the hands.",
        "In the tower case, the population sometimes gathers in the west. What could help it to find the east?",
        "A larger population, more mutation (a larger push), or several runs. Crossover between a west and an east parent can also land in between and explore.",
        "The best case is the one with the shortest chromosome. Every case can be easy or hard: it depends on the fitness landscape, not on the number of genes.",
        "Let's check what we know about local search.",
        moves=["Make one child in each case. Stop at each phase and ask: which genes came from which parent?",
               "In the round, switch on one-point crossover once, to show the invalid child.",
               "Run the timetable and the tower. For the tower, press New population a few times: some runs gather in the west first."],
    )
    return "§3.3.3 Simulation • Genetic algorithm case lab: four real problems", body, notes, "k3-gacases"

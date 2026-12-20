"""Chapter 3, §3.3–3.4: why each local and game search helps, where it works, and where it is used in the real world.

APPLIED          : title of a concept slide → cards (why it helps / where it works / where it fails) and a table of
                   real-world examples, appended to that slide by chapter3_deck.py.
round_slide()    : a real-world local-search problem, a vaccine round through twelve health posts (a travelling
                   salesperson problem). Hill climbing, random restarts and simulated annealing work on the same map
                   (chapter3/js/64_round.js); the best possible round is calculated exactly here (Held–Karp).
"""

import itertools
import json
import math
import random

from chapter2_deck import note

BLUE, GREEN, ORANGE = "#1f63ad", "#1d8a5b", "#b34a14"


def cards(why, where, limits, limits_title="Where it does not work well"):
    return '<div class="k3-chess-cards">' + "".join(
        f'<div class="k3-kind" style="--c:{c}"><b>{h}</b><ul>{"".join(f"<li>{x}</li>" for x in items)}</ul></div>'
        for h, c, items in [("Why it helps", BLUE, why), ("Where it works", GREEN, where), (limits_title, ORANGE, limits)]) + "</div>"


def examples(rows):
    return ('<h3>Real-world examples</h3><div class="table-wrap"><table class="k3-roomy"><thead><tr><th>Where</th><th>What the search does</th></tr></thead><tbody>'
            + "".join(f"<tr><td><strong>{a}</strong></td><td>{b}</td></tr>" for a, b in rows) + "</tbody></table></div>")


def ga_examples(rows):
    """Simple everyday examples of a genetic algorithm: what one individual is, its fitness, and how children are made."""
    return ('<h3>Real-world examples</h3><div class="table-wrap"><table class="k3-roomy"><thead><tr><th>Problem</th>'
            '<th>One individual is…</th><th>Fitness: better when…</th><th>A child gets…</th></tr></thead><tbody>'
            + "".join(f"<tr><td><strong>{a}</strong></td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in rows) + "</tbody></table></div>")


APPLIED = {
    "§3.3 Local search • Only the result counts": cards(
        ["Needs almost <strong>no memory</strong>: one state, or a few.",
         "Works in spaces far too large for A*, such as timetables with thousands of choices.",
         "Gives a <strong>good answer early</strong> and improves it while time is left."],
        ["Only the <strong>final state</strong> counts, not the way to it.",
         "A complete state can be changed a little (a <strong>neighbour</strong>) and scored.",
         "“Good enough, fast” is better than “perfect, never”."],
        ["When the path is the answer: a route from A to B.",
         "When a proof of the best answer is needed.",
         "When the score gives no hint which neighbour is better (a flat landscape)."]) + examples([
        ("Exam and class timetables", "Move one exam to another slot, count the clashes, keep the change if there are fewer."),
        ("Delivery rounds", "Change the order of the stops and keep the shorter round (see the simulation with the health posts)."),
        ("Chip and circuit layout", "Move a block on the chip and measure the length of the wires."),
        ("Training neural networks", "Gradient descent changes the weights a little in the direction that lowers the error: Chapter 6."),
    ]),
    "§3.3.1 Hill climbing and its problems": cards(
        ["Very <strong>simple</strong>: a loop of a few lines.",
         "Very <strong>fast</strong> on each step, and needs one state in memory.",
         "With <strong>random restarts</strong> it often finds the best answer after all."],
        ["The landscape is <strong>smooth</strong>: good states lie near other good states.",
         "Many good answers exist, so a local top is often good enough.",
         "As a last polishing step after another method."],
        ["Many <strong>local tops</strong>, plateaus or ridges.",
         "When one run must give the best answer.",
         "When moves that are worse for a while are needed (a detour)."]) + examples([
        ("Delivery software", "2-opt: undo two roads that cross, as long as the round gets shorter."),
        ("Tuning settings", "Change one setting of a machine or a program a little, keep it if the result is better."),
        ("Neural networks", "Gradient descent is hill climbing downhill on the error, with very small steps."),
    ]),
    "§3.3.2 Simulated annealing • Bad steps, at the right time": cards(
        ["It can <strong>escape local tops</strong>: it sometimes accepts a worse step.",
         "Early it explores (high T), late it settles down (low T).",
         "Still one state in memory, and easy to add to hill climbing."],
        ["Landscapes with <strong>many local tops</strong>.",
         "Problems with many constraints: timetables, layouts, routes.",
         "When there is time for many cheap steps."],
        ["When the cooling plan is too fast: it acts like hill climbing.",
         "When each step is expensive to score.",
         "It needs tuning: start temperature and cooling rate."]) + examples([
        ("Exam routine (like Pokhara University's)", "Fit every subject of every semester into days and halls so that no student has two papers on the same day. Early on, accept a routine with one more clash for a while, because moving that paper can open a much better routine later."),
        ("Exam hall seating plan", "Seat students so that no two from the same subject sit side by side. Swap two seats at a time. While T is high, a swap that adds one bad pair is sometimes kept, and that is how the plan gets out of a dead end."),
        ("Food delivery in Kathmandu", "Order the stops of one rider: Baneshwor, Koteshwor, Patan, Kalanki… A route that is 2 km longer for a while is sometimes accepted, and the rider ends with a much shorter round."),
        ("Hospital night-duty roster", "Give each nurse fair night shifts for the month with no one on two nights in a row. Swapping shifts can first make the roster a little worse before it becomes fair."),
    ]),
    "§3.3.3 Genetic algorithms • Learn from each other": cards(
        ["A <strong>population</strong> searches many places at once.",
         "<strong>Crossover</strong> combines good parts of two solutions.",
         "Needs only a score, no formula and no gradient."],
        ["Solutions that are made of <strong>parts</strong> which can be combined.",
         "Design problems with a score from a simulation.",
         "Large spaces where a rough good answer is enough."],
        ["Each score is expensive: a population needs many of them.",
         "Crossover breaks solutions (it must be designed with care).",
         "No guarantee, and many settings: size, mutation, selection."]) + ga_examples([
        ("🍵 A recipe for milk tea", "the amounts of tea, milk, sugar and ginger", "how much the customers like it",
         "tea and milk from one recipe, sugar and ginger from the other; mutation: a little more ginger"),
        ("🎒 Packing a bag for a trek", "yes or no for each item", "how useful the bag is, if it is not too heavy",
         "the first items as in one bag, the rest as in the other; mutation: take one item out or put it in"),
        ("📅 A class timetable", "a time slot for each class", "few clashes for teachers and students",
         "Sunday to Tuesday from one timetable, Wednesday to Friday from the other; mutation: move one class"),
    ]),
    "§3.4.1 The minimax algorithm": cards(
        ["It plans against the <strong>best answer</strong> of the opponent.",
         "The value is a <strong>guarantee</strong> for MAX.",
         "General: only moves, the end and a value depend on the game."],
        ["Two players, <strong>turns</strong>, <strong>zero-sum</strong>.",
         "Everything visible, no chance.",
         "Small games to the end; large games with a depth limit."],
        ["Dice and hidden cards (expectiminimax, other methods).",
         "More than two players, or players who also cooperate.",
         "Large trees without pruning or a depth limit."]) + examples([
        ("Chess and checkers programs", "Deep Blue, Stockfish, Chinook: minimax with alpha–beta and a depth limit."),
        ("Board-game apps", "Tic-tac-toe, Connect Four, Bagh-Chal: the computer player."),
        ("Security planning", "Choose the protection whose worst case against a clever attacker is the least bad."),
    ]),
    "§3.4.2 Alpha–beta pruning": cards(
        ["<strong>Same answer</strong> as minimax, less work.",
         "Best moves first: about b<sup>m/2</sup> nodes, so <strong>twice as deep</strong> in the same time.",
         "It skips only what can not change the decision."],
        ["Wherever minimax works.",
         "When good moves can be <strong>guessed first</strong>: captures, checks, the best move of the last search.",
         "Together with a depth limit and an evaluation."],
        ["Worst moves first: no cut at all.",
         "Very small trees: nothing to save.",
         "Dice and hidden cards, as they are."],
        "Where it helps little") + examples([
        ("Deep Blue (1997)", "Alpha–beta on special chips, about 200 million positions per second."),
        ("Stockfish", "Alpha–beta with very good move ordering and a small neural network as evaluation."),
        ("Branch and bound", "The same idea outside games: drop a branch when a bound shows it can not beat the best answer so far."),
    ]),
    "§3.4 Depth limit and evaluation • Games that are too large": cards(
        ["Makes minimax <strong>usable</strong> for chess, Go and Bagh-Chal.",
         "The program answers in a <strong>fixed time</strong>: it searches as deep as the clock allows.",
         "Knowledge goes into the evaluation, the search stays general."],
        ["Games far too large to search to the end.",
         "When features of a position predict the result: material, mobility, safety.",
         "With <strong>iterative deepening</strong>: depth 1, 2, 3, … until the time is up."],
        ["The <strong>horizon effect</strong>: a disaster one move behind the limit is not seen.",
         "A bad evaluation misleads every search.",
         "Positions in the middle of an exchange: search on until it is quiet."]) + examples([
        ("Chess clocks", "Engines deepen the search step by step and play the best move of the last complete depth when time runs out."),
        ("Stockfish", "A small neural network (NNUE) evaluates the positions at the limit."),
        ("Bagh-Chal on this slide deck", "Eaten goats +100, goats in danger +12, trapped tigers −40, at depth 1 to 5."),
    ]),
}


# ---------------------------------------------------------------- the vaccine round: twelve health posts
SEED = 1
KM = 0.1                                  # one unit of the map is 0.1 km
NAMES = ["Depot", "A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K"]


def posts():
    r, pts = random.Random(SEED), []
    while len(pts) < 12:
        p = (r.randint(50, 570), r.randint(50, 370))
        if all(math.dist(p, q) > 70 for q in pts):
            pts.append(p)
    return pts


def length(pts, tour):
    return sum(math.dist(pts[tour[i]], pts[tour[(i + 1) % len(tour)]]) for i in range(len(tour)))


def best_round(pts):
    """Held–Karp: the shortest round exactly. 12 stops: about 250 000 small steps."""
    n, d = len(pts), [[math.dist(a, b) for b in pts] for a in pts]
    dp = {(1 << k, k): (d[0][k], 0) for k in range(1, n)}
    for size in range(2, n):
        for sub in itertools.combinations(range(1, n), size):
            bits = sum(1 << k for k in sub)
            for k in sub:
                prev = bits & ~(1 << k)
                dp[(bits, k)] = min((dp[(prev, m)][0] + d[m][k], m) for m in sub if m != k)
    full = (1 << n) - 2
    cost, last = min((dp[(full, k)][0] + d[k][0], k) for k in range(1, n))
    tour, bits = [], full
    while last:
        tour.append(last)
        bits, last = bits & ~(1 << last), dp[(bits, last)][1]
    return cost, [0] + tour[::-1]


def hill_climb(pts, tour):
    """Best-improvement 2-opt, exactly as in 64_round.js: reverse the part i..j that shortens the round most."""
    t, n = list(tour), len(tour)
    while True:
        best, move = 0, None
        for i in range(1, n - 1):
            for j in range(i + 1, n):
                a, b, c, e = pts[t[i - 1]], pts[t[i]], pts[t[j]], pts[t[(j + 1) % n]]
                delta = math.dist(a, c) + math.dist(b, e) - math.dist(a, b) - math.dist(c, e)
                if delta < best - 1e-9:
                    best, move = delta, (i, j)
        if not move:
            return t
        i, j = move
        t[i:j + 1] = reversed(t[i:j + 1])


def round_data():
    pts = posts()
    opt, opt_tour = best_round(pts)
    assert abs(length(pts, opt_tour) - opt) < 1e-6
    r = random.Random(SEED * 31)
    while True:                       # the first random start on which hill climbing gets stuck: the lesson of the slide
        start = [0] + r.sample(range(1, 12), 11)
        end = hill_climb(pts, start)
        if length(pts, end) > opt * 1.01:
            break
    return {"pts": pts, "names": NAMES, "km": KM, "start": start, "opt": opt, "optTour": opt_tour,
            "stuck": length(pts, end)}


def round_slide():
    D = round_data()
    km = lambda v: f"{v * KM:.1f} km"
    data = json.dumps(D).replace("</", "<\\/")
    lead = ("A real local-search problem. One van takes vaccines from the depot to <strong>eleven health posts</strong> and comes back. "
            "In which order? There are 11! / 2 ≈ 20 million rounds. A state is a <strong>complete round</strong>; a neighbour "
            "<strong>reverses one part</strong> of it (2-opt: remove two roads, add two new ones). Every round has 55 such neighbours. "
            "Choose a method and press <strong>Step ▶</strong>: the table lists all 55 options with their change in length, and the map shows the one that is taken.")
    body = (f'<p class="c2-lead">{lead}</p>'
            f'<div class="demo c2-sim k3-round" data-demo="k3-round"><script type="application/json" data-round>{data}</script></div>'
            + '<div class="c2-split"><div><h3>The three methods on this map</h3><ol class="k3-steps">'
            "<li><strong>Hill climbing:</strong> compute all 55 reversals, take the one that shortens the round most (the top row), stop when every row is longer.</li>"
            "<li><strong>Random restarts:</strong> hill climbing from 10 random rounds, keep the best.</li>"
            "<li><strong>Simulated annealing:</strong> pick <em>one</em> reversal at random (🎲 in the table); keep it if it is shorter, and if it is longer, keep it only if r &lt; e<sup>−Δ/T</sup>; cool T slowly.</li></ol></div>"
            f'<div><div class="c2-callout"><strong>The best possible round</strong> is {km(D["opt"])}. We know it only because 12 stops are few: '
            "an exact method (dynamic programming) needs about 250 000 steps here, but for 60 stops more than all computers could do.</div>"
            '<div class="c2-callout tip"><strong>In real life</strong> delivery companies use exactly these ideas (2-opt, restarts, annealing and their relatives) '
            "for hundreds of stops: a round 2 % shorter, every day, for every van.</div></div></div>")
    notes = note(
        f"This is the same problem as the delivery apps solve. One van, the depot and eleven health posts. We want the shortest round.\n\nPress Hill climbing. Each step reverses one part of the round, and the crossing roads disappear one by one. Then it stops: {km(D['stuck'])}. No single reversal makes it shorter. But the best round is {km(D['opt'])}. We are on a local top, here a local valley, because we want the smallest length.\n\nNow Random restarts: ten new random rounds, hill climbing on each, keep the best. Very often one of them finds the best round.\n\nThen Simulated annealing. Watch the length in the chart: at the beginning it goes up and down, because longer rounds are accepted while the temperature is high. Later it only goes down.\n\nThe message: local search does not know whether it has the best answer. Here we can check it, because twelve stops are few. With a hundred stops nobody can check, and these methods are what is used.",
        "Parcel services plan rounds for thousands of vans every night with local search of this kind. A few percent shorter is a lot of fuel.",
        "You plan a shopping trip through the bazaar and notice that you walk past the same shop twice. You change the order of two parts. That is a 2-opt step.",
        "Hill climbing stopped above the best round. Why can it not continue?",
        "Every single reversal makes the round longer or equal. To reach the best round it would have to accept a longer round first.",
        "If hill climbing stops, the round is the best one. It is only the best among its neighbours: a local optimum.",
        "One more idea: many states at once, which learn from each other.",
        moves=["Press Hill climbing first and read the stop value aloud. Then show the best round.",
               "Press Random restarts. Ask: how many of the ten got stuck? Read the table.",
               "Press Simulated annealing and point at the chart: up and down first, then only down.",
               "“New random round” gives another start; sometimes hill climbing finds the best round at once."],
    )
    return "§3.3 Simulation • A vaccine round for eleven health posts", body, notes, "k3-round"

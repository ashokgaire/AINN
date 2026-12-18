"""Chapter 3, §3.3.3: a genetic algorithm on a real problem: load the relief truck (a 0/1 knapsack problem).

Sixteen kinds of relief goods, each with a weight and a priority (how much it helps). The truck carries 590 kg.
A chromosome is 16 bits: 1 = the item is loaded. Fitness = total priority; every kilogram over the limit costs 4 points,
more than any item is worth per kilogram, so an overloaded truck always loses against a lighter version of itself.

truck_slide() : the students pack the truck by hand first, then a genetic algorithm evolves loads step by step
                (selection by tournament, one-point crossover, mutation, elitism), in chapter3/js/67_truck.js.
The best load is calculated exactly here (dynamic programming), the greedy load (best value per kg first) too, and the
numbers quoted in the lecturer notes come from GA_STATS: 100 runs of the same algorithm for every setting.
"""

import json
import random

from chapter2_deck import note

ITEMS = [  # name, picture, kg, priority
    ("Vaccine cool box", "💉", 30, 90), ("Medicine kits", "💊", 50, 120), ("Water filters", "💧", 60, 110),
    ("Rice sacks", "🍚", 120, 100), ("Lentils", "🫘", 80, 60), ("Tents", "⛺", 90, 95), ("Blankets", "🧣", 70, 70),
    ("Solar lamps", "💡", 25, 40), ("Hygiene kits", "🧼", 35, 45), ("Baby food", "🍼", 40, 75),
    ("Generator", "🔌", 110, 80), ("Tarpaulins", "⛱️", 55, 50), ("Cooking stoves", "🔥", 65, 45),
    ("Stretchers", "🛏️", 45, 35), ("Radio set", "📻", 20, 30), ("Rehydration salts", "🧂", 15, 50),
]
CAP, PENALTY, N_ITEMS = 590, 4, len(ITEMS)
DEFAULT = {"size": 20, "mutation": 1 / 16, "crossover": True, "elite": True, "generations": 60}


def weight_value(bits):
    return (sum(ITEMS[i][2] for i in range(N_ITEMS) if bits[i]), sum(ITEMS[i][3] for i in range(N_ITEMS) if bits[i]))


def fitness(bits):
    w, v = weight_value(bits)
    return v if w <= CAP else max(0, v - PENALTY * (w - CAP))


def best_load():
    """Dynamic programming over the capacity: the exact optimum and its items."""
    dp, keep = [0] * (CAP + 1), [[False] * (CAP + 1) for _ in ITEMS]
    for i, (_, _, w, v) in enumerate(ITEMS):
        for c in range(CAP, w - 1, -1):
            if dp[c - w] + v > dp[c]:
                dp[c], keep[i][c] = dp[c - w] + v, True
    bits, c = [0] * N_ITEMS, CAP
    for i in range(N_ITEMS - 1, -1, -1):
        if keep[i][c]:
            bits[i], c = 1, c - ITEMS[i][2]
    return dp[CAP], bits


def greedy_load():
    """What most people do: the best priority per kilogram first, while it fits."""
    bits, w = [0] * N_ITEMS, 0
    for i in sorted(range(N_ITEMS), key=lambda i: -ITEMS[i][3] / ITEMS[i][2]):
        if w + ITEMS[i][2] <= CAP:
            bits[i], w = 1, w + ITEMS[i][2]
    return bits


def run_ga(r, size, mutation, crossover, elite, generations):
    """The algorithm of 67_truck.js. Returns (best fitness at the end, generation of the optimum or None)."""
    opt = OPT
    pop = [[1 if r.random() < 0.3 else 0 for _ in range(N_ITEMS)] for _ in range(size)]
    found = None
    for g in range(generations + 1):
        fit = [fitness(c) for c in pop]
        if found is None and max(fit) == opt:
            found = g
        if g == generations:
            return max(fit), found

        def tournament():
            return pop[max(r.sample(range(size), 3), key=lambda i: fit[i])]
        new = [pop[max(range(size), key=lambda i: fit[i])][:]] if elite else []
        while len(new) < size:
            a, b = tournament(), tournament()
            if crossover:
                k = r.randint(1, N_ITEMS - 1)
                kids = [a[:k] + b[k:], b[:k] + a[k:]]
            else:
                kids = [a[:], b[:]]
            for kid in kids:
                for i in range(N_ITEMS):
                    if r.random() < mutation:
                        kid[i] ^= 1
                if len(new) < size:
                    new.append(kid)
        pop = new


OPT, OPT_BITS = best_load()
GREEDY = weight_value(greedy_load())[1]
assert (OPT, GREEDY) == (845, 810) and weight_value(OPT_BITS)[0] <= CAP


def ga_stats(runs=100):
    settings = [("Default: 20 loads, mutation 1/16, crossover, elitism", {}),
                ("No mutation", {"mutation": 0}),
                ("No crossover", {"crossover": False}),
                ("Only 8 loads", {"size": 8}),
                ("40 loads", {"size": 40}),
                ("Much mutation, 3/16", {"mutation": 3 / 16})]
    out = []
    for label, change in settings:
        cfg = DEFAULT | change
        res = [run_ga(random.Random(seed), **cfg) for seed in range(runs)]
        found = sum(1 for _, g in res if g is not None)
        near = sum(1 for f, _ in res if f >= OPT * 0.97)
        out.append((label, found, near, round(sum(f for f, _ in res) / runs)))
    return out


GA_STATS = ga_stats()


def truck_slide():
    data = json.dumps({"items": [{"name": n, "icon": p, "kg": w, "value": v} for n, p, w, v in ITEMS], "cap": CAP, "penalty": PENALTY,
                       "opt": OPT, "optBits": OPT_BITS, "greedy": GREEDY, "default": DEFAULT}, ensure_ascii=False).replace("</", "<\\/")
    lead = (f"An earthquake has closed the road; one truck can still go. It carries <strong>{CAP} kg</strong>, but the goods weigh far more. "
            "Each item has a <strong>priority</strong>: how much it helps the people up the valley. "
            "<strong>Pack the truck yourself first.</strong> Then let a genetic algorithm evolve loads, one generation at a time.")
    stats = "".join(f"<tr><td>{a}</td><td>{b} of 100</td><td>{c} of 100</td><td>{d}</td></tr>" for a, b, c, d in GA_STATS)
    body = (f'<p class="c2-lead">{lead}</p>'
            f'<div class="demo c2-sim k3-truck" data-demo="k3-truck"><script type="application/json" data-truck>{data}</script></div>'
            '<div><div><h3>The problem as a genetic algorithm</h3><div class="table-wrap"><table class="k3-roomy k3-truck-def"><tbody>'
            "<tr><td><strong>Individual</strong></td><td>one complete load of the truck</td></tr>"
            "<tr><td><strong>Chromosome</strong></td><td>16 genes, one per item: 1 = loaded, 0 = left behind</td></tr>"
            f"<tr><td><strong>Fitness</strong></td><td>sum of the priorities; each kg over {CAP} costs {PENALTY} points</td></tr>"
            "<tr><td><strong>Selection</strong></td><td>tournament: pick 3 loads at random, the fittest becomes a parent</td></tr>"
            "<tr><td><strong>Crossover</strong></td><td>cut both parents at one random point and swap the ends</td></tr>"
            "<tr><td><strong>Mutation</strong></td><td>each gene flips with a small probability: one item is added or taken off</td></tr>"
            "<tr><td><strong>Elitism</strong></td><td>the best load is copied unchanged into the next generation</td></tr>"
            "</tbody></table></div></div>"
            f'<div><h3>100 runs of 60 generations for each setting</h3><div class="table-wrap k3-fit"><table class="k3-roomy"><thead><tr><th>Setting</th><th>Found the best load ({OPT})</th><th>Within 3 %</th><th>Average result</th></tr></thead><tbody>{stats}</tbody></table></div>'
            f'<div class="c2-callout tip"><strong>Greedy is not enough:</strong> loading the best priority per kg first gives {GREEDY}. The best load, {OPT}, leaves the radio set and the stretchers at home and takes the heavy rice sacks instead: it fills the truck to the last kilogram.</div></div></div>')
    (_, f0, n0, a0), (_, f1, _, a1), (_, f2, _, _), (_, f3, _, _), (_, f4, _, _), _ = GA_STATS
    notes = note(
        f"This is a real planning problem of relief work. The truck carries {CAP} kilograms, and the goods weigh much more. Each item has a priority. We want the load with the largest sum.\n\nFirst you pack. Click the items. The bar shows the weight; if it turns red, the truck is too heavy. Most people take the most useful things per kilogram first. That gives {GREEDY}. Good, but not the best.\n\nNow the genetic algorithm. Each row is one load, a chromosome with 16 genes. Press Next step and follow one child: two tournaments choose the parents, a cut point mixes them, and a few genes mutate. The best load is kept by elitism.\n\nThen press Run. Watch the chart: the best line climbs in steps, the average line follows. In our test with 100 runs, the default setting found the best load, {OPT}, in {f0} runs and came within 3 percent in {n0}. Without mutation it found it in {f1} runs: the population loses its variety. Without crossover, {f2}. With 40 loads, {f4}.\n\nSo a genetic algorithm gives a good load fast, not a guarantee. Here we can check, because 16 items have only 65,536 loads. For a warehouse with hundreds of items, nobody can check all loads.",
        "Airlines and shipping companies load containers and aircraft with optimisers of this kind; genetic algorithms are one of the methods used for packing and scheduling problems.",
        "A cook who has a small pot and many ingredients: what gives the most taste for the space?",
        "Why is the best load not the one with the best value per kilogram first?",
        "Because the items do not fit perfectly. Greedy leaves space that nothing useful fills. The best load uses the space completely with a different combination.",
        "The genetic algorithm always finds the best load. It finds a good load quickly; it is not guaranteed to find the best one.",
        "The truck was the bits case. Now the same algorithm on all four kinds of chromosome.",
        moves=["Give two minutes to pack by hand. Ask for the highest score in the room; write it on the board.",
               "Switch to the genetic algorithm and press Next step four times: selection, crossover, mutation, new generation.",
               "Press Run to generation 60. Compare the best with the scores of the class and with the greedy load.",
               "Set mutation to 0 and run again: the population becomes all the same and stops improving. Then crossover off.",
               "Press New seed: another run, another result. That is the honest message of the table."],
    )
    return "§3.3.3 Simulation • Load the relief truck with a genetic algorithm", body, notes, "k3-truck"

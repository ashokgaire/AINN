"""Chapter 3: "inside" views of the three algorithms students find hardest.

minimax_stack_slide() : minimax as recursion. A call stack beside the tree shows which calls are open, what each one
                        has seen so far (v), and how a value is handed back to the caller (chapter3/js/79_abstack.js).
ab_stack_slide()      : alpha–beta in the same view. Every stack row carries α, β and v; a number line shows the window
                        (α, β) of the current call. Rules light up: copy α, β DOWN; return v UP; MAX raises α, MIN lowers β;
                        cut when α ≥ β. The default tree has both kinds of cut (one at a MAX node, one at a MIN node).
wheel_slide()         : roulette-wheel selection for a genetic algorithm (chapter3/js/69_wheel.js): how a random number
                        picks a parent through the running sums, and what happens when one individual is a giant
                        or when all are alike.
Every count quoted on the slides (leaves seen, cuts, shares) is computed and asserted here.
"""

import json

from chapter2_deck import note
from chapter3_games import LEAVES as LEAVES3, NAMES as NAMES3, _tree as tree3_layout

INF = float("inf")


# ---------------------------------------------------------------- the two trees
def tree3():
    """Root (MAX) → A, B (MIN) → C, D, E, F (MAX) → 8 leaves. The tree of the minimax algorithm slide."""
    nodes = tree3_layout()
    out = []
    for n in nodes:
        row = {"id": n["id"], "kind": n["kind"], "kids": n["kids"], "x": n["x"], "y": n["y"] - 12}
        row["name"] = n["name"] if n["kind"] != "leaf" else "abcdefgh"[n["id"] - 7]
        if n["kind"] == "leaf":
            row["value"] = n["value"]
        out.append(row)
    return out


BOOK = [[3, 12, 8], [2, 4, 6], [14, 5, 2]]


def tree_book():
    """Root (MAX) → A, B, C (MIN) → 3 leaves each. The tree of Simulations 12 and 14."""
    nodes = [{"id": 0, "name": "root", "kind": "max", "kids": [1, 2, 3], "x": 500, "y": 50}]
    leaf_id = 4
    for i, group in enumerate(BOOK):
        x = 190 + 310 * i
        kids = list(range(leaf_id, leaf_id + 3))
        nodes.append({"id": i + 1, "name": "ABC"[i], "kind": "min", "kids": kids, "x": x, "y": 180})
        leaf_id += 3
    for i, group in enumerate(BOOK):
        for j, v in enumerate(group):
            nodes.append({"id": 4 + 3 * i + j, "name": "abcdefghi"[3 * i + j], "kind": "leaf", "kids": [], "value": v,
                          "x": 190 + 310 * i + 92 * (j - 1), "y": 330})
    return nodes


def _by_id(nodes):
    return {n["id"]: n for n in nodes}


def alphabeta(nodes, prune=True):
    """Returns (root value, leaves seen in order, cuts as (node name, skipped leaf names, 'alpha'|'beta'))."""
    N, seen, cuts = _by_id(nodes), [], []

    def leaves_under(i):
        n = N[i]
        return [n["name"]] if n["kind"] == "leaf" else [x for k in n["kids"] for x in leaves_under(k)]

    def value(i, a, b):
        n = N[i]
        if n["kind"] == "leaf":
            seen.append(n["name"])
            return n["value"]
        v = -INF if n["kind"] == "max" else INF
        for j, k in enumerate(n["kids"]):
            r = value(k, a, b)
            if n["kind"] == "max":
                v, a = max(v, r), max(a, max(v, r))
            else:
                v, b = min(v, r), min(b, min(v, r))
            if prune and a >= b:
                rest = [x for kk in n["kids"][j + 1:] for x in leaves_under(kk)]
                if rest:
                    cuts.append((n["name"], rest, "beta" if n["kind"] == "max" else "alpha"))
                break
        return v
    return value(0, -INF, INF), seen, cuts


def _check_trees():
    t3, tb = tree3(), tree_book()
    assert [n["value"] for n in t3 if n["kind"] == "leaf"] == LEAVES3 and NAMES3[1:3] == ["A", "B"]
    v, seen, cuts = alphabeta(t3, prune=False)
    assert v == 8 and len(seen) == 8
    v, seen, cuts = alphabeta(t3)
    # D (MAX) sees 9 > β = 8 that it got from A: the leaf d (3) is cut.  B (MIN) sees E = 2 < α = 8 from the root: F is cut.
    assert (v, seen) == (8, ["a", "b", "c", "e", "f"]), (v, seen)
    assert cuts == [("D", ["d"], "beta"), ("B", ["g", "h"], "alpha")], cuts
    v, seen, cuts = alphabeta(tb)
    assert (v, len(seen), cuts) == (3, 7, [("B", ["e", "f"], "alpha")]), (v, seen, cuts)
    return t3, tb


def _stack_sim(mode, modes):
    t3, tb = _check_trees()
    data = {"mode": mode, "modes": modes, "trees": {"deep": {"label": "3 levels (MAX–MIN–MAX)", "nodes": t3},
                                                     "book": {"label": "Book tree (3 × 3)", "nodes": tb}}}
    return (f'<div class="demo c2-sim k3-abs" data-demo="k3-abstack">'
            f'<script type="application/json" data-abs>{json.dumps(data)}</script></div>')


def minimax_stack_slide():
    lead = ("Minimax is a function that <strong>calls itself</strong>. Each open call waits on the <strong>call stack</strong> until its children "
            "have answered. Values are known only on the way <strong>back up</strong>. Press <strong>Next step</strong> and watch the stack grow and shrink.")
    body = f'<p class="c2-lead">{lead}</p>{_stack_sim("minimax", ["minimax"])}'
    notes = note(
        "Many students can calculate minimax on paper but can not follow the program. The reason is the recursion. So here we watch the program itself.\n\nOn the right is the call stack. Each row is a call of minimax that has started but not finished. The top row is the call that is working now.\n\nPress Next. The root starts, and it can not answer, because it needs its children. So it calls minimax for A. A calls C. C calls the leaf a. The leaf answers at once: 4. Now the row of the leaf disappears, and C writes v equals 4. Then the leaf b: 8. C has seen all its children, so C returns 8 to A and disappears from the stack.\n\nSee the pattern: down, down, down, then a value comes back, then down again. The stack is never deeper than the tree. That is why minimax needs so little memory: b times m.\n\nAt the end the root returns 8. The move is the child that gave the 8: A.",
        "Every program that calls a function inside a function uses a call stack. The debugger in your editor shows exactly this list.",
        "A manager asks two team leaders for a number. Each team leader asks the workers, waits, and reports the best or the worst answer upwards. The manager waits until all reports are in.",
        "When the leaf b returns 8, which calls are still waiting on the stack?",
        "The root, A and C. C takes the 8 at once; A and the root still wait for their other children.",
        "“Minimax first builds the whole tree and then calculates.” No: it walks the tree depth-first and keeps only the current path in memory.",
        "Here is the same program as an exam answer.",
        moves=["Before each Next, ask: will the stack grow (a call) or shrink (a return)?",
               "Stop when C returns 8 and point at the stack: three rows. Ask what A still needs.",
               "Switch to the book tree for a second example: only two levels, so the stack has at most three rows."],
    )
    return "§3.4.1 Inside minimax • The call stack, one call at a time", body, notes, "k3-abstack"


def ab_stack_slide():
    lead = ("The hard part of alpha–beta is the direction of the numbers. <strong>α and β go down</strong> (each child gets a copy); "
            "<strong>values come up</strong>. MAX raises α, MIN lowers β. When the window closes, <strong>α ≥ β</strong>, the other children are cut.")
    rules = ('<div class="k3-abs-key"><div><b style="color:#1f63ad">α</b> = what MAX already has for sure on this path. Starts at −∞, can only grow.</div>'
             '<div><b style="color:#b34a14">β</b> = what MIN already has for sure on this path. Starts at +∞, can only fall.</div>'
             '<div><b style="color:#1d8a5b">The window (α, β)</b> = the values that can still change the decision. If it is empty, stop.</div></div>')
    body = f'<p class="c2-lead">{lead}</p>{rules}{_stack_sim("alphabeta", ["alphabeta", "minimax"])}'
    notes = note(
        "This tree has three levels, and it has both kinds of cut. Watch the number line on the right. The blue mark is alpha, the orange mark is beta, and the green part between them is the window: the values that still matter.\n\nThe root starts with minus infinity and plus infinity. The whole line is green. The root calls A and gives it a copy: minus infinity, plus infinity. A gives C a copy. C reads 4 and 8: v becomes 8, alpha becomes 8. C returns 8 to A. A is MIN, so A lowers beta: beta is 8.\n\nNow the first cut. A calls D, and D gets a copy of alpha minus infinity and beta 8. D reads 9. D is MAX, so alpha becomes 9. Look at the line: alpha 9 is right of beta 8. The window is empty. D stops; the leaf 3 is cut. Why is it safe? D is worth 9 or more. A is MIN and already has 8, so A will never choose D.\n\nThe second cut is higher up. A returns 8 to the root, so the root has alpha 8. B gets a copy: alpha 8. B calls E with alpha 8. E reads 2 and minus 2 and returns 2. B is MIN, so beta becomes 2. Alpha 8, beta 2: closed. The whole subtree F is cut, two leaves. MAX already has 8, and B is worth 2 or less.\n\nFive of eight leaves, the same answer 8, the same move A.",
        "Chess engines spend a lot of effort on move ordering, because a good first move closes the window early, and then everything else is cut fast.",
        "Buying a phone. You already have an offer for 30,000 (that is α). A second shop's first phone costs 35,000, and that shop will only show you more expensive ones (that is MIN for you). You leave without looking at the rest.",
        "At D, β is 8. Where does this 8 come from, and why does D need it?",
        "From A: A already has 8 from C, and A is MIN. D needs it to know that anything above 8 will be refused by A.",
        "“α and β are calculated at the leaves and go up.” No: values go up. α and β are copied down from the caller and updated in the node itself.",
        "Here is the same algorithm as an exam answer.",
        moves=["Before the first cut, ask: D has 9 now. Should it look at its second leaf? Let the class argue first.",
               "At the second cut, point at the copied α = 8 in B's stack row: the root's knowledge travelled down two levels.",
               "Switch to Minimax mode on the same tree and compare: 8 of 8 leaves, the same value.",
               "Switch to the book tree: one cut, 7 of 9 leaves, as in Simulation 14."],
    )
    return "§3.4.2 Inside alpha–beta • What goes down, what comes up", body, notes, "k3-abstack"


# ---------------------------------------------------------------- the roulette wheel
PRESETS = {
    "x2": {"label": "Maximise x²", "strings": ["10110", "00111", "11001", "01010"]},
    "giant": {"label": "One giant", "strings": ["11111", "00011", "00101", "00010"]},
    "alike": {"label": "All alike", "strings": ["11100", "11011", "11101", "11010"]},
}


def wheel_data():
    out = {}
    for key, p in PRESETS.items():
        rows = [{"s": s, "x": int(s, 2), "f": int(s, 2) ** 2} for s in p["strings"]]
        out[key] = {"label": p["label"], "rows": rows}
    total = sum(r["f"] for r in out["x2"]["rows"])
    assert [r["f"] for r in out["x2"]["rows"]] == [484, 49, 625, 100] and total == 1258
    assert round(100 * 961 / sum(r["f"] for r in out["giant"]["rows"])) == 96
    shares = [r["f"] / sum(q["f"] for q in out["alike"]["rows"]) for r in out["alike"]["rows"]]
    assert max(shares) - min(shares) < 0.06
    return out


def wheel_slide():
    data = json.dumps(wheel_data())
    lead = ("Selection is the step where a random number meets the fitness. On a <strong>roulette wheel</strong> each individual gets a slice "
            "as large as its share of the total fitness. Spin, and see which slice the pointer stops on: that individual becomes a parent.")
    code = ('<pre class="k3-code">def roulette(population, fitness):\n'
            '    # the pointer stops at a random r\n'
            '    r = random.uniform(0, sum(fitness))\n'
            '    running = 0\n'
            '    for s, f in zip(population, fitness):\n'
            '        running += f      # end of this slice\n'
            '        if r &lt; running:\n'
            '            return s</pre>')
    cards = ('<div class="k3-abs-key k3-wheel-key">'
             '<div><b>Share</b> = f ÷ Σf. The chance to be picked in one spin.</div>'
             '<div><b>Expected copies</b> = share × number of spins = f ÷ average f.</div>'
             '<div><b>Too strong:</b> one giant takes almost every spin, and diversity is lost. <b>Too weak:</b> all alike, so selection is almost random. '
             'Tournament or rank selection fixes both.</div></div>')
    body = (f'<p class="c2-lead">{lead}</p><div class="demo c2-sim k3-wheel" data-demo="k3-wheel">'
            f'<script type="application/json" data-wheel>{data}</script></div>'
            f'<div class="c2-split"><div><h3>How a program spins the wheel</h3>{code}</div><div><h3>Read the numbers</h3>{cards}</div></div>')
    notes = note(
        "Selection is the step that students find most mysterious: “fitter ones are chosen more often”, but how does the program do it? With one random number and a running sum.\n\nWe maximise x squared, x between 0 and 31, with four strings. 11001 is 25, fitness 625. The total is 1258, so 11001 gets 625 of 1258, about half of the wheel. 00111 is 7, fitness 49, a thin slice of 4 percent.\n\nPress Spin once. The program draws a number r between 0 and 1258. Look at the table: the running sums are 484, 533, 1158, 1258. If r is 812, it is past 533 but below 1158, so it falls in the slice of 11001. That is the whole trick: the wheel is just the running sums.\n\nNow Spin 4: one generation needs four parents. Often 11001 is picked twice, and 00111 not at all. Spin 1000: the counts come very close to the expected numbers.\n\nThen the two problems. One giant: 11111 has 96 percent of the wheel. After one generation almost all parents are copies of it. The population loses its variety, and it can get stuck. All alike: every slice is about a quarter. Selection hardly prefers anybody, and progress is slow. This is why the truck and the case lab use tournament selection: pick three at random, the best of them wins. It depends only on who is better, not on how much.",
        "Roulette selection is also used outside GAs: particle filters in robot localisation resample their guesses with exactly this wheel.",
        "A raffle where each person gets as many tickets as their score. More tickets, more chances, but no guarantee.",
        "Why can the weakest string still be chosen?",
        "Its slice is small but not zero. If r falls inside it, it is picked. This keeps some variety in the population.",
        "“The fittest individual is always selected.” No: it is selected most often on average, but each spin is random.",
        "Now the whole algorithm, one generation, on paper.",
        moves=["Spin once and read the running sums aloud: where does r fall?",
               "Ask for a bet before Spin 4: which string will be picked twice?",
               "Spin 1000 and compare the counts with the expected copies.",
               "Choose One giant and then All alike. Ask what goes wrong in each, and why tournament selection helps."],
    )
    return "§3.3.3 Selection • Spinning the roulette wheel", body, notes, "k3-wheel"


# ---------------------------------------------------------------- watch a population evolve (8 × 8 pictures)
TARGETS = {
    "Smiley": ["00111100", "01000010", "10100101", "10000001", "10100101", "10011001", "01000010", "00111100"],
    "House": ["00011000", "00111100", "01111110", "11111111", "01000010", "01011010", "01011010", "01111110"],
    "Letter A": ["00011000", "00100100", "01000010", "01000010", "01111110", "01000010", "01000010", "01000010"],
}


def _bits(rows):
    return [int(c) for r in rows for c in r]


def evolve(target, seed, sel="tour", cross="one", mut=1, elite=True, n=16, max_gen=400):
    """The same GA as chapter3/js/66_population.js. Returns the generation of the first perfect picture, or None."""
    import random
    r = random.Random(seed)
    L = len(target)
    fit = lambda g: sum(a == b for a, b in zip(g, target))
    pop = sorted(([r.randint(0, 1) for _ in range(L)] for _ in range(n)), key=fit, reverse=True)

    def pick():
        if sel == "tour":
            return max((r.randrange(n) for _ in range(3)), key=lambda i: fit(pop[i]))
        return r.choices(range(n), weights=[fit(p) for p in pop])[0]
    for gen in range(1, max_gen + 1):
        kids = [pop[0][:]] if elite else []
        while len(kids) < n:
            a, b = pop[pick()], pop[pick()]
            if cross == "one":
                k = r.randrange(1, L)
                c = a[:k] + b[k:]
            elif cross == "uni":
                c = [x if r.random() < 0.5 else y for x, y in zip(a, b)]
            else:
                c = a[:]
            c = [x ^ 1 if r.random() < mut / 64 else x for x in c]
            kids.append(c)
        pop = sorted(kids, key=fit, reverse=True)
        if fit(pop[0]) == L:
            return gen
    return None


def population_stats(runs=100):
    t = _bits(TARGETS["Smiley"])
    out = {}
    for name, kw in {"default": {}, "no mutation": {"mut": 0}, "roulette": {"sel": "wheel"},
                     "no crossover": {"cross": "none"}, "high mutation": {"mut": 10}, "no elitism": {"elite": False}}.items():
        gens = [evolve(t, s, **kw) for s in range(runs)]
        ok = sorted(g for g in gens if g)
        out[name] = {"solved": len(ok), "median": ok[len(ok) // 2] if ok else None}
    return out


# population_stats(100) on the smiley, measured once (it takes about 90 s, so it is not run in the build):
# runs of 100 that reach 64/64 within 400 generations, and the median generation of those that do.
POP_STATS = {"default": (100, 59), "no crossover": (100, 90), "no elitism": (100, 72),
             "roulette": (26, 326), "no mutation": (0, None), "high mutation": (0, None)}


def population_slide():
    for rows in TARGETS.values():
        assert len(rows) == 8 and all(len(r) == 8 for r in rows)
    data = json.dumps({"targets": [{"name": k, "bits": _bits(v)} for k, v in TARGETS.items()]})
    lead = ("Sixteen individuals, each a chromosome of 64 bits drawn as an 8 × 8 picture. Fitness = pixels that match the target. "
            "Press <strong>Next generation</strong>: fit pictures get more children. <strong>Click a child</strong> to see where each of its pixels came from.")
    body = (f'<p class="c2-lead">{lead}</p><div class="demo c2-sim k3-pop" data-demo="k3-population">'
            f'<script type="application/json" data-pop>{data}</script></div>'
            '<div class="c2-callout"><strong>A toy, on purpose.</strong> In a real problem nobody knows the target; the fitness is a measurement, '
            'such as the priority of a truck load or the length of a round. A picture only makes the population <em>visible</em>.</div>')
    st = POP_STATS
    notes = note(
        f"This is the genetic algorithm with nothing hidden. Every individual is a picture, so you can see the whole population at once.\n\nGeneration 0 is noise: sixteen random pictures. Each matches about half of the 64 pixels, so the fitness is near 32.\n\nPress Next generation. On the left are the parents. Under each one you see how many children it got: ×3, ×2, or “no child”, faded. That is selection. On the right are the children. Click one: in the panel you see parent A in blue and parent B in orange, and the child. With one-point crossover the top rows come from A and the rest from B. A red frame is a mutated pixel.\n\nNow Play. Watch three things. The pictures on the right start to look like a face. The consensus picture, which is the average of the population, goes from grey to black and white: the population agrees more and more. And in the chart, the cloud of dots rises and becomes narrow.\n\nWe measured it 100 times on the smiley: with the default settings every run reached 64 of 64, typically after about {st['default'][1]} generations. Without crossover it takes about {st['no crossover'][1]}. With mutation zero, no run of 100 finished: a pixel that is wrong in every individual is lost forever, and the consensus marks it with a red frame. With mutation 10 of 64 none finished either: too much noise destroys good pictures. And with the roulette wheel only {st['roulette'][0]} of 100 finished within 400 generations, because all fitness values are close together, between 30 and 64: the slices are almost equal, as we saw on the wheel.",
        "Evolutionary art and design tools do exactly this with real images; engineers use the same loop where the fitness is a simulation of a wing or an antenna.",
        "A class that copies homework from the best students: the answers improve fast, but if everybody copies the same mistake, nobody can find the right answer any more.",
        "Set the mutation to 0 and play. Why does the best stay below 64 for ever?",
        "Some pixel is wrong in every picture (red frame in the consensus). Crossover only mixes existing pixels, so it can never create the right one.",
        "“The children are always better than the parents.” Click some children: many are worse. The population improves because selection prefers the good ones in the next round.",
        "Selection looked like magic: fit pictures got more children. How does the program decide?",
        moves=["Next generation twice. Click a child, name its two parents, and find the red pixel.",
               "Play until the face appears. Point at the consensus picture and the narrowing cloud of dots.",
               "New population, mutation 0, Play: the red lost pixels. Then 10/64: the noise.",
               "Roulette wheel: slow. Ask why, and keep the answer for the next slide."],
    )
    return "§3.3.3 Simulation • Watch a population evolve", body, notes, "k3-population"

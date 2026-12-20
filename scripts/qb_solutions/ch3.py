"""Chapter 3 · Problem Solving and Search — full solutions to the long questions.

Questions that repeat a past-paper question reuse its model answer (past_papers_data), so the two pages
never disagree; the figures here are shown with both (see qb_solutions/pp_figures.py).
"""

import math

from figures import diagram, matrices, plot
from past_papers_data import QUESTIONS

PP = {q["id"]: q["answer"] for q in QUESTIONS}

# ---------------------------------------------------------------- figures
WATER_JUG = diagram(
    {
        "s0": (60, 50, "(0,0)", {"kind": "goal"}), "s1": (170, 50, "(4,0)"), "s2": (280, 50, "(1,3)"),
        "s3": (390, 50, "(1,0)"), "s4": (500, 50, "(0,1)"), "s5": (500, 150, "(4,1)"),
        "s6": (390, 150, "(2,3)", {"kind": "agent", "bold": True}),
        "a1": (170, 150, "(0,3)", {"kind": "plain"}), "a2": (60, 150, "(4,3)", {"kind": "plain"}),
        "a3": (280, 150, "(3,0)", {"kind": "plain"}),
    },
    [("s0", "s1", "R1 fill 4"), ("s1", "s2", "R6 pour 4→3"), ("s2", "s3", "R4 empty 3"), ("s3", "s4", "R8 pour 4→3"),
     ("s4", "s5", "R1 fill 4", {"lx": 34}), ("s5", "s6", "R6 pour 4→3"),
     ("s0", "a1", "R2", {"dashed": True}), ("s1", "a2", "R2", {"dashed": True}), ("a1", "a3", "R7", {"dashed": True})],
    560, 190,
    "Solution path through the water-jug state space (x = 4-L jug, y = 3-L jug); dashed: some other branches "
    "a breadth-first search also generates. Goal (2, y) reached in 6 rule firings.",
)


def _minimax_tree() -> str:
    leaves = [5, 2, 7, 2, 2, 1, 8, 2, 6, 3, 5, 1, 4, 3]
    pruned = {3, 6, 7, 8, 9, 12, 13}  # leaf indexes never evaluated
    maxes = [("M1", 5, False), ("M2", "≥7", False), ("M3", 2, False), ("M4", "", True), ("M5", "", True),
             ("M6", 5, False), ("M7", "", True)]
    nodes, edges = {}, []
    W = 760
    lx = [40 + i * (W - 80) / 13 for i in range(14)]
    for i, v in enumerate(leaves):
        nodes[f"l{i}"] = (lx[i], 250, str(v), {"shape": "box", "w": 34, "h": 28,
                                               **({"fill": "#f1f3f5", "stroke": "#c3ccd4", "color": "#9aa7b3"} if i in pruned else {})})
    for j, (name, val, cut) in enumerate(maxes):
        x = (lx[2 * j] + lx[2 * j + 1]) / 2
        label = f"{name}\n{val}" if val != "" else f"{name}\npruned"
        nodes[name] = (x, 170, label, {"shape": "box", "w": 62, "h": 40, "kind": "mem",
                                       **({"fill": "#f1f3f5", "stroke": "#c3ccd4", "color": "#9aa7b3"} if cut else {})})
        for k in (2 * j, 2 * j + 1):
            cut_edge = k in pruned
            edges.append((name, f"l{k}", "", {"none": True, "dashed": cut_edge, "color": "#c3ccd4" if cut_edge else "#4d6275"}))
    mins = [("MIN-1", "5", ["M1", "M2"]), ("MIN-2", "≤2", ["M3", "M4", "M5"]), ("MIN-3", "≤5 → 5", ["M6", "M7"])]
    for name, val, kids in mins:
        x = sum(nodes[k][0] for k in kids) / len(kids)
        nodes[name] = (x, 90, f"{name}\n{val}", {"shape": "box", "w": 80, "h": 40, "kind": "env"})
        for k in kids:
            cut = k in ("M4", "M5", "M7")
            edges.append((name, k, "", {"none": True, "dashed": cut, "color": "#c3ccd4" if cut else "#4d6275"}))
    nodes["root"] = (nodes["MIN-2"][0], 20, "MAX root = 5", {"kind": "agent", "w": 150, "h": 30, "bold": True})
    for name, *_ in mins:
        edges.append(("root", name, "", {"none": True}))
    edges.append(("root", "MIN-1", "best move", {"none": True, "color": "#206962", "lx": -30}))
    nodes["n1"] = (nodes["M2"][0] + 60, 205, "β cut", {"shape": "text", "size": 11, "color": "#b8323e"})
    nodes["n2"] = (nodes["M4"][0] + 40, 130, "α cut", {"shape": "text", "size": 11, "color": "#b8323e"})
    nodes["n3"] = (nodes["M7"][0] + 10, 130, "α cut", {"shape": "text", "size": 11, "color": "#b8323e"})
    return diagram(nodes, edges, W, 275,
                   "Alpha–beta on the 14-leaf past-paper tree (left to right). Grey, dashed = never evaluated: "
                   "7 of 14 leaves are pruned, the root value is still 5.")


MINIMAX_TREE = _minimax_tree()

FARMER = diagram(
    {
        "a": (260, 25, "FWGC | ·", {"kind": "goal"}), "b": (260, 90, "WC | FG"), "c": (260, 155, "FWC | G"),
        "d": (140, 225, "C | FWG"), "e": (380, 225, "W | FGC"), "f": (140, 295, "FGC | W"), "g": (380, 295, "FWG | C"),
        "h": (260, 365, "G | FWC"), "i": (260, 430, "FG | WC"), "j": (260, 495, "· | FWGC", {"kind": "agent", "bold": True}),
    },
    [("a", "b", "take goat →", {"lx": 52}), ("b", "c", "← return alone", {"lx": 58}), ("c", "d", "take wolf →", {"lx": -50}),
     ("c", "e", "take cabbage →", {"lx": 58}), ("d", "f", "← bring goat", {"lx": -50}), ("e", "g", "← bring goat", {"lx": 50}),
     ("f", "h", "take cabbage →", {"lx": -58}), ("g", "h", "take wolf →", {"lx": 50}), ("h", "i", "← return alone", {"lx": 58}),
     ("i", "j", "take goat →", {"lx": 52})],
    520, 520,
    "All 10 safe states of the river crossing (left bank | right bank; F farmer, W wolf, G goat, C cabbage). "
    "Each edge is a crossing; the two branches are the two 7-step solutions.",
)

GA_CROSSOVER = matrices(
    [("Parent 1 (13)", [[0, 1, 1, 0, 1]], {"hi": {(0, 4)}}), ("Parent 2 (24)", [[1, 1, 0, 0, 0]], {"hi": {(0, 4)}}), "→",
     ("Child 1 (12)", [[0, 1, 1, 0, 0]], {"hi": {(0, 4)}}), ("Child 2 (25)", [[1, 1, 0, 0, 1]], {"hi": {(0, 4)}})],
    "Single-point crossover after bit 4: the tails (highlighted) are swapped.", cell=30,
)

GA_WHEEL = plot(
    520, 240, x=(0, 5), y=(0, 0.6), xlabel="Chromosome", ylabel="Selection probability",
    series=[], points=[(1, 0.144, "01101: 0.144"), (2, 0.492, "11000: 0.492"), (3, 0.055, "01000: 0.055"),
                       (4, 0.309, "10011: 0.309")],
    lines=[(1, 0, 1, 0.144, {"color": "#206962"}), (2, 0, 2, 0.492, {"color": "#206962"}),
           (3, 0, 3, 0.055, {"color": "#206962"}), (4, 0, 4, 0.309, {"color": "#206962"})],
    xticks=[1, 2, 3, 4], yticks=[0, 0.2, 0.4, 0.6],
    caption="Roulette-wheel selection: each chromosome's slice is f(x)/Σf, so 11000 (x = 24) is picked about twice.",
)

GREEDY_GRAPH = diagram(
    {
        "S": (80, 120, "S\nh=3", {"shape": "circle", "w": 58, "kind": "goal"}),
        "A": (80, 30, "A\nh=1", {"shape": "circle", "w": 58, "kind": "out"}),
        "B": (240, 120, "B\nh=4", {"shape": "circle", "w": 58}),
        "C": (400, 120, "C\nh=2", {"shape": "circle", "w": 58}),
        "G": (560, 120, "G\nh=0", {"shape": "circle", "w": 58, "kind": "agent"}),
        "note": (300, 40, "A is a dead end that LOOKS closest to G", {"shape": "text", "size": 12, "color": "#b8323e"}),
    },
    [("S", "A", "1", {"both": True, "none": True}), ("S", "B", "2", {"none": True}), ("B", "C", "2", {"none": True}),
     ("C", "G", "2", {"none": True})],
    620, 170, "Edge numbers are step costs; h is an admissible estimate of the distance to G.",
)

LANDSCAPE = plot(
    600, 260, x=(0, 100), y=(0, 10), xlabel="State space", ylabel="Objective (value)",
    series=[("", [(x, 2 + 2.2 * math.exp(-((x - 18) / 8) ** 2) + 5 * math.exp(-((x - 72) / 9) ** 2)
                   + (1.6 if 38 <= x <= 52 else 1.6 * math.exp(-((x - 38) / 3) ** 2) if x < 38 else 1.6 * math.exp(-((x - 52) / 3) ** 2)))
                  for x in range(0, 101)])],
    points=[(18, 4.2, "local maximum"), (45, 3.6, "plateau / flat region"), (72, 7.0, "global maximum", {"color": "#c0612b"}),
            (10, 3.1, "start", {"shape": "s", "size": 5, "color": "#3a5fb0"})],
    xticks=[], yticks=[],
    caption="Hill climbing moves uphill only, so from 'start' it stops at the local maximum; A* would never get stuck "
            "because it keeps every alternative on its frontier.",
)

SA_ACCEPT = plot(
    560, 260, x=(0, 20), y=(0, 1), xlabel="Temperature T", ylabel="P(accept worse move) = e^(ΔE/T)",
    series=[("ΔE = −1", [(t / 10, math.exp(-1 / (t / 10))) for t in range(1, 201)]),
            ("ΔE = −5", [(t / 10, math.exp(-5 / (t / 10))) for t in range(1, 201)], {"dashed": True})],
    xticks=[0, 5, 10, 15, 20], yticks=[0, 0.25, 0.5, 0.75, 1],
    caption="Hot: almost every bad move is accepted (exploration). Cold: only tiny bad moves are (exploitation). "
            "Larger drops are always less likely to be accepted.",
)

AUSTRALIA = diagram(
    {
        "WA": (70, 120, "WA", {"shape": "circle", "w": 56, "fill": "#cfe0fb", "stroke": "#3a5fb0"}),
        "NT": (210, 50, "NT", {"shape": "circle", "w": 56, "fill": "#d8f0d6", "stroke": "#3f8a37"}),
        "SA": (240, 160, "SA", {"shape": "circle", "w": 56, "fill": "#f8d5d2", "stroke": "#b8323e"}),
        "Q": (370, 60, "Q", {"shape": "circle", "w": 56, "fill": "#cfe0fb", "stroke": "#3a5fb0"}),
        "NSW": (400, 170, "NSW", {"shape": "circle", "w": 56, "fill": "#d8f0d6", "stroke": "#3f8a37"}),
        "V": (330, 250, "V", {"shape": "circle", "w": 56, "fill": "#cfe0fb", "stroke": "#3a5fb0"}),
        "T": (470, 260, "T", {"shape": "circle", "w": 56, "fill": "#f8d5d2", "stroke": "#b8323e"}),
    },
    [("WA", "NT", "", {"none": True}), ("WA", "SA", "", {"none": True}), ("NT", "SA", "", {"none": True}),
     ("NT", "Q", "", {"none": True}), ("SA", "Q", "", {"none": True}), ("SA", "NSW", "", {"none": True}),
     ("SA", "V", "", {"none": True}), ("Q", "NSW", "", {"none": True}), ("NSW", "V", "", {"none": True})],
    540, 290, "Constraint graph of the Australia map (edge = 'must differ'), coloured with the solution found below: "
              "red = SA, T; green = NT, NSW; blue = WA, Q, V.",
)

PUZZLE = matrices(
    [("Start state", [[7, 2, 4], [5, " ", 6], [8, 3, 1]]), "→", ("Goal state", [[" ", 1, 2], [3, 4, 5], [6, 7, 8]])],
    "8-puzzle instance (Russell & Norvig): h₁ = 8 misplaced tiles, h₂ = 18 total Manhattan distance; the true "
    "optimal cost h* = 26.", cell=38,
)

# ---------------------------------------------------------------- answers
LONG = {
    0: WATER_JUG + "\n\n" + PP["c3-water-jug"],
    1: MINIMAX_TREE + """

### 1. Minimax values (bottom-up)
MAX nodes take the maximum of their leaves, MIN nodes the minimum of their children:
| Node | Children | Value |
|---|---|---|
| M1 (MAX) | 5, 2 | 5 |
| M2 (MAX) | 7, 2 | 7 |
| M3 (MAX) | 2, 1 | 2 |
| M4 (MAX) | 8, 2 | 8 |
| M5 (MAX) | 6, 3 | 6 |
| M6 (MAX) | 5, 1 | 5 |
| M7 (MAX) | 4, 3 | 4 |
| MIN-1 | M1 = 5, M2 = 7 | **5** |
| MIN-2 | M3 = 2, M4 = 8, M5 = 6 | **2** |
| MIN-3 | M6 = 5, M7 = 4 | **4** |
| Root (MAX) | 5, 2, 4 | **5** → best move: MIN-1 |

### 2. Alpha–beta pruning, left to right
**α** = best value MAX is guaranteed so far (raised at MAX nodes); **β** = best value MIN is guaranteed so far (lowered at MIN nodes). A node's remaining children are pruned as soon as **α ≥ β**.

| Step | Node visited | Computation | (α, β) after | Cut-off |
|---|---|---|---|---|
| 1 | M1 | leaves 5, 2 → M1 = 5 | MIN-1: (−∞, 5) | — |
| 2 | M2 | leaf 7 → M2 ≥ 7; at M2 α = 7 ≥ β = 5 | — | **β-cutoff**: M2's 2nd leaf (2) pruned |
| 3 | MIN-1 | min(5, ≥7) = 5 | root: (5, +∞) | — |
| 4 | M3 | leaves 2, 1 → M3 = 2 | MIN-2: β = 2, α = 5 | — |
| 5 | MIN-2 | α = 5 ≥ β = 2 → MIN-2 ≤ 2 can never beat 5 | — | **α-cutoff**: M4 (8, 2) and M5 (6, 3) pruned |
| 6 | M6 | leaves 5, 1 → M6 = 5 | MIN-3: β = 5, α = 5 | — |
| 7 | MIN-3 | α = 5 ≥ β = 5 → MIN-3 ≤ 5 cannot improve the root | — | **α-cutoff**: M7 (4, 3) pruned |
| 8 | Root | max(5, ≤2, ≤5) = 5 | — | — |

### 3. Result
- **Root value = 5**; MAX's best move is to **MIN-1** (same answer as plain minimax).
- Leaves evaluated: 5, 2, 7, 2, 1, 5, 1 → **7 of 14**.
- Pruned: one leaf by a β-cutoff (under M2); M4, M5 (4 leaves) and M7 (2 leaves) by α-cutoffs.
- Alpha–beta never changes the result; with perfect move ordering it examines O(b^(m/2)) nodes instead of O(b^m).
""",
    2: FARMER + "\n\n" + PP["c3-farmer"] + """

**Legal vs illegal states.** A state is illegal when, on the bank *without* the farmer, the wolf is with the goat or the goat is with the cabbage. The 6 illegal states are (F,W,G,C) = (L,R,R,L), (L,R,R,R), (L,L,R,R), (R,L,L,R), (R,L,L,L), (R,R,L,L) — i.e. W = G ≠ F or G = C ≠ F. The other 10 states are legal and form the graph above.
""",
    3: GA_WHEEL + "\n\n" + GA_CROSSOVER + "\n\n" + PP["c3-ga"],
    4: GREEDY_GRAPH + """

### 1. Why greedy best-first search is incomplete
Greedy best-first search expands the node with the smallest **h(n)** — the node that *looks* closest to the goal — and ignores the cost already paid. In its tree-search form it keeps no record of visited states, so:
1. a **dead end** with a small h keeps attracting it;
2. after backing out of the dead end, the same tempting node is regenerated and chosen again → **infinite loop**;
3. even when it reaches a goal, the path need not be the cheapest (not optimal).

### 2. Greedy on the example graph (S → G)
| Step | Frontier (h) | Expand | Children added |
|---|---|---|---|
| 1 | S(3) | S | A(1), B(4) |
| 2 | A(1), B(4) | A | S(3) — A's only neighbour |
| 3 | S(3), B(4) | S | A(1), B(4) |
| 4 | A(1), B(4), B(4) | A | S(3) |
| … | … | S, A, S, A … | **never expands B → never reaches G** |

### 3. A* (f = g + h) on the same graph
| Step | Expand (g, h, f) | Frontier after (f) |
|---|---|---|
| 1 | S (0, 3, 3) | A 2, B 6 |
| 2 | A (1, 1, 2) | S 5, B 6 |
| 3 | S (2, 3, 5) | A 4, B 6, B 8 |
| 4 | A (3, 1, 4) | B 6, S 7, B 8 |
| 5 | B (2, 4, 6) | C 6, S 7, S 7, B 8 |
| 6 | C (4, 2, 6) | G 6, … |
| 7 | **G (6, 0, 6)** | goal popped → path S–B–C–G, cost **6** |

Each trip around the S–A loop adds to **g**, so the looping nodes' f-values (2 → 4 → 6 → …) eventually exceed f(B) = 6 and A* leaves the loop. This is uniform-cost search guided by h: the cost term guarantees progress, the heuristic speeds it up.

### 4. Why A* is complete and optimal
- **Complete:** every step has a positive cost, so g grows along any cycle; nodes with f ≤ C* are finite, and the goal is reached.
- **Optimal (admissible h):** if h(n) ≤ h*(n), a sub-optimal goal G₂ has f(G₂) = g(G₂) > C* ≥ f(n) for every node n on the optimal path, so G₂ is never popped before the optimal goal. With a **consistent** h, graph search also never needs to reopen a node.

### 5. Practical fixes for greedy search
1. Keep an **explored (closed) set** — graph search makes greedy complete in finite state spaces (here: S, A, then B, C, G), but still not optimal.
2. Switch to **A\\*** with an admissible heuristic for optimal paths.
3. Use a better heuristic (no misleading dead ends) or a depth limit with backtracking.
""",
    5: LANDSCAPE + """

### 1. The two algorithms
- **A\\* search** is a *systematic* search for a **path**: it expands the frontier node with the lowest f(n) = g(n) + h(n), keeps all alternatives on a priority queue, and returns the complete path to the goal.
- **Hill climbing** is a *local* search for a good **state**: it keeps only the current state and moves to the best neighbour while that improves the objective; it stops at a peak. The path does not matter (8-queens, timetables, VLSI layout).

### 2. Comparison
| Criterion | Hill climbing | A* search |
|---|---|---|
| Type | Local search / optimisation | Informed systematic (best-first) search |
| What it returns | A final state (configuration) | An optimal path from start to goal |
| Evaluation | Objective or heuristic value of the current state only | f(n) = g(n) + h(n): cost so far + estimate to go |
| Memory | O(1) — current state (and its neighbours) | O(b^d) — whole frontier and explored set |
| Completeness | **No** — gets stuck on local maxima, plateaux, ridges | **Yes** (finite branching, positive step costs) |
| Optimality | **No** — finds a local optimum | **Yes** with an admissible (tree) / consistent (graph) heuristic |
| Backtracking | None — never revisits alternatives | Implicit — any frontier node can be expanded next |
| Role of heuristic | It *is* the objective to climb | Guides order of expansion; must not overestimate |
| Speed | Very fast per step; good for huge state spaces | Can be slow and memory-hungry for large d |
| Fixes for weaknesses | Random restarts, sideways moves, stochastic HC, simulated annealing | IDA*, SMA*, weighted A*, better heuristics |
| Typical use | 8-queens, scheduling, tuning parameters, training a model by gradient ascent/descent | Route planning (maps, games), robot motion planning, puzzle solving |

### 3. Example contrast
In route finding from Kathmandu to Pokhara, A* returns the shortest road route because it compares all partial routes by g + h. Hill climbing on "straight-line distance to Pokhara" would greedily take the road that points west and can get stuck at a town whose neighbours are all farther away (a local optimum), with no way back.

### 4. Conclusion
Use **A\\*** when you need a guaranteed best path and the state space fits in memory; use **hill climbing** (or its stochastic variants) when only the final configuration matters and the space is too large for systematic search.
""",
    6: SA_ACCEPT + """

### 1. The problem with hill climbing
Hill climbing only accepts moves that improve the objective. At a **local maximum**, on a **plateau** or along a **ridge** no neighbour is better, so it stops — it can never go downhill to reach a higher peak elsewhere.

### 2. Idea of simulated annealing (SA)
Inspired by **annealing** in metallurgy: metal is heated and cooled slowly so its atoms settle into a low-energy crystal. SA picks a **random** neighbour:
- if it is better (ΔE > 0), **always accept**;
- if it is worse (ΔE < 0), **accept it with probability e^(ΔE/T)**.

The temperature **T** starts high and decreases. Early on (high T) the search explores freely and can escape local maxima; later (low T) it behaves like hill climbing and settles at a peak.

### 3. Pseudocode
```
function SIMULATED-ANNEALING(problem, schedule) returns a state
    current ← problem.INITIAL
    for t = 1 to ∞ do
        T ← schedule(t)
        if T = 0 then return current
        next ← a randomly selected successor of current
        ΔE ← VALUE(next) − VALUE(current)
        if ΔE > 0 then current ← next
        else current ← next only with probability e^(ΔE / T)
```

### 4. Cooling schedule
- **Geometric (most common):** T(k+1) = α · T(k), with α between 0.8 and 0.99.
- **Linear:** T(k) = T₀ − c·k. **Logarithmic:** T(k) = c / log(1 + k) — theoretically reaches the global optimum with probability → 1, but very slowly.
- Choose T₀ so that most bad moves are accepted at first (e.g. 80%), and repeat several moves at each temperature.
- If T is lowered **slowly enough**, SA finds a global optimum with probability approaching 1.

### 5. Numerical illustration
Current value 20, random neighbour value 17 → ΔE = −3.
| T | e^(ΔE/T) | Meaning |
|---|---|---|
| 10 | e^(−0.3) = 0.74 | worse move usually accepted (exploration) |
| 3 | e^(−1) = 0.37 | sometimes accepted |
| 1 | e^(−3) = 0.05 | rarely accepted |
| 0.5 | e^(−6) = 0.0025 | practically never (pure hill climbing) |

### 6. Why it approaches the global optimum
At high temperature SA performs a near-random walk over the landscape, so it is not trapped by the first peak; as T falls, the probability of leaving a high, wide peak becomes smaller than that of leaving a low, narrow one, so the search ends up in the best region. Applications: VLSI layout, timetabling, travelling salesman, job-shop scheduling.
""",
    7: """### 1. Setting
Uniform tree, branching factor **b = 10**, shallowest goal at depth **d = 5** (root at depth 0). Worst case: the goal is the last node at depth 5. Goal test when a node is generated (BFS) / expanded (DFS, IDS).

### 2. Breadth-first search (BFS)
Generates every node level by level:
**N(BFS) = b + b² + b³ + b⁴ + b⁵ = 10 + 100 + 1,000 + 10,000 + 100,000 = 111,110 nodes** (111,111 counting the root).
- **Memory:** BFS keeps the whole frontier: about b^d = **10⁵ nodes** (O(b^d)). At 1 KB per node ≈ 100 MB. One level deeper (d = 6) needs ≈ 1 GB.
- Complete: yes. Optimal: yes, if all step costs are equal.

### 3. Depth-first search (DFS)
- Dives down one branch first. If the tree is infinite or has cycles it can descend forever — **not complete**, **not optimal**.
- With a maximum depth m, time is O(b^m): with m = 5 it can still generate up to ≈ 111,110 nodes in the worst case, but if m is large (say 20) it is 10²⁰ — hopeless — and may find a deep, poor solution.
- **Memory:** only the current path plus unexpanded siblings: **b·m = 10 × 5 = 50 nodes** (O(bm)) — tiny.

### 4. Iterative deepening search (IDS)
Runs depth-limited DFS with limits 0, 1, 2, …, d. Nodes at depth k are generated (d − k + 1) times:
**N(IDS) = d·b + (d−1)·b² + … + 1·b^d = 5·10 + 4·100 + 3·1,000 + 2·10,000 + 1·100,000**
**= 50 + 400 + 3,000 + 20,000 + 100,000 = 123,450 nodes.**
- Overhead vs BFS: 123,450 / 111,110 ≈ 1.11 → only **≈ 11% more work**, because most nodes are at the bottom level, which is generated only once.
- **Memory:** like DFS, **O(bd) = 10 × 5 = 50 nodes**.
- Complete and optimal (unit step costs) like BFS.

### 5. Summary
| Algorithm | Nodes generated (b = 10, d = 5) | Memory | Complete | Optimal |
|---|---|---|---|---|
| BFS | 111,110 | ~100,000 nodes (O(b^d)) | Yes | Yes (unit costs) |
| DFS | up to O(b^m); unbounded if m = ∞ | ~50 nodes (O(bm)) | No (infinite/cyclic) | No |
| IDS | 123,450 | ~50 nodes (O(bd)) | Yes | Yes (unit costs) |

**Conclusion.** IDS combines the completeness and optimality of BFS with the small memory of DFS for an ≈ 11% time overhead — it is the preferred uninformed search when the search space is large and the solution depth is unknown.
""",
    8: AUSTRALIA + """

### 1. Definition
A **constraint satisfaction problem (CSP)** is a triple **(X, D, C)**:
- **X** = {X₁, …, Xₙ} — variables;
- **D** = {D₁, …, Dₙ} — a domain of allowed values for each variable;
- **C** — constraints, each restricting the values that a subset of variables may take together.

A **solution** is a complete, consistent assignment: every variable has a value and no constraint is violated.

### 2. Map colouring of Australia
- **Variables:** WA, NT, SA, Q, NSW, V, T.
- **Domains:** {Red, Green, Blue} for each.
- **Constraints:** neighbouring regions differ: WA≠NT, WA≠SA, NT≠SA, NT≠Q, SA≠Q, SA≠NSW, SA≠V, Q≠NSW, NSW≠V (T is an island, unconstrained).

### 3. Backtracking search with MRV, degree heuristic and forward checking
- **MRV (minimum remaining values):** assign next the variable with the fewest legal values left ("fail first").
- **Degree heuristic:** break ties by choosing the variable involved in the most constraints with unassigned variables.
- **Forward checking:** after each assignment, delete the value from the domains of its unassigned neighbours; if any domain becomes empty, backtrack immediately.

| Step | Choose (why) | Assign | Domains after forward checking |
|---|---|---|---|
| 0 | — | — | all {R, G, B} |
| 1 | SA (all have 3 values; SA has the highest degree, 5) | SA = R | WA, NT, Q, NSW, V = {G, B}; T = {R, G, B} |
| 2 | NT (MRV tie at 2 values; degree 2: WA, Q) | NT = G | WA = {B}, Q = {B} |
| 3 | Q (MRV = 1 value; degree 1: NSW) | Q = B | NSW = {G} |
| 4 | WA (MRV = 1) | WA = B | — |
| 5 | NSW (MRV = 1) | NSW = G | V = {B} |
| 6 | V (MRV = 1) | V = B | — |
| 7 | T (only one left) | T = R | — |

**Solution:** SA = Red, NT = Green, Q = Blue, WA = Blue, NSW = Green, V = Blue, T = Red. Check: every edge of the constraint graph joins different colours ✓. Thanks to MRV and forward checking, **no backtracking** was needed.

### 4. What backtracking does when it is needed
Without the heuristics, a fixed order WA, NT, Q, NSW, V, SA can choose WA = R, NT = G, Q = R, NSW = B, V = G — every step is consistent, but now SA's neighbours use R, G and B, so **SA has no legal colour**. Plain backtracking discovers this only when it reaches SA and must undo V, NSW, … one by one. **Forward checking** detects the dead end earlier: right after NSW = B, SA's domain {R, G, B} − {R (WA), G (NT), R (Q), B (NSW)} is empty, so the search backtracks at NSW immediately. **MRV** avoids it altogether by colouring the most constrained region, SA, first.

### 5. Other techniques
Arc consistency (AC-3) propagates further than forward checking; least-constraining-value orders the values; min-conflicts local search solves huge CSPs (e.g. 1-million-queens) quickly. Applications: timetabling, scheduling, Sudoku, configuration.
""",
    9: PUZZLE + """

### 1. Problem formulation
| Component | 8-puzzle |
|---|---|
| States | Positions of the 8 tiles and the blank on a 3 × 3 board (9!/2 = 181,440 reachable states) |
| Initial state | Any given configuration |
| Actions | Move the blank Left, Right, Up or Down (if inside the board) |
| Transition model | Swap the blank with the adjacent tile |
| Goal test | Board equals the goal configuration |
| Path cost | 1 per move |

Typical solutions take about 22 moves; with b ≈ 3 a blind search generates ≈ 3²² ≈ 3 × 10¹⁰ nodes — so we need good heuristics for A*.

### 2. Two admissible heuristics (from relaxed problems)
- **h₁ = number of misplaced tiles.** Relaxation: a tile can jump to *any* square in one move. Each misplaced tile needs at least one move, so h₁ never overestimates.
  For the start state above every tile 1–8 is misplaced → **h₁ = 8**.
- **h₂ = sum of Manhattan distances** of the tiles from their goal squares. Relaxation: a tile can move to any *adjacent* square, even if occupied. Each move moves one tile one square, so a tile at Manhattan distance k needs ≥ k moves.
  Start state: tiles 1…8 contribute 3 + 1 + 2 + 2 + 2 + 3 + 3 + 2 → **h₂ = 18**.
- True cost of this instance: **h* = 26**, so 8 ≤ 18 ≤ 26 ✓.

### 3. Proof that both are admissible
A heuristic is admissible if h(n) ≤ h*(n) for every n. The optimal solution of the real puzzle is also a solution of each relaxed problem (the relaxed problems allow *more* moves), so the optimal cost of a relaxed problem ≤ the real optimal cost. h₁ and h₂ are the exact optimal costs of their relaxed problems, therefore h₁(n) ≤ h*(n) and h₂(n) ≤ h*(n).

### 4. Proof that h₂ dominates h₁
For every misplaced tile its Manhattan distance is **at least 1**; for a correctly placed tile both heuristics count 0. Summing over tiles: h₂(n) = Σ dᵢ ≥ Σ [tile i misplaced] = h₁(n). Hence **h₁(n) ≤ h₂(n) ≤ h*(n) for all n**: h₂ dominates h₁ and is still admissible.

### 5. Why domination matters
A* expands every node with f(n) < C*, i.e. h(n) < C* − g(n). A larger admissible h makes this condition false for more nodes, so A* with h₂ never expands more nodes than with h₁. Russell & Norvig report for d = 24: A*(h₁) ≈ 39,135 nodes vs A*(h₂) ≈ 1,641 nodes (effective branching 1.48 vs 1.26). **Prefer the larger admissible heuristic** (and max(h₁, h₂) if neither dominates).
""",
}

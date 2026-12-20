"""Depth reading for Chapter 3, slides on informed search and heuristics (What / Why / How)."""

READING = {
"§3.2.2 From steps to prices • g, h and f": """
BFS counts steps, so a steep hill (cost 8) looks as good as a road (cost 1). To respect prices, the frontier needs a new order: a **priority queue**, from which the node with the smallest number leaves first.

## Two numbers for every node
- **g(n):** the cost of the path from the start to n. It looks **back**, and it is known exactly.
- **h(n):** an estimate of the cost from n to the goal. It looks **ahead**, and it is only a guess. h is called the **heuristic function**.

## Three algorithms, one formula
All three are **best-first search**: the same loop with a priority queue ordered by a function f.
- **Uniform-cost search (lowest cost first, Dijkstra):** f(n) = g(n). Looks only back. Uninformed.
- **Greedy best-first search:** f(n) = h(n). Looks only ahead. Informed.
- **A* search:** f(n) = g(n) + h(n). Looks back and ahead. Informed.

So three famous algorithms differ in one short formula.

## A first heuristic
On a map, the straight-line distance to the goal. No road is shorter than a straight line, so this guess is never too large. A guess that never overestimates is called **admissible**. Admissibility is what makes A* optimal; the next slides explain why.

> Remember: f(n) = g(n) + h(n) is an estimate of the cost of the **cheapest complete path that passes through n**.

?? A node has g = 12 and h = 5. What are its priorities in UCS, greedy and A*? || UCS: 12. Greedy: 5. A*: 17.
""",

"§3.2.2 Lowest cost first • Algorithm and diagram": """
**Lowest cost first** (uniform-cost search, Dijkstra's algorithm) asks at every step: which known place is cheapest to reach? It removes the node with the smallest **g**, the sum of the step costs behind it.

## The algorithm
1. Put the start in a priority queue with g = 0.
2. If the queue is empty, return failure.
3. Remove the node with the smallest g.
4. If it is the goal, return the path and stop.
5. Mark it as explored.
6. For every child: g(child) = g(node) + step cost. Add the child if it is new. If it is already in the queue with a **larger** g, replace it (a cheaper path was found).
7. Go to step 2.

## Reading the trace
From S: A gets 1, B gets 4. A is cheapest. Through A, B costs only 1 + 2 = 3, so B's entry is **replaced** (4 → 3); D gets 4, C gets 6. Then B (3): C improves to 5. Then D (4): G enters with 13. Then C (5): G improves to 8. Then G leaves with 8. Path S → A → B → C → G, cost 8.

## Why the goal test is on removal
G entered the queue with cost 13 and was later improved to 8. If the search had stopped when G was **added**, it would have returned 13. Testing when a node is **removed** guarantees that no cheaper path remains, because every node still in the queue has g ≥ the goal's g.

## Properties
Complete if every step cost is at least some ε > 0; optimal; it expands nodes in order of increasing g, like a wave of equal cost spreading from the start.

?? Why does UCS replace an entry in the queue instead of adding a second copy? || Both work, but replacing keeps only the cheapest known path to each state; a second, dearer copy would only waste work (it would be skipped later because the state is already explored).
""",

"Classwork • Lowest cost first": """
Run uniform-cost search from S to G on the classwork graph. This reading explains how to work; check your answer with the walkthrough or your lecturer afterwards.

## Keep a cost list
Next to the graph, write a small list: the best known g for each place. When you find a cheaper path, cross out the old value and write the new one. This list is the core of the algorithm.

## Each step
1. Take the node with the smallest g out of the queue. Write it as "Visit (g)".
2. If it is G, stop.
3. For each neighbour that is not explored: compute g(node) + road cost. If the neighbour is new, add it; if it is waiting with a larger g, replace it; if it is waiting with a smaller g, change nothing.
4. Write the queue, smallest g first.

## What to watch for
- Mark every **improvement** (a node whose g falls). These are the moments where UCS is better than a simple "first found" search.
- A short-looking direct road is not necessarily on the best path; only the sum matters.
- Stop when G is **removed**, not when it first appears.

?? A node waits in the queue with g = 7. You find a new path to it with g = 9. What do you do? || Nothing: keep 7, because the new path is more expensive.
""",

"§3.2.2.2 Greedy best-first search": """
**Greedy best-first search** always expands the node that **seems nearest to the goal**: f(n) = h(n). It never asks what the path has cost so far.

## The Kathmandu–Tansen trace
With straight-line distances to Tansen as h: Kathmandu → Naubise (156) → Mugling (100). At Mugling, Dumre has h = 86 and Narayangadh h = 88. Greedy takes Dumre because it is 2 km "better", then Pokhara (58), then Tansen (0). The route is 320 km. But the route through Narayangadh and Butwal is only **299 km**. A difference of 2 km in a guess decided everything, and greedy never looks back.

## Properties
- **Complete:** in a finite space, if it skips states already reached. Without that, it can loop.
- **Optimal:** no.
- **Time and space:** O(b^m) in the worst case; with a good heuristic often very fast in practice.

## Why "greedy"
It takes what looks best now and ignores the consequences, like a hiker who always walks towards the summit and ends up at a cliff. The straight line ignores that the road via Pokhara is long and winding.

## When to use it
When you need an answer quickly and a slightly longer path does no harm: a game character that must move now, a first rough plan to be improved later.

?? Greedy found a route of 320 km; the best is 299 km. Which information did greedy ignore that would have revealed this? || The cost already travelled, g(n). It sorted only by h, the remaining straight-line distance.
""",

"§3.2.2.2 Greedy best-first • Algorithm and diagram": """
Greedy best-first uses the same steps as uniform-cost search, but sorts the queue by **h**, a guess of the cost ahead: **f(n) = h(n)**. It still keeps **g(n)**, the cost of the path so far, exactly as uniform-cost search does, but only to report what the path costs. g never decides which node comes out.

## The algorithm
1. Put the start in a priority queue with g = 0, ordered by h.
2. If the queue is empty, return failure.
3. Remove the node with the smallest h (its g plays no part in the choice).
4. If it is the goal, return the path and its cost g(goal), and stop.
5. Mark it as explored.
6. For every child that is neither explored nor already in the queue: g(child) = g(node) + step cost; add it with its h.
7. Go to step 2.

> Remember: g and h are both on the table. UCS sorts by g, greedy sorts by h, A* sorts by g + h. Greedy *has* g; it just does not use it to choose.

## Reading the trace
The graph has ten places. Every h is admissible and consistent: it never overestimates.

The queue is sorted by h; the g in brackets is recorded but never used to sort.

1. **S (h 9, g 0)** → children A 7 (g 2), B 8 (g 5), C 8 (g 3).
2. **A (h 7, g 2)** → children D 4 (g 5), E 6 (g 6). Queue: D 4, E 6, B 8, C 8.
3. **D (h 4, g 5)**: a **dead end**, its only road goes back to A. Nothing is added. Queue: E 6, B 8, C 8.
4. **E (h 6, g 6)** → B is already in the queue, so it is **skipped**; J 3 (g 12) and K 4 (g 13) are added. Queue: J 3, K 4, B 8, C 8.
5. **J (h 3, g 12)** → G 0 (g 17). Queue: G 0, K 4, B 8, C 8.
6. **G (h 0, g 17)** comes out: stop.

Path S → A → E → J → G, cost g(G) = 2 + 4 + 6 + 5 = **17**, after 6 visits. The cheapest path is S → C → F → K → G = 3 + 2 + 3 + 4 = **12**. C was in the queue from the first visit, waiting with h 8.

## Two things that make this graph harder
- **The dead end.** Greedy does not walk back along the roads. It just takes the next smallest h out of the queue. Going back happens through the queue.
- **The skip.** At E, greedy meets B a second time. B is already in the queue, so greedy ignores it. The priority of B is h(B), and h does not depend on the way, so there is nothing to update. (Through E, B would cost g 8 instead of 5; greedy does not compare.)

> Example: Lowest cost first on the same graph needs 10 visits and finds 12. A* needs 8 visits and also finds 12.

## Comparing the two numbers
- **g (UCS):** exact cost of the path behind; spreads in all directions; optimal; more visits.
- **h (greedy):** guess of the path ahead; points towards the goal; few visits; not optimal.
A* combines both.

> Mistake: Updating h when a new path is found. h depends only on the node, not on the path, so it never changes. Only g changes with the path.

?? Why does greedy never need to "replace" a node in the queue the way UCS does? || Its priority h(n) depends only on the node, so a new path to the same node gives the same priority; there is nothing to improve.

?? If h(D) were 9 instead of 4, which node would greedy visit third, and would the result change? || E (h 6) comes out before D (9). The rest is the same: E, J, G, so the path still costs 17, but with only 5 visits.
""",

"Classwork • Greedy best-first search": """
Run greedy best-first search from S to G on the same graph as the lowest-cost classwork. Only the number that sorts the queue changes: now it is the orange h.

## What changes from the last classwork
- **Lowest cost first** asked "what has the way cost so far?" (g, looking back). It knew no direction, so it spread everywhere, but it found the best cost.
- **Greedy** asks "how far does G still seem?" (h, looking ahead). It points the search towards G, so it needs fewer visits. But h is only a guess, and greedy forgets g.

## How to work
1. Sort the queue by h only: f(n) = h(n).
2. Keep g as well (g(child) = g(node) + road cost) and write it in brackets, but never use it to choose.
3. After each visit write the queue: smallest h first, g in brackets.
4. When G comes out, its g is the cost of the path you found.
5. Compare the cost and the number of visits with the lowest-cost result.

## What to look for
Find the step where greedy takes a road that looks good by h but is expensive in reality. That is exactly the weakness A* fixes by adding g.

?? Why can greedy need fewer visits than lowest cost first on the same graph? || Because h gives it a direction towards the goal, so it does not expand cheap nodes that lie in the wrong direction.
""",

"§3.2.2.3 A* search": """
**A*** estimates the cost of the whole path through a node: **f(n) = g(n) + h(n)**. It is complete, and with an **admissible** heuristic (never too large) it is **optimal**.

## The Kathmandu–Tansen trace
At Mugling, Dumre has f = 135 + 86 = 221 and Narayangadh 146 + 88 = 234, so A* first goes to Dumre, like greedy. But then the paths through Dumre become expensive, and Narayangadh is next. Later Tansen is in the frontier with 320 (via Pokhara), but A* does **not** stop: Butwal has f = 260 + 21 = 281 < 320, so a cheaper path may exist. Through Butwal it finds Tansen with 299, a cheaper path to a known place, and replaces the entry. Hetauda (287) is still smaller than 299, so it is checked too. Only then does Tansen (299) leave the frontier, and nothing smaller is left.

## Why A* is optimal (admissible h)
1. Suppose A* returns a goal with cost C, but a cheaper path with cost C* < C exists.
2. Then some node n on the cheaper path is still waiting in the frontier.
3. h is admissible, so f(n) = g(n) + h(n) ≤ g(n) + h*(n) = C*.
4. So f(n) ≤ C* < C, and n would have left the frontier before the goal. Contradiction.

## Properties
- **Complete:** yes (finite b, step costs ≥ ε > 0).
- **Optimal:** yes if h is admissible (for graph search with re-opening, or if h is consistent).
- **Efficient:** with a consistent h, no other optimal algorithm using the same h is guaranteed to expand fewer nodes.
- **Space:** it keeps all generated nodes; memory is its main weakness.

> Remember: A* stops when the goal **leaves** the frontier, not when it enters. That is the moment when the proof applies.

?? Tansen entered the frontier with 320 km while Butwal waited with f = 281. Why did A* not stop? || Because 281 < 320 means a path through Butwal might be cheaper. A* only stops when the goal has the smallest f in the frontier.
""",

"§3.2.2.3 A* • Algorithm and diagram": """
A* sorts the queue by **f = g + h**: the cost behind plus the guess ahead.

## The algorithm
1. Put the start in a priority queue with g = 0 and f = 0 + h(start).
2. If the queue is empty, return failure.
3. Remove the node with the smallest f.
4. If it is the goal, return the path and stop.
5. Mark it as explored.
6. For every child: g(child) = g(node) + step cost; f(child) = g(child) + h(child). Add the child if it is new; if it is in the queue with a larger f, replace it.
7. Go to step 2.

## Reading the trace
- S: f = 0 + 7 = 7 → A (1 + 6 = 7), B (4 + 4 = 8).
- A (7): B improves to 3 + 4 = 7; C = 6 + 2 = 8; D = 4 + 5 = 9.
- B (7): C improves to 5 + 2 = 7.
- C (7): G = 8 + 0 = 8.
- G (8) leaves: path S → A → B → C → G, cost 8.

D waits with f = 9 > 8 and is never expanded.

## Comparing the three searches on this graph
- Lowest cost first: cost 8, 6 visits.
- Greedy: cost 9, 4 visits.
- A*: cost 8, 5 visits.
A* keeps the guarantee of the first and part of the speed of the second.

## How to write A* in an exam
Always write g and h separately, e.g. "C 5 + 2 = 7". It shows your working, and most mistakes come from adding the wrong g after a replacement.

?? Why is D never expanded? || Its f = 9 is larger than the cost of the solution found (8). With an admissible h, every path through D costs at least 9, so it cannot be better.
""",

"Classwork • A*": """
Run A* from S to G on the classwork graph with f = g + h, then compare it with lowest cost first and greedy on the same graph.

## How to work
1. For every node write g and h separately: "A 2 + 4 = 6".
2. After each visit write the queue sorted by f.
3. When you find a smaller g for a waiting node, replace it and recompute f (h stays the same).
4. Stop when G **leaves** the queue.

## Questions to answer afterwards
- What is the path and its cost? Is it the same cost as lowest cost first found?
- How many visits did A* need compared with lowest cost first and greedy?
- Which node does A* never visit, and why? Compare its f with the final cost.

## How to check that A* can be trusted here
If you know the true remaining costs h*, check h(n) ≤ h*(n) for every node. If all values pass, the heuristic is admissible and A* must return the optimal cost.

?? A node waits with f = 11 when A* removes the goal with cost 8. Can a path through that node be cheaper than 8, if h is admissible? || No. With admissible h, f is a lower bound on the cost of any path through the node, so every such path costs at least 11.
""",

"§3.2.2 Simulation 5 • The highways of Nepal": """
From Kathmandu to Tansen on a map of twelve places with simplified road distances. The frontier table shows g, h and the priority at every step.

## What each search does
- **Greedy:** Naubise, Mugling, then Dumre (h 86 beats 88) and arrives with **320 km** after 6 places.
- **A*:** also takes Dumre first (221 < 234) but then switches to Narayangadh as the Dumre routes grow expensive. It finds **299 km**, visiting 11 places.
- **Lowest cost first:** also 299 km, with 12 places.

## The landslide experiment
Block the road between Mugling and Narayangadh. Now predict before you run: which route does each search find? A* and UCS adapt and still find the cheapest remaining route; greedy may now be lucky or unlucky depending on how the straight lines point.

## What to note in your notebook
For each search: the route, its length, and the number of places visited. The pattern to see: UCS and A* always agree on cost; A* visits fewer places; greedy is fast but not reliable.

?? A* and lowest cost first both find 299 km. Why does A* visit fewer places? || Its h pushes it towards Tansen, so it does not expand places that are cheap to reach but lie in the wrong direction.
""",

"§3.2.2.1 Heuristics • A good guess": """
Greedy search and A* both depend on a **heuristic function h(n)**. This reading answers three questions: **what** a heuristic is, **why** we use one, and **how** to make and check a good one.

## What is a heuristic function?
A heuristic function h(n) is an **estimate of the cost of the cheapest path from node n to a goal**. It is computed from the state alone, quickly, without searching. Examples: the straight-line distance to the destination on a map; the number of misplaced tiles in the 8-puzzle.

h(n) :: the estimated cost from n to the nearest goal
h*(n) :: the true cost of the cheapest path from n to a goal (unknown during search)
admissible :: h(n) ≤ h*(n) for every n: never an overestimate
consistent :: h(A) ≤ cost(A, B) + h(B) for every edge A → B, and h(goal) = 0

Every heuristic must satisfy h(goal) = 0. A heuristic is a **guess**, but a disciplined guess: it is not typed in by feeling, it comes from a formula.

## Why do we use heuristics?
- **Uninformed search is blind.** BFS and UCS spread in all directions, because they know the goal only when they stand on it. The work grows like b^d.
- **A heuristic gives direction.** It tells the search which nodes are probably closer to the goal, so it can ignore nodes in the wrong direction. In the 8-puzzle, A* without a heuristic visits 37,846 boards for a 20-move puzzle; with a good heuristic, 113.
- **Knowledge beats speed.** Exponential growth cannot be beaten by a faster computer. Each extra level multiplies the work by b. Domain knowledge, put into h, cuts the work by orders of magnitude.
- **With admissibility, it costs nothing in quality.** A* with an admissible h still finds the optimal solution. The heuristic only removes work, not correctness.

## How good is a guess? Four guesses for one place
The true remaining cost from n is 5 km.
- h = 0 km: never too large, so admissible, but it knows nothing; A* becomes uniform-cost search.
- h = 3 km (straight line): admissible, a good guess.
- h = 5 km: admissible and perfect; A* walks straight to the goal.
- h = 7 km: too large, **not admissible**; A* may return a worse path.
An admissible heuristic is an **optimist**: it says "from here it is at least … km".

## How to check admissibility
Compare each h(n) with the true cost h*(n). If **one** value is larger, the heuristic is not admissible. In practice you show admissibility by argument, not by checking every node: "no road is shorter than the straight line, so h ≤ h*".

## How to check consistency
For every edge A → B: h(A) ≤ cost(A, B) + h(B). The guess may not drop faster than the cost you pay.
- Road A → B costs 2, h(A) = 4, h(B) = 3: 4 ≤ 2 + 3 = 5. Consistent.
- h(B) = 1: 4 ≤ 2 + 1 = 3? No. The guess fell by 3 on a road of cost 2.
A consistent heuristic is always admissible. With a consistent h, f never decreases along a path, so A* never needs to re-open an explored node.

> Remember: Admissible = never too large. Consistent = never drops faster than the step cost. Consistent ⇒ admissible, not the other way round.

?? On a road A → B of cost 4, h(A) = 9 and h(B) = 6. Is this pair consistent? || Check 9 ≤ 4 + 6 = 10. Yes, consistent for this edge.
""",

"§3.2.2.1 Heuristics • How to calculate h": """
Where do the numbers h(n) come from? They are **calculated** with one recipe that always produces an admissible heuristic: **relax the problem**.

## What: a relaxed problem
A **relaxed problem** is the original problem with one or more rules removed. Because the relaxed problem allows more actions, its optimal cost can never be larger than the original's. So the exact solution cost of the relaxed problem is an **admissible heuristic** for the original.

## Why it works
Every solution of the real problem is also a solution of the relaxed problem (it just does not use the extra freedom). So the cheapest relaxed solution is at most the cheapest real solution: h(n) ≤ h*(n). And if the relaxed problem is easy, we get h by a formula instead of a search.

## How: the four-step recipe
1. **Relax:** drop a rule. Here: "you must follow the roads". Now you may fly straight.
2. **Solve the easy problem with a formula,** for every place n: h(n) = √((x − x_G)² + (y − y_G)²).
3. **Round down, never up:** 8.06 → 8. Rounding up could make a guess larger than the truth.
4. **Check:** h(G) = 0, and h(n) ≤ h*(n) for every n.

## A worked row
A is at (3, 4), G at (10, 0). Straight line: √(7² + 4²) = √65 = 8.06 → h(A) = 8. The true road cost from A is 11. 8 ≤ 11 ✓.

## Other relaxations
- **Grid without diagonals:** Manhattan distance |dx| + |dy|.
- **Travel time:** distance ÷ top speed (no car can be faster than its top speed).
- **8-puzzle:** tiles may jump, or slide over each other (next slide).
- **Two admissible guesses h₁ and h₂:** take max(h₁, h₂). It is still admissible and at least as good as either.

> Mistake: Using the average speed instead of the top speed for a time heuristic. On a fast stretch the true time can be less than the estimate, so h becomes too large.

?? A robot moves on a grid, only up/down/left/right, each step cost 1. From (2, 5) to the goal (7, 1), what is the Manhattan heuristic, and why is it admissible? || |7 − 2| + |1 − 5| = 5 + 4 = 9. It is the cost with all walls removed (a relaxed problem), so the real path can only be equal or longer.
""",

"§3.2.2.1 Heuristics • Guesses for the 8-puzzle": """
For the 8-puzzle there is no map and no straight line. We use the same trick: **make the game easier, then count**.

## What: two classic heuristics
- **h₁ = number of misplaced tiles.** Relaxation: a tile may jump to its home square in one move.
- **h₂ = sum of Manhattan distances** of the tiles from their home squares. Relaxation: a tile may slide one square at a time, even onto a square that is occupied.
(The gap is never counted.)

## Worked example
On the slide's board, tiles 1, 2, 3, 4 and 7 are home. Tiles 8, 6 and 5 are not.
- h₁ = 3 (three tiles are misplaced).
- h₂: tile 8 needs 1 step, tile 6 needs 2, tile 5 needs 2 → h₂ = 5.
The real puzzle needs 5 moves. Check: 3 ≤ 5 and 5 ≤ 5. Both admissible.

## Why both are admissible
Each counts the moves of an easier game. In the real game a tile moves at most one square per move, only into the gap; so the real game needs at least as many moves as either easy game.

## Why h₂ is better: dominance
Every misplaced tile needs at least one step, so h₂(n) ≥ h₁(n) for every board. We say **h₂ dominates h₁**. A dominating admissible heuristic is closer to the truth, so A* expands fewer nodes: with h₂, every node with f < C* that A* expands is also expanded with h₁, but not vice versa.

## How to choose between heuristics
- **Bigger is better,** as long as it stays admissible.
- With several admissible heuristics, take **max(h₁, h₂, …)**.
- **It must be fast.** A heuristic that takes as long as the search itself wins nothing. Counting tiles is very cheap.

?? A board has tiles 1–6 home, and tiles 7 and 8 swapped (each one square from home). Compute h₁ and h₂. || h₁ = 2 (two tiles misplaced); h₂ = 1 + 1 = 2.
""",

"§3.2.2.1 Simulation 6 • What is a good guess worth?": """
The 8-puzzle has no map and no kilometres, but it has a good guess. This simulation shows **how A* uses that guess** to solve the puzzle, and **why breadth-first search cannot keep up**. All three tabs use the same board.

## ① The two guesses
- **h₁, misplaced tiles:** count the tiles that are not at home.
- **h₂, taxi distance:** add, for every tile, the number of steps to its home (rows + columns), as if tiles could pass through each other.

Both are **admissible**: a tile that is away from home needs at least one move, and at least as many moves as its steps. h₂ ≥ h₁ on every board, so h₂ is the better guess.

## ② How A* solves the puzzle
For every board A* writes three numbers:

g :: moves made from the start to this board
h :: the guess h₂: moves still needed, at least
f :: g + h: the length of any solution through this board, at least

The loop:
1. Take the board with the **smallest f** out of the frontier (on a tie, the one with the smaller h).
2. If it is the goal, stop.
3. Otherwise make its children (one move each, 2 to 4 of them). A child that is already known with fewer or equal moves is skipped; this is usually the move back. The others go into the frontier with their own f.

> Example: Medium board. The start has g = 0, h₂ = 6, f = 6. A* only opens boards with f = 6 first, then f = 8, then 10, then 12. The goal comes out with f = 12 after **45** boards.

**Why A* may stop at the goal.** When the goal comes out, its f = g is the length of the solution found. Every board still waiting has f at least as large, and because h never guesses too much, f really is a lower limit. So no shorter solution can exist. The green line "proved so far" shows this limit growing.

**Why A* needs so few boards.** A move that pushes a tile away from home makes h larger by 1 and g larger by 1, so f grows by 2. Such boards sink to the back of the frontier and are usually never opened.

## ③ Why BFS is lost
BFS uses no guess. It takes boards in order of distance from the start: **every** board 1 move away, then **every** board 2 moves away, and so on. It may not look at a board 26 moves away before it has looked at all boards 0–25 moves away.

Boards looked at, on the four boards of the simulation:

- Easy: 4 moves. BFS 37, A* h₁ 5, A* h₂ 5.
- Medium: 12 moves. BFS 1,700, A* h₁ 109, A* h₂ 45.
- Hard: 20 moves. BFS 37,846, A* h₁ 1,932, A* h₂ 113.
- Very hard: 26 moves. BFS 157,594, A* h₁ 24,947, A* h₂ 550.

The chart shows the cause. The number of boards at each distance grows quickly (16 at distance 4, 748 at 12, 16,993 at 20). BFS must clear all of them; A* takes at most a few dozen per distance.

**Honest note.** The 8-puzzle has only 181,440 boards, so BFS does finish, and it finds the same number of moves. On the Very hard board it simply looks at 87 % of all boards. The 15-puzzle has 10,461,394,944,000 boards: at a million boards per second BFS would need up to 121 days, and only 8 bytes per board would already be 84 TB of memory. That is the real sense of "BFS cannot solve it": the work grows exponentially with the length of the solution.

> Mistake: "A better heuristic finds a shorter solution." All three searches find the same number of moves. A* is optimal with any admissible h; a better h only means **fewer boards**.

?? A board has g = 5 and h₂ = 7. What does f = 12 tell you? || Every solution that passes through this board needs at least 12 moves. If a board with f = 10 is waiting, A* opens that one first.

?? Why must BFS look at all 16,993 boards at distance 20 before it can find a solution of 21 moves? || BFS takes boards strictly in order of distance; it has no information that would let it skip a board that is closer than the goal.
""",

"§3.2.2.1 Heuristics • Underestimation: h ≤ h*": """
**Underestimation** means every guess is at most the truth: h(n) ≤ h*(n). The guess is an optimist ("from here it is at least … km"). A* stays **optimal**; the only price is extra visits.

## What happens on the map
Using straight-line values (all below the truth):
- S: f = 0 + 10 = 10 → B = 5 + 7 = 12, A = 7 + 8 = 15.
- B (12): C = 10 + 3 = 13.
- C (13): G = 14 + 0 = 14.
- G (14) leaves before A (15). Answer: S → B → C → G, cost 14, the best.

A is never opened: f(A) = 15 > 14, and since h(A) does not overestimate, every path through A costs at least 15.

## Why it is safe
For any node n on the best path: f(n) = g(n) + h(n) ≤ g(n) + h*(n) = C* = 14. A goal reached by a worse path has f equal to its real cost, which is > 14. So all nodes of the best path leave the queue before any worse goal.

## How much does underestimation cost?
The smaller h, the more nodes A* must check:
- h = 0 (A* becomes lowest cost first): 6 visits, cost 14.
- straight line (underestimate): 4 visits, cost 14.
- h = h* (exact): 4 visits, and f stays 14 along the best path.
Under-estimating more costs **time**, never **correctness**.

## Why use an underestimate at all, rather than the exact h*?
Because computing h* exactly is as hard as solving the problem. A cheap underestimate gives most of the benefit at a tiny cost.

?? If h = 0 everywhere, is A* still optimal? What does it become? || Yes, h = 0 is admissible. A* becomes uniform-cost search (lowest cost first), which is optimal but explores the most nodes.
""",

"§3.2.2.1 Heuristics • Overestimation: h > h*": """
**Overestimation** means at least one guess is larger than the truth. The guess becomes a pessimist and can scare A* away from a good place.

## What happens on the map
Change only one number: h(B) = 7 → 14 (the true remaining cost from B is 9).
- S: f = 10 → A = 7 + 8 = 15, B = 5 + 14 = 19.
- A (15): D = 12 + 5 = 17.
- D (17): G = 18 + 0 = 18.
- G (18) leaves before B (19). A* returns S → A → D → G = **18**, 4 km more than the best (14).
B is never opened.

## Why it went wrong
f(B) = 19 claims "every path through B costs at least 19". That is false; it is 14. The optimality proof relies on f being a lower bound. Once one value overestimates on the best path, the proof breaks and A* may stop with a worse goal.

## One value is enough
h is admissible only if **every** h(n) ≤ h*(n). An overestimate on a place off the best path (try h(A) = 20) does no harm here, but that is luck, not a guarantee: you cannot know in advance which places lie on the best path.

## Why would anyone overestimate on purpose?
Overestimating makes A* more greedy: it trusts h more and explores less. **Weighted A*** uses f = g + w·h with w > 1. It is not optimal, but its answer is at most w times the best cost, and it is often much faster on large maps. That is a deliberate trade of quality for speed, made knowingly.

?? With overestimation, does A* always return a worse path? || No. It may still return the best path, but it is no longer guaranteed to. Overestimation removes the guarantee, not necessarily the result.
""",

"§3.2.2.1 Heuristics • Under vs over, and a classwork": """
This slide puts the whole picture of heuristics in one table, then gives a classwork in which you test two heuristic tables yourself.

## What each kind of h does to A*
- **h = 0:** A* becomes lowest cost first. Optimal, most visits (on our map: 14, 6 visits).
- **0 ≤ h ≤ h* (admissible, under):** optimal; fewer visits the closer h is to h* (14, 4 visits).
- **h = h* (exact):** walks straight along the best path (14, 4 visits).
- **h > h* somewhere (over):** no guarantee; may return a dearer path, often with fewer visits (18, 4 visits).
- **w·h with w > 1 (weighted A*):** deliberate overestimate; answer at most w × best; much faster on big maps.

**Under costs time, never correctness. Over can save time, but can cost the best answer.**

## How to do the classwork
1. **Find the true costs h*.** For each node, find the cheapest path to G by hand. This is the reference.
2. **Test admissibility.** For each table, compare every h(n) with h*(n). Circle each value that is too large. One circle means the table is not admissible.
3. **Run A*** with each table: write every visit with f = g + h, the path and its cost.
4. **Explain** any difference: find the node whose overestimated f made A* stop too early.

## Why this is the typical exam question
It tests the three skills of the heuristic section at once: computing h*, checking h ≤ h*, and tracing A* to see the consequence.

?? A table has h(S) = 6, h(X) = 5, h(Y) = 6 and true costs h*(S) = 7, h*(X) = 6, h*(Y) = 3. Is it admissible? || No: h(Y) = 6 > 3. One overestimate is enough to lose admissibility.
""",

"§3.2.2 Simulation 7 • Four searches and a pond": """
Between start and goal lies a pond. Water costs 5 per step, dry ground 1. Run all four searches, then scale the heuristic and watch when A* loses its guarantee.

## The four searches
- **BFS:** goes straight through the water: 10 steps but cost 34. It counts steps, not cost.
- **Greedy:** also through the water, cost 34, with only 11 visits.
- **Lowest cost first:** walks around the pond: 16 steps, cost 16, 83 visits.
- **A*:** the same cost 16 with 59 visits.

## Scaling h (weighted A*)
The slider multiplies h by a factor w.
- **w = 0:** the guess disappears; A* becomes lowest cost first (83 visits).
- **w = 1:** normal A* (59 visits, cost 16).
- **w = 3:** h is too large in principle; A* visits only 36 places and is lucky: cost still 16.
- **w = 5:** 11 visits, but it walks through the water: cost 34. It has become greedy.

## The lesson
Increasing the weight trades quality for speed. With admissible h you get a guarantee; beyond it you get speed and a risk. "It worked on this map" is not a guarantee.

?? Why does BFS find a path with fewer steps but much higher cost than UCS? || BFS minimises the number of steps; UCS minimises total cost. Through the water is shorter in steps but each water step costs 5.
""",

"Checkpoint 3.3 • Informed search": """
Six questions on heuristics, greedy search and A*.

## Revision summary
- Best-first search: one loop, one priority queue, f decides. UCS: f = g. Greedy: f = h. A*: f = g + h.
- **What** a heuristic is: an estimate h(n) of the cheapest cost from n to a goal, with h(goal) = 0.
- **Why:** it directs the search towards the goal and cuts the work by orders of magnitude.
- **How:** relax the problem and solve the easy version exactly; round down; take max of several admissible guesses.
- **Admissible:** h ≤ h* everywhere → A* optimal. **Consistent:** h(A) ≤ c(A,B) + h(B) → admissible and no re-opening.
- **Dominance:** h₂ ≥ h₁ everywhere (both admissible) → h₂ expands no more nodes.
- A* stops when the goal **leaves** the queue (remember Tansen: 320 in the frontier, but 281 still waiting).

## Typical exam question
Given a table of h values and a graph: compute h*, decide admissibility (one value too large is enough to lose it), and trace A*.

?? A* has Tansen in the frontier with f = 320 and Butwal with f = 281. What does it do next, and why? || It expands Butwal, because 281 is the smallest f. A path via Butwal might cost less than 320 (it does: 299).
""",
}

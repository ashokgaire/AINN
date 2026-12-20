"""Depth reading for Chapter 3, slides on local search, games and the chapter review."""

READING = {
"§3.3 Local search • Only the result counts": """
Until now the **path** was the answer. For many problems the path does not matter: nobody asks how the exam timetable was built, only whether it is good. **Local search** works on such problems.

## How local search works
- Keep **one complete state**, for example a full (possibly bad) timetable.
- Change a small thing (a **neighbour** state) and evaluate it.
- Move if it looks better; repeat.
- Remember neither the path nor the states visited.

## Optimisation problems
The task is to find a state with the best value of an **objective function**. "Find the highest peak" and "find the lowest cost" are the same task: just change the sign.

## The state-space landscape
Picture every state as a point along the ground and its value as the height. The goal is the **global maximum**, the highest point. The landscape also has **local maxima** (peaks lower than the highest), **plateaus** (flat areas) and **ridges**.

## What you win and lose
- **Win:** almost no memory (one or a few states); good results in spaces far too large for A* (a timetable with thousands of variables).
- **Lose:** no proof that the result is the best one, and usually no guarantee of finding a solution at all.

objective function :: the value to maximise (or a cost to minimise) for a complete state
neighbour :: a state reached by one small change
global maximum :: the best state in the whole space
local maximum :: a state better than all its neighbours but not the best overall

?? Why is local search suitable for 8 queens but not for finding the shortest route on a map? || In 8 queens only the final board matters. For the shortest route, the path itself is the answer, and local search does not keep or optimise a path.
""",

"§3.3.1 Simulation 8 • A climber in the fog": """
Hill climbing is a climber in thick fog who sees only the neighbouring positions. The rule: if a neighbour is higher, go there; if none is higher, stop.

## What the experiments show
- **One mountain:** from every start the climber reaches the top. With a single peak, hill climbing is perfect.
- **Three peaks:** from the left the climber climbs a small hill and stops. To the climber this is the top of the world: a **local maximum**. Remove the fog and the higher peaks are visible.
- **100 random starts:** only about 40 of 100 reach the highest peak. Where a climb ends depends on where it starts; each peak has its own "basin".
- **A plateau:** the climber stops on flat ground, because no neighbour is strictly higher.

## The lesson
Hill climbing is fast and needs almost no memory, but it is **incomplete**: it can get stuck. The next slides give remedies: random restarts, sideways moves, simulated annealing and genetic algorithms.

?? If 40% of random starts reach the global maximum, how many restarts do you need on average to reach it once? || About 1 / 0.4 = 2.5 restarts.
""",

"§3.3.1 Hill climbing • The heuristic is the hill": """
Hill climbing needs a height for every state. In a real problem the height is a number we compute, and usually it is a **heuristic** or an objective function. This slide connects local search with the heuristics of informed search.

## What: the heuristic as a landscape
For the 8-puzzle we use h₂ (sum of Manhattan distances) and turn it upside down: the smaller h₂, the higher the climber. h₂ = 0, the goal, is the top. Each move goes to the neighbour board with the smallest h₂.

## Why it works sometimes and fails sometimes
- **Start A:** h₂ falls 5, 4, 3, 2, 1, 0: the goal in five moves.
- **Start B:** h₂ falls 5, 4, 3, and then every neighbour has h₂ ≥ 3. The climber is stuck on a local optimum, although the puzzle is solvable.
A heuristic is only a guess of the distance. Sometimes the right move must first make h₂ worse; hill climbing never allows that.

## How the same h is used by three algorithms
- **Hill climbing:** keeps one board, cannot go back → stuck at h₂ = 3.
- **Greedy best-first (f = h):** keeps a frontier, can go back to another branch → finds a way.
- **A* (f = g + h):** keeps a frontier and the cost → finds the best way, 13 moves.
The heuristic is the same. What differs is the memory: one state versus a frontier.

?? Why can greedy best-first escape where hill climbing gets stuck, with the same h? || Greedy keeps a frontier of all generated boards, so when one branch stops improving it can expand another waiting board; hill climbing keeps only the current board.
""",

"§3.3.1 Hill climbing and its problems": """
Hill climbing takes the best neighbour as long as it is better than the current state: climbing in fog without memory. Three kinds of landscape stop it.

## The three problems and their remedies
- **Local maximum:** every neighbour is lower, but a higher peak exists elsewhere. _Remedy:_ **random restart**: run hill climbing many times from random states and keep the best result.
- **Plateau:** all neighbours have the same value, so there is no direction. A **shoulder** is a plateau with an exit upwards. _Remedy:_ allow a limited number of **sideways moves** (to equal neighbours), so the climber can cross a shoulder.
- **Ridge:** a narrow crest runs diagonally (6, 7, 8). From the 7, all four neighbours north, east, south and west are lower (5, 5, 4, 4), so the climber stops although the 8 is close. _Remedy:_ **more kinds of moves**, here diagonal ones.

## Variants
- **Steepest ascent:** look at all neighbours and take the best one.
- **Stochastic hill climbing:** choose randomly among the better neighbours, steeper ones more often. Slower, sometimes finds better peaks.
- **First choice:** generate random neighbours until one is better. Good when a state has very many neighbours.
- **Random restart:** a loop around any of these. It is complete with probability approaching 1 as the number of restarts grows.

## Eight queens numbers
Steepest-ascent hill climbing solves only about 14% of random 8-queens boards, but it needs only about 4 steps when it succeeds. With up to 100 sideways moves, about 94% are solved. With random restarts, nearly all.

?? A climber stands on a flat area where all neighbours have the same value, but one side eventually rises. What is this called, and what helps? || A shoulder (a plateau with an exit). Allowing sideways moves helps the climber cross it.
""",

"§3.3.1 Hill climbing • Algorithm and diagram": """
Steepest-ascent hill climbing on eleven states in a row; each state has a left and a right neighbour.

## The algorithm
1. Set current = a start state (often random).
2. Look at all neighbours of current and take the best one, next.
3. If value(next) ≤ value(current), return current: no neighbour is better.
4. Otherwise set current = next and go to step 2.

```
current = start
while True:
    best = best_neighbour(current)
    if value(best) <= value(current):
        return current          # a peak
    current = best
```

## Reading the trace
- Run 1 from x1 (4): neighbours 2 and 6 → x2 (6) → neighbours 4 and 8 → x3 (8) → neighbours 6 and 5 are lower → stop at **8**, a local maximum. The algorithm does not know that 12 exists.
- Run 2 from x6 (6): → x7 (9) → x8 (12) → neighbours 9 and 10 are lower → stop at **12**, the global maximum.

## The ≤ in step 3
Because the test is "smaller **or equal**", the climber also stops on a plateau. Changing it to "<" would allow sideways moves, but then it can walk back and forth forever, so sideways moves must be limited.

## Random restart
A loop around this algorithm: climb, remember the best peak so far, start again from a new random state, and return the best after a fixed number of runs.

?? From x2 (value 6) with neighbours 4 and 8, what does the algorithm do? || It moves to the neighbour with 8 (x3), because 8 > 6.
""",

"Classwork • Hill climbing": """
Run steepest-ascent hill climbing on a small grid by hand, from two different starts, and find all local maxima.

## How to work
1. Write a row per step: Current, Neighbours (with their values), Move to.
2. Neighbours are the squares up, down, left and right (no diagonals), as on the slide.
3. Move to the **best** neighbour only if it is **strictly better**; otherwise stop.
4. After both runs, scan the grid for every square whose neighbours are all lower. Those are the local maxima.

## What to notice
- Steepest ascent prefers the biggest immediate gain. A slightly smaller gain might lead to a much higher peak later, but the algorithm cannot see that.
- Two different starts can end on different peaks. Only one of them can be the global maximum.
- The number of local maxima tells you how hard the landscape is for hill climbing.

?? Why can taking the largest immediate improvement lead to a worse final result? || Because the steepest step can lead into the basin of a lower peak, while a smaller step would have led towards the higher peak.
""",

"§3.3.1 Simulation 9 • Eight queens, 1000 attempts": """
Eight queens, one per column. The number on each free square is h, the number of attacking pairs, if the queen of that column moves there. Low is good, so the climber goes **down**.

## The formulation for local search
- **State:** a complete board with one queen per column (8^8 ≈ 16.8 million states).
- **Neighbours:** move one queen within its column: 8 × 7 = 56 neighbours.
- **Objective:** h = number of pairs of queens attacking each other (same row or diagonal). Goal: h = 0.

## The algorithm, line by line
The panel beside the board lights up the line that is running:
1. **current** ← a random board, one queen in each column.
2. Look at all **56 neighbours** and compute h for each one (the small numbers on the squares).
3. **best** ← the neighbour with the smallest h (green squares); if several are equal, pick one by chance (orange arrow).
4. If h(best) ≥ h(current): **stop**. No single move helps.
5. **current** ← best, and go back to line 2.
6. **Random restart:** if it stopped with h > 0, go back to line 1 with a new random board.

Each press of **Next step** does one of these: first the look (lines 2–3), then the move (line 5) or the stop (line 4). The chart under the algorithm draws h after every move; a red dashed line marks a restart.

## What happens
h falls quickly, for example 17 → 12 → 8 → 5 → 3 → 2, and after three to five moves it stops. Often not at zero: every neighbour has an h that is larger or equal. That is a **local minimum** (all neighbours worse) or a **plateau** (some neighbours equal).

## 1000 random boards
- Plain steepest descent solves only about **12 %**. The histogram shows the rest: about half stop at h = 1 and a third at h = 2. Close to the goal, but stuck.
- Each attempt is very short (about 3–4 moves), so a failure is cheap. **Random restart** therefore needs only about 8 attempts on average to find a solution.
- With up to **100 sideways moves**, about 94 % are solved, but with more moves per attempt (around 20).

## Play a solved run
After the test, **Play a solved run** replays random-restart hill climbing taken from the test: a few attempts that got stuck, then the one that reached h = 0, move by move. It ends on the solved board, and the rows of the eight queens are listed.

## Why it is still fast
Even with restarts, local search solves 8 queens in a few hundred evaluations; a systematic search for the same board size explores far more. For n = 1,000,000 queens local search still works in seconds.

> Mistake: "The algorithm is stuck, so it must be a bug." Being stuck is the normal behaviour of hill climbing: it only ever sees its 56 neighbours. Restarts and side steps are the standard cures.

?? How many neighbours does a board have in this formulation, and why? || 56: each of the 8 queens can move to 7 other squares in its column.

?? An attempt stops with h = 1. Name two ways to continue. || Random restart (start again from a new random board), or allow sideways moves so that it can walk across a plateau. Simulated annealing (next section) also accepts some worse moves.
""",

"§3.3.2 Simulated annealing • Bad steps, at the right time": """
A blacksmith heats metal and cools it slowly, so its atoms settle into a good order. **Simulated annealing** does the same with a search: at the start it accepts bad steps often, later almost never.

## The program
```
T = start_temperature
while T > 0.5:
    next = a random neighbour of here
    delta = value(next) - value(here)
    if delta > 0: here = next                       # better: always
    elif random() < exp(delta / T): here = next     # worse: sometimes
    T = T * 0.99                                    # cool down
```

## The acceptance probability
P(accept a worse step) = e^(ΔE / T), with ΔE < 0 for a worse step. Two things make the chance smaller: a **worse** step (more negative ΔE) and a **lower temperature** T.

Examples (step down by ΔE):
- down 2: T = 40 → 95%; T = 10 → 82%; T = 2 → 37%; T = 0.5 → 2%.
- down 10: T = 40 → 78%; T = 10 → 37%; T = 2 → 0.7%.
- down 30: T = 40 → 47%; T = 10 → 5%; colder → about 0.

## Hot and cold
- **Hot:** almost a random walk. It explores and can leave a local maximum.
- **Cold:** almost hill climbing. It improves and settles.
The **cooling schedule** controls the change from exploring to improving.

## The guarantee is theoretical
If T falls slowly enough, annealing finds the global optimum with probability approaching 1. "Slowly enough" can mean impractically slowly; in practice you choose a schedule that is good enough.

?? Compute the probability of accepting a step that is worse by 4 at T = 8. || e^(−4/8) = e^(−0.5) ≈ 0.61.
""",

"§3.3.2 Simulated annealing • Algorithm and diagram": """
Simulated annealing on the same eleven states, starting from the local maximum x3 where hill climbing stopped. r is a random number between 0 and 1; a worse step is taken if r < P.

## The algorithm
1. Set current = start and T = a high start temperature.
2. If T is very small, return current.
3. Choose a **random** neighbour, next.
4. Compute ΔE = value(next) − value(current).
5. If ΔE > 0, set current = next.
6. Otherwise set current = next only with probability e^(ΔE/T).
7. Lower the temperature (e.g. T = 0.8·T) and go to step 2.

## Three differences from hill climbing
The neighbour is random (not the best), a worse neighbour is sometimes accepted, and the temperature falls every round.

## Reading the trace
- T = 10: x3 → x4, ΔE = −3, P = e^(−0.3) = 0.74, r = 0.42 < 0.74 → accept (downhill).
- T = 8: x4 → x5, ΔE = −2, P = 0.78, r = 0.65 → accept. Now in the valley.
- T = 6.4, 5.1, 4.1: three better steps → always accepted, up to x8 (12).
- T = 3.3: x8 → x9, ΔE = −2, P = 0.54, r = 0.93 → reject.
- T = 2.6: x8 → x7, ΔE = −3, P = 0.32, r = 0.88 → reject.
Hot, it walked down into the valley; cold, it stays on the highest peak.

## How to write it in an exam
One row per step: T, move, ΔE, P (only for worse steps; better steps have P = 1), r, decision. Compute e^x with a calculator, or compare fractions: the more negative ΔE/T, the closer P is to 0.

?? At T = 2, a step has ΔE = −3. P = e^(−1.5) ≈ 0.22. With r = 0.3, is it accepted? || No: r = 0.3 is not smaller than P = 0.22, so the worse step is rejected.
""",

"Classwork • Simulated annealing": """
Run six steps of simulated annealing by hand. The temperature, the chosen neighbour and the random number r are given for each step.

## How to work
1. First explain why hill climbing would stop at the start: compare the start with both neighbours.
2. For each step compute ΔE = value(next) − value(current).
3. If ΔE > 0, accept (P = 1).
4. If ΔE ≤ 0, compute P = e^(ΔE/T) with a calculator. Accept if r < P.
5. If a step is rejected, the current state does not change; the next step starts from the same state.

## Your table
Columns: Step, T, Move, ΔE, P, r, Accept?

## What to look for
- While T is high, worse steps are accepted easily; this is how the search crosses a valley.
- When T is low, even a small worse step has P near 0.
- Compare the final state with where hill climbing stopped.

> Mistake: Comparing r with ΔE or with T instead of with P. The decision is only r < P.

?? At T = 0.5, a step has ΔE = −3. What is P, and is the step likely to be accepted? || P = e^(−6) ≈ 0.0025, so almost certainly rejected.
""",

"§3.3.2 Simulation 10 • Cool down slowly": """
The same three-peak landscape, now with both hill climbing and annealing over 100 random starts, with different cooling factors.

## What the results show
- Hill climbing finds the highest peak in about 40 of 100 runs.
- Annealing with fast cooling (factor 0.7): only about 24 — **worse** than hill climbing, because it freezes before it has explored, often in a random place.
- Factor 0.98: about 50. Factor 0.995: about 72. Factor 0.999: about 93.
- But one run with 0.999 needs more than 4,000 steps instead of 8.

## The trade-off
Slow cooling buys a better result with more computation. There is no free lunch: annealing is better than hill climbing only if you give it enough time.

## Watching one run
At the beginning the climber jumps around and looks confused: that is exploration. As T falls, it calms down and finally climbs the hill it stands on. Where it stands when the temperature becomes low decides the result.

?? Why can annealing with very fast cooling be worse than plain hill climbing? || It accepts random bad steps at first and then freezes almost immediately, so it ends wherever the random walk left it, without the steady climbing that hill climbing does.
""",

"Classwork • Genetic algorithm": """
One generation of a genetic algorithm on 5-bit strings, with fitness f(x) = x², where x is the string read as a binary number.

## How to work
1. **Decode:** convert each string to x. Bit values from left: 16, 8, 4, 2, 1. Example: 10101 = 16 + 4 + 1 = 21.
2. **Fitness:** compute x².
3. **Selection chance:** fitness ÷ sum of all fitness values. Check that the chances add up to 100%.
4. **Crossover:** for each given pair and cut point, write the head of parent 1 + tail of parent 2, and head of parent 2 + tail of parent 1. Use a vertical bar to mark the cut.
5. **Mutation:** flip the given bit only.
6. **Children:** decode them and compute their fitness.
7. **Compare:** best and average fitness before and after.

## What to notice
- The fittest individual has the largest chance and may be selected more than once; the weakest may not be selected at all.
- Crossover can combine the high bits of one parent with the low bits of another.
- Check whether both the best and the average fitness improved.

?? Decode 11010 and compute its fitness for f(x) = x². || 16 + 8 + 2 = 26; fitness 676.
""",

"§3.3.3 Simulation 11 • Evolution of eight queens": """
Twenty boards written as strings. Follow one generation in four stages, then let the population evolve until a board reaches fitness 28 (no attacking pairs).

## The four stages
1. **Selection:** bars show fitness and the percentage chance to be a parent. The chances are not very different; even weak boards can be chosen, which keeps diversity.
2. **Pairs:** the chosen parents.
3. **Crossover:** blue digits from the first parent, orange from the second.
4. **Mutation:** framed digits were changed at random.

## The run
The green line (best fitness) rises in steps and then stays flat for a long time; the grey line (average) follows more smoothly. Typically it needs on the order of a hundred or more generations to reach 28. Flat stretches mean the population has become similar; then only mutation brings new material.

## Experiments
- Mutation rate 0: the population often gets stuck, because missing digits can never appear.
- Very high mutation: the GA becomes a random search; good boards are destroyed.
- Larger population: more diversity and fewer generations, but more work per generation.

?? Why does the best fitness often stay flat for many generations? || The population has become similar (low diversity), so crossover produces little new; progress waits for a lucky mutation.
""",

"Checkpoint 3.4 • Local search": """
Six questions on hill climbing, simulated annealing and genetic algorithms.

## Revision summary
- Local search keeps one (or a few) complete states and improves them; the path does not matter.
- Hill climbing: move to the best neighbour while it is better. Problems: local maxima, plateaus, ridges. Remedies: random restarts, sideways moves, more kinds of moves.
- Simulated annealing: random neighbour; better is always accepted; worse with P = e^(ΔE/T); T falls over time.
- Genetic algorithm: population, fitness, selection ∝ fitness, crossover, mutation.

## Comparing probabilities without a calculator
To compare e^(ΔE/T) values, compare ΔE/T: the value closer to 0 gives the larger probability. For example −3/10 = −0.3 is much more likely than −3/1 = −3.

## When local search is the wrong choice
When the solution is a **sequence of actions** (a route, a Rubik's cube solution), the final state is already known; what we need is the path. Use systematic search there.

?? Which has the higher acceptance probability: ΔE = −4 at T = 8, or ΔE = −1 at T = 1? || ΔE/T = −0.5 versus −1. −0.5 is closer to 0, so the first (P ≈ 0.61 vs 0.37).
""",

"§3.4 Adversarial search • Games": """
Until now the world waited for us. In a game someone answers every move, and that someone wants the **opposite**. A fixed plan ("left, left, right") is useless; we need a **strategy**: an answer to every possible reply.

## A game as a search problem
- **S₀:** the initial position.
- **To-Move(s):** whose turn it is.
- **Actions(s):** the legal moves.
- **Result(s, a):** the position after a move.
- **Is-Terminal(s):** is the game over?
- **Utility(s):** the value of a terminal position for the player, e.g. +1, 0, −1.
Compared with ordinary search, the new parts are whose turn it is and the utility, which replaces the path cost.

## The games of this chapter
Two players, **MAX** (wants a high value) and **MIN** (wants a low value), who take turns. The games are:
- **zero-sum:** what one wins, the other loses;
- **deterministic:** no dice;
- **of perfect information:** both players see everything.
Examples: chess, Go, tic-tac-toe, Bagh-Chal, checkers.

## Two questions sort every game
1. **Is there chance?** Dice or a shuffled deck decide part of what happens.
2. **Can both players see everything?**
perfect information :: both players see the complete state of the game (chess: every piece is on the board).
imperfect information :: some part of the state is hidden from a player (Stratego: you see where the enemy pieces are, but not what they are).

The four boxes:
- **Visible, no chance:** chess, Go, tic-tac-toe, Bagh-Chal, checkers. This is where minimax works.
- **Visible, with chance:** ludo, backgammon, Monopoly.
- **Hidden, no chance:** Battleship, Stratego, Lukamari (hide-and-seek).
- **Hidden, with chance:** Call Break, Marriage, poker.

- **Battleship:** each player places ships secretly. You call a square and hear only "hit" or "miss". There is no dice, but you decide with incomplete information. A battlefield is similar: each army knows its own troops, but not where the enemy stands behind the hills. (A real battle also has chance: weather, wrong reports.)
- **Stratego:** the positions of the enemy pieces are visible, their ranks are hidden. You must infer which piece is strong.
- **Lukamari (hide-and-seek):** the hiders' places are hidden; the seeker only knows what they have seen so far.
- **Call Break and Marriage:** the cards in the other hands are hidden **and** the deal is random, so they have both difficulties.

> Teaching line: Imagine chess where your opponent covers some pieces with a cloth. You know where they stand, not whether each is a king, a pawn or a queen. Now you must plan your moves and also reason about what you cannot see. That is imperfect information.

Minimax in this chapter needs the first box: visible, no chance. Chance needs **expectiminimax** (average over the dice); hidden information needs reasoning about **beliefs** (which states are possible).

## The minimax value
The value of a position, assuming both players play perfectly from there on: the best that MAX can guarantee against the best play of MIN.

?? Why is a plan "move A, then move B, then move C" useless in a game? || Because the opponent's replies are not under our control; after each reply a different move may be needed. A strategy must say what to do for every reply.

?? Battleship has no dice. Why can plain minimax still not be used? || It has imperfect information: you cannot see where the opponent's ships are, so you do not know the current state. Minimax needs the full state at every node.
""",

"§3.4 Zero-sum • One number for both players": """
**Zero-sum** means that at every end of the game, the utilities of the two players add up to 0 (or the same constant). What one wins, the other loses.

## Tic-tac-toe utilities
- X wins: X +1, O −1, sum 0.
- Draw: 0 and 0, sum 0.
- O wins: X −1, O +1, sum 0.

## Why one number is enough
Because U_O = −U_X, O maximising its own utility is exactly the same as O **minimising X's utility**. So we write only X's number at each leaf: X is **MAX**, O is **MIN**. This is the whole reason minimax works with one value per node.

## When it does not apply
If both players can lose together (a failed deal) or both can win (cooperation), the game is not zero-sum. One number is no longer enough, and plain minimax does not apply; each player needs its own utility.

## The worked board
X to move with three empty squares. Each leaf carries X's utility. Every board above takes the **max** of its children if X is to move and the **min** if O is to move. The green edges show what each player chooses.

?? In a zero-sum game, a leaf has utility +1 for MAX. What is MIN's utility there, and what does MIN want? || −1. MIN wants to reach leaves with the smallest MAX value, which is the same as the largest value for itself.
""",

"§3.4.1 Simulation 12 • Minimax by hand": """
MAX moves first with three moves A, B, C; MIN answers; nine leaves give the results. Compute the value on paper before pressing Run.

## Working the example
- Left MIN node: leaves 3, 12, 8 → MIN takes **3**.
- Middle MIN node: 2, 4, 6 → **2**.
- Right MIN node: 14, 5, 2 → **2**.
- MAX chooses between 3, 2, 2 → move **A**, value **3**.

## Why not the move with the 14?
Because MIN will answer with 2. A large leaf is worthless if the opponent can avoid it. Always ask first what MIN will do.

## Change a leaf
If the rightmost 2 becomes 7, the right MIN node becomes min(14, 5, 7) = 5. Now MAX chooses between 3, 2 and 5 → move C, value 5. One leaf changed the best move.

## How to write it in the exam
Write min(…) or max(…) beside each node with the values of its children, then the result. Mark the line of best play from the root down.

?? Leaves under the three MIN nodes are (4, 9), (6, 7), (1, 10). What is the root value and best move? || MIN values 4, 6, 1. MAX takes 6: the middle move, value 6.
""",

"Classwork • Minimax": """
Compute minimax values on a tree with MAX, MIN, MAX levels and leaves at the bottom, then decide the root move.

## How to work
1. Label each level MAX or MIN first. The root is MAX; levels alternate.
2. Start at the lowest internal nodes and work upwards, left to right.
3. Beside each node write max(…) or min(…) with its children's values, then the result.
4. At the root, name the move (L or R) whose child has the larger value.
5. For the "what if" question, recompute only the nodes on the path from the changed leaf to the root.

## A useful check
The root value must equal one of the leaf values, and following the best moves from the root must lead to that leaf.

?? A leaf changes, and the root value changes too. Must the best move change? || Not necessarily. The value can change while the same move stays the best, if the other move is still worse.
""",

"§3.4.1 Simulation 13 • Can you beat it?": """
The computer calculates every tic-tac-toe position to the end of the game with minimax. Try to win; then show the minimax values and see why you cannot.

## What the values show
- At the start, all nine squares show 0: with perfect play tic-tac-toe is a **draw**, and no first move wins.
- After you play the centre, only the four corners keep 0 for the computer; the edges lose.
- If you start in a corner, the only good answer is the centre.

## Why the computer cannot lose
It is not clever; it is complete. After your first move it looks at about 60,000 positions and chooses a move with the best guaranteed value. Against perfect play the best you can get is a draw.

## What this means for bigger games
The same program cannot play chess: the tree is astronomically larger. Real game programs must prune and stop early, which the next slides explain.

?? Why do all nine opening squares show the value 0? || Because from every first move, both sides can force at least a draw with perfect play; no first move leads to a forced win.
""",

"§3.4.2 Simulation 14 • Cut the tree": """
The same tree as Simulation 12, now with α and β. Find which leaves can be skipped, then reorder the moves and count again.

## Working the example
Leaves: (3, 12, 8), (2, 4, 6), (14, 5, 2).
- First MIN node: 3 → value 3; at the root α = 3.
- Second MIN node: first leaf 2 → β = 2 ≤ α = 3 → **cut**: leaves 4 and 6 are never examined.
- Third MIN node: 14 and 5 are larger than 3, so the search must continue; the last leaf 2 gives value 2, but nothing is left to skip.
- 7 of 9 leaves are examined; the root value is still 3.

## Move ordering
- **Best moves first:** only 5 of 9 leaves.
- **Worst moves first:** all 9.
On a deeper tree the effect is much larger, because cuts high in the tree remove whole subtrees.

## Practical ordering tricks
Real programs try promising moves first: captures, moves that were best in a previous shallower search (iterative deepening), and "killer moves" that caused cuts elsewhere.

?? Why does ordering the best moves first produce more cuts? || Good values are found early, so α (or β) is tight early, and later, worse branches are recognised and cut after their first child.
""",

"Classwork • Alpha–beta pruning": """
Run alpha–beta on the minimax classwork tree, left to right, starting with α = −∞ and β = +∞.

## How to work
1. Pass α and β **down** to each child when you enter it.
2. At a MAX node, raise α when a child returns a larger value. At a MIN node, lower β when a child returns a smaller value.
3. After each child, test α ≥ β. If true, cross out the remaining children of this node.
4. A whole subtree can be skipped when the cut happens at a higher node.
5. Write α and β beside each node when you leave it.

## Check
The root value and the chosen move must be the same as in your minimax answer. If they differ, you have made a mistake, because pruning never changes the result. Programmers use exactly this as a test: run minimax and alpha–beta on many random trees and compare.

?? At a MAX node with β = 5 (passed down), the first child returns 6. What happens? || α becomes 6 ≥ β = 5, so the other children are cut: the MIN node above will never let play reach a node worth at least 6 when it has 5 already.
""",

"§3.4 Depth limit and evaluation • Games that are too large": """
Even with pruning, no program reaches the end of a chess game. So the search stops at a **depth limit** and **estimates** the position there. This is the idea of the heuristic again, now for games.

## Two changes to minimax
- Instead of "is the game over?" (is_terminal) we ask "is it deep enough?" (depth == 0 or the game is over): a **cutoff test**.
- Instead of "who has won?" (utility) we ask "who stands better?" (evaluate): an **evaluation function**.

## What: an evaluation function
A function eval(s) that estimates the minimax value of a non-terminal position without searching further. Usually a **weighted sum of features**:

eval(s) = w₁·f₁(s) + w₂·f₂(s) + …

In chess: queen 9, rook 5, bishop and knight 3, pawn 1, plus positional features. In Bagh-Chal, seen by the tigers: eaten goats (0 to 5) × +100, goats in danger × +12, trapped tigers (0 to 4) × −40.

## Why: the same reason as heuristics
The full tree is far too large. An estimate at the cutoff lets the search choose sensible moves in limited time. Like h in A*, a better estimate gives better decisions for the same amount of search.

## How: making a good evaluation function
1. Choose **features** that experts use to judge a position (material, mobility, safety).
2. Choose **weights**, by expert knowledge or by learning from games.
3. Make it **fast**, because it is called at every leaf of the search.
4. Make it agree with the utility at terminal states (a win must score higher than any non-terminal position).

## The horizon effect
A program with depth 3 does not see a disaster at move 4. It may play delaying moves that push the disaster beyond its horizon and believe the problem is gone. Remedies: search "noisy" positions (captures, threats) deeper (**quiescence search**), and use iterative deepening.

## Modern programs
Strong engines combine deep alpha–beta search with evaluation functions learned by neural networks, or replace minimax with Monte Carlo tree search guided by a network (as in AlphaZero).

## The horizon effect on the chess board
On the slide, the chess position is searched with a depth limit of **1**: after White's move the program evaluates the material. Qxd5 and Nxd5 both show +5, and Qxd5 comes first, so depth 1 plays Qxd5. Black's answer exd5, which takes the queen, lies **behind the horizon**. With depth 2 the same move is worth −4, and the program plays Nxd5 (+2). Real programs avoid this with **quiescence search**: at the limit they keep searching captures until the position is quiet.

?? In Bagh-Chal, a position has 2 eaten goats, 1 goat in danger and 1 trapped tiger. Compute the tigers' evaluation with the weights above. || 2·100 + 1·12 + 1·(−40) = 200 + 12 − 40 = 172.
""",

"§3.4 Simulation 15 • Bagh-Chal": """
Bagh-Chal is a traditional game from Nepal. Four tigers hunt twenty goats. Tigers win when they have eaten five goats; goats win when no tiger can move.

## The rules in short
Tigers start in the four corners. Goats are placed one at a time; only after all are placed may they move. A tiger eats a goat by jumping over it to a free point in a straight line. Goats cannot eat; they win by blocking.

## What the program uses
Everything from this hour: minimax, alpha–beta pruning, a depth limit and an evaluation function.

## The depth experiment
Let the computer play itself.
- Tigers search 3 moves ahead, goats 1: the tigers win nearly always.
- Tigers 1, goats 3: the goats win more often.
The evaluation function is the same in both runs; only the depth changed. Deeper search sees threats earlier.

## Things to think about
- Bagh-Chal is a two-player, zero-sum, deterministic game of perfect information, so minimax applies.
- It is asymmetric: the two sides have different pieces, moves and goals, so the evaluation function must look at the position from one side.

?? Why does searching deeper help even with the same evaluation function? || The program sees consequences (captures, traps) that happen further ahead, so fewer dangers lie beyond its horizon.
""",

"Checkpoint 3.5 • Games": """
Six questions on minimax, alpha–beta and evaluation.

## Revision summary
- Game formulation: initial state, To-Move, Actions, Result, Is-Terminal, Utility.
- Zero-sum: one number per leaf; MAX maximises it, MIN minimises it.
- Minimax: bottom-up; max at MAX, min at MIN; O(b^m) time, O(b·m) space.
- Alpha–beta: the same result; prunes when α ≥ β; best ordering O(b^(m/2)).
- Large games: depth limit + evaluation function (weighted features); beware the horizon effect.

## The trap in tree questions
Do not look for the largest leaf. Ask first what MIN will do. A big leaf beside a small one under a MIN node is worth nothing.

## Testing with two methods
Minimax and alpha–beta must give the same root value. Use the slow, simple one to test the fast one; you will do this in the lab.

?? Why can a tree's largest leaf be irrelevant to MAX's decision? || If it is under a MIN node that also has a small leaf, MIN will choose the small one, so the large leaf is never reached with perfect play.
""",

"Which algorithm when? • A decision table": """
Do not start with the algorithm. Start with the problem and answer these questions from top to bottom.

## The decision questions
1. **Does somebody work against you?** → Minimax with alpha–beta; add a depth limit and evaluation function for large games.
2. **Does only the result count, and is the space huge?** → Local search: hill climbing with restarts, then annealing or a genetic algorithm. No proof that the result is the best.
3. **Do you need the cheapest path, and is there an admissible estimate?** → A*. Check that h is admissible; watch the memory.
4. **The cheapest path but no estimate?** → Lowest cost first (A* with h = 0).
5. **A quick path is enough, and there is an estimate?** → Greedy best-first. The path may be much too long.
6. **All steps cost the same, and the goal is near?** → BFS. Memory grows like b^d.
7. **All steps cost the same, depth unknown, little memory?** → Iterative deepening.

## Why the order matters
The early questions decide the **kind** of problem (game, optimisation, path-finding). Only then do the details (costs, estimates, memory) choose between similar algorithms.

## Take the simplest method first
Measure it. If it solves the problem in a second, you are finished. Use a more complex method only when the measurement shows you need it.

?? You must schedule 500 exams into rooms and times, and only the final schedule matters. Which family of methods fits? || Local search (hill climbing with restarts, simulated annealing or a genetic algorithm).
""",

"In practice • Who searches today?": """
Search is one of the oldest ideas of AI, and it runs in many programs that nobody calls AI any more.

## Examples
- **Route planners (lowest cost, A*):** engines such as OSRM precompute shortcuts in the road network, so a search across a continent takes milliseconds.
- **Computer games (A*):** characters find paths around walls many times per second.
- **Social networks (BFS):** "friends of friends" are the people at depth 2 of a breadth-first search.
- **University timetables (local search):** systems such as UniTime plan courses and exams with constraint solving and local search.
- **Chip design (simulated annealing):** one of the first uses, in 1983, was placing components so that the wires stay short.
- **Antenna design (genetic algorithm):** NASA flew an antenna in 2006 whose unusual bent shape was found by an evolutionary algorithm.

## A warning
Search gives the best answer **to the question that was written down**. If an important constraint or cost is missing from the formulation (a road closed at night, a teacher who cannot teach on Fridays), the "optimal" answer can be useless or harmful. The formulation is the responsibility of the people who build the system.

?? A route planner returns the fastest route, which passes a school at closing time. What went wrong, in search terms? || Nothing in the algorithm; the cost function (formulation) did not include safety or time-dependent restrictions, so the optimal answer to the written question is not what people want.
""",

"The four labs • What to expect": """
Four labs cover the prescribed practical work on search. Every part has the same steps: observe, predict, experiment, explain.

## The labs
1. **Search the campus with BFS and DFS** (after hour 3, about 65 min, 25 marks). You write the legal moves, the queue and the stack. One word changes, and the robot thinks in another order.
2. **Find the cheapest way with A*** (after hour 5, about 75 min, 25 marks). You write prices, a heuristic, and one search with three rules. Then you break A* on purpose with an estimate that is too large.
3. **Plan the exam week with local search** (after hour 7, about 75 min, 25 marks). You write a cost function, neighbours, hill climbing, annealing and crossover, and compare your own timetable against three algorithms.
4. **Play to win with minimax** (after hour 8, about 75 min, 25 marks). You write minimax, alpha–beta and an evaluation function: a program that never loses at tic-tac-toe, and a team for Bagh-Chal.

## How the labs check your work
You write each algorithm in full from a short specification. A check then runs your function and animates what it did, so you can see exactly where it differs from the expected behaviour.

## Practical notes
Keep each notebook and its tools file in the same folder. A wrong prediction with a good explanation earns full marks; a correct result without explanation does not.

?? In Lab 2 you give A* an overestimating heuristic on purpose. What do you expect to observe? || A* may return a path that is more expensive than the optimal one (often with fewer nodes expanded).
""",

"Chapter assessment • Mixed checkpoint": """
Ten questions on the whole chapter. Aim for at least 8 of 10; use paper for the trace questions.

## If you score below 8
Write down the numbers you missed and revisit the matching simulation:
- formulation → Simulation 1 and Checkpoint 3.1;
- BFS / DFS / IDS → Simulations 2–4;
- heuristics, greedy, A* → Simulations 5–7;
- local search → Simulations 8–11;
- games → Simulations 12–15.

## The chapter in ten lines
1. Formulate: states, actions, transition model, goal test, path cost.
2. All tree/graph searches are one loop; the frontier order defines the algorithm.
3. BFS: queue, complete, optimal for equal costs, memory b^d.
4. DFS: stack, little memory, not optimal.
5. IDS: the best uninformed default.
6. UCS: lowest g, optimal for any positive costs.
7. A*: f = g + h; optimal with admissible h; a heuristic is a relaxed-problem estimate.
8. Local search: one state, improve; restarts, annealing, populations.
9. Minimax: max/min bottom-up; alpha–beta: same answer, fewer nodes.
10. Large games: depth limit plus evaluation function.

?? Which single property of h guarantees that A* returns an optimal path? || Admissibility: h(n) never exceeds the true cost from n to the goal.
""",

"Review questions and further reading": """
These questions have the style of the exam. Do not only read them: write at least one full trace and the A* optimality proof by hand.

## How to approach the typical questions
- **Four phases of a problem-solving agent:** goal formulation, problem formulation, search, execution, with a daily-life example (planning a bus trip).
- **Production system for jugs of 4 and 3 litres, goal 2 litres in the big jug:** fill the small jug, pour into the big one, fill the small again and pour until the big one is full (1 litre moves), leaving 2 litres in the small jug; empty the big one and pour the 2 litres in.
- **Well-defined vs ill-defined:** use the choose / measure / limit / result method.
- **BFS vs IDS for b = 3, d = 4:** BFS visits 1 + 3 + 9 + 27 + 81 = 121 nodes; IDS visits 5·1 + 4·3 + 3·9 + 2·27 + 1·81 = 5 + 12 + 27 + 54 + 81 = 179.
- **Admissible heuristic and A* proof:** define h ≤ h*; then the four-sentence proof by contradiction.
- **Manhattan distance vs misplaced tiles:** both admissible; Manhattan dominates, so A* expands fewer nodes.
- **Local maximum, plateau, ridge:** a drawing and a remedy for each.
- **Simulated annealing and T:** worse steps are accepted with probability e^(ΔE/T); high T explores, low T exploits.
- **Minimax and alpha–beta on a given tree:** values at every node, pruned leaves crossed out, same root value.

## Further reading
Russell and Norvig, _Artificial Intelligence: A Modern Approach_: Chapter 3 (solving problems by searching), Chapter 4 (local search), Chapter 5 (adversarial search). Keep your notes on heuristics: evaluation functions, and later the loss functions of neural networks, are estimates of the same kind.

?? For b = 2 and d = 3, how many nodes do BFS and IDS visit (full levels)? || BFS: 1 + 2 + 4 + 8 = 15. IDS: 4·1 + 3·2 + 2·4 + 1·8 = 4 + 6 + 8 + 8 = 26.
""",

"§3.4.1 Chess board • Minimax picks a move": """
The same minimax that we used on small trees, now on a real chess position. White (MAX) is to move and the material is level. Three White moves are shown, each with three answers of Black (MIN). Each leaf is scored by **material**: pawn 1, knight 3, bishop 3, rook 5, queen 9, White minus Black. A checkmate of White counts as −∞.

## The three candidate moves
- **Qxd5** (the queen takes the rook) looks best: +5 at once. But Black answers exd5 or Nxd5 and takes the queen: 5 − 9 = **−4**. MIN chooses this answer, so Qxd5 is worth −4.
- **Nxd5** (the knight takes the rook). Black takes back the knight: 5 − 3 = **+2**. Black's other answer, Bc5, would leave +5, but MIN will not choose it. So Nxd5 is worth +2.
- **Ne4** looks active, but the knight on c3 was guarding d1. Black plays **Rd1#**, checkmate, so Ne4 is worth **−∞**.
- The root: max(−4, +2, −∞) = **+2** → White plays **Nxd5**. It is also the best of all 26 legal White moves at this depth.

## The algorithm, cleanly
1. If the position is the end of the game or the depth limit is reached, return its value.
2. Otherwise try every legal move and call minimax one level deeper.
3. White (MAX) to move: return the largest value.
4. Black (MIN) to move: return the smallest value.
5. At the root, play the move with the largest value.

## Why minimax helps
- It plans against the opponent's **best** answer, so it does not fall for traps such as Qxd5.
- The value is a **guarantee**: White gets at least +2, whatever Black does. A weaker opponent can only give White more.
- It is general: the search contains no chess knowledge. Only the moves, the end test and the value depend on the game.

## Where it works
- Two players who take turns, in a **zero-sum** game (one's gain is the other's loss).
- **Perfect information** and **no chance**: chess, checkers, Go, tic-tac-toe, Bagh-Chal.
- Small games can be searched to the end; large games need a **depth limit** and an **evaluation function** (here: material).
- Not directly for dice (use expected values: expectiminimax), hidden cards, or more than two players.

## Real-world examples
- **Chess programs:** Deep Blue, which beat Garry Kasparov in 1997, and Stockfish today use minimax with alpha–beta.
- **Checkers:** the program Chinook; in 2007 its team proved that checkers is a draw with perfect play.
- **Game apps:** the computer player in tic-tac-toe, Connect Four or Bagh-Chal.
- **Security and worst-case planning:** choose the protection or the plan whose worst result is the least bad.

material :: a simple evaluation: the sum of the piece values of White minus those of Black
depth limit :: the number of half-moves after which the search stops and evaluates
guaranteed value :: what MAX gets at least, even against a perfect opponent

> Mistake: Choosing the move with the biggest capture. Minimax chooses the move with the best value **after** the opponent's best answer.

> Mistake: Thinking that a quiet move is safe. Ne4 captures nothing and loses at once, because it removes a defender.

?? Black's answers to Nxd5 give +5 (Bc5), +2 (Nxd5) and +2 (exd5). Why is Nxd5 worth +2 and not +5? || Because Black (MIN) chooses the answer. Black takes back the knight and holds White to +2; Bc5 would be a gift that a good opponent does not give.
""",

"§3.4.2 Chess board • Alpha–beta skips replies": """
The same chess position, now searched with **alpha–beta**. The answer is the same as with minimax, **Nxd5** with value +2, but fewer leaves are looked at.

## As the moves come (Qxd5, Nxd5, Ne4)
1. **Qxd5:** nothing to compare with yet, so all three answers are looked at: min(+2, −4, −4) = −4. α = −4.
2. **Nxd5:** every answer is above −4, so all three are looked at: min(+5, +2, +2) = +2. α = +2.
3. **Ne4:** the first answer, Bc5, gives 0. Now β = 0 ≤ α = 2: **cut**. White will never play Ne4, so Nxe4 and even Rd1# are never looked at.
4. **7 of 9** leaves.

## Best moves first (Nxd5, Qxd5, Ne4)
1. **Nxd5** first: +2, α = +2.
2. **Qxd5:** the first answer takes the queen: −4 ≤ 2 → cut.
3. **Ne4:** the first answer is Rd1#: −∞ ≤ 2 → cut.
4. **5 of 9** leaves, the same move and value.

## The algorithm, cleanly
1. Start with α = −∞ (the best sure value of MAX) and β = +∞ (the best sure value of MIN).
2. Search depth-first, as in minimax, and pass α and β down.
3. At a MAX node: α = max(α, value) after each child.
4. At a MIN node: β = min(β, value) after each child.
5. As soon as α ≥ β, stop at this node.
6. At the root, play the move with the largest value: always the same as minimax.

## Why alpha–beta helps
- **Same result** as minimax, with less work.
- With the best moves first it looks at about b^(m/2) positions instead of b^m. In the same time, it searches about **twice as deep**, and depth is what makes a game program strong.
- It skips only what can not change the decision: a branch that is cut may contain anything, even a mate, because the move above it is already rejected.

## Where it works
- Wherever minimax works: two players, turns, zero-sum, everything visible.
- Best when good moves can be **guessed first**: captures, checks, the best move from the last, shallower search.
- It saves little when the worst moves come first, and it does not apply as it is to dice or hidden cards.

## Real-world examples
- **Deep Blue (1997):** alpha–beta on special chips, about 200 million positions per second.
- **Stockfish:** alpha–beta with very good move ordering and a small neural network as evaluation.
- **Phone game apps:** chess, checkers and Bagh-Chal players that must answer quickly on a small processor.
- **Outside games:** the same idea, “stop a branch when a bound shows it can not win”, is **branch and bound** in scheduling and route planning.

α (alpha) :: the best value MAX can already guarantee on the current path
β (beta) :: the best value MIN can already guarantee on the current path
cut :: stopping at a node because α ≥ β; its other children are never looked at
move ordering :: trying the most promising moves first, so that cuts come early

> Remember: Alpha–beta skips moves that **can not change the decision**, not "bad" or "dangerous" moves. Here it skipped a checkmate, because Ne4 was already rejected.

?? In the order “as the moves come”, Black's answers to Ne4 were Rd1#, Nxe4, Bc5 instead. How many leaves would alpha–beta look at? || 7 again: Rd1# gives −∞ ≤ 2, so the other two are cut. One answer is enough in both cases, because each is already ≤ α.
""",

"§3.3 Simulation • A vaccine round for eleven health posts": """
A real local-search problem: one van carries vaccines from the depot to eleven health posts and back. **In which order?** This is the **travelling salesperson problem** (TSP), one of the most studied problems in computer science.

## Formulated for local search
- **State:** a complete round, for example Depot → C → A → K → … → Depot.
- **Score:** the length of the round (smaller is better).
- **Neighbour (2-opt):** reverse one part of the round. On the map, two roads that cross become two roads that do not cross.
- With 11 posts there are 11! / 2 ≈ 20 million different rounds, and every new post multiplies the number.

## What the three methods do
1. **Hill climbing:** try all 55 reversals, take the one that shortens the round most, repeat until none helps. Fast, but it can stop in a **local optimum**: no single reversal helps, yet a shorter round exists.
2. **Random restarts:** run hill climbing from 10 random rounds and keep the best. Cheap and often enough.
3. **Simulated annealing:** pick a random reversal; keep it if it is shorter, and if it is longer keep it with probability e^(−Δ/T). T starts high and falls slowly, so early on it explores, later it only improves.

## Why we can check the answer here
With 12 stops, an exact method (dynamic programming, Held–Karp) finds the best round in about 250 000 steps. Its cost grows like n² · 2ⁿ: for 60 stops it is hopeless. Real delivery problems have hundreds of stops, so companies use local search and accept a round that is very good, not provably best.

## Real-world examples
- **Parcel and food delivery:** rounds for many vans every day.
- **Drilling holes in circuit boards:** the drill visits thousands of points; a shorter path saves machine time.
- **Collecting waste, reading meters, visiting patients at home.**

local optimum :: a state that no single neighbour improves, but that is not the best state
2-opt :: a neighbour step for rounds: remove two roads and reconnect by reversing the part between them
travelling salesperson problem :: find the shortest round that visits every place once and returns to the start

> Mistake: "Hill climbing stopped, so this is the shortest round." It is only shorter than all its neighbours.

?? Hill climbing stopped at a round that is 7 % longer than the best one. Name two ways to do better and the price of each. || Random restarts (price: more runs of hill climbing) and simulated annealing (price: many more steps and a cooling plan to choose). Both may accept or start from worse rounds to escape the local optimum.
""",

"§3.3.3 Simulation • Load the relief truck with a genetic algorithm": """
A real optimisation problem from relief work: one truck, **590 kg**, and sixteen kinds of goods that weigh far more together. Each item has a weight and a **priority** (how much it helps). Which items should go? This is the **0/1 knapsack problem**: every item is either loaded (1) or left behind (0).

## The problem as a genetic algorithm
- **Individual:** one complete load. **Chromosome:** 16 genes, one per item, for example 1101 0011 0000 1001.
- **Fitness:** the sum of the priorities. Each kilogram over 590 costs 4 points. That is more than any item is worth per kilogram, so removing weight from an overloaded truck always raises its fitness.
- **Selection (tournament):** draw 3 loads at random; the fittest becomes a parent. Do this twice for two parents.
- **Crossover (one point):** cut both parents at the same random place and swap the ends. The child gets the first items of one load and the last items of the other.
- **Mutation:** every gene flips with probability 1/16: an item is added or taken off.
- **Elitism:** the best load is copied unchanged, so the best never gets lost.

## The algorithm, cleanly
1. Make a population of random loads.
2. Compute the fitness of every load.
3. Until the time is up: build a new population by selection, crossover and mutation (keep the best load by elitism).
4. Return the best load ever seen.

## What the simulation shows
- **By hand,** most people load the best priority per kilogram first (greedy). That gives 810. The best load is 845: it leaves the radio set and the stretchers at home and takes the heavy rice sacks, filling the truck to the last kilogram.
- **The genetic algorithm** usually comes very close within 60 generations and often finds 845, but not always. Our test of 100 runs per setting is in the table on the slide.
- **No mutation:** the population becomes all the same; a gene that is lost can not return, and progress stops.
- **Larger population:** finds the best more often, at the price of more fitness calculations.
- **Too much mutation:** good loads are destroyed faster than selection can keep them.

## Why it helps here
- Loads are made of **parts** that can be combined: a good front half (medicine, vaccines) and a good back half (rehydration salts, tarpaulins).
- It needs only a **fitness**, no formula for the best direction.
- It gives a good answer quickly even when checking every load is impossible: 16 items have 65,536 loads, 60 items already more than 10^18.

## Real-world examples
- **Loading containers, trucks and aircraft:** what goes where, within weight and space limits.
- **Choosing projects within a budget:** which projects to fund for the most benefit (the same knapsack structure).
- **Timetables and shift plans:** each chromosome is a whole plan; crossover takes parts of two good plans.

chromosome :: the encoding of one solution, here 16 genes of 0 or 1
tournament selection :: draw a few individuals at random and take the fittest as a parent
elitism :: copying the best individual unchanged into the next generation
knapsack problem :: choose items with weights and values to get the most value within a weight limit

> Mistake: "The GA found 845, so it always finds the best." It is a random search: another seed may end at 835 or 840. Here we can check with an exact method only because the problem is small.

?? Why does the GA without mutation stop improving, even with crossover? || Crossover only recombines genes that are already in the population. When every load has a 0 for an item, no crossover can produce a 1 there. Only mutation brings it back.
""",

"§3.3.3 Genetic algorithm • One algorithm, four kinds of chromosome": """
A genetic algorithm always runs the **same loop**: evaluate every individual, select parents, cross them, mutate the children, replace the population, repeat. What you must design for a new problem is how a solution is written down and how two operators work on it.

## Four questions to design a GA
1. **What is one solution?** → the **chromosome** (the encoding).
2. **How good is it?** → the **fitness**, one number.
3. **How do two good solutions mix?** → **crossover**. The child must still be a valid solution.
4. **How does one solution change a little?** → **mutation**. Small, and still valid.

## The four cases
- **Bits** (which goods go on the truck): 1/0 per item. Crossover: one-point, cut both parents and swap the ends. Mutation: flip one bit.
- **Order** (the vaccine round): each post exactly once. Crossover: **order crossover** (OX). Mutation: swap two posts, or reverse a piece.
- **Whole numbers** (exam timetable): the day (1–4) of each exam. Crossover: **uniform**, each gene from parent 1 or 2 by a coin. Mutation: move one exam to a random day.
- **Real numbers** (tower position): x and y in km. Crossover: **blend**, a point between the parents. Mutation: a small random push.

## The classic mistake: one-point crossover on an order
Parents ABCDEFGH and CHAGBDEF, cut after 5 → child ABCDE + DEF = **ABCDEDEF**. D and E appear twice, G and H never: it is not a round. **Order crossover** keeps a piece of parent 1 in place (CDE at places 3–5) and fills the free places with the other posts in the order of parent 2 (H, A, G, B, F) → **HACDEGBF**. Every post exactly once.

## What never changes
Selection (for example a tournament of three) and replacement (with elitism) only compare fitness numbers. They are the same code for every case.

## How to handle constraints
- **Penalty:** allow invalid solutions but lower their fitness (the overloaded truck).
- **Repair:** fix the child after crossover (remove duplicates, take items off).
- **Valid operators:** design crossover and mutation so that invalid children can not appear (order crossover).

chromosome :: the encoding of one solution that the operators work on
order crossover :: keeps a piece of one parent in place and fills the rest in the order of the other parent
uniform crossover :: each gene comes from one of the two parents, chosen by a coin
blend crossover :: for real numbers: the child lies between the parents

> Mistake: "A GA works on bit strings only." Any representation works, if crossover and mutation keep the solutions valid (or the fitness punishes invalid ones).

?? Design a GA for seating 40 students in an exam hall so that friends do not sit side by side. What are the chromosome, fitness, crossover and mutation? || Chromosome: the order of the 40 students over the seats (a permutation). Fitness: the number of friend pairs side by side (fewer is better). Crossover: order crossover. Mutation: swap two students.
""",

"§3.3.3 Simulation • Genetic algorithm case lab: four real problems": """
The same genetic algorithm (20 individuals, tournament of 3, elitism) runs on four real problems. Only the chromosome, the crossover and the mutation change.

## The four cases in the lab
- **🚚 Bits: load the truck.** 16 genes, 1 = loaded. One-point crossover, bit flips. Best possible: 845.
- **🗺️ Order: the vaccine round.** The order of 11 health posts. Order crossover, swap two posts. Switch on one-point crossover to see why it fails: posts appear twice (red ×2) or are missed.
- **📅 Whole numbers: the exam timetable.** 10 exams, a day from 1 to 4 each. Uniform crossover, move one exam. The fitness counts students with two exams on the same day. An exact search shows that 0 is possible with 4 days, but with 3 days at least 21 students would clash.
- **📡 Real numbers: a mobile tower.** Two genes, x and y. Blend crossover (a point between the parents), a small push as mutation. The fitness counts the people within 22 km. The east of the valley is best (13,200 people), the west is a **local top** (11,000).

## How to use the lab
1. Choose a case and press **Make one child** three times: parents → crossover → mutation. Look at the frames: blue genes from parent 1, orange from parent 2, red = mutated.
2. Press **Run**: the chart shows the best value of each generation against the best possible value.
3. In the tower case, watch the purple dots: the population spreads, then gathers around a good place. Press **New population** several times: sometimes it gathers in the west first.

## What to notice
- The loop and the selection are identical in all four cases.
- The **wrong operator** can destroy validity (one-point crossover on a route).
- Real numbers need **small** mutations to fine-tune and some larger ones to explore; a population that gathers too early can stay on a local top.

?? Why does uniform crossover make sense for the timetable but not for the round? || In the timetable any day for any exam is allowed, so any mix of the parents' days is a valid timetable. In a round each post must appear exactly once; taking each place from a random parent would repeat and miss posts.
""",
}

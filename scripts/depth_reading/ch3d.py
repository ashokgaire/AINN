"""Depth reading for Chapter 3: the elaborated study notes for the three hard algorithms
(genetic algorithm, minimax, alpha–beta) and the "inside" slides of chapter3_inside.py.
These entries are merged last in ch3.py, so a title here is the only reading of that slide."""

READING = {
# ================================================================ genetic algorithm
"§3.3.3 Genetic algorithms • Learn from each other": """
A **genetic algorithm (GA)** is local search with a **population**. Instead of one climber, many candidate solutions live at the same time. Good ones have more children, and each child mixes two parents. Over many generations the population moves towards good regions of the search space.

## The idea in one paragraph
Hill climbing improves **one** state by small changes. A GA keeps **k** states (for example 20). In each generation it (1) measures how good each one is, (2) lets the better ones become parents more often, (3) combines two parents into a child, and (4) changes the child a little by chance. The children replace the old population, and the loop starts again.

## The vocabulary, and what it means in a program
individual / chromosome :: one complete candidate solution, written as a string (bits, digits, a list)
gene :: one position of the string, e.g. the row of the queen in column 3
population :: the k individuals of one generation
fitness :: a number that says how good an individual is; larger is better
selection :: choosing parents; fitter individuals are chosen more often, but not always
crossover :: making a child from two parents, e.g. the head of one and the tail of the other
mutation :: a small random change of a child, e.g. flip one bit
generation :: one pass of the loop: from one population to the next
elitism :: copying the best individual unchanged into the next generation

## The loop, step by step
1. **Initialise:** create k random individuals.
2. **Evaluate:** compute the fitness of each one.
3. **Select** two parents (roulette wheel or tournament, see the selection slide).
4. **Crossover:** with probability p_c, mix the two parents into a child; otherwise copy a parent.
5. **Mutate:** change each gene of the child with a small probability p_m.
6. Repeat 3–5 until there are k children: the new population.
7. **Stop** when an individual is good enough, or after a fixed number of generations. Return the best individual ever seen.

## A whole generation by hand: maximise x², x from 0 to 31
Each individual is x written with 5 bits. Fitness f = x².
- Population: 10110 (x = 22, f = 484), 00111 (7, 49), 11001 (25, 625), 01010 (10, 100). Sum 1258, average 314.5, best 625.
- **Selection** with four random numbers r between 0 and 1258. The running sums are 484, 533, 1158, 1258. r = 812 → 11001; r = 150 → 10110; r = 1200 → 01010; r = 700 → 11001. The weak 00111 was not picked; 11001 was picked twice.
- **Crossover.** Pair 1: 11|001 and 10|110, cut after bit 2 → 11110 and 10001. Pair 2: 010|10 and 110|01, cut after bit 3 → 01001 and 11010.
- **Mutation.** In 01001 the first bit flips → 11001.
- New population: 11110 (900), 10001 (289), 11001 (625), 11010 (676). Sum 2490, average **622.5** (was 314.5), best **900** (was 625).
One generation almost doubled the average. Notice how: the child 11110 took the good head 11 from one parent and the good 110 from the other.

## Why it works
- **Selection** pushes the population towards high fitness (exploitation).
- **Crossover** combines good parts from different parents. It helps when parts of a solution are good on their own (good left columns of a chess board, good high bits of x).
- **Mutation** creates genes that nobody has. Without it, a value lost from the whole population can never come back.
- The **population** keeps several good regions alive at the same time, so a GA is less likely to stop on the first local maximum than a single climber.

## Three everyday examples
- **A recipe for milk tea.** One individual = the amounts of tea, milk, sugar and ginger. Fitness = how much the customers like it. A child takes tea and milk from one recipe, sugar and ginger from the other; mutation adds a little more ginger.
- **Packing a bag for a trek.** One individual = yes or no for each item. Fitness = how useful the bag is, as long as it is not too heavy. A child packs the first items like one bag and the rest like the other; mutation takes one item out or puts one in.
- **A class timetable.** One individual = a time slot for each class. Fitness = few clashes for teachers and students. A child takes Sunday to Tuesday from one timetable and Wednesday to Friday from the other; mutation moves one class.
In each case you only need a way to **score** a solution, not a formula for the best one.

## When to use a GA, and when not
- **Good fit:** huge spaces, a fitness you can compute but no gradient or direction, solutions made of parts (timetables, loads, routes, designs).
- **Poor fit:** when a simple hill climber with restarts already works (eight queens), when each fitness evaluation is very expensive, or when you need a proof of optimality.

> Mistake: "The child is always better than its parents." Many children are worse. The population improves because selection prefers the better ones in the next round.

> Mistake: "A GA finds the best solution." It finds good solutions, with no guarantee, and often needs many fitness evaluations.

> Remember: The loop never changes. For a new problem you design four things: the chromosome, the fitness, the crossover and the mutation.

?? Without mutation, why can the population 10110, 10011, 11001, 10010 never produce an x below 16? || Every individual has a 1 in the first bit. Crossover only copies existing bits, so the first bit stays 1 for ever: x ≥ 16. Only mutation could flip it.

?? Two parents 11111 and 00000 are cut after bit 2. What are the children? || 11000 and 00111.
""",

"§3.3.3 Genetic algorithm • Algorithm and diagram": """
One generation of a GA for eight queens, in four stages. Blue and orange show which parent each digit comes from.

## The algorithm, as you write it in the exam
```
function GENETIC-ALGORITHM(population, fitness):
    repeat
        new_population = []
        for i = 1 to size(population):
            x = SELECT(population, fitness)
            y = SELECT(population, fitness)
            child = CROSSOVER(x, y)
            if small random probability: child = MUTATE(child)
            add child to new_population
        population = new_population
    until some individual is fit enough, or enough time has passed
    return the best individual in population
```

## The chromosome for eight queens
The string 24748552 means: the queen of column 1 is in row 2, column 2 in row 4, and so on. One digit per column, so two queens can never share a column, and every string is a legal board. Fitness = the number of pairs of queens that do **not** attack each other. There are 8 · 7 / 2 = 28 pairs, so 28 is a solution.

## Reading the trace
- **Fitness:** 24, 23, 20 and 11. Sum 78.
- **Selection chance** = fitness ÷ sum: 24/78 = 31 %, 23/78 = 29 %, 20/78 = 26 %, 11/78 = 14 %. In this run the weakest board was not chosen and the second board was chosen twice.
- **Crossover:** the first pair is cut after digit 3, the second after digit 5. Each child takes the head of one parent and the tail of the other.
- **Mutation:** one digit changes in three children (red). It made one child better (23 → 24) and one worse (21 → 18).
- After one generation the fitness values are 24, 22, 18, 22: the best is still 24. Progress shows over many generations, not in each one.

## Two details that exams like
- **Selection is with replacement:** the same board can be a parent twice (here: the second board).
- **Crossover point:** chosen at random for each pair. With n genes there are n − 1 possible cuts.

## Elitism
In the plain algorithm the best board can get lost: it may not be chosen, or its children may be worse. **Elitism** copies the best one (or the best few) unchanged into the next generation. The best fitness then never falls.

> Formula: P(select i) = f(i) ÷ Σ f(j). Expected number of copies of i in k picks = k · f(i) ÷ Σ f(j) = f(i) ÷ average f.

> Mistake: Cutting the two parents at different places. One-point crossover uses the same cut point for both parents, otherwise the children have the wrong length.

?? Four individuals have fitness 10, 20, 30 and 40. What is the selection chance of the one with 30, and how many copies do you expect in 4 picks? || 30 / 100 = 30 %; 4 · 0.3 = 1.2 copies (= 30 ÷ average 25).

?? Why is 24748552 a better chromosome for eight queens than a list of 8 (row, column) pairs? || With one digit per column, every string is a legal board with one queen per column, and crossover and mutation always give legal boards. With free pairs, children could have two queens on one square.
""",

"§3.3.3 Simulation • Watch a population evolve": """
Sixteen individuals, each a chromosome of 64 bits drawn as an 8 × 8 picture. Fitness = the number of pixels that match the target. Because every individual is a picture, you can see the **whole population** at once, and how it changes.

## What each panel shows
- **Generation g (left):** the parents. Under each picture: its fitness, and how many children it got (×1, ×2, ×3). Faded pictures got no child: they die out.
- **Generation g + 1 (middle):** the children. Click one.
- **How the chosen child was made (right):** parent A (blue frames), parent B (orange frames) and the child, with every pixel framed in the colour of the parent it came from. A red frame is a mutated pixel.
- **Consensus:** the average of the whole population, pixel by pixel. Black or white = everybody agrees; grey = the population still disagrees. A red frame = **every** individual is wrong there: the right value is lost.
- **Chart:** every dot is one individual of one generation. The green line is the best, the grey line the average, the purple line the diversity (the share of pixels on which the population still disagrees).

## What you should see
1. Generation 0: noise. A random picture matches about half of 64 pixels, so the fitness is near 32.
2. After a few generations the dots in the chart rise; fit pictures have many children, weak ones none.
3. The consensus turns from grey to black and white: the population becomes alike. The cloud of dots becomes narrow.
4. At the end, progress comes mostly from mutation, which fixes the last wrong pixels.

## What we measured (100 runs each, on the smiley, up to 400 generations)
- Default (tournament of 3, one-point crossover, mutation 1/64, elitism): 100 of 100 reach 64/64, typically after about 59 generations.
- No crossover: 100 of 100, but slower, about 90 generations. Crossover combines good rows of different parents.
- No elitism: 100 of 100, about 72 generations.
- Roulette wheel instead of tournament: only 26 of 100 within 400 generations. All fitness values lie between about 30 and 64, so the slices of the wheel are nearly equal and selection hardly prefers the better pictures.
- No mutation: 0 of 100. Lost pixels (red in the consensus) can never come back.
- Mutation 10/64: 0 of 100. Each child changes about 10 pixels, so good pictures are destroyed faster than they are built.

## Exploration and exploitation
These experiments show the central balance of every GA. **Selection** exploits what is good now; **mutation** and **crossover** explore. Too much exploitation (a giant on the roulette wheel, no mutation) makes the population alike too early: **premature convergence**. Too much exploration (mutation 10/64) turns the GA into random search.

diversity :: how different the individuals of a population are; here, the share of genes on which they disagree
premature convergence :: the population becomes alike before it has found a good solution
exploitation :: using what is already good (selection)
exploration :: trying new things (mutation, crossover)

> Remember: In a real problem nobody knows the target. The picture is only a way to make the population visible. In the truck or the timetable the fitness is a measurement, not a comparison with a known answer.

?? With mutation 0, the consensus shows two red pixels. Can crossover ever fix them? || No. Every individual has the wrong value there, and crossover only copies values from parents. Only mutation can create the missing value.

?? Why does the roulette wheel work so badly here, although it works well for x²? || Here all fitness values are close (about 30 to 64), so every slice is about the same size and selection is nearly random. For x², the values differ a lot (49 to 625).
""",

"§3.3.3 Selection • Spinning the roulette wheel": """
Selection is the step where chance meets fitness. **Fitness-proportionate selection** (the **roulette wheel**) gives each individual a slice of a wheel as large as its share of the total fitness. Each spin picks one parent.

## How the program spins the wheel
```
def roulette(population, fitness):
    r = random.uniform(0, sum(fitness))   # where the pointer stops
    running = 0
    for s, f in zip(population, fitness):
        running += f                       # the end of this slice
        if r < running:
            return s
```
The wheel is nothing but the **running sums** of the fitness values. Draw one random number and find the first running sum that is larger.

## Worked example: maximise x²
- 10110: x = 22, f = 484, share 38.5 %, slice 0 – 484
- 00111: x = 7, f = 49, share 3.9 %, slice 484 – 533
- 11001: x = 25, f = 625, share 49.7 %, slice 533 – 1158
- 01010: x = 10, f = 100, share 7.9 %, slice 1158 – 1258
Sum 1258, average 314.5. If r = 812: 812 ≥ 484, 812 ≥ 533, 812 < 1158 → **11001**.

Expected copies in 4 spins = f ÷ average: 1.54, 0.16, 1.99 and 0.32. So 11001 is expected about twice, 00111 almost never. But each spin is random: in a single generation anything can happen. Spin 1000 times, and the counts come close to the shares.

## Two ways the wheel goes wrong
- **One giant** (11111 with f = 961 against 9, 25 and 4): it owns 96 % of the wheel. Almost all parents are copies of one individual, the population loses its variety, and it can get stuck: **premature convergence**.
- **All alike** (784, 729, 841, 676): every slice is about 25 %. Selection hardly prefers the best, so progress is slow. The population simulation showed this: with the wheel only 26 of 100 runs finished.
- The wheel also needs fitness ≥ 0. For a cost that you minimise, you must first turn it into a fitness, e.g. f = largest cost − cost.

## The alternatives
- **Tournament selection:** pick k individuals at random (e.g. k = 3); the best of them is the parent. Only the **order** counts, not how much better. A larger k means stronger pressure. Used in our truck, case lab and population simulations.
- **Rank selection:** sort by fitness and give slices by rank (e.g. 4, 3, 2, 1), not by the raw value.
- **Elitism** is added to any of them: copy the best unchanged.

selection pressure :: how strongly selection prefers the fitter individuals
fitness-proportionate selection :: roulette wheel; chance = f ÷ Σf
tournament selection :: the best of k randomly chosen individuals becomes a parent

> Formula: P(i) = f(i) ÷ Σf. Expected copies in n spins = n · P(i) = f(i) ÷ average f when n = population size.

> Mistake: "Roulette selection always picks the fittest." It picks the fittest most often on average. Any individual with f > 0 can be picked.

?? Fitness values 5, 15, 30, 50. Give the running sums and say which individual r = 47 picks. || Running sums 5, 20, 50, 100. 47 ≥ 20 and 47 < 50 → the third individual (f = 30).

?? In a tournament of 3 with replacement from a population of 10, how likely is it that the very worst individual becomes a parent? || Only if all three picks are the worst one: (1/10)³ = 0.001.
""",

# ================================================================ minimax
"§3.4.1 The minimax algorithm": """
**Minimax** finds the best move in a two-player, zero-sum game with perfect information, **assuming the opponent also plays perfectly**. It computes a value for every position from the bottom of the game tree to the top: at MAX's turn the **largest** child value, at MIN's turn the **smallest**.

## The key idea: think from the other chair
A plan for a game can not be a sequence of moves, because the opponent chooses every second move. So MAX asks for each possible move: "If I play this, what is the **worst** thing MIN can do to me?" and then takes the move whose worst case is best. That is where the name comes from: **max**imise the **min**imum.

## How the values are computed
1. At a terminal position (the game is over) the value is the **utility**, e.g. +1 win, 0 draw, −1 loss, seen from MAX.
2. At a position where **MAX** is to move: value = max of the values of the children.
3. At a position where **MIN** is to move: value = min of the values of the children.
4. At the root, MAX plays the move to the child with the largest value.

## The program
```
def minimax(state):
    if is_terminal(state): return utility(state)
    values = [minimax(result(state, a)) for a in actions(state)]
    if to_move(state) == MAX: return max(values)
    return min(values)
```
The function calls itself for every child before it can answer. So it is a **depth-first search** of the whole tree, and values become known only **on the way back up** (see "Inside minimax").

## A tiny example
MAX can choose A or B. Under A, MIN can answer with leaves 3 or 12; under B with 2 or 14.
- A = min(3, 12) = 3. B = min(2, 14) = 2. Root = max(3, 2) = 3 → play **A**.
- The 14 is the largest leaf, but MAX can not reach it: under B, MIN answers with 2.

## Properties
- **Complete:** yes, if the tree is finite.
- **Optimal:** yes, against an optimal opponent.
- **Time:** O(b^m): every node is visited. **Space:** O(b · m), only the current path and its siblings, as in depth-first search.

## The problem of size
- Tic-tac-toe: b ≤ 9, m ≤ 9; minimax reaches the end (549,946 positions in the tree).
- Chess: b ≈ 35, m ≈ 80 half-moves; about 10^123 nodes. Impossible.
- Go: b ≈ 250, m ≈ 150; about 10^360 nodes.
Two answers follow in this chapter: **alpha–beta pruning** (skip what can not matter) and a **depth limit with an evaluation function** (stop early and estimate).

## What if the opponent makes mistakes?
Then MAX gets at least the minimax value, often more. Minimax is the safe choice: it maximises the **worst case**. Against a known weak player another move could set a better trap, but only with a risk.

minimax value :: the outcome of a position if both players play perfectly from there to the end
utility :: the value of a terminal position, from MAX's point of view
ply :: one move by one player (a half-move)

> Mistake: "MAX goes towards the largest leaf." The largest leaf is useless if MIN can avoid it. Always ask first what MIN will do one level below.

> Mistake: "MIN plays badly on purpose." MIN plays as well as MAX; it only wants the opposite: a small value.

?? What does the minimax value at the root mean? || The best outcome MAX can guarantee, whatever MIN does, if both play perfectly from the start.

?? MAX has moves A (MIN then chooses between 5 and 9) and B (MIN chooses between 1 and 20). Which move, and what value? || A = 5, B = 1, so MAX plays A with value 5.
""",

"§3.4.1 Minimax • Algorithm and diagram": """
Minimax on a tree with three levels: MAX moves, MIN answers, MAX moves again, then the game ends. Values travel up one node at a time, in depth-first order.

## The algorithm
1. If the state is terminal, return its utility.
2. Otherwise call minimax on every child, left to right.
3. If MAX is to move, return the largest child value.
4. If MIN is to move, return the smallest.
5. At the root, play the move whose child has the largest value.

## Reading the trace (leaves 4, 8 · 9, 3 · 2, −2 · 9, −1)
- C (MAX): max(4, 8) = 8.
- D (MAX): max(9, 3) = 9.
- A (MIN): min(8, 9) = 8.
- E (MAX): max(2, −2) = 2.
- F (MAX): max(9, −1) = 9.
- B (MIN): min(2, 9) = 2. MIN can hold MAX down to 2 on this side, although there are two 9s.
- Root (MAX): max(8, 2) = 8 → play **A**.
The **principal variation** (best play by both) is root → A → C → leaf 8.

## Why the order of the trace matters
Minimax is depth-first: a node gets its value only when **all** its children have one. So the order of completion is C, D, A, E, F, B, root, exactly the order of the rows in the trace table. Writing the trace in this order shows the examiner that you understand the recursion, not only the arithmetic.

## The exam checklist
1. Draw the tree; write MAX or MIN beside each level **before** you start. They alternate.
2. Work from the bottom: write each value in its node with its min(…) or max(…).
3. Mark the line of best play from the root to a leaf.
4. Name the move and its value: "MAX plays A, value 8".

## How to check your answer
- The root value must equal the value of some leaf (minimax never invents numbers).
- Follow your line of best play: at every MAX node it goes to the largest child, at every MIN node to the smallest.

principal variation :: the sequence of moves when both sides play perfectly; the green line in the diagram

> Mistake: Switching max and min on a level. Label the levels first.

> Mistake: Taking the max of the leaves under a MIN node because the numbers "look good for MAX". The level decides who chooses.

?? In this tree, why does MAX not go towards B, where there are two leaves with 9? || MIN chooses at B and will pick E (value 2), so B is worth only 2 to MAX; A guarantees 8.

?? Change the leaf −2 into 12. Does the move change? || E = max(2, 12) = 12, B = min(12, 9) = 9, root = max(8, 9) = 9: MAX now plays B.
""",

"§3.4.1 Inside minimax • The call stack, one call at a time": """
Students often calculate minimax correctly on paper but can not say what the **program** does. The answer is the **call stack**: the list of calls that have started but not finished.

## How to read the simulation
- **Tree (left):** the yellow ring is the call that is working now. An orange path shows the calls that are open. A green arrow shows a value travelling **up**.
- **Call stack (right):** one row per open call; the top row is the one working now. For each call you see who is to move, the children values it has already received, and v, its best value so far.
- **Rules:** the rule that applies in this step lights up: call, leaf, back, finished.

## The rhythm of the recursion
1. A call starts. If it is not a leaf, it can not answer yet, so it **calls its first child** and waits. The stack grows by one row.
2. A leaf answers at once with its utility. Its row leaves the stack.
3. **Back** in the parent, the value is used: v = max(v, r) at MAX, v = min(v, r) at MIN. Then the next child is called.
4. When all children have answered, the call is **finished**: it returns v to its caller, and its row leaves the stack.

## The three-level tree, as a stack story
- Stack: root → A → C → leaf a. The leaf returns 4. C: v = max(−∞, 4) = 4.
- Leaf b returns 8. C: v = 8. C is finished and returns 8 to A. A: v = min(+∞, 8) = 8.
- A calls D. D gets 9 and 3, returns 9. A: v = min(8, 9) = 8. A returns 8 to the root.
- The same on the right: E returns 2, F returns 9, B returns min(2, 9) = 2.
- Root: v = max(8, 2) = 8. The stack is empty.

## Why this matters
- **Memory:** the stack is never deeper than the tree (here at most 4 rows: root, A, C and a leaf). That is why minimax needs only O(b · m) memory, even when the tree has billions of nodes.
- **Time:** every node is called once, so the time is O(b^m).
- **Alpha–beta** is the same recursion, with two extra numbers passed **down** in every call. If you understand this stack, alpha–beta is a small step.

call stack :: the list of function calls that have started and not yet returned; the top one is running
return value :: the number a call hands back to its caller when it is finished

> Remember: Values go **up** the stack. Nothing is known about a node until all of its children have returned.

?? At the moment when C returns 8, which calls are on the stack? || The root and A (C's row is just leaving). A is waiting for D; the root is waiting for A and then B.

?? The tree has depth 3 and every node has 2 children. What is the largest number of rows the stack ever has, counting the leaf? || 4: root, a MIN node, a MAX node and a leaf.
""",

# ================================================================ alpha–beta
"§3.4.2 Alpha–beta pruning": """
**Alpha–beta pruning** computes **exactly the same root value and move** as minimax, but it skips branches that can not change the decision. If a move is already known to be worse than one you have, you do not need to know **how much** worse.

## The intuition first
MAX has found a move worth 3. Now MAX looks at a second move. MIN's first answer there gives 2. MIN will choose 2 or something even smaller, so the second move is worth **at most 2**. MAX already has 3. Every other answer under the second move is irrelevant: **cut**.

## The two numbers
- **α (alpha):** the best value that **MAX** is already sure of on the path from the root to here. Starts at −∞ and can only grow.
- **β (beta):** the best value (the smallest) that **MIN** is already sure of on this path. Starts at +∞ and can only fall.
- Together they form a **window (α, β)**: only values inside it can still change the decision.
- **Cut** as soon as α ≥ β: the window is empty.

## Where the numbers travel (the hard part)
- α and β go **down**: each child gets a copy of its parent's current α and β.
- Values go **up**: a child returns its value v, as in minimax.
- A **MAX** node updates **α** (α = max(α, v)); a **MIN** node updates **β** (β = min(β, v)).
- A node never sends its own new α or β back up. The parent updates its own bound from the returned value.

## The two kinds of cut
- **At a MIN node (α cut):** MIN has found a value ≤ α. MAX, somewhere above, already has α and will never let the game come here.
- **At a MAX node (β cut):** MAX has found a value ≥ β. MIN, somewhere above, already has β and will never let the game come here.

## The program
```
def value(s, α, β):
    if is_terminal(s): return utility(s)
    if to_move(s) == MAX:
        v = -∞
        for a in actions(s):
            v = max(v, value(result(s, a), α, β)); α = max(α, v)
            if α >= β: break          # β cut
        return v
    v = +∞
    for a in actions(s):
        v = min(v, value(result(s, a), α, β)); β = min(β, v)
        if α >= β: break              # α cut
    return v
```
Start with value(root, −∞, +∞).

## An everyday picture
You compare two restaurants. The first is fine. In the second, the first thing you see is a rat in the kitchen. You do not read the rest of the menu: the second restaurant is already worse than the first, however good the soup is.

## Move ordering decides the savings
- Worst moves first: no cuts, O(b^m), as slow as minimax.
- Random order: about O(b^(3m/4)).
- Best moves first: O(b^(m/2)). In the same time the program searches **twice as deep**.
Real programs try captures first, then the best move of a previous shallower search, then "killer moves" that caused cuts elsewhere.

alpha (α) :: the value MAX can already guarantee on the current path; a lower bound
beta (β) :: the value MIN can already guarantee on the current path; an upper bound
pruning :: skipping children that can not change the value at the root

> Remember: Alpha–beta never changes the root value or the chosen move. It only saves work.

> Mistake: "α and β are computed at the leaves and passed up." Values go up; α and β are passed **down** and updated inside each node.

?? At a MIN node, α = 5 and the first child returns 3. What happens and why? || β becomes 3, so α ≥ β (5 ≥ 3): cut. MAX already has 5 elsewhere, and this MIN node can only be worth 3 or less.

?? At a MAX node, β = 4 and the first child returns 7. What happens? || α becomes 7 ≥ β = 4: cut. This node is worth at least 7, but the MIN node above already has 4 and will never choose it.
""",

"§3.4.2 Inside alpha–beta • What goes down, what comes up": """
This slide shows alpha–beta as the program runs it: the tree, the **call stack** with α, β and v for every open call, and a **number line** with the window (α, β) of the call that is working now.

## The five rules that light up
1. **Call:** a child gets a **copy** of α and β. (Down.)
2. **Leaf:** return the value.
3. **Back** with a value r. MAX: v = max(v, r), α = max(α, v). MIN: v = min(v, r), β = min(β, v).
4. **α ≥ β:** the window is empty, skip the other children (cut).
5. **Finished:** return v to the caller. (Up.) The node's own α and β are thrown away.

## The three-level tree, step by step (leaves 4, 8 · 9, 3 · 2, −2 · 9, −1)
- root (α −∞, β +∞) calls A with (−∞, +∞); A calls C with (−∞, +∞).
- C reads 4: v = 4, α = 4. Reads 8: v = 8, α = 8. C returns **8**.
- A (MIN): v = 8, **β = 8**. Window (−∞, 8).
- A calls D with (−∞, 8). D reads 9: v = 9, α = 9. Now **α 9 ≥ β 8: cut** the leaf 3. D returns 9 (really "≥ 9").
- Why safe? D is a MAX node, so it is worth 9 or more. A is MIN and already has 8 from C: A will never choose D.
- A: v = min(8, 9) = 8. A returns **8**. Root: v = 8, **α = 8**.
- Root calls B with **(8, +∞)**: the root's knowledge travels down. B calls E with (8, +∞).
- E reads 2: v = 2, α = max(8, 2) = 8. Reads −2: v = 2. E returns **2**, not 8: v and α are different numbers.
- B (MIN): v = 2, β = 2. Now **α 8 ≥ β 2: cut** the whole subtree F (leaves 9 and −1). B returns 2 (really "≤ 2").
- Root: v = max(8, 2) = 8 → play **A**. Leaves looked at: **5 of 8**.

## Two lessons hidden in this tree
- **Both kinds of cut:** at D (a MAX node, β cut) and at B (a MIN node, α cut).
- **Bounds come from far away:** the β = 8 that cuts at D comes from A, one level up; the α = 8 that cuts at B comes from the root. This is why α and β must be passed down in every call.

## v is not α
A MAX node returns v (its best child value), **not** α. In E, α = 8 because the root already had 8, but E's own best child is 2, so E returns 2. If E returned 8, B would think it can get 8 from E, which is false.

## How to read the number line
- Blue mark: α. Orange mark: β. Green part: the window: values that can still change the decision.
- When the blue mark passes the orange one, the window turns red: α ≥ β, cut.

window (α, β) :: the range of values that can still change the decision at the root
fail-high / fail-low :: a node whose search was cut; its value is only a bound (≥ or ≤), not exact

> Mistake: Returning α from a MAX node (or β from a MIN node). Return v. α and β are for deciding when to stop, not answers.

> Mistake: Giving the child the parent's **old** α. The child gets the α and β of the parent **at the moment of the call**, after all earlier children have updated them.

?? In the three-level tree, with what α and β is E called, and why? || α = 8, β = +∞. The root has α = 8 from A, B got a copy, and B's β is still +∞ before its first child returns.

?? If the leaves under D were in the order 3, 9, would there be a cut at D? || No. After 3: v = 3, α = 3 < β = 8, continue. After 9: α = 9 ≥ 8, but there is nothing left to skip. The order of moves decides the savings.
""",

"§3.4.2 Alpha–beta • Algorithm and diagram": """
Alpha–beta on the book tree (leaves 3, 12, 8 · 2, 4, 6 · 14, 5, 2), written as an exam answer.

## The algorithm
1. Call value(root, α = −∞, β = +∞).
2. At a terminal state return its utility.
3. At a MAX node: v = −∞; for each child v = max(v, value(child, α, β)), then α = max(α, v); if α ≥ β, stop and skip the other children. Return v.
4. At a MIN node: v = +∞; for each child v = min(v, value(child, α, β)), then β = min(β, v); if α ≥ β, stop. Return v.
5. At the root, play the action with the largest value (the same as minimax).

## Reading the trace
- A (α −∞, β +∞): 3 → β = 3; 12 and 8 change nothing. A = 3. At the root α = 3.
- B (α 3, β +∞): 2 → β = 2. α 3 ≥ β 2 → **cut** 4 and 6. B ≤ 2.
- C (α 3, β +∞): 14 → β = 14; 5 → β = 5; 2 → β = 2. α ≥ β, but there is no child left to skip. C = 2.
- Root: max(3, ≤ 2, 2) = 3, move **A**. 7 of 9 leaves.

## Why B may stop after the 2
MAX already has 3 from A. B is a MIN node, so its value can only be 2 or less, whatever the other leaves are. MAX will never choose B, so the 4 and the 6 can not change the decision.

## A table you can draw in the exam
For each node, write one row when the node is finished:
- node, α and β on entry, the children in the order they were seen, the updates, the value (with ≤ or ≥ if cut), and which children were pruned.

## Exam tips
- Write α and β beside each node when you enter it, and update them as children return.
- Mark pruned leaves or subtrees with a cross or a double line on the edge.
- Write "≤ 2" (or "≥ 9") for a node that was cut: its exact value is unknown, only a bound.
- Always finish with: "Root value 3, move A, the same as minimax; leaves e and f were pruned."
- Count the leaves examined; examiners often ask for it.

## Check your work
- Run minimax on the same tree: the root value must be the same.
- A cut happens only when α ≥ β. If you cut with α < β, you made a mistake.
- If you can not find any cut, check the order: maybe the best moves come last.

> Mistake: Writing "B = 2" for a cut node. Write "B ≤ 2": the 4 and 6 were never examined.

?? After the cut at B, is the value of B exactly 2? || Not necessarily: it is at most 2 (≤ 2). In this tree it is exactly 2, but the algorithm does not know that, because 4 and 6 were not examined.

?? Reorder the leaves under C as 2, 5, 14. How many leaves does alpha–beta examine now? || After 2: β = 2 ≤ α = 3, cut 5 and 14. In total 3 + 1 + 1 = 5 of 9.
""",
}

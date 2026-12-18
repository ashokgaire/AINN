"""Depth reading for Chapter 3, slides on problem solving and uninformed search."""

READING = {
"Problem Solving and Search Algorithms": """
In Chapter 2 the goal-based agent called a ready-made function to find its way. This chapter opens that function. A searching agent tries out sequences of actions **in its head**, using a model, before it moves. Wrong turns in the head cost almost nothing; only the best sequence is carried out.

## Why search is hard
The idea is simple, but the number of possibilities grows exponentially. With 10 actions per state, there are 10 one-step plans, 100 two-step plans, a million six-step plans. Every algorithm in this chapter is an answer to one question: **in which order do I try things**, so that I find a good answer without trying everything?

## The five parts of the chapter
1. **3.1 Problem solving:** how to describe a problem so that a program can solve it (states, actions, transition model, goal test, path cost).
2. **3.2.1 Uninformed search:** BFS, DFS and iterative deepening. They know nothing about where the goal is.
3. **3.2.2 Informed search:** heuristics, greedy best-first and A*. A good guess about the remaining distance saves a lot of work.
4. **3.3 Local search:** hill climbing, simulated annealing, genetic algorithms. Only the final state counts, not the path to it.
5. **3.4 Games:** minimax and alpha–beta pruning, when an opponent works against you.

## The colours used everywhere
In the simulations and labs, **yellow** marks the frontier (states that are known but not yet expanded) and **teal** marks visited states. Watching how the yellow region grows is the fastest way to understand an algorithm.

?? With 3 possible actions in every state, how many different action sequences of length 5 are there? || 3^5 = 243.
""",

"Opening mission • Medicine for the health post": """
A truck must bring medicine from a depot to a health post. Each square costs fuel: road 1, rice field 3, forest 5, steep hill 8. The task: find the route with the **least total fuel**.

## Why the obvious route is not the best
Most people follow the road first. That route costs 29. A better route exists, costing 23, because sometimes crossing one expensive square saves a long detour on cheap ones. Humans judge routes by length and by "it looks like a road"; the real measure is the sum of costs.

## How the computer finds the best route
The computer asks: where can I be with 1 unit of fuel? With 2? With 3? It grows a region of "reachable for at most this much fuel" and always extends the cheapest frontier point first. When the health post enters this region, no cheaper route can exist, because every cheaper possibility has already been examined. This is **lowest-cost-first search** (uniform-cost search), which you will study in section 3.2.2.

## What the mission already shows
- A problem needs a precise **cost** (the performance measure).
- The algorithm must be **systematic**: it should not miss a cheaper route.
- The answer comes with a **guarantee** (optimality), not just a good guess.

?? Why can the search be sure the route of cost 23 is the best one when it reaches the health post? || Because it expands places in order of increasing cost; every place reachable for less than 23 was already examined, and none of them was the health post.
""",

"Chapter route • Eight lecture hours": """
The chapter has eight lecture hours, one of the largest parts of the course. Each hour answers one question.

## The plan
- **Hour 1, problem solving (3.1):** how do I describe a problem so that a program can solve it? (Two jugs and six rules.)
- **Hours 2–3, uninformed search (3.2.1):** in which order do I try things if I know nothing about the goal? (A tree, a campus, the cost of growth.)
- **Hours 4–5, informed search (3.2.2):** what is a good guess worth? (Highways of Nepal, the 8-puzzle, a pond.)
- **Hours 6–7, local search (3.3):** what if only the result counts, not the way to it? (A climber in fog, eight queens, a population of boards.)
- **Hours 7–8, adversarial search (3.4):** what if somebody plays against me? (A game tree, tic-tac-toe, Bagh-Chal.)

## What you should be able to do at the end
- Write a real problem as states, actions, transition model, goal test and costs.
- Trace BFS, DFS, iterative deepening, uniform-cost, greedy and A* by hand, with the frontier after every step.
- Decide whether a heuristic is admissible and explain what happens if it is not.
- Run hill climbing, simulated annealing and a genetic algorithm step by step.
- Compute minimax values and show which branches alpha–beta prunes.

> Remember: Most algorithms in the first five hours are the **same loop**. Learn the loop once, then learn what changes.

?? Which hour addresses problems where the path does not matter, only the final state? || Hours 6–7, local search (3.3).
""",

"§3.1.1 Problem-solving agents": """
A **problem-solving agent** is a goal-based agent that looks for a **sequence of actions** that reaches its goal. A reflex agent asks "what do I do now?"; a problem-solving agent asks "what will happen if I do this, then this, then this?"

## What it needs: a model
To imagine the result of an action without doing it, the agent needs a **model** of the world: for each state and action, what state follows. If the model is wrong, the plan is wrong, however good the search.

## What it gains: cheap mistakes
A wrong turn in the head takes a microsecond; on the road it takes an hour and fuel. Search explores many bad options cheaply and carries out only the good one.

## When it works best
Classical search assumes a world that is:
- **known:** the agent knows the results of actions;
- **fully observable:** it knows its current state;
- **deterministic:** each action has exactly one result;
- **static:** nothing changes while it plans and acts.
Under these conditions the plan stays correct while it is executed, so the agent can follow it step by step. When they do not hold, the agent must sense again during execution and replan (or use methods from later chapters).

## Abstraction
The agent's model leaves out details that do not matter. A route planner does not model the colour of the truck or the songs on the radio. Choosing the right level of detail is part of the problem-solving skill: too much detail makes search impossible; too little makes the plan useless.

?? Which property of the world must hold so that a plan made at 8:00 is still correct at 8:10? || The world must be static (nothing changes on its own) and deterministic (actions do what the model predicts).
""",

"§3.1.2 The problem-solving process • Four phases": """
Every problem in this chapter goes through four phases. The second phase needs a person, and it decides whether the others can succeed.

## The four phases
1. **Formulate the goal:** what do I want? (The medicine must be at the health post.) The goal tells us which states are good enough.
2. **Formulate the problem:** which states and actions do I look at? (Squares and four directions.) This is where abstraction happens.
3. **Search:** try sequences of actions in the model until one reaches the goal.
4. **Execute:** carry out the solution, one action after the other.

## The agent program
```
state = update(state, percept)
if plan is empty:
    goal = formulate_goal(state)
    problem = formulate_problem(state, goal)
    plan = search(problem)
return plan.pop_first()
```
The agent does not search again at every step. It searches once, stores the plan, and takes out one action at a time.

## Open loop and closed loop
This program does not check whether the world still matches its model. That is an **open-loop** system: it acts with closed eyes. In a static, deterministic world that is fine. If the bridge is gone on Tuesday, an open-loop agent drives into the river. A **closed-loop** agent compares each new percept with what it expected and replans when they differ, like a navigation app saying "rerouting".

> Mistake: Thinking the search phase is the hard part. In practice, a bad formulation in phase 2 cannot be repaired by any algorithm.

?? In which phase do we decide that the truck cannot stop in the middle of a square? || Phase 2, problem formulation; it is a simplification we choose, not a fact of the world.
""",

"§3.1.3 Production systems • Memory, rules, control": """
A **production system** is the classic way to write a problem solver. It keeps three things apart: what is true now, what can be done, and who decides.

## The three parts
1. **Working memory:** the current state, e.g. (a, b) = (5, 0): five litres in the big jug, none in the small one.
2. **Rule base:** productions of the form IF condition THEN action. A rule matches if its condition is true in the working memory.
3. **Control strategy:** often several rules match. The strategy chooses one. This choice is where search enters.

## The recognise–act cycle
1. **Match:** find all rules whose conditions are true. Together they form the **conflict set**.
2. **Choose (conflict resolution):** the control strategy picks one rule.
3. **Fire:** the rule's action changes the working memory, producing a new state.
Then repeat until the goal is reached or no rule matches.

## What makes a good control strategy
- **It causes motion:** it does not keep firing rules that lead back to an earlier state.
- **It is systematic:** it does not forget a possibility; every option is eventually tried.
BFS and DFS are systematic control strategies; "always fire the first rule that matches" is not, because it can loop.

## Why production systems matter
The same structure appears in expert systems (Chapter 5): a fact base, a rule base, and an inference engine with a conflict-resolution strategy. Separating knowledge (rules) from control makes both easier to change.

working memory :: the current state of the problem
rule base :: IF condition THEN action productions
conflict set :: all rules that match the current state
control strategy :: decides which matching rule fires

?? The strategy "always fire the first matching rule" loops in the jug problem. Which property of a good control strategy does it violate? || It does not cause motion: it returns to states it has already visited (and it is not systematic, so it can miss the solution).
""",

"§3.1.3 Simulation 1 • Two jugs, six rules": """
A 5-litre jug and a 3-litre jug, no markings, unlimited water. Goal: exactly 4 litres in the big jug.

## The formulation
- **State:** (a, b), litres in the big and small jug. a ∈ 0..5, b ∈ 0..3, so 6 × 4 = 24 states.
- **Initial state:** (0, 0).
- **Goal test:** a = 4.
- **Six rules:** fill big, fill small, empty big, empty small, pour big → small (until small is full or big is empty), pour small → big.

## Being the control strategy yourself
First you choose the rules. You will notice that many choices lead back to states you have seen. A human remembers; a naive program does not.

## Strategies to compare
- **First match:** always fire the first rule that fits. It fills the big jug, fills the small one, empties the big one... and returns to an earlier state, looping forever.
- **BFS or DFS with memory of visited states:** systematic, so the goal is found. BFS finds the solution with the fewest rule firings.

## One shortest solution (6 steps)
(0,0) → fill big (5,0) → pour into small (2,3) → empty small (2,0) → pour into small (0,2) → fill big (5,2) → pour into small until full (4,3). Now a = 4.

?? From (5,2), how much water moves when you pour the big jug into the small jug, and what is the new state? || The small jug can take 1 more litre, so 1 litre moves: (4, 3).
""",

"§3.1.4 Well-defined and ill-defined problems": """
A program can only search if someone can say exactly when the job is done. Many important problems do not start that way.

## Well-defined problems
- **Start:** known exactly.
- **Actions:** a clear list, with clear results.
- **Goal:** a test that says yes or no.
- **Solution:** can be checked and compared; two people who check it agree.
Examples: the 8-puzzle, shortest route, Sudoku, eight queens.

## Ill-defined problems
At least one part is missing or disputed: the start is partly unknown, the actions are open-ended, or people disagree about whether the goal is reached. Solutions are better or worse, never simply right. Examples: design a pleasant city centre, write a good essay, improve traffic.

## Turning an ill-defined problem into a search problem
"Make our canteen better" cannot be searched. Make it well-defined in four steps:
1. **Choose** one aspect: the waiting time at lunch.
2. **Measure** it: nobody waits longer than 8 minutes.
3. **Limit** what may change: the break times of 14 classes.
4. **Result:** a search problem: give each class a break time so that the maximum waiting time is at most 8 minutes.

## Be honest about what was lost
The well-defined version solves _a_ problem, not _the_ problem. Food quality, price and seats were dropped. Every formulation is a choice, and the choice should be stated.

?? Turn "reduce exam stress" into a well-defined search problem. || For example: choose the exam timetable; measure that no student has two exams on one day; limit changes to the dates of 12 exams within two weeks; search for an assignment of dates that satisfies the test.
""",

"§3.1.5 Problem formulation • Five parts": """
A well-defined search problem has **five parts**. If you can fill in this table, you can apply every algorithm of this chapter without changing the algorithm.

## The five parts
1. **States and the initial state.** What describes a situation, and where do we start?
2. **Actions(s).** Which actions are possible in state s?
3. **Transition model Result(s, a).** Which state follows action a in state s?
4. **Goal test.** Is this state a goal?
5. **Path cost g.** What does a sequence of actions cost? Usually the sum of step costs c(s, a, s′).

## Three examples
- **Relief truck:** state = the truck's square; initial = depot; actions = N, E, S, W if possible; result = the next square; goal = at the health post?; cost = fuel of the squares entered.
- **Two jugs:** state = (a, b); initial = (0, 0); actions = the matching rules; result = the new amounts; goal = a = 4?; cost = 1 per rule.
- **8-puzzle:** state = positions of 8 tiles and the gap; actions = slide one of 2–4 tiles into the gap; result = tile and gap swap; goal = tiles 1–8 in order; cost = 1 per move.

## The state space
All states reachable from the initial state, with actions as arrows between them, form a **graph**: the state space. A **solution** is a path from the initial state to a goal state. An **optimal** solution has the lowest path cost of all solutions.

## Abstraction and size
The truck's colour, driver and radio are left out because they do not change the solution. Good abstraction keeps the state space small: two jugs have 24 states; the 8-puzzle has 9!/2 = 181,440 reachable states; a 15-puzzle about 10^13.

?? Formulate the 8-queens problem (place 8 queens so none attack each other) with the five parts. || States: boards with 0–8 queens; initial: empty board; actions: add a queen to the leftmost empty column in a square not attacked; result: board with that queen added; goal: 8 queens, none attacked; cost: not important (1 per queen).
""",

"§3.1.5 State, action, transition • One step up close": """
Three words carry every search problem: a **state**, the **actions** possible in it, and the **transition model** that says where each action leads.

## State s: a snapshot
A state contains everything the search must know about one moment, and nothing more. For the 8-puzzle: where the 8 tiles and the gap are. Not the board's colour, not who is playing.

## Actions(s): what is possible here
The list of actions depends on the state. In the 8-puzzle it is easiest to think of the _gap_ moving:
- gap in the centre: 4 actions (up, down, left, right);
- gap on an edge: 3 actions;
- gap in a corner: 2 actions.
The average number of actions per state is the **branching factor b**, which decides how fast search grows.

## Result(s, a): where it leads
The transition model returns the state after action a. The agent uses it to try actions in its head without touching the real board. Each arrow s —a→ s′ is one **transition**.

## From one step to a graph
Apply Result to the new states again and again, and the arrows grow into the **state space** graph. Search algorithms never build the whole graph in advance; they generate it piece by piece, only where they look.

?? In the 8-puzzle, the gap is in the top-left corner. How many actions are possible, and which? || Two: the gap moves right or down (equivalently, the tile to the right or below slides into the gap).
""",

"§3.1.5 The state space • Vacuum world as a graph": """
The vacuum world is small enough to draw completely: two rooms, one robot, dirt or no dirt in each room. 2 × 2 × 2 = **8 states**.

## The formulation
- **States:** robot's room × dirt in left room × dirt in right room.
- **Initial state:** any; here the robot is in the left room and both rooms are dirty.
- **Actions:** Left, Right, Suck.
- **Transition model:** Left and Right move the robot between rooms and keep the dirt as it is; Suck removes the dirt in the robot's room. Suck in a clean room, Left in the left room and Right in the right room change nothing (self-loops, usually not drawn).
- **Goal test:** both rooms clean.
- **Path cost:** 1 per action.

## A solution
From (left, dirty, dirty): Suck → Right → Suck. Path cost 3. It is optimal: each dirty room needs one Suck, and the robot must move once.

## How to draw it in an exam
1. Draw 8 boxes in two rows (robot left / robot right) and four columns (both dirty, only left dirty, only right dirty, both clean).
2. Add L and R arrows between the rows (vertical pairs).
3. Add S arrows inside each row where they remove dirt.
4. Mark the initial state and the two goal states (both clean, robot in either room).

?? How many goal states does the vacuum world have, and why? || Two: both rooms clean with the robot in the left room, and both rooms clean with the robot in the right room.
""",

"Checkpoint 3.1 • Describe the problem": """
Five questions on problem formulation. Decide alone first, then discuss with your neighbour, giving reasons, not just letters.

## Revision summary
- A problem-solving agent needs a model, and works best in a known, observable, deterministic, static world.
- Four phases: goal formulation, problem formulation, search, execution. Open loop ignores percepts while executing; closed loop checks them.
- Production system: working memory, rule base, control strategy; match → choose → fire.
- Well-defined problems have an exact start, actions, goal test and comparable solutions.
- Five parts: states and initial state, Actions(s), Result(s, a), goal test, path cost.

## Counting states
Multiply the possibilities of each independent part. Vacuum: 2 robot positions × 2 × 2 dirt values = 8. Two jugs: 6 × 4 = 24. A robot on a 5 × 5 grid with a parcel that is either carried or at one of 3 locations: 25 × 4 = 100.

?? A robot can be in 4 rooms; each of 3 lamps is on or off. How many states? || 4 × 2 × 2 × 2 = 32.
""",

"§3.2 Search algorithms • One loop, many orders": """
All search algorithms of the next hours are the **same loop**. They differ in one line only: **which node leaves the frontier next?**

## The general loop
```
frontier = [start]
while frontier:
    node = take one out of the frontier
    if node is a goal: return the path to node
    for child in expand(node):
        if child is new: add child to the frontier
return "no solution"
```
BFS takes the oldest node, DFS the newest, uniform-cost the cheapest so far, greedy the one that looks closest to the goal, A* the one with the lowest estimated total.

## Words you need
node :: a state together with the path that led to it (the same state can appear in several nodes)
expand :: apply all actions to a node and create its children
frontier :: nodes that have been generated but not yet expanded (also called the open list)
explored set :: states already reached or expanded; without it, search can run in circles on a graph

## Tree search and graph search
If we never remember visited states, the search treats the graph as a tree and may revisit states endlessly (A → B → A → B ...). **Graph search** keeps a set of reached states and skips children it has seen. It costs memory but avoids loops and repeated work.

## Four questions for every algorithm
1. **Complete?** Does it always find a solution if one exists?
2. **Optimal?** Is the solution it finds the cheapest?
3. **Time complexity:** how many nodes does it generate?
4. **Space complexity:** how many nodes must it store at once?
They are expressed with **b** (branching factor), **d** (depth of the shallowest goal) and **m** (maximum depth of the space).

?? What is the difference between a state and a node? || A state is a situation in the world; a node is a data structure containing a state plus its parent, the action, the path cost and depth. Two different paths to the same state give two nodes.
""",

"§3.2.1 Simulation 2 • Three orders on one tree": """
A tree of 15 nodes (A to O) with one goal. Choose an algorithm and predict which node is visited next. The frontier panel shows exactly what is in memory.

## What to observe
- **BFS (queue, oldest first):** level by level. With goal L it visits L as the 12th node; up to 8 nodes wait in the frontier at once.
- **DFS (stack, newest first):** down the left side to the bottom, then back. It needs 11 visits for L, and at most 4 nodes wait.
- **Iterative deepening:** repeats depth-limited DFS with limits 0, 1, 2, 3. It revisits the top levels, but stores as little as DFS.

## Change the goal
Click another node to make it the goal. A goal on the left side favours DFS; a shallow goal on the right side favours BFS. Neither is always faster. What _is_ constant: BFS always uses more memory on a wide tree, and BFS always finds the shallowest goal.

> Try: For each algorithm, write the frontier after each step on paper before you click Next. This is exactly the exam skill.

?? Why does BFS need so much more frontier memory than DFS on this tree? || BFS keeps a whole level (and part of the next) in its queue, which grows like b^d; DFS keeps only the current path and the siblings beside it, about b·m nodes.
""",

"§3.2.1.1 Breadth-first search": """
**Breadth-first search (BFS)** visits all nodes at depth 1, then all at depth 2, and so on. The frontier is a **FIFO queue**: the node that waited longest leaves first.

## The code
```
frontier = deque([start]); before = {start: None}
while frontier:
    here = frontier.popleft()          # oldest
    if here == goal: break
    for there in neighbours(here):
        if there not in before:
            before[there] = here
            frontier.append(there)
```
`before` stores each node's parent, so the path can be rebuilt by walking back from the goal.

## Properties
- **Complete:** yes, if the branching factor b is finite. The wave eventually reaches any goal.
- **Optimal:** yes, **if all steps cost the same.** The first path found has the fewest steps, because all shorter paths were finished before. Fewest steps is not least cost when costs differ.
- **Time:** O(b^d). **Space:** O(b^d), because the frontier holds a whole level.

## Memory is the real problem
With b = 10, 1 million nodes per second and 1 kB per node:
- depth 4: 11,111 nodes, 11 ms, 11 MB;
- depth 6: about 1.1 million, 1.1 s, 1.1 GB;
- depth 8: about 10^8, 2 minutes, 111 GB;
- depth 10: about 10^10, 3 hours, 11 TB.
Time grows painfully, but memory runs out first.

## A small optimisation
Graph search can test for the goal when a node is **generated** instead of when it is expanded. For BFS with equal costs this is still optimal and saves a level of work. In the traces of this course we test when a node leaves the queue, which is the general rule that also works for UCS and A*.

?? Why is BFS optimal for equal step costs but not for different costs? || With equal costs, fewest steps means least cost. With different costs, a path with more but cheaper steps can cost less, and BFS ignores costs.
""",

"§3.2.1.1 BFS • Algorithm and diagram": """
This slide gives BFS as numbered steps, the form expected in an exam, with a trace on a small tree.

## The algorithm
1. Put the start node in a queue (FIFO). Mark it as reached.
2. If the queue is empty, return failure.
3. Remove the node at the front (the oldest).
4. If it is the goal, return the path to it and stop.
5. Otherwise expand it: mark every child that is not yet reached and add it at the back of the queue.
6. Go to step 2.

## Reading the trace
Write one row per visit: the visited node, then the queue after it (front … back). In the example, after visiting B the queue is C D E G. G is in the queue, but BFS does **not** stop yet: it stops only when G leaves the queue (step 7). Nodes H and I were generated but never visited.

## How to get full marks on a BFS trace
- Add children in the stated order (usually left to right or alphabetical).
- Do not add a child that has already been reached.
- Write the queue after **every** visit.
- Rebuild the path from the parent links: G's parent is B, B's parent is S → S, B, G.

> Mistake: Stopping when the goal is added to the queue. In this course's version of the algorithm, the goal test is applied when a node is removed.

?? In the trace, why is H never visited? || BFS reaches G (depth 2) before any depth-3 node; H is at depth 3, so the search stops first.
""",

"Classwork • Breadth-first search": """
Run BFS by hand from A to goal K on the given tree. This reading explains the method; try the classwork on paper before you check the solution with your lecturer or the step-by-step walkthrough.

## Set up your table
Draw three columns: Step, Visit, Queue after it (front … back). Start with the queue containing A.

## Rules to follow exactly
1. Take the **front** node out. Write it in the Visit column.
2. If it is K, stop.
3. Add its children at the **back**, left to right, skipping any already reached.
4. Write the whole queue.

## Things to check when you finish
- The order of visits should go level by level: all depth-1 nodes before any depth-2 node.
- The goal is found only when it **leaves** the queue, which may be several steps after it entered.
- Count how many nodes are still waiting in the queue at that moment; they were generated but not needed.
- The path comes from parent links, not from the order of visits.

> Try: Before you start, predict on which step K will be visited, using only its depth and the number of nodes above it.

?? A node is at depth 3 in a tree where every node has 2 children. At most how many nodes can BFS visit before it? || All nodes at depths 0–2 (1 + 2 + 4 = 7) plus the depth-3 nodes to its left: at most 7 + 7 = 14.
""",

"§3.2.1.2 Depth-first search": """
**Depth-first search (DFS)** follows one path to its end, then goes back to the last choice and tries the next branch. The frontier is a **LIFO stack**: the newest node leaves first.

## The code
The program is the same as BFS with one word changed: `frontier.pop()` (newest) instead of `popleft()` (oldest).

## Properties
- **Complete:** only in a finite state space, and only if it avoids revisiting states. In an infinite space, or with loops and no explored set, it can run forever.
- **Optimal:** no. It returns the first path it finds, which may be long.
- **Time:** O(b^m), where m is the maximum depth. Bad if m is much larger than d.
- **Space:** O(b·m) on a tree: only the current path plus the unexpanded siblings along it.

## Strength: memory
With b = 10 and m = 12, DFS on a tree stores about 121 nodes. BFS with a goal at depth 6 would store a million.

## Weakness: one wrong turn
If the first branch is endless (or very deep), DFS never comes back, even when the goal is right next to the start.

## Careful with the space claim
The small memory holds for **tree search**. If DFS keeps a set of all visited states (graph search, to avoid loops), that set can grow as large as the state space, and the memory advantage is gone. A common compromise is to check only the states on the current path.

?? DFS and BFS search the same tree; DFS finds the goal first. Does that mean DFS is the better algorithm? || No. It depends on where the goal is. DFS was lucky because the goal was on an early branch; in general DFS is not optimal and can be much slower.
""",

"§3.2.1.2 DFS • Algorithm and diagram": """
DFS as numbered steps, with a trace on the same tree used for BFS.

## The algorithm
1. Push the start node on a stack (LIFO).
2. If the stack is empty, return failure.
3. Pop the node on top (the newest).
4. If it is the goal, return the path to it and stop.
5. Otherwise push its children that are not yet reached. **Push the right child first**, so that the left child ends up on top and is explored first.
6. Go to step 2.

## Reading the trace
Write the stack **top first** after every visit. In the example: S is popped, B then A are pushed (A on top). A is popped, D then C pushed. C is popped, I then H pushed. The stack is now H I D B. H, I and D are leaves and are popped one by one. Then B, then E and G. 9 visits in total, against 7 for BFS, and the stack never held more than 4 nodes.

## The result
The path is again S → B → G, but only because there is just one path to G in this tree. In a graph with several paths, DFS may return a longer one.

> Mistake: Pushing children left first. Then the rightmost child is on top and DFS explores the tree from the right, giving a different order from the expected answer.

?? Why does the DFS stack stay small even though it visits more nodes than BFS here? || It stores only the current path's unexplored siblings, not whole levels; when a branch is finished its nodes are removed.
""",

"Classwork • Depth-first search": """
Run DFS by hand from A to goal K on the same tree as the BFS classwork, then compare the two results.

## Set up your table
Three columns: Step, Visit, Stack after it (**top first**). Start with A on the stack.

## Rules
1. Pop the top node; write it in the Visit column.
2. If it is K, stop.
3. Push its children that are not yet reached, **right child first**, so the left child is on top.
4. Write the whole stack, top first.

## Comparing with BFS
When you finish, compare:
- the number of visits;
- the largest frontier size (stack vs queue);
- the path found.
Then ask yourself whether DFS would still be faster if the goal were in the rightmost part of the tree. Try it mentally: DFS would explore almost the whole left side first.

> Remember: "Faster on this tree" is not "faster in general". The comparison table on a later slide gives the general answer in terms of b, d and m.

?? On a tree, DFS found the goal in fewer visits than BFS. Name a goal position for which DFS would be much slower. || A shallow goal in the rightmost branch: DFS explores every deep left branch first, while BFS reaches it after one or two levels.
""",

"§3.2.1.3 Iterative deepening": """
**Iterative deepening search (IDS)** does not guess a depth limit. It runs depth-limited DFS with limit 0, then 1, then 2, and so on, until it finds the goal.

## The idea
```
for limit in 0, 1, 2, 3, ...:
    answer = depth_limited(start, limit)
    if answer is found: return answer
```
Each round forgets everything from the previous round and starts again from the root.

## Properties
- **Complete:** yes, like BFS (for finite b).
- **Optimal:** yes if all steps cost the same, like BFS: it finds the shallowest goal.
- **Time:** O(b^d), like BFS.
- **Space:** O(b·d), like DFS.
It combines the best of both.

## "But it repeats everything!"
Yes, and it hardly matters. With b = 10 and the goal at depth 5:
- nodes per level: 1, 10, 100, 1,000, 10,000, 100,000 (sum 111,111 for BFS);
- IDS visits level k in every round with limit ≥ k, so level 0 six times, level 1 five times, ..., level 5 once;
- work: 6 + 50 + 400 + 3,000 + 20,000 + 100,000 = 123,456.
Only about 11% more work than BFS, while memory falls from 111,111 nodes to about 51.

The reason: in a tree, almost all nodes are on the last level, and the last level is visited only once.

## When to use it
IDS is the preferred uninformed method when the state space is large and the depth of the solution is unknown.

?? With b = 2 and the goal at depth 3, how many node visits does IDS make in total (worst case, full levels)? || Levels have 1, 2, 4, 8 nodes. Rounds: limit 0: 1; limit 1: 3; limit 2: 7; limit 3: 15. Total 26 (BFS: 15).
""",

"§3.2.1.3 Depth-limited and iterative deepening • Algorithm and diagram": """
Iterative deepening is built from two parts: **depth-limited search (DLS)**, a DFS that may not go below a limit, and a loop that runs DLS with limit 0, 1, 2, …

## Depth-limited search
```
def dls(node, limit):
    if is_goal(node): return [node]
    if limit == 0: return CUTOFF
    cut = False
    for child in expand(node):
        r = dls(child, limit - 1)
        if r is CUTOFF: cut = True
        elif r is not FAILURE: return [node] + r
    return CUTOFF if cut else FAILURE
```
Every recursive call gives the child one level less. At limit 0 it does not look at children.

## Cutoff versus failure
This distinction is important:
- **CUTOFF:** the search stopped because of the limit; a goal might exist deeper. Try a larger limit.
- **FAILURE:** the whole subtree was searched without hitting the limit, and there is no goal. A larger limit will not help.

## Iterative deepening
1. Set limit = 0.
2. Run DLS from the start.
3. If it returns a path, return it.
4. If it returns failure, return failure.
5. If it returns cutoff, increase the limit and go to step 2.

## Reading the trace
In the example: limit 0 visits only S (cutoff); limit 1 visits S, A, B (cutoff, because there were children below the line); limit 2 reaches G after 7 visits. Write each round as one row: the limit, the visits in order, and the result.

?? Why must DLS distinguish cutoff from failure? || So that iterative deepening knows whether to try a larger limit (cutoff) or to stop because no solution exists (failure); otherwise it would loop forever on unsolvable problems.
""",

"Classwork • Iterative deepening": """
Run iterative deepening from A to goal K on the same tree as before. For each limit, write the visits in order and the result: cutoff or found.

## How to do it without mistakes
- **Restart from A in every round.** This is the step most students forget. Each round is a fresh depth-limited DFS.
- Within a round, use the DFS order (left child first).
- Do not expand nodes at the limit depth: visit them, test them, and go back.
- A round with nodes cut off at the limit ends with **cutoff**.

## Your table
Columns: Limit, Visits in this round, Result. One row per limit: 0, 1, 2, …

## Afterwards
- Add up the visits of all rounds and compare with your BFS and DFS totals.
- Find the node visited most often. Hint: the root is visited once in every round.

?? In round with limit 2, which depths are visited, and which are only tested but not expanded? || Depths 0, 1 and 2 are visited; nodes at depth 2 are tested for the goal but not expanded.
""",

"§3.2.1 Simulation 3 • BFS, DFS and iterative deepening on the campus": """
A campus map is not a tree: there are many paths to the same square, so the robot keeps a record of squares it already knows (graph search).

## The three algorithms on a map
- **BFS:** a queue. Spreads like a wave: all squares 1 step away, then 2, then 3. Finds the **shortest** path. Memory: the whole wave, large.
- **DFS:** a stack. Goes down one corridor as far as possible, then back. Finds _any_ path, often long. Memory: small.
- **IDS:** DFS with a limit, in a loop. Within one round it is DFS; over rounds it finds the goal level by level like BFS. Shortest path, small memory; the price is revisiting near squares in every round.

## The "Long wall" map
- BFS finds a path of 17 steps after visiting 94 squares.
- DFS visits 63 squares, but its path has 59 steps: a snake across the map.
- IDS finds a 17-step path like BFS, with DFS-sized memory, but visits squares many times.

## All three are uninformed
They use only the map and the goal test. None of them knows in which direction the goal lies. That is what informed search (A*) adds next.

?? On the campus, DFS visited fewer squares than BFS. Why is its result still worse? || Its path is much longer (59 vs 17 steps). DFS returns the first path it finds, not the shortest.
""",

"§3.2.1 Simulation 4a • What is in memory, step by step": """
Time is the number of visits. **Memory** is how many nodes the search must hold **at the same moment**. This simulation shows the memory as a row of boxes, one box for each of the 40 nodes of a tree with 3 children per node and depth 3.

## One rule for all three searches
A node stays in memory while
1. it **waits** in the frontier (yellow), or
2. something **below it is still waiting** (dark teal), because the search needs it to give back the way to the goal.

Every other node is **thrown away** (dashed circle). It was visited, and nothing depends on it any more.

## What you see
- **Breadth-first:** after the second level is expanded, all 27 leaves wait in the queue, and their 13 ancestors are still needed. Memory: **40 of 40 boxes**, the whole tree. In general about b^d.
- **Depth-first:** it holds one path (A and three nodes below it) and the brothers that wait beside that path. Memory never goes above **10 boxes**. When a leaf is visited it is thrown away at once; when the last child of a node is done, the node goes too. In general about b · m.
- **Iterative deepening:** inside each round it is a depth-first search with a limit, so it also needs at most **10 boxes** (b · d). Between rounds everything is forgotten. The price is time: **58 visits** instead of 40.

> Mistake: “DFS uses little memory because it visits few nodes.” Here DFS visits all 40 nodes, exactly as many as BFS. It uses little memory because it **throws nodes away early**.

## Reading the chart
The chart draws the number of boxes in use after every visit. Run each search to the end and its line stays. BFS climbs to the top and comes down only at the end; DFS and IDS stay flat and low. That flat line is the whole reason iterative deepening exists.

term :: meaning
frontier :: nodes that are made but not yet visited (waiting)
kept node :: a visited node that is still needed for the way back
peak memory :: the largest number of nodes held at one moment

?? A tree has b = 10 and depth 3, and the goal is the last leaf. How many nodes does BFS hold at its peak, and about how many does DFS hold? || BFS: 1 + 10 + 100 + 1000 = 1111 (the whole tree). DFS: a path of 4 plus 9 waiting brothers on each of 3 levels, about 31 = b · m + 1.
""",

"§3.2.1 Simulation 4b • How fast it grows": """
This simulation does not search; it calculates. Change the branching factor b, the depth of the goal d and the maximum depth m, and compare the work and memory of BFS, DFS and IDS.

## What the numbers show
- **BFS** keeps a whole level in the frontier: memory ~ b^d. Each step deeper multiplies memory by b.
- **DFS** keeps one path and its siblings: memory ~ b·m. It grows linearly. But its time ~ b^m can be enormous if m ≫ d.
- **IDS** keeps memory ~ b·d like DFS, and time ~ b^d like BFS (with a small overhead).

## The logarithmic scale
The cards use a logarithmic scale: each line is a factor of 10. A straight line on this scale means exponential growth. Notice how small changes in b or d move the numbers by orders of magnitude.

## Lessons
- Exponential growth makes uninformed search impractical beyond small depths.
- Memory, not time, is usually the first limit for BFS.
- The way to beat exponential growth is not a faster computer but **knowledge**: a heuristic that points the search towards the goal (section 3.2.2).

?? If b doubles from 5 to 10 with d = 6, by what factor does BFS memory grow? || (10/5)^6 = 2^6 = 64 times.
""",

"§3.2.1 Uninformed search • Comparison": """
Uninformed (blind) searches know the goal only when they stand on it. This table summarises them.

## The comparison
- **BFS:** next node is the oldest; complete yes; optimal if step costs are equal; time O(b^d); space O(b^d).
- **DFS:** newest; complete no (yes in a finite space if known states are not revisited); optimal no; time O(b^m); space O(b·m).
- **Depth-limited (limit ℓ):** newest, above ℓ; complete only if ℓ ≥ d; optimal no; time O(b^ℓ); space O(b·ℓ).
- **Iterative deepening:** newest, ℓ grows; complete yes; optimal if step costs are equal; time O(b^d); space O(b·d).
- **Lowest cost (uniform-cost):** lowest path cost g; complete if every step costs at least some ε > 0; optimal yes; time and space depend on the costs, roughly O(b^(1 + C*/ε)) where C* is the optimal cost.

## How to choose
- **BFS:** the goal is near, memory is enough, and you need the fewest steps.
- **DFS:** many solutions, all deep, any one will do; memory is tight.
- **IDS:** large space, unknown depth, need the shortest path: the default uninformed choice.
- **Uniform-cost:** step costs differ and you need the cheapest path.

## Learn the reasons, not the table
- BFS and IDS are complete because they finish a level before the next.
- They are optimal only for equal costs because they count steps, not cost.
- DFS is cheap in memory because it forgets finished branches.

?? Steps have different costs and you need the cheapest path. Which uninformed search do you choose? || Uniform-cost search (lowest cost first).
""",

"Checkpoint 3.2 • Uninformed search": """
Six questions on BFS, DFS and iterative deepening. Use paper for the first two: most exam mistakes come from a frontier kept in the head.

## Revision summary
- One loop; the frontier decides the order. Queue → BFS. Stack → DFS. Stack with a growing limit → IDS.
- Goal test when the node is **removed** from the frontier.
- Do not add children that were already reached (graph search).
- BFS: complete, optimal for equal costs, memory O(b^d).
- DFS: not optimal, can fail in infinite spaces, memory O(b·m).
- IDS: complete, optimal for equal costs, memory O(b·d), about 11% overhead for b = 10.

## Does the order of children matter?
The order changes the sequence of visits and, for DFS, which solution is found first. It does not change the properties (completeness, optimality, complexity). In the exam, use the order given in the question.

> Try: After this checkpoint you can do Lab 1, where you write the queue and the stack yourself.

?? A student's BFS trace finds a deeper goal before a shallower one. What mistake did they probably make? || They used the frontier as a stack (taking the newest node) instead of a queue, so the search was actually DFS.
""",
}

"""Chapter 3, Lab 2: Find the cheapest way with A* (75 minutes)."""
from .ch3_lab1 import MAPS as CAMPUSES
from .parts import HOW, art, checkpoint, code, fold, md, part, report, setup, submit

NAME = "Lab_02_Find_the_Cheapest_Way_with_A_Star"
TASKS = {
    "# TODO Task 1": ('''
# TODO Task 1: replace the three dots ... Then run this cell.

class PricedProblem(CampusProblem):                  # given: everything from Lab 1, and one new method
    """The campus, and now every square has a price."""

    def price(self, here, there):
        # TODO line 1: the price of a step from here to there. Use 5 if there in self.campus.hazards else 1
        return ...


check_price(PricedProblem)                           # given: shows Done, or the line to look at
''', ["5 if there in self.campus.hazards else 1"]),
    "# TODO Task 2": ('''
# TODO Task 2: replace the three dots ... Then run this cell.

class GuidedProblem(PricedProblem):                  # given: everything from Task 1, and one new method
    """The campus with prices, and the robot can guess how far the goal is."""

    def estimate(self, square):
        x, y = square                                # given
        goal_x, goal_y = self.goal                   # given
        # TODO line 2: add both differences, without a minus sign. Use abs(x - goal_x) + abs(y - goal_y)
        return ...


check_estimate(GuidedProblem)                        # given: shows Done, or the line to look at
''', ["abs(x - goal_x) + abs(y - goal_y)"]),
    "# TODO Task 3": ('''
# TODO Task 3: replace the three dots ... Then run this cell.

def best_first(problem, priority):
    """Always visit the square with the smallest number. The rule priority(g, h) makes this number."""
    frontier = [(0, problem.start)]                  # given: pairs of (number, square)
    before = {problem.start: None}                   # given: as in Lab 1
    cost = {problem.start: 0}                        # given: g, the lowest price from the start to every known square
    visited = []

    while frontier:
        number, here = heappop(frontier)             # given: takes out the pair with the smallest number
        if here in visited:                          # given: an old pair of a square that is finished
            continue
        visited.append(here)
        if here == problem.goal:
            break
        for there in problem.neighbours(here):
            # TODO line 3: the price of the whole way to there. Use cost[here] + problem.price(here, there)
            g = ...
            # TODO line 4: go on if the square is new OR the new way is cheaper. Use there not in cost or g < cost[there]
            if ...:
                cost[there] = g                      # given
                before[there] = here                 # given
                h = problem.estimate(there)          # given: your method from Task 2
                heappush(frontier, (priority(g, h), there))
    return route(before, problem.goal), visited


check_best(best_first)                               # given: shows Done, or the line to look at
''', ["cost[here] + problem.price(here, there)", "there not in cost or g < cost[there]"]),
    "# TODO Task 4": ('''
# TODO Task 4: replace the three dots ... Then run this cell.
# g is the price from the start to this square. h is the estimate from this square to the goal.

def lowest_cost(g, h):
    # TODO line 5: this search looks only back
    return ...


def greedy(g, h):
    # TODO line 6: this search looks only ahead
    return ...


def a_star(g, h):
    # TODO line 7: this search looks back and ahead
    return ...


check_priorities(lowest_cost, greedy, a_star)        # given: shows Done, or the line to look at
''', ["g", "h", "g + h"]),
    "# TODO Task 5": ('''
# TODO Task 5: replace the three dots ... Then run this cell.

class CityProblem:
    """A trip through the city. A state is the name of a place."""

    def __init__(self, start, goal, roads=ROADS):
        self.start, self.goal = start, goal
        self.roads = roads | {(b, a): km for (a, b), km in roads.items()}     # given: both directions

    def neighbours(self, place):
        return [b for a, b in self.roads if a == place]

    def price(self, here, there):
        return self.roads[here, there]

    def estimate(self, place):
        # TODO line 8: the straight line from this place to the goal. Use math.dist(PLACES[place], PLACES[self.goal])
        return ...


check_city(CityProblem)                              # given: shows Done, or the line to look at
''', ["math.dist(PLACES[place], PLACES[self.goal])"]),
}

MAPS = {
    "river": "..............\n..............\n......##......\n......~#......\n..S...~#....G.\n......~~......\n......##......\n..............\n..............",
    "free": CAMPUSES["free"],
    "hazard": "..........\n..........\n...####...\nS...~~...G\n...####...\n..........\n..........",
    "trap": CAMPUSES["trap"],
    "open": "S.........\n..........\n....#.....\n....#.....\n....#..~..\n......~...\n.........G",
}
SIMULATIONS = {"search": {
    "algorithms": ["bfs", "cost", "greedy", "astar"], "prices": True, "maps": MAPS,
    "experiments": [
        {"id": "A", "name": "Steps or battery", "map": "river", "alg": "bfs", "need": ["BFS", "Lowest cost"],
         "observe": "The river from Part 1. BFS visits 99 squares and pays 24. Lowest cost first will find the way for 16.",
         "ask": "How many squares must <b>Lowest cost</b> visit for this better way?",
         "options": ["Fewer than 99", "Also 99", "More than 99"], "answer": 2,
         "steps": ["Run <b>BFS</b>. Look at the steps and at the cost.", "Run <b>Lowest cost</b>. The number on each yellow square is its price so far, <b>g</b>."],
         "explain": "It visits 117 squares. Lowest cost first tries every cheap square before an expensive one, also the squares behind the robot, because it does not know where the goal is. For this care it gets the best way: 16 steps, all of them dry, cost 16. BFS has only 12 steps, but three of them go through water."},
        {"id": "B", "name": "A sense of direction", "map": "free", "alg": "cost", "need": ["Lowest cost", "Greedy"],
         "observe": "An empty campus with 70 squares. The goal is seven steps to the east.",
         "ask": "Greedy looks only at <b>h</b>, the estimated distance to the goal. How many squares will it visit?",
         "options": ["About 50, like Lowest cost", "About 25", "Only 8"], "answer": 2,
         "steps": ["Run <b>Lowest cost</b>.", "Run <b>Greedy</b>. The number on each yellow square is now h.", "Run <b>A*</b> too."],
         "explain": "Every step to the east makes h smaller, so Greedy drives straight to the goal: 8 squares, and the start is one of them. Lowest cost needs 51. Nothing stands in the way here, so the estimate is perfect. A* also needs only 8."},
        {"id": "C", "name": "Greedy at the river", "map": "river", "alg": "greedy", "need": ["Greedy", "A*"],
         "observe": "The river again. Straight ahead there is water.",
         "ask": "What will the way of Greedy cost here?",
         "options": ["16, the cheapest way", "24, as much as BFS", "It finds no way"], "answer": 1,
         "steps": ["Run <b>Greedy</b>.", "Run <b>A*</b>. Below each number you see <b>g + h</b>."],
         "explain": "Greedy visits only 14 squares, but it drives through the river and pays 24. It never looks back at the price. A* adds both numbers. It visits 75 squares and pays 16. So there are two different wishes: little thinking, or the cheapest way."},
        {"id": "D", "name": "Too much hope", "map": "river", "alg": "astar", "need": ["A*", "A* with h × 3"],
         "observe": "Now we make the estimate wrong on purpose: h × 3. The robot believes that the goal is three times as far away as it is.",
         "ask": "What will happen to A*?",
         "options": ["Fewer visited squares, same cost", "Fewer visited squares, higher cost", "More visited squares, higher cost"], "answer": 1,
         "steps": ["Run <b>A*</b>.", "Move the slider <b>h ×</b> to 3 and run <b>A*</b> again."],
         "explain": "A* visits 22 squares and not 75, but its way costs 20 and not 16. The squares on the way round the river look too expensive now, so A* does not try them in time. A* keeps its promise only if <b>h is never larger than the true cost</b>."},
    ]}}

CHECKPOINT = [
    {"type": "predict", "q": "Which square does this program take out?", "code": ["frontier = []", "heappush(frontier, (7, 'A'))", "heappush(frontier, (3, 'B'))", "heappush(frontier, (5, 'C'))", "number, here = heappop(frontier)"],
     "options": ["A, it came first", "B, it has the smallest number", "C, it came last"], "answer": 1, "explain": "A queue gives back the oldest one and a stack the newest one. heappop gives back the pair with the smallest number, and it does not matter when it came in."},
    {"type": "debug", "q": "A* returns a way that is too expensive, although h is right. Which line is wrong?", "code": ["g = cost[here] + problem.price(here, there)", "if there not in cost:", "    cost[there] = g", "    before[there] = here"], "answer": 1,
     "explain": "This line keeps the first way to a square, also when a cheaper one is found later. It must be: if there not in cost or g < cost[there]."},
    {"type": "mcq", "q": "When does A* certainly find the cheapest way?",
     "options": ["Always", "When h is never larger than the true cost", "When h is as large as possible", "When there are no walls"], "answer": 1,
     "explain": "Such an estimate is called admissible. Our h ignores walls and water, so the true cost can only be higher. If h is too large, A* may still be lucky, but there is no guarantee."},
    {"type": "mcq", "q": "You know nothing about the goal, so you use h = 0 everywhere. What does A* do now?",
     "options": ["It fails", "It works like Greedy", "It works like depth-first search", "It works like Lowest cost first"], "answer": 3,
     "explain": "g + 0 is g. The way is still the cheapest one, but the search has no sense of direction and visits more squares. This search is also known as Dijkstra's algorithm."},
]


def cells():
    return [
        md("""
# Lab 2: Find the cheapest way with A*

**CMP 342 Artificial Intelligence and Neural Network, Chapter 3: Problem Solving and Search**<br>
BE Software Engineering, NCIT · 75 minutes · 25 marks

In Lab 1 every step cost the same. Today the campus has a river, and the battery of the robot pays five times as much for a square with water. BFS does not see this. You give the robot two new numbers: what the way has cost so far, and a guess about the rest. Together they make **A\\***, the search inside many games and route planners.
"""),
        art("back_and_ahead", "A robot on the campus with a river. Behind it is the paid way, g = 3. Ahead of it is the estimate, h = 7, a line that ignores walls and water. Lowest cost first reads g, greedy reads h, and A* reads g + h."),
        md("""
**After this lab you can**

- give every step a price and explain why the shortest way is not always the cheapest,
- write an estimate, also called a **heuristic**, and say when it is safe,
- write one search in Python that becomes lowest cost first, greedy or A*,
- use the same search on a road map.

| Time | Part | What you do |
|---|---|---|
| 0–13 min | **Part 1** The ground has a price | follow BFS through a river, write the price |
| 13–20 min | **Part 2** A sense of direction | write the estimate |
| 20–36 min | **Part 3** Be the algorithm | four experiments in the simulation |
| 36–52 min | **Part 4** Write it | one search, three rules |
| 52–59 min | **Part 5** Break it | an estimate that is too large |
| 59–70 min | **Part 6** A real map | from the college into the city, and a traffic jam |
| 70–75 min | Finish | your conclusion, the checkpoint |

**Short of time?** Do the experiments A, C and D in class. B and the second half of Part 6 can be done at home.
"""),
        md(HOW),
        *setup(),
        md("""
### Your code from Lab 1

These are the three parts that you wrote in Lab 1. Run the cell. If you like, put your own code in their place.
"""),
        code('''
# given: the solution of Lab 1
class CampusProblem:
    """The delivery as a search problem. A state is the square where the robot stands."""

    def __init__(self, map="trap"):
        self.map, self.campus = map, Campus(map)
        self.start, self.goal = self.campus.start, self.campus.goal

    def neighbours(self, square):
        result = []
        for direction in "NESW":
            there = next_square(square, direction)
            if self.campus.inside(there) and there not in self.campus.walls:
                result.append(there)
        return result


def route(before, goal):
    if goal not in before:
        return []
    way, here = [], goal
    while here is not None:
        way.append(here)
        here = before[here]
    return way[::-1]


def breadth_first(problem):
    frontier, before, visited = deque([problem.start]), {problem.start: None}, []
    while frontier:
        here = frontier.popleft()
        visited.append(here)
        if here == problem.goal:
            break
        for there in problem.neighbours(here):
            if there not in before:
                before[there] = here
                frontier.append(there)
    return route(before, problem.goal), visited


print("Your robot can search again.")
'''),
        md("""
---
## Part 1: The ground has a price (5–13 min)

Blue squares are water. A step onto water costs **5**, every other step costs **1**.

**TODO 1, predict.** *BFS will go* (through the river / round it)*, because*
"""),
        code('show(breadth_first, CampusProblem("river"))'),
        md("""
**TODO 2, write.** Look at the picture.

- *Steps: __ . Squares with water on the way: __ . Cost: __*
- *Draw a way round the river with your finger. It has __ steps and costs __ .*
- *BFS did not find it, because*

> **TODO, Task 1.** Tell the robot what a step costs.
"""),
        code(TASKS["# TODO Task 1"][0]),
        md(fold("Hint", "Python can choose between two values in one line: `5 if condition else 1`. The condition is: the square `there` is in the set `self.campus.hazards`.") + "\n\n"
           + part(TASKS, 1, "The price belongs to the **problem**, not to the search. If the robot gets better wheels tomorrow, you change this line and nothing else.")),
        md("""
---
## Part 2: A sense of direction (13–20 min)

A person who looks for a building does not walk in rings. We look into the right direction, although we do not know every wall. The robot knows the position of the goal, so it can make a guess too: how many columns and how many rows is it away?

This guess is called **h**, the *heuristic*. It ignores walls and water.

**TODO 3, predict.** The robot is on (2, 4) and the goal is on (12, 4). *h = __ . The cheapest way costs 16. So the guess is* (too small / right / too large)*.*

> **TODO, Task 2.** Write the estimate.
"""),
        code(TASKS["# TODO Task 2"][0]),
        md(fold("Hint", "`abs(-3)` is 3. Without `abs`, a goal to the west would give a negative distance.") + "\n\n"
           + part(TASKS, 2, "The robot moves only north, east, south and west, so it needs at least this many steps. Each step costs at least 1. So the true cost is **never smaller** than h. Remember this sentence, you need it in Part 5.")),
        md("""
---
## Part 3: Be the algorithm (20–36 min)

Now the frontier is a **priority queue**: the square with the **smallest number** leaves first. Three searches use three different numbers.

| Search | Number | In words |
|---|---|---|
| **Lowest cost first** | g | What did we pay so far? |
| **Greedy** | h | How far does the goal seem to be? |
| **A\\*** | g + h | How expensive will the whole way be? |

Do the experiments **A to D**: observe, predict, experiment, explain.
"""),
        code('simulation("search")'),
        md("""
**TODO 4, write.** One row for each experiment.

| Experiment | My prediction | First search: cost / visited | Second search: cost / visited | Why |
|---|---|---|---|---|
| A Steps or battery | | BFS: | Lowest cost: | |
| B A sense of direction | | Lowest cost: | Greedy: | |
| C Greedy at the river | | Greedy: | A*: | |
| D Too much hope | | A*: | A* with h × 3: | |

**Your turn.** Choose **Free play**, the campus `river` and **A\\***, and switch on **I am the algorithm**. Click ten times on the square that A* takes next.

- *__ of 10 right. If two squares have the same number, then*
"""),
        md("""
---
## Part 4: Write it (36–52 min)

You do not write three searches. You write **one**, and it gets the rule for the number from outside.

Compare it with your BFS from Lab 1. The loop is the same. New are the price `g` and the question whether a **cheaper** way to a known square was found.

> **TODO, Task 3.** Write the lines 3 and 4.
"""),
        code(TASKS["# TODO Task 3"][0]),
        md(fold("Hint", """
3. `cost[here]` is the price from the start to `here`. Add the price of one more step.
4. Two cases are good: nobody knows this square, or we know it but the new way is cheaper. Between them stands `or`.
""") + "\n\n" + part(TASKS, 3, """
- **Line 3** adds up the price of the whole way. Without `cost[here]`, the robot would see only the last step.
- **Line 4** is the difference to BFS. There the first way was always the best one. Here a longer way can be cheaper, so the robot must be ready to change its mind.""")),
        md("""
> **TODO, Task 4.** Write the three rules. Each one has at most five signs.
"""),
        code(TASKS["# TODO Task 4"][0]),
        md(fold("Hint", "Look at the table in Part 3.") + "\n\n" + fold("Solution", "Line 5: `return g`\n\nLine 6: `return h`\n\nLine 7: `return g + h`\n\nOne search and three short rules make three different robots. The robot that only looks back is careful, the robot that only looks ahead is hasty, and A* does both.")),
        code('''
searches = {
    "Breadth-first": breadth_first,
    "Lowest cost": lambda problem: best_first(problem, lowest_cost),
    "Greedy": lambda problem: best_first(problem, greedy),
    "A*": lambda problem: best_first(problem, a_star),
}

show(searches["A*"], GuidedProblem("river"), "A*")

compare(searches, ["river", "free", "open"], GuidedProblem, prices=True)
'''),
        md("""
**TODO 5, write.**

- *On which campus does Greedy pay too much, and why not on the others?*
- *On `open`, A\\* visits nearly as many squares as Lowest cost. Look at the campus with `look("open")`: where are the start and the goal? Why does h help so little there?*
"""),
        md("""
---
## Part 5: Break it (52–59 min)

In the simulation, h × 3 made the way more expensive. The next table tries seven factors.

**TODO 6, predict.** *From the factor __ on, the way will not be the cheapest one any more.*
"""),
        code('factor_table(best_first, GuidedProblem, "river")'),
        md("""
**TODO 7, experiment.** Write `"hazard"` and then `"trap"` in the place of `"river"`, and run the cell again each time.

| Campus | Visited with h × 1 | First factor with a way that is too expensive |
|---|---|---|
| river | | |
| hazard | | |
| trap | | |

*With h × 2 the robot sometimes still finds the cheapest way. Can we rely on it? Explain with the sentence from Part 2.*
"""),
        md(fold("Solution", """
| Campus | Visited with h × 1 | First factor with a way that is too expensive |
|---|---|---|
| river | 75 | 3 |
| hazard | 38 | 2 |
| trap | 49 | none of them |

No. An estimate that is **never larger than the true cost** is called **admissible**, and with it A* **guarantees** the cheapest way. With a larger estimate A* can be lucky, as on `trap`, where the guarantee is gone but the way is still the best one. Who needs a quick answer may accept this. Who needs the best answer may not.
""")),
        md("""
---
## Part 6: A real map (59–70 min)

The robot leaves the campus. A state is now a place in the city, and a step is a road with a length in kilometres. The positions are rounded and only a few roads are on the map, so do not use it for driving.

Your search stays as it is. Only the problem is new, and it needs its own estimate. Columns and rows make no sense here, but a straight line does: **no road is shorter than the straight line.**

> **TODO, Task 5.** Write line 8.
"""),
        code(TASKS["# TODO Task 5"][0]),
        md(fold("Hint", "`PLACES[\"Balkumari\"]` is the position `(0, 0)` in kilometres. `math.dist` needs two positions.") + "\n\n"
           + part(TASKS, 5, "The robot can not fly, so every real way is at least as long as the straight line. The estimate is never too large, and A* keeps its guarantee.")),
        code('''
rules = {"Lowest cost": lowest_cost, "Greedy": greedy, "A*": a_star}

show_city(best_first, a_star, CityProblem("Balkumari", "Ratna Park"))

race_city(best_first, rules, CityProblem("Balkumari", "Ratna Park"))
'''),
        md("""
### A traffic jam

Between Koteshwor and Tinkune nothing moves this morning. The road is 1 km long, but today it costs as much as 4 km.

**TODO 8, predict.** *Greedy will* (change its way / keep its way)*, because* ______ *. A\\* will*
"""),
        code('''
morning = changed(ROADS, "Koteshwor", "Tinkune", 4.0)          # None closes the road

show_city(best_first, a_star, CityProblem("Balkumari", "Ratna Park", morning))

race_city(best_first, rules, CityProblem("Balkumari", "Ratna Park", morning))
'''),
        md("""
**TODO 9, write.**

- *Greedy pays __ km and A\\* pays __ km. The reason is*
- *The estimate did not change, although the road became more expensive. Is it still safe? Why?*

**TODO 10, find.** Without any jam, look for a start and a goal for which **Greedy** takes a longer way than **A\\***. The names of the places are in the picture. *Think first: where does the straight line point into a bad direction?*
"""),
        code('''
# TODO 10: change the start and the goal until Greedy pays more than A*
race_city(best_first, rules, CityProblem("Balkumari", "Pulchowk"))
'''),
        md(fold("Hint", "Stay on the two roads that go round the empty middle of the map. Start or end near Maitighar, and go to the other side.") + "\n\n"
           + fold("Solution", "For example from **Maitighar** to **Gwarko**. Greedy pays 6.6 km and A* 5.3 km. Other answers: Balkumari to Maitighar (6.4 and 5.5), Ratna Park to Gwarko (8.2 and 6.9), Koteshwor to Kupondole (6.5 and 5.4).")),
        md("""
---
## Finish (70–75 min)

**TODO 11, conclude.** Use your own numbers.

| I would use | when | My proof, a number from today |
|---|---|---|
| BFS | | |
| Lowest cost first | | |
| Greedy | | |
| A* | | |

**TODO 12.** A route app wants to show the **fastest** way and not the shortest one. What is g now? Which h is safe? *Tip: no car in the city drives faster than 60 km/h.*

*My answer:*
"""),
        *checkpoint(2),
        md("""
**TODO 13, reflect.**

- *My prediction that was most wrong, and what I learned from it:*
- *A situation in which I myself search like Greedy:*
"""),
        md(fold("Challenge for fast students: a robot that drives diagonally", """
A new robot can also drive to the four diagonal neighbours, and each step still costs 1. Run this cell.

```python
class DiagonalProblem(GuidedProblem):
    def neighbours(self, square):
        x, y = square
        around = [(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx, dy) != (0, 0)]
        return [s for s in around if self.campus.inside(s) and s not in self.campus.walls]


campus = \"\"\"
........
~~#....#
S~.#...G
.#.#....
........\"\"\"

for rule in (lowest_cost, a_star):
    problem = DiagonalProblem(campus)
    way, visited = best_first(problem, rule)
    print(rule.__name__, "cost", sum(problem.price(a, b) for a, b in zip(way, way[1:])), way)
```

Lowest cost first pays 8 and A* pays 9. So A* is wrong, although your code is right. **What broke?** Repair the method `estimate` for this robot.
""") + "\n\n" + fold("Solution of the challenge", """
Columns plus rows is too large now. One diagonal step moves the robot one column **and** one row. The smallest possible number of steps is the larger one of the two differences:

```python
    def estimate(self, square):
        return max(abs(square[0] - self.goal[0]), abs(square[1] - self.goal[1]))
```

Then A* pays 8 again. The lesson: an estimate belongs to its problem. If the actions change, check it again.
""")),
        report("Chapter 3, Lab 2", ["Task 1", "Task 2", "Task 3", "Task 4", "Task 5"]),
        submit("the table of the experiments, five tasks, the table of the factors, the two trips through the city and your conclusion", [
            ("Price and estimate (TODO 1 to 3, Tasks 1 and 2)", 4), ("Four experiments with predictions and reasons (TODO 4)", 6), ("One search and three rules in Python (Tasks 3 and 4, TODO 5)", 6), ("The broken estimate (TODO 6 and 7)", 3), ("The city and the traffic jam (Task 5, TODO 8 to 10)", 3), ("Conclusion and reflection (TODO 11 to 13)", 3)],
            "**Next:** in Lab 3 nobody asks for the way. You plan an exam week, and only the finished plan counts."),
    ]


TEXT = [
    ("**TODO 1, predict.**", "Through the river. BFS counts steps, and the way through the river has the fewest steps. It does not know that water is expensive."),
    ("**TODO 2, write.** Look", """
- Steps: **12**. Squares with water: **3**. Cost: 9 × 1 + 3 × 5 = **24**.
- A way round the river has **16** steps and costs **16**.
- BFS did not find it, because it finishes all ways with 12 steps before it looks at longer ones. It returns the first way that reaches the goal.
"""),
    ("**TODO 3, predict.**", "h = |2 − 12| + |4 − 4| = **10**. The cheapest way costs 16, so the guess is **too small**. This is good: h knows nothing about the river."),
    ("**TODO 4, write.** One row", """
| Experiment | First search: cost / visited | Second search: cost / visited | Why |
|---|---|---|---|
| A Steps or battery | BFS: 24 / 99 | Lowest cost: 16 / 117 | BFS counts steps, the other one counts the price. |
| B A sense of direction | Lowest cost: 7 / 51 | Greedy: 7 / 8 | Every step to the east makes h smaller, and nothing stands in the way. |
| C Greedy at the river | Greedy: 24 / 14 | A*: 16 / 75 | Greedy never looks at the price. A* looks at the price and at the direction. |
| D Too much hope | A*: 16 / 75 | A* with h × 3: 20 / 22 | h is now larger than the true cost, so the way round the river looks too expensive. |

If two squares have the same number, the simulation accepts both. The code takes the one with the smaller column, then the smaller row. The cost of the way stays the same.
"""),
    ("**TODO 5, write.**", """
- On `river`: Greedy pays 24 and the cheapest way costs 16, because water lies in the direction of the goal. On `free` and `open` the direct way is also a cheap one.
- On `open` the start is in one corner and the goal in the opposite one. Nearly every square lies on some way with 15 steps, so g + h is the same number, 15, for nearly all of them. A* has no reason to prefer one, and it visits 64 squares. Lowest cost visits 67. Greedy needs 16 here. **The estimate helps only if it separates good squares from bad ones.**
"""),
    ("**TODO 6, predict.**", "On `river` it is the factor **3**. With 1.5 and 2 the estimate is already too large, but the robot is lucky."),
    ("**TODO 7, experiment.**", "The table is in the solution below. We can not rely on h × 2: it works on `river` and fails on `hazard`, where the robot pays 17 and not 13. The guarantee needs an estimate that is never larger than the true cost."),
    ("**TODO 8, predict.**", "Greedy will keep its way, because it looks only at the straight line to the goal, and this line did not change. A* will change its way and drive through Gwarko, Lagankhel and Pulchowk."),
    ("**TODO 9, write.**", """
- Greedy pays **10.1** km and A* pays **8.0** km. Greedy never asks what a road costs, so it drives into the jam.
- Yes. The road became more expensive, so the true cost became higher and the estimate is still not larger than it. It would be dangerous if a road became *cheaper* than the straight line.
"""),
    ("**TODO 11, conclude.**", """
| I would use | when | My proof |
|---|---|---|
| BFS | every step costs the same and I have no estimate | on `free` it finds 7 steps, the best way, but on `river` it pays 24 and not 16 |
| Lowest cost first | prices are different and I have no estimate | `river`: cost 16, but 117 visited squares |
| Greedy | a quick answer is more important than the best one | `river`: only 14 visited squares, but cost 24 |
| A* | prices are different and I have a safe estimate | `river`: cost 16 with 75 visited squares |

**TODO 12.** g is the **time** from the start to this place, in minutes. A safe h is the straight line divided by the highest speed: at 60 km/h, every kilometre needs at least one minute, so h = straight line in km × 1 minute. With the usual speed of 20 km/h, h would be too large as soon as one road is quicker.
"""),
    ("**TODO 13, reflect.**", """
- *Most wrong:* for example “A* always visits far fewer squares”. On `open` it saved only 3 of 67.
- *I search like Greedy* when I follow the direction of a tower in a part of the city that I do not know, and then stand in front of a river without a bridge.
"""),
]
CODE = [
    ('factor_table(best_first, GuidedProblem, "river")', 'for campus in ("river", "hazard", "trap"):\n    print(campus)\n    factor_table(best_first, GuidedProblem, campus)'),
    ('# TODO 10: change the start and the goal until Greedy pays more than A*\nrace_city(best_first, rules, CityProblem("Balkumari", "Pulchowk"))', '# Greedy pays more than A* here, because the straight line points into the empty middle of the map\nrace_city(best_first, rules, CityProblem("Maitighar", "Gwarko"))'),
]

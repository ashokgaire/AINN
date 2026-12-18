"""Chapter 3, Lab 1: Search the campus with BFS and DFS (65 minutes)."""
from .parts import HOW, art, checkpoint, code, fold, md, part, report, setup, submit

NAME = "Lab_01_Search_the_Campus_with_BFS_and_DFS"
TASKS = {
    "# TODO Task 1": ('''
# TODO Task 1: replace the three dots ... Then run this cell.

class CampusProblem:
    """The delivery as a search problem. A state is the square where the robot stands."""

    def __init__(self, map="trap"):
        self.map, self.campus = map, Campus(map)     # given
        self.start = self.campus.start               # given: the start state, for example (1, 3)
        self.goal = self.campus.goal                 # given: the goal state, for example (8, 3)

    def neighbours(self, square):
        """All squares that the robot can reach with one action."""
        result = []
        for direction in "NESW":                     # given: north, east, south, west, always in this order
            there = next_square(square, direction)   # given: the next square in this direction
            # TODO line 1: two things must be true. The square is on the campus, and it is not a wall. Use self.campus.inside(there) and there not in self.campus.walls
            if ... and ...:
                result.append(there)                 # given
        return result


check_1(CampusProblem)                               # given: shows Done, or the line to look at
''', ["self.campus.inside(there)", "there not in self.campus.walls"]),
    "# TODO Task 2": ('''
# TODO Task 2: replace the three dots ... Then run this cell.

def route(before, goal):
    """before[square] is the square from which the search came. Follow it back to the start."""
    if goal not in before:
        return []                                    # given: the goal was never reached
    way, here = [], goal
    while here is not None:                          # given: the start has no square before it
        way.append(here)
        # TODO line 2: go back one square. Use before[here]
        here = ...
    return way[::-1]                                 # given: turn the list round, so that it begins at the start


check_2(route)                                       # given: shows Done, or the line to look at
''', ["before[here]"]),
    "# TODO Task 3": ('''
# TODO Task 3: replace the three dots ... Then run this cell.

def breadth_first(problem):
    frontier = deque([problem.start])                # given: known squares that are not visited yet
    before = {problem.start: None}                   # given: every known square, and where we came from
    visited = []                                     # given: for the numbers in the picture

    while frontier:
        # TODO line 3: take the OLDEST square out of the frontier. Use frontier.popleft()
        here = ...
        visited.append(here)                         # given
        if here == problem.goal:                     # given: the goal test
            break
        for there in problem.neighbours(here):       # given: your code from Task 1
            # TODO line 4: go on only if this square is new. Use there not in before
            if ...:
                before[there] = here                 # given: remember where we came from
                # TODO line 5: put the new square at the end of the frontier. Use frontier.append(there)
                ...
    return route(before, problem.goal), visited


check_3(breadth_first)                               # given: shows Done, or the line to look at
''', ["frontier.popleft()", "there not in before", "frontier.append(there)"]),
    "# TODO Task 4": ('''
# TODO Task 4: replace the three dots ... Then run this cell.

def depth_first(problem):
    frontier = deque([problem.start])
    before = {problem.start: None}
    visited = []

    while frontier:
        # TODO line 6: take the NEWEST square out of the frontier. Use frontier.pop()
        here = ...
        visited.append(here)
        if here == problem.goal:
            break
        for there in problem.neighbours(here):
            if there not in before:
                before[there] = here
                frontier.append(there)
    return route(before, problem.goal), visited


check_4(depth_first)                                 # given: shows Done, or the line to look at
''', ["frontier.pop()"]),
}

MAPS = {
    "free": "..........\n..........\n..........\n.S......G.\n..........\n..........\n..........",
    "court": "..............\n...#######....\n.........#....\n.........#....\n..S......#..G.\n.........#....\n.........#....\n...#######....\n..............",
    "blocks": "..............\n.##.##.##.##..\n.##.##.##.##..\n..............\n.S#.##.##.#G..\n.##.##.##.##..\n..............\n.##.##.##.##..\n..............",
    "closed": "..........\n......###.\n......#.#.\n.S....#G#.\n......#.#.\n......###.\n..........",
    "trap": "..........\n...###....\n.....#....\n.S...#..G.\n.....#....\n...###....\n..........",
}
SIMULATIONS = {"search": {
    "algorithms": ["bfs", "dfs"], "maps": MAPS,
    "experiments": [
        {"id": "A", "name": "Two shapes", "map": "free", "alg": "bfs", "need": ["BFS", "DFS"],
         "observe": "An empty campus. The start is on the left, the goal is seven steps to the east.",
         "ask": "How does the area of visited squares grow with BFS?",
         "options": ["Like a ring around the start", "Like a straight line to the goal", "Like a snake"], "answer": 0,
         "steps": ["Choose <b>BFS</b>, set the speed to slow and press <b>Run</b>.", "Choose <b>DFS</b> and run it on the same campus."],
         "explain": "BFS takes the oldest square, so it finishes all squares at distance 1, then distance 2, and so on. DFS takes the newest square and follows one way to its end: a snake. Neither of them knows where the goal is."},
        {"id": "B", "name": "The long way round", "map": "blocks", "alg": "dfs", "need": ["BFS", "DFS"],
         "observe": "Houses with streets between them. The shortest way has 12 steps.",
         "ask": "How long will the way of DFS be?",
         "options": ["12 steps, like BFS", "About 20 steps", "More than 35 steps"], "answer": 2,
         "steps": ["Run <b>BFS</b>.", "Run <b>DFS</b>. Follow the numbers with your finger."],
         "explain": "DFS returns the first way that it finds, and its snake walks through many streets first: 42 steps. BFS can not miss the shortest way, because it finishes all shorter ways first. DFS visited fewer squares, though: 47 against 60."},
        {"id": "C", "name": "The courtyard", "map": "court", "alg": "bfs", "need": ["BFS", "DFS"],
         "observe": "A courtyard with three walls stands between the robot and the goal. It is open to the west, and the robot stands at its entrance.",
         "ask": "Which search visits fewer squares here?",
         "options": ["BFS", "DFS", "Both the same"], "answer": 1,
         "steps": ["Run <b>BFS</b>.", "Run <b>DFS</b>.", "Compare three columns: steps, visited, largest frontier."],
         "explain": "DFS visits 29 squares and BFS 105, because the snake went round the courtyard by luck. But the way of DFS has 28 steps and the way of BFS 18. Fewer visited squares and the best way are two different goals."},
        {"id": "D", "name": "No way", "map": "closed", "alg": "bfs", "need": ["BFS", "DFS"],
         "observe": "Walls close the goal on all sides.",
         "ask": "What will the two searches do?",
         "options": ["Both run forever", "Both visit every reachable square and then stop", "BFS stops, DFS runs forever"], "answer": 1,
         "steps": ["Run <b>BFS</b>.", "Run <b>DFS</b>.", "Look at the frontier at the end."],
         "explain": "Every square enters the frontier only once. When the frontier is empty, nothing is left to try, so the search can say: there is no way. Without the list of known squares, both would walk in circles forever."},
    ]}}

CHECKPOINT = [
    {"type": "predict", "q": "Which place is visited last in this program?", "code": ["frontier = deque(['A', 'B'])", "here = frontier.popleft()", "frontier.append('C')", "here = frontier.popleft()"],
     "options": ["A", "B", "C"], "answer": 1, "explain": "popleft takes the oldest one. First A leaves, then B. C came later and has to wait. With pop() the last one would be C."},
    {"type": "debug", "q": "This search never ends. Which line is wrong?", "code": ["while frontier:", "    here = frontier.popleft()", "    for there in problem.neighbours(here):", "        frontier.append(there)", "        before[there] = here"], "answer": 3,
     "explain": "Every neighbour is added, also the squares that are known already. The search goes from A to B and back to A forever. It must ask first: if there not in before."},
    {"type": "mcq", "q": "BFS has visited 40 squares and its frontier is empty. The goal was not found. What do you know?",
     "options": ["The goal is far away", "There is no way to the goal", "DFS could still find a way", "The program has a mistake"], "answer": 1,
     "explain": "All reachable squares were visited. DFS would visit the same 40 squares in another order and also find nothing."},
    {"type": "mcq", "q": "When is the way of BFS certainly the cheapest one?",
     "options": ["Always", "When every step costs the same", "When there are no walls", "When the goal is near"], "answer": 1,
     "explain": "BFS finds the way with the fewest steps. If some steps cost more than others, a longer way can be cheaper. That is the topic of Lab 2."},
]


def cells():
    return [
        md("""
# Lab 1: Search the campus with BFS and DFS

**CMP 342 Artificial Intelligence and Neural Network, Chapter 3: Problem Solving and Search**<br>
BE Software Engineering, NCIT · 65 minutes · 25 marks

In Chapter 2 your robot planned its way with a function that somebody else wrote: `shortest_path`. Today you open this function and write it yourself. Then you change one word, and the robot thinks in a completely different way.
"""),
        art("queue_stack", "Two searches on the same campus. BFS takes the oldest square from a queue and grows like a ring. DFS takes the newest square from a stack and grows like a snake."),
        md("""
**After this lab you can**

- describe a delivery as a search problem: states, actions, start, goal and cost,
- follow BFS and DFS by hand and say which square is next,
- write both searches in Python,
- explain when each one is the better choice.

| Time | Part | What you do |
|---|---|---|
| 0–12 min | **Part 1** The problem | describe the delivery, write the legal moves |
| 12–30 min | **Part 2** Be the algorithm | four experiments in the simulation |
| 30–47 min | **Part 3** Write it | BFS in three lines, DFS in one |
| 47–60 min | **Part 4** Test it | two campuses of your own, and a puzzle without a map |
| 60–65 min | Finish | your conclusion, the checkpoint |

**Short of time?** Do the experiments A, B and D in class. C and the puzzle with the jugs can be done at home.
"""),
        md(HOW),
        *setup(),
        md("""
---
## Part 1: The delivery as a search problem (5–12 min)

### Background

A search needs five answers. Then the computer can solve the problem without knowing that it is about a robot.

| Part | Question |
|---|---|
| **State** | What must we know about the situation, and nothing more? |
| **Start** | In which state do we begin? |
| **Actions** | Which states can we reach with one action? |
| **Goal** | How do we notice that we are finished? |
| **Cost** | What does one action cost? |
"""),
        code('look("trap")'),
        md("""
**TODO 1, write.** Describe the delivery on this campus.

| Part | For our robot |
|---|---|
| State | |
| Start | |
| Actions | |
| Goal | |
| Cost | |

> **TODO, Task 1.** Now write the actions in Python: which squares can the robot reach with one step?
"""),
        code(TASKS["# TODO Task 1"][0]),
        md(fold("Hint", "Copy the two expressions from the instruction. The first one takes the place of the first three dots, the second one the place of the others. The word `and` between them is already there.") + "\n\n"
           + part(TASKS, 1, "Without the first part, the robot leaves the map at the edge. Without the second part, it walks through walls. **The search will know nothing about walls.** It only asks this method for neighbours.")),
        md("""
---
## Part 2: Be the algorithm (12–30 min)

Both searches work with a list of squares that are known but not visited yet. It is called the **frontier**. In every round, the search takes one square out, visits it, and puts its new neighbours in.

- **BFS**, breadth-first search: the **oldest** square leaves first, like people in a queue.
- **DFS**, depth-first search: the **newest** square leaves first, like plates on a stack.

The next cell opens the simulation. Do the experiments **A to D**: observe, predict, experiment, explain.
"""),
        code('simulation("search")'),
        md("""
**TODO 2, write.** One row for each experiment.

| Experiment | My prediction | BFS: steps / visited | DFS: steps / visited | Why |
|---|---|---|---|---|
| A Two shapes | | | | |
| B The long way round | | | | |
| C The courtyard | | | | |
| D No way | | | | |

**TODO 3, your turn.** Choose **Free play** and the campus `trap`, and switch on **I am the algorithm**. Now you click the next square yourself. Make 10 choices as BFS and 10 as DFS.

- *BFS: __ of 10 right. DFS: __ of 10 right.*
- *My rule for finding the next DFS square:*
"""),
        md("""
---
## Part 3: Write it (30–47 min)

During the search we remember for every square **from which square we came**. This is the dictionary `before`. At the end we follow it from the goal back to the start.

> **TODO, Task 2.** Write line 2.
"""),
        code(TASKS["# TODO Task 2"][0]),
        md("""
Now the search. Read the whole function first. It is the same loop that you played in the simulation.

> **TODO, Task 3.** Write the lines 3, 4 and 5.
"""),
        code(TASKS["# TODO Task 3"][0]),
        md(fold("Hint for lines 2 to 5", """
2. `before` is a dictionary. `before[here]` is the square from which we came.
3. The method needs its brackets: `frontier.popleft()`.
4. `there not in before` is true when nobody has found this square yet.
5. This line has no `=`. It only puts a square into the frontier.
""") + "\n\n" + part(TASKS, 2, "The start has `None` before it, so the loop ends there. The list is built from the goal to the start, so it must be turned round.") + "\n\n"
           + part(TASKS, 3, """
- **Line 3** decides that this is BFS. The oldest square is always one of the nearest squares.
- **Line 4** keeps the search from walking in circles. It also makes sure that every square keeps its *first* way, which is the shortest one.
- **Line 5** puts the new square behind all others, so it has to wait for its turn.""")),
        code('show(breadth_first, CampusProblem("trap"))'),
        md("""
> **TODO, Task 4.** Write line 6. Everything else is the same as before.
"""),
        code(TASKS["# TODO Task 4"][0]),
        md(fold("Solution", "`here = frontier.pop()`\n\n`pop()` takes the last element of the list, and the last element is the newest one.")),
        code('''
show(depth_first, CampusProblem("trap"))

compare({"Breadth-first": breadth_first, "Depth-first": depth_first}, ["free", "blocks", "court", "closed"], CampusProblem)
'''),
        md("""
**TODO 4, write.** Compare the table with your results from the simulation. Are the numbers the same? Where does DFS lose, and where does it win?

*My answer:*
"""),
        md("""
---
## Part 4: Test it (47–60 min)

### Two campuses of your own

You know now how DFS thinks. Use it.

> **TODO 5, build.** Change the two maps. `#` is a wall, `S` the start, `G` the goal. Each map has exactly one S and one G.
>
> - **Campus 1:** the way of DFS is at least **ten times** as long as the way of BFS.
> - **Campus 2:** both ways have the same length, and DFS visits **less than half** of the squares.

Before you change anything: *DFS goes first into the direction* ______, *because*
"""),
        code('''
# TODO 5: change the two maps
campus_1 = """
..........
..........
..........
.S......G.
..........
..........
.........."""

campus_2 = """
..........
..........
..........
.S......G.
..........
..........
.........."""

check_campuses(campus_1, campus_2, CampusProblem, breadth_first, depth_first)
'''),
        md(fold("Hint", """
The neighbours enter the stack in the order north, east, south, west. The newest one leaves first, so DFS goes **west** first. If west is closed, it goes south.

For campus 1, put the goal near the start, but in the direction that DFS tries last. You need no wall at all.
""") + "\n\n" + fold("Solution", """
```text
campus 1              campus 2
..........            ..........
.G........            ..........
..........            ..........
.S........            .G.....S..
..........            ..........
..........            ..........
..........            ..........
```

On campus 1 the goal is two steps to the north. DFS leaves to the west and comes back after 26 steps. On campus 2 the goal is straight to the west, so DFS walks directly to it: 6 steps and 7 visited squares, while BFS visits 51.

Nothing changed in the algorithm. Only the world is different.
""")),
        md("""
### The same code solves a puzzle

Two jugs hold **5** and **3** litres. They have no marks. You can fill a jug, empty a jug, or pour from one into the other until one is full or empty. How do you get exactly **4 litres** into the big jug while the small one is full?

There is no robot and no map here, but there are states and actions. `JugProblem` is ready: a state is `(litres in the big jug, litres in the small jug)`. Your own `breadth_first` does the rest, and you do not change a single line.

**TODO 6, predict.** *BFS will need about __ actions, and DFS* (the same / more / fewer)*.*
"""),
        code('''
show_jugs(breadth_first, JugProblem(5, 3, goal=(4, 3)))
show_jugs(depth_first, JugProblem(5, 3, goal=(4, 3)))
'''),
        code('''
# TODO 7: change the goal and run again. Which amounts are possible with 6 and 3 litres?
show_jugs(breadth_first, JugProblem(6, 3, goal=(4, 0)))
'''),
        md("""
**TODO 7, write.** The answer for 6 and 3 litres says *impossible*. How can the computer be so sure, although it only tries things? Find one goal that is possible with these jugs.

*My answer:*
"""),
        md("""
---
## Finish (60–65 min)

**TODO 8, conclude.** Use your own numbers.

- *BFS is the better choice when*
- *DFS is the better choice when*
- *Both stop when there is no way, because*

**TODO 9.** On our campus, water costs the robot five times as much battery as a dry square. Which of the two searches finds the cheapest way then? Explain.

*My answer:*
"""),
        *checkpoint(1),
        md("""
**TODO 10, reflect.**

- *My prediction that was most wrong, and what I learned from it:*
- *Another problem from my own life with states and actions:*
"""),
        md(fold("Challenge for fast students: the best of both", """
**Iterative deepening** runs DFS again and again: first with a limit of 1 step, then 2, then 3. It finds the shortest way like BFS, but it keeps only one way in memory.

Write it. The function `limited` returns a way with at most `limit` steps, or `None`.

```python
def limited(problem, here, limit, way):
    if here == problem.goal:
        return way
    if limit == 0:
        return None
    for there in problem.neighbours(here):
        if there not in way:                     # do not walk in a circle
            found = limited(problem, there, limit - 1, way + [there])
            if found:
                return found
    return None


def iterative_deepening(problem):
    for limit in range(30):
        way = limited(problem, problem.start, limit, [problem.start])
        if way:
            return way


print(iterative_deepening(JugProblem(5, 3, goal=(4, 3))))
```

**Think:** it visits the first squares again in every round. Why is this not as bad as it sounds?

**Then measure.** Count the calls of `limited` for each limit on `CampusProblem("open")`. The campus has fewer than 70 free squares, but the last round without success, with limit 14, needs 93,821 calls. Each round needs about twice as many as the one before. What does this search not remember?
""")),
        report("Chapter 3, Lab 1", ["Task 1", "Task 2", "Task 3", "Task 4", "Your two campuses"]),
        submit("your description of the problem, the table of the experiments, four tasks with their pictures, your two campuses, the puzzle and your conclusion", [
            ("The delivery as a search problem, and the legal moves (TODO 1, Task 1)", 4), ("Four experiments with predictions and reasons (TODO 2 and 3)", 7), ("BFS and DFS in Python (Tasks 2 to 4, TODO 4)", 6), ("Two campuses and the puzzle (TODO 5 to 7)", 4), ("Conclusion and reflection (TODO 8 to 10)", 4)],
            "**Next:** in Lab 2 the ground gets a price, and the robot gets a sense of direction: A*."),
    ]


TEXT = [
    ("**TODO 1, write.** Describe the delivery", """
| Part | For our robot |
|---|---|
| State | the square where the robot stands, for example (1, 3). The walls do not belong to the state, because they never change. |
| Start | (1, 3) |
| Actions | go north, east, south or west, if the next square is on the campus and free |
| Goal | the robot stands on (8, 3) |
| Cost | 1 for each step |
"""),
    ("**TODO 2, write.** One row", """
| Experiment | BFS: steps / visited | DFS: steps / visited | Why |
|---|---|---|---|
| A Two shapes | 7 / 48 | 17 / 57 | BFS takes the oldest square, so it grows like a ring. DFS takes the newest one and follows one way to its end. |
| B The long way round | 12 / 60 | 42 / 47 | DFS returns the first way that it finds. BFS finishes all ways of length 11 before it looks at length 12. |
| C The courtyard | 18 / 105 | 28 / 29 | DFS was lucky with the direction, but its way is 10 steps longer. |
| D No way | no way / 55 | no way / 55 | Both visit all reachable squares. Then the frontier is empty. |

**TODO 3.** A rule for DFS: look at the newest squares, that is, the neighbours of the square that was visited last. Among them, the last one in the order N, E, S, W is next. If there are none, go back to the newest open square before them.
"""),
    ("**TODO 4, write.** Compare", "The numbers are the same, because the simulation uses the same order of directions: north, east, south, west. DFS loses in the length of its way: 42 steps instead of 12 on `blocks`. It wins in the number of visited squares on `blocks` (47 against 60) and `court` (29 against 105). On `free` it loses in both columns. On `closed` both visit every reachable square."),
    ("Before you change anything:", "West. The neighbours enter the stack in the order north, east, south, west, and the newest one leaves first."),
    ("**TODO 6, predict.**", "BFS needs **6** actions, the smallest possible number. DFS needs **9**. It visits fewer states (10 against 13), but its solution is longer."),
    ("**TODO 7, write.**", "The frontier became empty after 6 states. So the computer has tried **every** state that can be reached, and (4, 0) is not one of them. With 6 and 3 litres only multiples of 3 are possible, for example `goal=(3, 0)` or `goal=(3, 3)`."),
    ("**TODO 8, conclude.**", """
**TODO 8.**

- *BFS is the better choice when* I need the way with the fewest steps and the memory is large enough. On `blocks` it found 12 steps, DFS 42.
- *DFS is the better choice when* any solution is good enough, when there are many solutions, or when the memory is small. A frontier with only a few ways is enough for it.
- *Both stop when there is no way, because* every state enters the frontier only once, and the number of states is finite.

**TODO 9.** Neither of them. BFS finds the fewest steps, and DFS finds any way. Both never look at the price of a square. A way with more steps around the water can be cheaper. Lab 2 repairs this.
"""),
    ("**TODO 10, reflect.**", """
- *Most wrong:* for example “DFS is always faster”. On the free campus it visited 57 squares and BFS 48.
- *Another problem:* the order of my examinations. A state is the set of subjects that I have finished, and an action is to study one more.
"""),
]
CODE = [
    ('# TODO 5: change the two maps\ncampus_1 = """\n..........\n..........\n..........\n.S......G.\n..........', '# the solution from above\ncampus_1 = """\n..........\n.G........\n..........\n.S........\n..........'),
    ('campus_2 = """\n..........\n..........\n..........\n.S......G.', 'campus_2 = """\n..........\n..........\n..........\n.G.....S..'),
    ("# TODO 7: change the goal and run again. Which amounts are possible with 6 and 3 litres?\nshow_jugs(breadth_first, JugProblem(6, 3, goal=(4, 0)))", "# 4 litres are impossible with these jugs, 3 litres are possible\nshow_jugs(breadth_first, JugProblem(6, 3, goal=(4, 0)))\nshow_jugs(breadth_first, JugProblem(6, 3, goal=(3, 0)))"),
]

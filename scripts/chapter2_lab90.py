"""Chapter 2, extra lab: build three vacuum agents in 90 minutes.

Writes labs/02_Intelligent_Agents/extensions/Extension_Vacuum_Agents_90_Minutes.ipynb. Students fill in a few short
blanks (written as ...), each under a comment "# TODO line n". Every task has a line guide, a check, a hint and a hidden solution.
The flat, the pictures and the checks are in vacuum_tools.py, next to the notebook: hand out both files.
The infographics come from chapter2_lab90_art.py.
"""
import base64
from pathlib import Path

import nbformat as nbf

LAB_PATH = (
    Path(__file__).resolve().parent.parent
    / "labs"
    / "02_Intelligent_Agents"
    / "extensions"
    / "Extension_Vacuum_Agents_90_Minutes.ipynb"
)

# ---------------------------------------------------------------- tasks: (student cell, solution cell)
TASKS = {
    "practice": ("""
# TODO practice: replace the three dots with your first name in quotes, for example "Sita". Then run this cell.
my_name = ...

print("Hello,", my_name)
""", """
my_name = "Sita"

print("Hello,", my_name)
"""),
    1: ('''
# TODO Task 1: replace the three dots ... in lines 1, 2 and 3. Then run this cell.

def run_agent(agent, world):
    for step in range(world.limit):      # given: repeat, but never forever

        # TODO line 1, SENSE: ask the world for the percept. Use world.percept()
        percept = ...

        # TODO line 2, DECIDE: give the percept to the agent. It returns an action.
        action = ...

        # TODO line 3, ACT: tell the world to carry out this action. Use world.do( )
        ...

        if world.finished:               # given: the robot stopped or the battery is empty
            break
    return world


check_1(run_agent)                       # given: prints PASS, or the line to look at
''', '''
def run_agent(agent, world):
    for step in range(world.limit):
        percept = world.percept()        # line 1  SENSE
        action = agent(percept)          # line 2  DECIDE
        world.do(action)                 # line 3  ACT
        if world.finished:
            break
    return world


check_1(run_agent)
'''),
    2: ('''
# TODO Task 2: replace the three dots ... in lines 1, 2 and 3. Then run this cell.

def reflex_agent(percept):

    # TODO line 1: the condition. Is the square under the robot dirty? Use percept.dirty
    if ...:
        # TODO line 2: the action for a dirty square. An action is text, so write it in quotes.
        return ...

    # TODO line 3: otherwise pick one free direction at random. Use random.choice( ) and percept.free
    return ...


check_2(reflex_agent)                    # given: prints PASS, or the line to look at
''', '''
def reflex_agent(percept):
    if percept.dirty:                    # line 1
        return "SUCK"                    # line 2
    return random.choice(percept.free)   # line 3


check_2(reflex_agent)
'''),
    3: ('''
# TODO Task 3: replace the three dots ... in lines 1, 2 and 3. Then run this cell.

class MemoryAgent:
    def __init__(self):
        self.visited = set()             # given: squares it has been on
        self.trail = []                  # given: the moves it made, so it can walk back

    def __call__(self, percept):
        # TODO line 1: remember this square. Add percept.place to the set self.visited
        ...

        if percept.dirty:                # given: the same rule as before
            return "SUCK"

        # TODO line 2: keep direction d only if it leads to a NEW square.
        #              Write a condition with next_place(percept.place, d) and self.visited
        new = [d for d in percept.free if ...]

        if new:                          # given: there is something new, so go there
            self.trail.append(new[0])
            return new[0]

        if self.trail:                   # given: nothing new here, so walk one step back
            return OPPOSITE[self.trail.pop()]

        # TODO line 3: nothing new and no way back, so the robot has seen everything. Which action now?
        return ...


check_3(MemoryAgent)                     # given: prints PASS, or the line to look at
''', '''
class MemoryAgent:
    def __init__(self):
        self.visited = set()
        self.trail = []

    def __call__(self, percept):
        self.visited.add(percept.place)  # line 1

        if percept.dirty:
            return "SUCK"

        new = [d for d in percept.free if next_place(percept.place, d) not in self.visited]   # line 2

        if new:
            self.trail.append(new[0])
            return new[0]

        if self.trail:
            return OPPOSITE[self.trail.pop()]

        return "STOP"                    # line 3


check_3(MemoryAgent)
'''),
    4: ('''
# TODO Task 4: replace the three dots ... in lines 1, 2 and 3. Then run this cell.

def score(world):

    # TODO line 1: 10 points for every cleaned square. Use world.cleaned
    points = ...

    # TODO line 2: 1 point for every step. Use world.steps
    cost = ...

    # TODO line 3: the points minus the cost
    return ...


check_4(score)                           # given: prints PASS, or the line to look at
''', '''
def score(world):
    points = 10 * world.cleaned          # line 1
    cost = 1 * world.steps               # line 2
    return points - cost                 # line 3


check_4(score)
'''),
    5: ('''
# TODO Task 5: replace the three dots ... in lines 1 and 2. Then run this cell.

def expected(outcomes):
    total = 0
    for p, value in outcomes:            # given: one possible outcome at a time

        # TODO line 1: add the probability times the score of this outcome. Use p and value
        total = total + ...

    return total


def rational_agent(routes):
    best = None
    for name in routes:                  # given: look at every route once

        # TODO line 2: is this route better than the best one so far?
        #              Compare expected(routes[name]) with expected(routes[best])
        if best is None or ...:
            best = name

    return best


check_5(expected, rational_agent)        # given: prints PASS, or the line to look at
''', '''
def expected(outcomes):
    total = 0
    for p, value in outcomes:
        total = total + p * value        # line 1
    return total


def rational_agent(routes):
    best = None
    for name in routes:
        if best is None or expected(routes[name]) > expected(routes[best]):   # line 2
            best = name
    return best


check_5(expected, rational_agent)
'''),
    "bonus": ('''
# TODO Bonus: replace the three dots ... in line 1. Then run this cell.

class PatrolAgent(MemoryAgent):          # given: it can do everything MemoryAgent can
    def __call__(self, percept):
        action = super().__call__(percept)   # given: ask the old agent first
        if action == "STOP":

            # TODO line 1: forget all squares except this one.
            #              Make self.visited a new set that holds only percept.place
            ...

            action = percept.free[0]     # given: start a new round
            self.trail.append(action)
        return action


check_bonus(PatrolAgent)                 # given: prints PASS, or the line to look at
''', '''
class PatrolAgent(MemoryAgent):
    def __call__(self, percept):
        action = super().__call__(percept)
        if action == "STOP":
            self.visited = {percept.place}   # line 1
            action = percept.free[0]
            self.trail.append(action)
        return action


check_bonus(PatrolAgent)
'''),
}


def md(text):
    return ("markdown", text.strip())


ART = Path(__file__).resolve().parent / "chapter2" / "lab90"


def art(name, alt):
    """An infographic, stored inside the notebook. chapter2_lab90_art.py draws the PNG files."""
    data = base64.b64encode((ART / name).read_bytes()).decode("ascii")
    return ("markdown", f"![{alt}](attachment:{name})", {name: {"image/png": data}})


def code(text):
    return ("code", text.strip("\n"))


def hint(text, label="Hint"):
    return f"<details>\n<summary><b>{label}</b> (click to open)</summary>\n\n{text.strip()}\n\n</details>"


def solution(key, why):
    body = TASKS[key][1].strip().rsplit("\n\n\ncheck_", 1)[0]
    return f"<details>\n<summary><b>Solution</b> (try first, then click to open)</summary>\n\n```python\n{body}\n```\n\n**Why each line**\n\n{why.strip()}\n\n</details>"


def cells():
    return [
        md("""
# Extension: Build three agents in 90 minutes

**CMP 342 Artificial Intelligence and Neural Network, Chapter 2: Intelligent Agents**<br>
BE Software Engineering, NCIT

A robot vacuum stands in a small flat. Its body is ready, but it has no mind. You write the mind, in a few short lines at a time.

| Time | Part | Your TODO |
|---|---|---|
| 0–10 min | Start: meet the flat and the percept | run the cells and look, 1 practice TODO |
| 10–25 min | **Task 1** The loop: sense, decide, act | write 3 lines |
| 25–40 min | **Task 2** A reflex agent | write 3 lines |
| 40–58 min | **Task 3** An agent with memory | write 3 lines |
| 58–72 min | **Task 4** Measure performance and compare | write 3 lines |
| 72–85 min | **Task 5** Choose rationally when the result is uncertain | write 2 lines |
| 85–90 min | Finish: three questions and your report | short answers |

Faster than the clock? There is a bonus task at the end.
"""),
        md("""
## How to work

Go from top to bottom and run every cell with **Shift + Enter**. Where you have to do something yourself, you see the word **TODO**.

| You see | What you do |
|---|---|
| `# TODO line 1: ...` in a code cell | Read the instruction. Replace the three dots `...` **below it** with your code. |
| `# given` in a code cell | Leave this line as it is. |
| **TODO, write** | Double-click the text cell and type your answer. |
| **TODO, talk** | Discuss it with your neighbour. |
| **TODO, predict** | Say what will happen, **before** you run the next cell. |

After a task, run its cell. The check at the bottom prints one of three words:

- **PASS**: correct, go on.
- **NOT YET**: look at the line it names, change it, and run the cell again.
- **TODO**: there are still three dots in the cell.

**Stuck for three minutes?** Open the **Hint**. Still stuck after five more? Open the **Solution**, read why each line is there, and type it yourself.

You need Python 3.9 or newer and the file `vacuum_tools.py` in the same folder as this notebook. No extra libraries, no internet.

**TODO, write: your name and roll number.** *(double-click here)*
"""),
        md("## Start (0–10 min)\n\nRun the next cell first. It loads the flat, the pictures and the checks from the file `vacuum_tools.py`."),
        code("""
import random

try:
    from vacuum_tools import *
    print("Ready. The flat, the pictures and the checks are loaded.")
except ModuleNotFoundError:
    print("Put the file vacuum_tools.py into the same folder as this notebook, then run this cell again.")
"""),
        md("""
### A practice TODO

Every TODO in this notebook works like this one. Run the cell once **before** you change it. Python says `Hello, Ellipsis`, because *Ellipsis* is its name for the three dots. Then do the TODO and run the cell again.

If you read the word *Ellipsis* later in this lab, a TODO is still open.
"""),
        code(TASKS["practice"][0]),
        md("""
### Look at the flat

Dots on the floor are dust. Blue blocks are furniture. The round robot starts in the top left corner. The infographics in this lab show the same flat, with the furniture drawn as a sofa, a table, a plant and a shelf.
"""),
        code("""
world = Flat(seed=1)
picture(world, "A flat before cleaning")
"""),
        md("""
### What can the robot sense?

The robot does **not** see the flat as you do. It gets only a **percept**: what its sensors report at this moment.
"""),
        art("1_percept.png", "Two views of the same flat. You see every square. The robot senses one square: its place is (2, 0), it is dirty, and LEFT and DOWN are open. All other squares are dark."),
        md("Now read the percept of your own robot. It still stands in the top left corner, so its three answers are different."),
        code("""
percept = world.percept()

print("place:", percept.place)    # (column, row), counted from the top left corner
print("dirty:", percept.dirty)    # True or False, only for the square under the robot
print("free: ", percept.free)     # directions that are not blocked by a wall or furniture
"""),
        md("""
**TODO, talk (2 min).** Which of these can the robot know from one percept?

1. Is the square under me dirty?
2. How much dust is left in the flat?
3. Can I move right?

""" + hint("1 and 3: yes. 2: no. One percept covers one square only, so this flat is **partially observable** for the robot. Keep this in mind for Task 3.", "Answer")),
        md("""
### What can the robot do?

There are six actions, written as text: `"SUCK"`, `"LEFT"`, `"RIGHT"`, `"UP"`, `"DOWN"`, `"STOP"`. The world carries out an action with `world.do(...)`.
"""),
        code("""
world = Flat(seed=1)

world.do("RIGHT")
print("after RIGHT:", world.percept())

world.do("DOWN")      # furniture is in the way, so the robot stays where it is
print("after DOWN: ", world.percept())
"""),
        # ------------------------------------------------------------ task 1
        md("""
---
## Task 1: The loop (10–25 min)

Every agent lives in the same loop: **sense, decide, act**. Then the world has changed, and it starts again. You write this loop now, and every agent in this lab will use it.
"""),
        art("2_loop.png", "The loop between the world and the agent. Line 1 SENSE: a percept passes through a hatch in the wall to the agent. Line 2 DECIDE: the agent chooses an action. Line 3 ACT: the action goes back through a second hatch and changes the world."),
        md("""
**Line guide**

| Line | In words | Pieces you need |
|---|---|---|
| 1 SENSE | Ask the world for the percept. | `world.percept()` |
| 2 DECIDE | Give the percept to the agent. It returns an action. | `agent`, `percept` |
| 3 ACT | Tell the world to carry out the action. | `world.do(...)` |

The agent is a function: percept in, action out. You call it like any other function.

> **TODO, Task 1.** Write lines 1, 2 and 3 in the next cell. Each row of the line guide is one line of code.
>
> **Done when** the check prints `PASS     Task 1`.
"""),
        code(TASKS[1][0]),
        md(hint("""
You have already used two of the three pieces in the cells above: `world.percept()` and `world.do("RIGHT")`.

In line 3, use the variable `action` in place of `"RIGHT"`. In line 2, put `percept` between the brackets of `agent( )`.
""") + "\n\n" + solution(1, """
- **Line 1** reads the sensors. It is inside the loop because the world changes after every action, so an old percept is out of date.
- **Line 2** is the only place where a decision is made. If we swap the agent, the loop stays the same.
- **Line 3** is the only place where the world changes.
""")),
        md("""
### Try your loop

Here is the simplest agent of all. It ignores its percept and always goes right. Click the picture to play it again.
"""),
        code("""
def go_right(percept):
    return "RIGHT"


world = watch(go_right)
if world:
    world.trace(5)
"""),
        md("""
**TODO, talk (1 min).** The loop works, but the robot is useless. Which of the three steps is wrong: sense, decide or act?

""" + hint("**Decide.** The percept arrives and the action is carried out, but `go_right` never uses the percept. In the next task you write a better decision.", "Answer")),
        # ------------------------------------------------------------ task 2
        md("""
---
## Task 2: A reflex agent (25–40 min)

A **simple reflex agent** uses only the percept of this moment. It follows condition–action rules:

> **If** the square is dirty, **then** suck. **Otherwise**, move in a random free direction.
"""),
        art("3_reflex.png", "A marble run. A percept marble falls to a gate that asks: dirty? True leads to SUCK. False leads to a wheel that picks one open direction at random. A memory drawer beside it is empty."),
        md("""
**Line guide**

| Line | In words | Pieces you need |
|---|---|---|
| 1 | The condition: is this square dirty? | `percept.dirty` is already `True` or `False` |
| 2 | The action for a dirty square. | an action is text, so it needs quotes: `"..."` |
| 3 | Pick one of the free directions at random. | `random.choice(a_list)` returns one element; the list is `percept.free` |

> **TODO, Task 2.** Write lines 1, 2 and 3 in the next cell. Say the rule aloud first: *if the square is dirty, then ..., otherwise ...*
>
> **Done when** the check prints `PASS     Task 2`.
"""),
        code(TASKS[2][0]),
        md(hint("""
`if percept.dirty:` is enough. You do not need `== True`.

`random.choice(["tea", "coffee"])` returns `"tea"` or `"coffee"`. Use it with `percept.free`.
""") + "\n\n" + solution(2, """
- **Line 1** tests the condition of the rule. `percept.dirty` is `True` or `False`, so it can stand alone after `if`.
- **Line 2** leaves the function at once. Line 3 is reached only when the square is clean, so no `else` is needed.
- **Line 3** uses `percept.free`, so the robot never drives into a wall.
""")),
        md("### Watch it work\n\nChange `seed` to get another flat. Run the cell a few times: the agent moves at random, so no two runs are the same."),
        code("""
world = watch(reflex_agent, seed=1)
if world:
    world.trace(8)
"""),
        md("""
**TODO, write (2 min).** Double-click this cell and answer under the questions.

1. Did it clean the whole flat?
2. Does it ever stop by itself?
3. Follow the purple line. How often does it cross squares that are already clean?

*Your answers:*

""" + hint("""
1. Usually not. With 80 steps it often leaves one or more dirty squares.
2. Never. It has no rule for stopping, and it cannot have one: from a single percept it cannot know that the whole flat is clean.
3. Very often. It does not know where it has been.
""", "Compare your answers")),
        # ------------------------------------------------------------ task 3
        md("""
---
## Task 3: An agent with memory (40–58 min)

A **model-based agent** keeps a small picture of the world inside itself. Ours remembers two things:

- `self.visited`: the squares it has been on (a Python `set`)
- `self.trail`: the moves it made, so that it can walk back

The plan: go to a new square if there is one. If not, walk one step back. If there is nothing new and no way back, the whole flat has been seen.

It is a **class** and not a function, because a function forgets everything when it returns. An object keeps `self.visited` between two percepts. The method `__call__` lets us use the object like a function, so your loop from Task 1 still works.
"""),
        art("4_memory.png", "Four moments of the memory agent. 1: a new square, so put a LEFT card on the pile and go left. 2: a dead end, so take the top card off and do the opposite. 3: one more card back. 4: nothing new and no card left. What now?"),
        md("""
**Line guide**

| Line | In words | Pieces you need |
|---|---|---|
| 1 | Put the current square into the memory. | `self.visited.add(...)`, `percept.place` |
| 2 | Keep direction `d` only if the square it leads to is **not** in the memory. | `next_place(percept.place, d)`, `not in`, `self.visited` |
| 3 | Everything is seen. Return the right action. | one of the six actions |

> **TODO, Task 3.** Write lines 1, 2 and 3 in the next cell. Start with lines 1 and 3, they are short. Line 2 is the hard one: look at part 1 of the picture again, where the robot finds a new square.
>
> **Done when** the check prints `PASS     Task 3`. The check sends your agent through 20 flats, and it must clean all of them and stop.
"""),
        code(TASKS[3][0]),
        md(hint("""
**Line 1.** A set has the method `add`: `my_set.add(thing)`.

**Line 2.** Read it aloud: "d, for every d in the free directions, if the next place is not in visited." For example, `next_place((0, 0), "RIGHT")` is `(1, 0)`.

**Line 3.** What should a robot do when the work is finished?
""") + "\n\n" + solution(3, """
- **Line 1** updates the model of the world. It comes first, so the current square is never counted as new.
- **Line 2** combines the percept (`percept.free`) with the memory (`self.visited`). This is the difference between a reflex agent and a model-based agent.
- **Line 3** is possible only because of the memory. The reflex agent could never know that it was finished.
""")),
        md("### Watch it work, in the same flat as before"),
        code("""
world = watch(MemoryAgent, seed=1)
if world:
    world.trace(16)      # find steps 12, 14 and 15 from the infographic
"""),
        md("""
**TODO, talk (1 min).** `watch(MemoryAgent)` builds a **new** agent for every flat. What would go wrong if we used the same agent object again in a second flat?

""" + hint("Its memory would still hold the squares of the first flat. It would believe that everything is already visited, and stop too early. A memory helps only while it matches the world.", "Answer")),
        # ------------------------------------------------------------ task 4
        md("""
---
## Task 4: Measure performance (58–72 min)

Which agent is better? We cannot say before we decide **what counts as success**. That is the **performance measure**.

Ours: **10 points for every cleaned square, minus 1 point for every step**, because steps use battery.

**Line guide**

| Line | In words | Pieces you need |
|---|---|---|
| 1 | Ten points for each cleaned square. | `world.cleaned` |
| 2 | One point for each step. | `world.steps` |
| 3 | Points without the cost. | a minus sign |

> **TODO, Task 4.** Write lines 1, 2 and 3 in the next cell.
>
> **Done when** the check prints `PASS     Task 4`. Test yourself first: how many points are 5 cleaned squares in 20 steps?
"""),
        code(TASKS[4][0]),
        md(hint("Multiplication in Python is `*`. For 5 cleaned squares and 20 steps the result must be 50 - 20 = 30.") + "\n\n" + solution(4, """
- **Line 1** rewards the result we want: clean squares. It does not reward using the suction.
- **Line 2** makes wasted steps visible. Without it, a robot that wanders all day looks as good as a quick one.
- **Line 3** puts both into one number, so that agents can be compared.
""")),
        md("""
### Compare the three agents

**TODO, predict.** Which agent wins, and will any score be below zero?

*Your prediction:* *(double-click here and write)*

Then run the cell. Every agent gets the same 40 flats.
"""),
        code("""
compare({"go right": go_right, "reflex": reflex_agent, "memory": MemoryAgent}, score)
"""),
        md("""
### A bad measure

Someone suggests an easier measure: **10 points every time the suction is used**. Here is an agent that loves this measure. Run the cell and look at the columns *cleaned* and *dust left*.
"""),
        code("""
def bad_score(world):
    return 10 * world.sucks


def always_suck(percept):
    return "SUCK"


compare({"always suck": always_suck, "reflex": reflex_agent, "memory": MemoryAgent}, bad_score)
"""),
        art("5_judges.png", "Two robots, two judges. Judge A pays for clean squares and charges for steps: Tidy gets 33, Greedy gets -80. Judge B pays for every use of the suction: Tidy gets 80, Greedy gets 800 and wins."),
        md("""
**TODO, talk (1 min).** The winner leaves almost the whole flat dirty. Is that agent irrational?

""" + hint("No. It is rational for **this** measure: nothing earns more points than sucking all day. The measure is wrong, not the agent. Measure what you want in the world (clean squares), not what you think the robot should do (use the suction).", "Answer")),
        # ------------------------------------------------------------ task 5
        md("""
---
## Task 5: Choose when the result is uncertain (72–85 min)

This is the delivery robot from Simulation 2 in the lecture. It must choose a route **before** it knows what will happen. For every route it knows the possible outcomes: a probability and a score.
"""),
        code("""
#            on time      delayed      incident       each pair is (probability, score)
parcel = {
    "A main road":      [(0.61, 67), (0.27, 61), (0.12, 23)],
    "B park path":      [(0.73, 73), (0.23, 67), (0.04, 10)],
    "C service tunnel": [(0.84, 81), (0.15, 65), (0.01, 15)],
}
"""),
        md("""
The **expected score** is the average score if the robot could make the same trip very many times: *probability × score*, added up over all outcomes.

By hand for route A: 0.61 × 67 + 0.27 × 61 + 0.12 × 23 = 40.87 + 16.47 + 2.76 = **60.1**
"""),
        art("6_expected.png", "Each outcome of route A is a block of ice: the width is its probability, the height its score. The melted ice fills a tank to the level 60.1, the expected score. Route B reaches 69.1 and route C 77.9, the highest."),
        md("""
**Line guide**

| Line | In words | Pieces you need |
|---|---|---|
| 1 | Probability times score of this outcome. | `p`, `value` |
| 2 | Is the expected score of this route higher than that of the best route so far? | `expected(routes[name])`, `>`, `expected(routes[best])` |

> **TODO, Task 5.** Write line 1 in `expected` and line 2 in `rational_agent`, both in the next cell.
>
> **Done when** the check prints `PASS     Task 5`. In the cell after it, route A must get the 60.1 that we calculated by hand.
"""),
        code(TASKS[5][0]),
        md(hint("""
**Line 1.** The loop already gives you `p` and `value`. Multiply them.

**Line 2.** `routes[name]` is the list of outcomes of the route we look at now. `routes[best]` is the list of the best one so far. Compare the expected scores of these two lists with `>`.
""") + "\n\n" + solution(5, """
- **Line 1** lets a likely outcome count more than an unlikely one.
- **Line 2** compares expected scores, not best cases. `best is None` is true only for the first route, when there is nothing to compare with.
""")),
        md("### Let the agent choose, then send the robot"),
        code("""
def deliver(outcomes):
    \"\"\"One real delivery: chance picks one of the outcomes.\"\"\"
    return random.choices([value for p, value in outcomes], weights=[p for p, value in outcomes])[0]


try:
    for name in parcel:
        print(f"{name:<18} expected score {expected(parcel[name]):.1f}")
    choice = rational_agent(parcel)
    print("\\nThe agent takes:", choice)
    print("Ten deliveries: ", [deliver(parcel[choice]) for _ in range(10)])
    many = [deliver(parcel[choice]) for _ in range(10000)]
    print(f"Average of 10000: {sum(many) / len(many):.1f}")
except TypeError:
    print("Finish Task 5 first, then run this cell again.")
"""),
        md("""
Run the cell several times and look for a 65 or a 15 among the ten deliveries. In those cases the robot made the **right decision** and still had a **bad outcome**. Rational does not mean lucky, and it does not mean all-knowing.

### The same agent, another measure

Now the robot carries a hot lunch, and speed counts most. The streets and the probabilities are the same, only the scores are different.

**TODO, predict.** Which route will the agent take now, A, B or C? Then run the cell.
"""),
        code("""
lunch = {
    "A main road":      [(0.61, 72), (0.27, 57), (0.12, 45)],
    "B park path":      [(0.73, 67), (0.23, 52), (0.04, 6)],
    "C service tunnel": [(0.84, 63), (0.15, 19), (0.01, 9)],
}

try:
    expected(parcel["A main road"])      # stops here while Task 5 is not finished
    print("Parcel:", rational_agent(parcel))
    print("Lunch: ", rational_agent(lunch))
except TypeError:
    print("Finish Task 5 first, then run this cell again.")
"""),
        md("""
**TODO, talk (1 min).** You did not change the agent. Why did its choice change?

""" + hint("The performance measure changed, so the scores of the outcomes changed. An agent is rational **with respect to a measure**. Both choices are rational.", "Answer")),
        # ------------------------------------------------------------ finish
        md("""
---
## Finish (85–90 min)

**TODO, write: match your code with the words of Chapter 2.** Double-click this cell and fill the right column.

| Word | Where is it in your code? |
|---|---|
| Percept | |
| Agent program | |
| Environment | |
| Performance measure | |
| Internal state (model) | |

**TODO, write: answer in one or two sentences each.**

1. What can the memory agent do that the reflex agent can never do, and why?
2. Give an example of a bad performance measure for a software tool you use.
3. The robot took the route with the highest expected score and had an incident. Was the decision wrong?

*Your answers:*

""" + hint("""
| Word | In the code |
|---|---|
| Percept | `world.percept()` |
| Agent program | `reflex_agent`, `MemoryAgent` |
| Environment | `Flat` |
| Performance measure | `score` |
| Internal state | `self.visited` and `self.trail` |

1. It can stop when the work is finished. It knows which squares it has seen; a single percept never shows that.
2. Example: judging a support chatbot by how fast it closes chats. It can close them without solving anything.
3. No. Judge the decision by what was known at that time. The outcome was bad luck.
""", "Compare your answers")),
        md("**Your report.** Run the next cell. A task that says *not finished* still has a TODO: go back to it, or run its cell again."),
        code("report(my_name)"),
        md("**TODO, hand in.** Save the notebook (Ctrl + S) and submit it with all outputs visible."),
        # ------------------------------------------------------------ bonus
        md("""
---
## Bonus: dust that falls later

In a real flat new dust keeps falling. Run the cell. The day is longer now (160 steps), and a new square may get dusty every 10 steps.
"""),
        code("""
world = watch(MemoryAgent, seed=4, new_dust=True, limit=160, title="MemoryAgent, while new dust keeps falling")
"""),
        md("""
The memory agent stops and never sees the new dust. Its memory says "clean", but the world has moved on.

**The idea:** when the old agent wants to stop, forget everything except the current square and start a new round.

| Line | In words | Pieces you need |
|---|---|---|
| 1 | Make the memory a new set that holds only this square. | `self.visited = {...}`, `percept.place` |

> **TODO, Bonus.** Write line 1 in the next cell. **Done when** the check prints `PASS     Bonus`.
"""),
        code(TASKS["bonus"][0]),
        md(solution("bonus", """
- **Line 1** throws the old model away, because it no longer matches the world. The current square stays in it, since the robot has just seen it.
""")),
        code("""
world = watch(PatrolAgent, seed=4, new_dust=True, limit=160, title="PatrolAgent, in the same flat")
compare({"memory": MemoryAgent, "patrol": PatrolAgent}, score, new_dust=True, limit=160)
"""),
        md("""
**Think further.** Look at the score and at the dust that is left. The patrol agent has the cleaner flat. Does it also have the higher score? How would you change `score` if a clean flat matters more to you than the battery?
"""),
    ]


def build(solved=False):
    notebook = nbf.v4.new_notebook()
    answers = {student.strip("\n"): answer.strip("\n") for student, answer in TASKS.values()}
    for i, (kind, text, *meta) in enumerate(cells()):
        if kind == "markdown":
            cell = nbf.v4.new_markdown_cell(text)
            if meta:
                cell["attachments"] = meta[0]
        else:
            cell = nbf.v4.new_code_cell(answers.get(text, text) if solved else text)
        cell.id = f"lab03-{i:02d}"
        notebook.cells.append(cell)
    notebook.metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
        "course": {"code": "CMP 342", "chapter": 2},
    }
    nbf.validate(notebook)
    return notebook


def chapter_2_ninety_minute_lab():
    notebook = build()
    LAB_PATH.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(notebook, LAB_PATH)
    print(f"Created: {LAB_PATH} ({len(notebook.cells)} cells)")
    return LAB_PATH


if __name__ == "__main__":
    chapter_2_ninety_minute_lab()

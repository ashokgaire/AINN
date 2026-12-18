"""Lab 1: Explore and build an intelligent agent (45 minutes)."""
from .parts import HOW, art, checkpoint, code, fold, md, report, setup, solution, submit

NAME = "Lab_01_Explore_and_Build_an_Agent"
TASKS = {
    "# TODO practice": ('''
# TODO practice: replace the three dots with your name in quotes, for example "Sita". Then run this cell.
my_name = ...

print("Namaste,", my_name)
''', ['"Full solution"']),
    "# TODO Task 1": ('''
# TODO Task 1: replace the three dots ... in lines 1, 2 and 3. Then run this cell.

def run_robot(robot, campus):
    while not campus.finished:                   # given: again and again, until the trip is over

        # TODO line 1, SENSE: ask the campus for the percept. Use campus.percept()
        percept = ...

        # TODO line 2, DECIDE: give the percept to the robot. You get back an action.
        action = ...

        # TODO line 3, ACT: let the campus carry out the action. Use campus.do( )
        ...

    return campus


check_1(run_robot)                               # given: shows Done, or the line to look at
''', ["campus.percept()", "robot(percept)", "campus.do(action)"]),
    "# TODO Task 2": ('''
# TODO Task 2: replace the three dots ... in lines 1 and 2. Then run this cell.

def reflex_robot(percept):
    wishes = towards(percept.place, percept.goal)   # given: all four directions, the best one first

    for direction in wishes:                        # given: look at one direction after the other

        # TODO line 1: is this direction open? Look for it in percept.free
        if ...:
            # TODO line 2: then go this way. Return the direction.
            return ...

    return "STOP"                                   # given: all four directions are blocked


check_2(reflex_robot)                               # given: shows Done, or the line to look at
''', ["direction in percept.free", "direction"]),
}


def cells():
    return [
        md("""
# Lab 1: Explore and build an intelligent agent

**CMP 342 Artificial Intelligence and Neural Network, Chapter 2: Intelligent Agents**<br>
BE Software Engineering, NCIT · 45 minutes · 10 marks

In five labs you build the mind of **one robot**. It must deliver parcels on a campus that it does not know. Today it learns to see and to act. It has no memory and no plan yet.
"""),
        art("journey1", "The path of one robot through five labs. You are at lab 1: it reacts to what it senses. Lab 2: it knows what counts as success. Lab 3: it remembers, plans and compares. Lab 4: it learns from experience. Lab 5: it is tested under new conditions."),
        md("""
**After this lab you can**

- name the environment, percepts, actions, sensors and actuators of an agent,
- explain what an agent cannot know, and what follows from that,
- write the loop that every agent uses: sense, decide, act.

| Time | Part | What you do |
|---|---|---|
| 0–5 min | Start | run the setup, write your name |
| 5–19 min | **Part 1** Watch an agent | observe and predict in Simulation 1 |
| 19–32 min | **Part 2** Build the loop | write 5 short lines of Python |
| 32–39 min | **Part 3** Change the campus | make your robot fail |
| 39–45 min | Finish | your diagram, the key question, the checkpoint |
"""),
        md(HOW),
        *setup(),
        code(TASKS["# TODO practice"][0]),
        md("""
---
## Part 1: Watch an agent (5–19 min)

### Background

An **agent** gets **percepts** from its environment through **sensors**, and it changes the environment with **actions** through **actuators**. A percept is only what the sensors report at this moment. It is not the whole world.
"""),
        art("loop", "Environment, perception, decision, action, and back to the environment. The robot stands on a campus that is mostly covered by fog. Its sensors reach only the squares next to it."),
        md("""
### Observe

The next cell opens **Simulation 1** from the lecture. The robot there cleans a yard. Keep the world *Hidden obstacle trap* and press **Step** ten times. After each step, read the four panels on the right.
"""),
        code("simulator(1)"),
        md("""
**TODO 1, write.** Double-click this cell and fill in the second column. One short sentence per row.

| Question | Your answer |
|---|---|
| What is the environment? | |
| What can the agent observe? | |
| Which actions can it do? | |
| Which information does it not get? | |
| What does success mean here? | |
"""),
        md("""
### Predict, then experiment

**TODO 2, write.** Fill in the column *My prediction* for all four rows **before** you run anything. Then set up each situation in the simulation, run it, and fill in the last two columns.

| Situation | Set it up like this | My prediction | What happened | Why |
|---|---|---|---|---|
| 1. An obstacle blocks the way | World *Two rooms, one doorway*. Run. Then switch *Internal state* off and run again | | | |
| 2. The agent sees only its own square | World *Open floor*. Run with sensor range 2, then with range 0 | | | |
| 3. The information is incomplete | World *Hidden obstacle trap*, sensor range 2. Step until something surprises the agent | | | |
| 4. The agent changes the world | Any world. Step until the action is SUCK, then make one more step and compare the two percepts | | | |
"""),
        md("""
---
## Part 2: Build the loop (19–32 min)

Now you get your own robot. It stands on a campus, and it knows the **address** of the delivery (the green flag) but not the way. Everything under the grey lines is still unknown to it.
"""),
        code("""
campus = Campus("open", sees="near")       # sees="near": the sensors reach only the squares around the robot
_card(board(campus), "The campus, as the robot knows it at the start")

percept = campus.percept()
print("place:", percept.place)             # (column, row), counted from the top left corner
print("goal: ", percept.goal)              # the address of the delivery
print("free: ", percept.free)              # directions that are open: N, E, S, W
print("bump: ", percept.bump)              # did the last move hit something?
""".replace("_card(board(campus), \"The campus, as the robot knows it at the start\")", 'look("open", "The campus, as the robot knows it at the start", sees="near")')),
        md("""
### Task 1: the loop

| Line | In words | Pieces you need |
|---|---|---|
| 1 SENSE | Ask the campus for the percept. | `campus.percept()` |
| 2 DECIDE | Give the percept to the robot. It returns an action. | `robot`, `percept` |
| 3 ACT | Let the campus carry out the action. | `campus.do(...)` |

A robot is a function here: a percept goes in, an action comes out.

> **TODO, Task 1.** Write lines 1, 2 and 3. **Done when** the check shows **Done**.
"""),
        code(TASKS["# TODO Task 1"][0]),
        md(fold("Hint", "You have used `campus.percept()` in the cell above. In line 2, call `robot` like any other function and put `percept` between its brackets. In line 3, put `action` between the brackets.")
           + "\n\n" + solution(TASKS["# TODO Task 1"], """
- **Line 1** stands inside the loop, because the world changes after every action. An old percept is out of date.
- **Line 2** is the only place where something is decided. With another robot, the loop stays the same.
- **Line 3** is the only place where the world changes.
""")),
        md("""
### Task 2: a robot that reacts

A **simple reflex agent** uses only the percept of this moment. Your rule: *take the first direction on the wish list that is open.*

`towards(place, goal)` gives you the wish list. If the goal is in the east, the list starts with `"E"`.

| Line | In words | Pieces you need |
|---|---|---|
| 1 | Is this direction open? | `direction`, `in`, `percept.free` |
| 2 | Then go this way. | `return` sends the action back to the loop |

> **TODO, Task 2.** Write lines 1 and 2. **Done when** the check shows **Done**.
"""),
        code(TASKS["# TODO Task 2"][0]),
        md(fold("Hint", "`\"E\" in (\"N\", \"E\")` is `True`. Write the same with `direction` and `percept.free`. The action is the direction itself, so line 2 returns the variable `direction`, without quotes.")
           + "\n\n" + solution(TASKS["# TODO Task 2"], """
- **Line 1** compares the wish with the percept. This is the condition of a condition–action rule.
- **Line 2** leaves the function at once, so the first open direction wins. The order of the wish list decides what “best” means.
""")),
        md("Watch your robot. The grey squares open up when its sensors reach them. Click the picture to play it again."),
        code("""
trip = watch(reflex_robot, "open", "My reflex robot", sees="near")
if trip:
    trip.trace(6)
"""),
        md("""
---
## Part 3: Change the campus (32–39 min)

The robot stays the same now, and you change the environment. Each sign is one square: `.` free, `#` wall, `S` start, `G` goal.

> **TODO 3.** Replace some dots with `#` so that your robot **never arrives**, although a way to the goal exists. Run the cell after every change. **Done when** the check shows **Done**. Then try it with fewer walls. Who in your row needs the fewest?
"""),
        code('''
# TODO 3: change some dots to # and run this cell again.
my_campus = """
..........
..........
..........
S........G
..........
..........
..........
"""

watch(reflex_robot, my_campus, "My reflex robot on my campus")
check_campus(my_campus, reflex_robot)
'''),
        md(fold("Hint", "Think of the shape of the letter U, or of a dead end: the robot must walk *away* from the goal to get out. What would the robot have to remember?")
           + "\n\n" + fold("One solution with only two walls", """
```text
....#.....      the wall squares are (4, 3) and (4, 4)
```

Put one `#` directly in the way and one below it. At the wall the robot steps south, because south comes next on its wish list. There the way east is blocked too, and north brings it closer to the goal again. So it goes up and down for ever. Its percepts repeat, so its actions repeat.
""")),
        md("""
**TODO 4, write.** What did the robot perceive when it got stuck, and why did it choose the same action again?

*Your answer:*
"""),
        md("""
---
## Finish (39–45 min)

### Your diagram

> **TODO 5.** Describe the loop of **your delivery robot** in five short texts. Run the cell. It draws your diagram.
"""),
        code('''
# TODO 5: write a short text in quotes in every line. Then run this cell.
draw_loop(
    environment=...,     # what surrounds the robot?
    percept=...,         # what do its sensors report?
    decision=...,        # how does it choose?
    action=...,          # what can it do?
    change=...,          # what is different after the action?
)
'''),
        md("""
**TODO 6, write.** Explain your diagram in three or four sentences. Use the words *percept*, *action* and *environment*.

*My explanation:*

**TODO 7, the key question.** Can an agent be intelligent if it cannot observe the entire environment? Give a reason and one example from everyday life.

*My answer:*
"""),
        *checkpoint(1),
        md("""
**TODO 8, reflect.** Two sentences are enough.

- *The most important thing I learned:*
- *One thing this robot cannot do yet:*
"""),
        report("Lab 1", ["Task 1", "Task 2", "Your campus", "Your diagram"]),
        submit("the table and the predictions from Part 1, your three code cells with their outputs, your campus, the diagram with its explanation, and your answers", [
            ("Observation table (TODO 1)", 2), ("Predictions, results and reasons (TODO 2)", 3), ("Loop and reflex robot (Tasks 1 and 2)", 2), ("A campus that defeats the robot, with the reason (TODO 3 and 4)", 1), ("Diagram, explanation and key question (TODO 5 to 7)", 2)],
            "**Next:** in Lab 2 you decide what a *good* delivery is. Without that, nobody can say whether a robot is good."),
    ]


TEXT = [
    ("**TODO 1, write.**", """
| Question | Answer |
|---|---|
| What is the environment? | A yard with 8 × 8 squares, walls, one hidden obstacle and dirt. |
| What can the agent observe? | Its position, dirt and walls up to two squares away, and whether it bumped. |
| Which actions can it do? | Move north, east, south or west, and SUCK. |
| Which information does it not get? | Squares outside its sensor range, and the hidden obstacle at (3,3), even when it is close. |
| What does success mean here? | All dirt is gone, with few actions (−1 each) and few collisions (−5 each). |
"""),
    ("**TODO 2, write.** Fill in", """
| Situation | What happened | Why |
|---|---|---|
| 1. An obstacle blocks the way | With memory it finds the doorway and cleans everything in 25 actions, without a collision. Without memory it is still busy after 120 actions, and 3 dirty squares are left. | The wall is in the percept, so it never hits it. Without internal state it forgets which squares it has already seen and goes back and forth. |
| 2. The agent sees only its own square | Range 2: 28 actions, 12 points. Range 0: 58 actions, −18 points. | It notices dirt only when it stands on it, so it must visit nearly every square. |
| 3. The information is incomplete | In step 5 it hits an obstacle at (3,3) that was in no percept. After that it walks around it. | The sensors do not react to this obstacle. The bump is new information, and the memory keeps it. |
| 4. The agent changes the world | Before: *dirt here yes*. After SUCK: *dirt here no*. | The action changed the environment, and the next percept shows the new state. |
"""),
    ("**TODO 4, write.** What did", "In front of the wall the percept says that east is closed and south is open. One square further south, east is closed too and north is open. The two percepts follow each other for ever. A reflex robot has only this percept, so the same percept always gives the same action. It cannot notice that it was there before."),
    ("**TODO 6, write.** Explain", """
**TODO 6.** The campus is the environment. The sensors give the robot a percept: where it is, where the goal is, and which of the four directions are open. The program takes the first open direction that leads towards the goal. The wheels carry out this action, the robot stands on a new square, and the environment gives it a new percept.

**TODO 7.** Yes. An agent is judged by what it does with the information it has. A taxi driver cannot see behind the next corner and still drives well, because the driver remembers the streets and slows down when the view is blocked. Less information makes the task harder, so memory, new percepts and careful actions become more important.
"""),
    ("**TODO 8, reflect.**", """
- *Learned:* the percept is not the world. The same rule works on one campus and fails on another.
- *Cannot do yet:* it does not remember where it was, so it cannot leave a dead end.
"""),
]
CODE = [
    ('''my_campus = """
..........
..........
..........
S........G
..........
..........
..........
"""''', '''my_campus = """
..........
..........
..........
S...#....G
....#.....
..........
..........
"""'''),
    ('''    environment=...,     # what surrounds the robot?
    percept=...,         # what do its sensors report?
    decision=...,        # how does it choose?
    action=...,          # what can it do?
    change=...,          # what is different after the action?''', '''    environment="The campus: paths, buildings and the delivery address",
    percept="My place, the address, and which of the four directions are open",
    decision="Take the first open direction that leads towards the address",
    action="Drive one square north, east, south or west, or stop",
    change="The robot stands on a new square, so the next percept is different",'''),
]

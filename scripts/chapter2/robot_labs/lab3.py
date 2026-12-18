"""Lab 3: Compare five agent architectures (75 minutes)."""
from .parts import HOW, art, checkpoint, code, fill, fold, md, narrow, report, setup, solution, submit

NAME = "Lab_03_Five_Agent_Architectures"
TASKS = {
    "# TODO practice": ('''
# TODO practice: replace the three dots with your name in quotes. Then run this cell.
my_name = ...

print("Namaste,", my_name)
''', ['"Full solution"']),
    "# TODO Task 1": ('''
# TODO Task 1: replace the three dots ... Then run this cell.

def reflex_robot(percept):
    if percept.coins:                                # given: is there a coin on a square next to me?
        # TODO line 1: go to it. percept.coins is a list of directions. Take the first one: percept.coins[0]
        return ...

    for direction in towards(percept.place, percept.goal):   # given: your rule from Lab 1
        if direction in percept.free:
            return direction
    return "STOP"


check_1(reflex_robot)                                # given: shows Done, or the line to look at
''', ["percept.coins[0]"]),
    "# TODO Task 2": ('''
# TODO Task 2: replace the three dots ... Then run this cell.

class MemoryRobot:
    def __init__(self):
        self.visits = Counter()                      # given: how often was I on each square?

    def __call__(self, percept):
        self.visits[percept.place] += 1              # given: remember this square
        if percept.coins:
            return percept.coins[0]

        def points(direction):                       # given: a LOW number is good
            square = next_square(percept.place, direction)
            # TODO line 2: three points for each visit to this square. Use self.visits[square]
            return ... + distance(square, percept.goal)

        return min(percept.free, key=points)         # given: the direction with the lowest number


check_2(MemoryRobot)                                 # given: shows Done, or the line to look at
''', ["3 * self.visits[square]"]),
    "# TODO Task 3": ('''
# TODO Task 3: replace the three dots ... Then run this cell.

class GoalRobot:
    def __init__(self):
        self.map = Map()                             # given: its own map, empty at first

    def __call__(self, percept):
        self.map.add(percept)                        # given: put everything it sees on the map
        path = shortest_path(self.map, percept.place, percept.goal)   # given: for example ["N", "N", "E", "E"]

        # TODO line 3: do only the first step of the path. In the next round it plans again.
        return ...


check_3(GoalRobot)                                   # given: shows Done, or the line to look at
''', ["path[0]"]),
    "# TODO Task 4": ('''
# TODO Task 4: replace the three dots ... Then run this cell.

class UtilityRobot:
    def __init__(self, cost=1, slip=0):
        self.map, self.cost, self.slip = Map(), cost, slip   # given: it knows what a step costs and how slippery it is

    def __call__(self, percept):
        self.map.add(percept)
        plans = make_plans(self.map, percept, self.cost, self.slip)   # given: straight to the goal, or past some coins

        # TODO line 4: the utility of a plan is what it earns minus what it costs. Use plan.value and plan.cost
        best = max(plans, key=lambda plan: ...)

        return best.path[0]                          # given: the first step of the best plan


check_4(UtilityRobot)                                # given: shows Done, or the line to look at
''', ["plan.value - plan.cost"]),
    "# TODO Task 5": ('''
# TODO Task 5: replace the three dots ... Then run this cell.

class LearningRobot:
    Q = {}                                           # given: its experience. practise() fills it

    def __call__(self, percept):
        unknown = {"N": 0, "E": 0, "S": 0, "W": 0}
        guesses = self.Q.get((percept.place, percept.taken), unknown)   # given: for example {"N": -4, "E": 7.5}

        # TODO line 5: take the direction with the highest guess. Use guesses[direction]
        return max(guesses, key=lambda direction: ...)


check_5(LearningRobot)                               # given: shows Done, or the line to look at
''', ["guesses[direction]"]),
}


def part(number):
    """The folded solution of one robot: only its own lines, without the check."""
    body = fill(*TASKS[f"# TODO Task {number}"]).split("\n\n\ncheck_")[0]
    return f"```python\n{narrow(body)}\n```"


def cells():
    return [
        md("""
# Lab 3: Compare five agent architectures

**CMP 342 Artificial Intelligence and Neural Network, Chapter 2: Intelligent Agents**<br>
BE Software Engineering, NCIT · 75 minutes · 25 marks

The same robot, the same campus, five different minds. Which one is the best? That is the wrong question. In this lab you find out **when** each one is the best.
"""),
        art("journey3", "The path of one robot through five labs. You are at lab 3: it remembers, plans and compares."),
        md("""
**After this lab you can**

- describe how a simple reflex, a model-based, a goal-based, a utility-based and a learning agent decide,
- predict which of them fails in a given environment, and explain why,
- write the one line of code that makes each of them different,
- compare agents fairly: same campus, same measure, more than one run.

| Time | Part | What you do |
|---|---|---|
| 0–10 min | **Part 1** Predict | five predictions before anything runs |
| 10–45 min | **Part 2** Six experiments | guided mode of Simulation 4, about 6 minutes each |
| 45–62 min | **Part 3** Five lines of code | one line for each robot, then your own race |
| 62–70 min | **Part 4** Look inside one decision | the decision inspector |
| 70–75 min | Finish | your conclusion, the checkpoint |

**Short of time?** Do the experiments A, B, E and F in class, and C and D at home.
"""),
        md(HOW),
        *setup("It also opens Simulation 4 inside this notebook."),
        code(TASKS["# TODO practice"][0]),
        md("""
---
## Part 1: Predict (0–10 min)

### Background

| Robot | How it decides |
|---|---|
| **R** Simple reflex | It looks only at the percept of this moment. |
| **M** Model-based | It also remembers where it was. |
| **G** Goal-based | It plans a way to the goal and takes the first step. |
| **U** Utility-based | It compares plans: what does each one earn, and what does it cost? |
| **L** Learning | It takes the move that paid off before. |

The measure is the same for all: **+50** for the goal, **+15** for a coin, **−1** for each step, **−5** for a bump, **−4** for a hazard. On slippery ground a fall in a hazard costs **−20** more.

**TODO 1, write.** Answer before you run anything. Guessing is allowed, leaving a row empty is not.

| Question | My prediction | Because |
|---|---|---|
| Which agent might get stuck in a loop? | | |
| Which agent can remember places it has visited? | | |
| Which agent can plan a route to the goal? | | |
| Which agent can compare rewards with costs? | | |
| Which agent can improve through experience? | | |
"""),
        md("""
---
## Part 2: Six experiments (10–45 min)

The next cell opens Simulation 4 in **guided mode**. For each experiment A to F:

1. **Observe** the campus.
2. **Predict**: click an answer. The run starts only after that.
3. **Experiment**: follow the steps.
4. **Explain**: read the explanation, then write your own sentence in the table below.

After every run, press **Save this run** under *My results*. You need the numbers in a moment.
"""),
        code("simulator(4)"),
        md("""
**TODO 2, write.** One row per experiment. The last column counts most: say what the agent *knew* and why it decided as it did.

| Experiment | My prediction | What happened | Why |
|---|---|---|---|
| A The U-shaped trap | | | |
| B A coin away from the route | | | |
| C Every step costs more | | | |
| D A dangerous shortcut | | | |
| E Only the next squares | | | |
| F Practice | | | |
"""),
        md("""
**TODO 3, paste.** In the simulation, press **Copy for my notebook**. Then double-click this cell and paste below this line. A table with all your runs appears.

*(paste here)*
"""),
        md("""
---
## Part 3: Five lines of code (45–62 min)

Now you write these minds yourself. Every robot below is complete **except for one line**, the line that makes it what it is. Your robots must get the same numbers as the ones in Simulation 4.

### Simple reflex: a rule on the percept

> **TODO, Task 1.** Write line 1.
"""),
        code(TASKS["# TODO Task 1"][0]),
        md("""
### Model-based: a memory

This robot gives every open direction a number: the distance to the goal, plus a punishment for squares it already knows. It takes the **lowest** number.

> **TODO, Task 2.** Write the first half of line 2.
"""),
        code(TASKS["# TODO Task 2"][0]),
        md("""
### Goal-based: a plan

`shortest_path` finds the way with the fewest steps on the robot's own map. How it searches is the topic of Chapter 3.

> **TODO, Task 3.** Write line 3.
"""),
        code(TASKS["# TODO Task 3"][0]),
        md("""
### Utility-based: plans with a price

`make_plans` returns a list of plans. Each plan has `plan.value` (points it will collect) and `plan.cost` (points it expects to pay, also for possible falls).

> **TODO, Task 4.** Write line 4.
"""),
        code(TASKS["# TODO Task 4"][0]),
        md("""
### Learning: experience

After practice, the robot has a guess for every direction on every square: how many points will follow? In Lab 4 you write the practice yourself.

> **TODO, Task 5.** Write line 5.
"""),
        code(TASKS["# TODO Task 5"][0]),
        md(fold("Hint for all five lines", """
1. A list starts at 0, so the first direction is `percept.coins[0]`.
2. `self.visits[square]` is a number. Multiply it by 3.
3. `path` is a list of directions, and you need its first element.
4. Earns minus costs: two names with a minus sign between them.
5. `guesses` is a dictionary. `guesses["E"]` is the guess for east. Here the key is the variable `direction`.
""") + "\n\n" + fold("Solution and the reason for each line", "\n\n".join([
            part(1), "**Line 1** is a condition–action rule. It uses nothing but the percept of this moment.",
            part(2), "**Line 2** uses the memory. A square that was visited twice costs 6 extra points, so the robot walks away from a dead end.",
            part(3), "**Line 3** does only one step. If the next percept shows something new, the robot makes a better plan.",
            part(4), "**Line 4** is the difference to the goal-based robot. Two plans can both reach the goal, and one can still be better.",
            part(5), "**Line 5** has no map and no plan. Everything it knows is in the guesses."]))),
        md("""
### Your race

All five robots start on the campus of experiment A. The learning robot practises first. Compare the table with your saved run A or F.
"""),
        code('''
robots = {
    "Simple reflex": reflex_robot,
    "Model-based": MemoryRobot,
    "Goal-based": GoalRobot,
    "Utility-based": UtilityRobot,
    "Learning": LearningRobot,
}

race_all(robots, "trap");
'''),
        md("""
> **TODO 4.** Run the next cell with other settings. Maps: `"trap"`, `"coins"`, `"hazard"`, `"maze"`, `"open"`. Settings: `cost=3`, `slip=0.2`, `sees="near"` (only the next squares). Find **one campus on which the model-based robot beats the goal-based robot**.
"""),
        code('''
# TODO 4: change the map and the settings
race_all(robots, "trap", cost=3);
'''),
        md("""
**TODO 5, write.** Which campus and settings did you find, and why does the model-based robot win there?

*My answer:*
"""),
        md("""
---
## Part 4: Look inside one decision (62–70 min)

Go back to Simulation 4 and choose **Free play**. Take any campus, click one agent, and press **Step** until it makes an interesting decision. Read the **Decision inspector**.

**TODO 6, write.** Do this for **two different agents** on the same square if you can.

| Question | Agent 1: | Agent 2: |
|---|---|---|
| What did it perceive? | | |
| What did it know besides the percept? | | |
| Which actions were possible? | | |
| Why did it choose this one? | | |
| What happened next? | | |
"""),
        md("""
### A challenge without steps

**TODO 7.** In Simulation 4, open **Challenge mode** and solve **one** of the five problems. Build the campus yourself, write the explanation there, and check it. Then write your solution here.

*The problem:*

*How I built the campus, and why it works:*
"""),
        md("""
---
## Finish (70–75 min)

**TODO 8, conclude.** Complete the sentences with what you measured.

- *A simple reflex agent is enough when*
- *Memory helps when*
- *Planning helps when*
- *Utility helps when*
- *Learning helps when*

**TODO 9.** A friend says: “The utility-based agent is always the best one.” Answer with one of your own results.

*My answer:*
"""),
        *checkpoint(3),
        md("""
**TODO 10, reflect.**

- *My prediction that was most wrong, and what I learned from it:*
- *One limit of this comparison:*
"""),
        report("Lab 3", ["Reflex robot", "Memory robot", "Goal robot", "Utility robot", "Learning robot"]),
        submit("your predictions, the table of the six experiments, the pasted results, five robots with the race, the inspector table and your conclusion", [
            ("Predictions with a reason, written before the runs (TODO 1)", 3), ("Six experiments: results and explanations (TODO 2 and 3)", 9), ("Five decision lines and the race (Tasks 1 to 5, TODO 4 and 5)", 6), ("Two decisions, step by step (TODO 6)", 3), ("Challenge and conclusion (TODO 7 to 9)", 4)],
            "**Next:** in Lab 4 you write the practice of the learning robot."),
    ]


TEXT = [
    ("**TODO 1, write.** Answer before", """
| Question | What the runs show |
|---|---|
| Stuck in a loop? | The **simple reflex** agent. The same percept gives the same action. An untrained learning agent also fails at first, because it moves at random. |
| Remembers places? | The **model-based** agent. In this simulation, G and U also keep a map of what they have seen. |
| Plans a route? | The **goal-based** and the **utility-based** agent. |
| Compares rewards with costs? | The **utility-based** agent. |
| Improves through experience? | The **learning** agent. |
"""),
    ("**TODO 2, write.** One row", """
| Experiment | What happened | Why |
|---|---|---|
| A The U-shaped trap | R stays at the wall (60 steps, −60). M 17 steps, 33 points. G and U 13 steps, 37 points. | R has only the percept, and the percept repeats. M sees that it was here before. G and U see the trap on the map and never enter it. |
| B A coin away from the route | U brings 2 coins: 21 steps, 59 points. M finds one by chance: 15 steps, 50. G takes the shortest way: 13 steps, 37. | For G every way to the goal is equally good, and it takes the shortest. U adds up what a way earns and costs. |
| C Every step costs more | With cost 3, U takes only 1 coin: 15 steps, 20 points. G gets 11. | The second coin needs 6 more steps. 6 × 3 = 18 points is more than the 15 points of the coin. |
| D A dangerous shortcut | In the average of 20 runs U gets about 26 to 28 points, G and R about 10. U never walks through the water. | U multiplies the damage of a fall by its probability. G only counts steps. In a single run G can be lucky. |
| E Only the next squares | G and U fall from 37 to 31 points. M keeps 33 and is now the best. | Without the map, the planners assume that unknown squares are free. They walk into the trap and must turn round. |
| F Practice | Before: about −100. After 100 practice runs: 13 steps, 37 points, as good as G. | It learned from points which move pays off on which square. It has no map, so this works only on this campus. |
"""),
    ("**TODO 5, write.** Which campus", "For example `race_all(robots, \"open\")`: the model-based robot gets 50 points and the goal-based robot 35. A coin lies next to the way of the model-based robot, and its rule picks it up. The goal-based robot ignores coins. Another example is `race_all(robots, \"trap\", sees=\"near\")`: 33 against 31, because the planner walks into the trap that it cannot see. With the map of the trap, the planner wins again: 37 against 33."),
    ("**TODO 6, write.** Do this", """
Example: the campus *U-shaped trap* with the known map.

| Question | Agent 1: simple reflex, at (4,3) | Agent 2: goal-based, at (1,3) |
|---|---|---|
| What did it perceive? | The goal is 4 squares east. East is a wall, north, south and west are free. | The goal is 7 squares east. All four directions are free. |
| What did it know besides the percept? | Nothing. | The map with all walls. |
| Which actions were possible? | N, S, W | N, E, S, W |
| Why did it choose this one? | East is blocked, so it takes the first free direction clockwise: south. | Its plan around the wall has 13 steps and starts with north. |
| What happened next? | One square further south the percept sends it back north. | It planned again and followed the same plan to the goal. |
"""),
    ("**TODO 7.** In Simulation 4", """
*The problem:* Safe on slippery ground.

*Solution:* Two hazards on the straight way between start and goal, and a slip probability of 20%. G takes the shortest way through the water. For U, each hazard square costs 4 + 20 × 0.4 = 12 points on average, and the way around costs only two more steps. So U stays dry.
"""),
    ("**TODO 8, conclude.**", """
**TODO 8.**

- *A simple reflex agent is enough when* the percept contains everything that the decision needs, for example on an open campus without dead ends.
- *Memory helps when* the robot sees only a small part of the world and could come back to the same place.
- *Planning helps when* the robot has a map and the way to the goal is not obvious.
- *Utility helps when* several ways reach the goal and they differ in cost, risk or reward.
- *Learning helps when* nobody can give the robot a map or rules, and it may practise safely.

**TODO 9.** No. In experiment E the utility-based agent got 31 points and the model-based agent 33. It had a good method but not the information that the method needs. It is also slower to compute, and its result is only as good as the costs and probabilities that we give it.
"""),
    ("**TODO 10, reflect.**", """
- *Most wrong:* for example “G always beats M”. It did, as long as it had the map.
- *One limit:* five small campuses, one goal and one measure. With another reflex rule or another utility function the ranking could be different.
"""),
]
CODE = [('# TODO 4: change the map and the settings\nrace_all(robots, "trap", cost=3);', '# two campuses on which the model-based robot beats the goal-based robot\nrace_all(robots, "open");\nrace_all(robots, "trap", sees="near", pictures=False);')]

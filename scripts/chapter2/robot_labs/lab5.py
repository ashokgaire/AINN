"""Lab 5: Evaluate an agent and solve a challenge (45 minutes, in groups)."""
from .parts import HOW, art, checkpoint, code, fold, md, setup, submit

NAME = "Lab_05_Agent_Evaluation_and_Challenge"
TASKS = {
    "# TODO Challenge 1": ('''
# TODO Challenge 1: the robot sees only the next squares. Which architecture can do this?

# TODO line 1: put at least two architectures in the brackets.
#              Ready to use: ReflexRobot, ModelRobot, GoalRobot
architectures = [ReflexRobot]

test_1(architectures)
''', []),
    "# TODO Challenge 2": ('''
# TODO Challenge 2: fast or safe? First decide who waits for the parcel.

def my_measure(trip):
    # TODO line 1: how many points does one step cost for your customer, and one fall? Change the two numbers.
    return 50 - 1 * trip.steps - 1 * trip.falls


class CarefulRobot:                                  # given: it takes the cheapest way
    danger = 0

    def __init__(self):
        self.map = Map()

    def __call__(self, percept):
        self.map.add(percept)
        price = lambda square: 1 + (self.danger if square in self.map.hazards else 0)   # the price of one square
        return cheapest_path(self.map, percept.place, percept.goal, price)[0]


# TODO line 2: compare at least three values of danger between 0 and 20
test_2(CarefulRobot, my_measure, danger=[0])
''', []),
    "# TODO Challenge 3": ('''
# TODO Challenge 3: this robot has a memory, but it does not use it.

class MyRobot:
    def __init__(self):
        self.visits = Counter()                      # given: how often was I on each square?

    def __call__(self, percept):
        self.visits[percept.place] += 1              # given: remember this square

        def points(direction):                       # given: the robot takes the direction with the LOWEST number
            square = next_square(percept.place, direction)
            # TODO line 1: make squares expensive that it knows already. Use self.visits[square] and a weight of your choice.
            return distance(square, percept.goal)

        return min(percept.free, key=points)


test_3(MyRobot)
''', []),
    "# TODO Challenge 4": ('''
# TODO Challenge 4: glass walls are invisible to the sensors. This robot never learns from a bump.

class MyRobot:
    def __init__(self):
        self.map = Map()
        self.target = None                           # given: the square it wanted to reach with its last move

    def __call__(self, percept):
        self.map.add(percept)

        # TODO lines 1 and 2: if there was a bump, put self.target on the map as a wall.
        #                     Use percept.bump and self.map.walls.add( )

        path = shortest_path(self.map, percept.place, percept.goal)
        if not path:
            return "STOP"
        self.target = next_square(percept.place, path[0])
        return path[0]


test_4(MyRobot)
''', []),
    "# TODO Challenge 5": ('''
# TODO Challenge 5: these settings waste the practice. Change them so that 10 of 10 robots arrive.

settings = {
    "tries": 100,          # practice runs, 100 at most
    "alpha": 0.05,         # TODO line 1: how much it believes each surprise, from 0 to 1
    "curiosity": 0.9,      # TODO line 2: how often it tries a random move, from 0 to 1
}

test_5(settings)
''', []),
    "# TODO poster": ('''
# TODO poster: replace the three dots with short texts in quotes. Then run this cell.

poster(
    group        = ...,        # the names in your group
    challenge    = ...,        # the problem in one sentence
    architecture = ...,        # the architecture you chose, and why
    measure      = ...,        # what is success?
    result       = ...,        # two numbers: before and after
    limitation   = ...,        # the condition in which it still fails
)
''', ['"Group 3: Full solution"', '"The sensors do not see glass walls, and the robot runs into them again and again."',
      '"Goal-based with its own map. It can plan, so it only needs to know where the glass is."',
      '"Trips that arrive, out of 20 campuses with 5 glass walls."', '"Before: 4 of 20 trips arrive. After: 20 of 20."',
      '"On slippery ground a bump can come from a slip. Then it draws walls that do not exist, and only 7 of 20 arrive."']),
}


# the solution of every challenge: (text in the starter code, text in the solved code)
CHANGES = {
    1: [("architectures = [ReflexRobot]", "architectures = [ReflexRobot, ModelRobot, GoalRobot]")],
    2: [("50 - 1 * trip.steps - 1 * trip.falls", "50 - 1 * trip.steps - 40 * trip.falls      # a hospital waits for medicine"), ("danger=[0])", "danger=[0, 1, 3, 12])")],
    3: [("            return distance(square, percept.goal)", "            return 3 * self.visits[square] + distance(square, percept.goal)")],
    4: [("        #                     Use percept.bump and self.map.walls.add( )\n", "        #                     Use percept.bump and self.map.walls.add( )\n        if percept.bump:\n            self.map.walls.add(self.target)\n")],
    5: [('"alpha": 0.05, ', '"alpha": 0.5,  '), ('"curiosity": 0.9, ', '"curiosity": 0.2, ')],
}


def challenge(number, name, level, story, hint, lines, why):
    key = f"# TODO Challenge {number}"
    return [md(f"""
---
### Challenge {number}: {name}

*{level}*

{story}
"""),
            code(TASKS[key][0]),
            md(fold("Hint", hint) + "\n\n" + fold("Solution", f"```python\n{lines}\n```\n\n{why}"))]


def cells():
    return [
        md("""
# Lab 5: Evaluate an agent and solve a challenge

**CMP 342 Artificial Intelligence and Neural Network, Chapter 2: Intelligent Agents**<br>
BE Software Engineering, NCIT · 45 minutes · 15 marks · groups of three or four

Five robots are in the repair shop. Each one works, and each one fails at its job. Your group takes **one** of them, finds out why it fails, repairs it, and shows where it still fails.
"""),
        art("journey5", "The path of one robot through five labs. You are at lab 5: it is tested and repaired."),
        md("""
**After this lab you can**

- choose an architecture for a problem and give a reason,
- define a performance measure **before** you test,
- improve an agent and prove it with numbers,
- test it under new conditions and say honestly where it fails.

| Time | Part | What your group does |
|---|---|---|
| 0–5 min | Start | form the groups, run the setup |
| 5–12 min | **Part 1** Choose | pick a challenge, watch the robot fail, predict |
| 12–27 min | **Part 2** Repair | change the code, test, improve |
| 27–33 min | **Part 3** Limits | test new conditions, fill in the poster |
| 33–43 min | **Part 4** Present | two minutes for each group |
| 43–45 min | Finish | checkpoint and reflection |
"""),
        md(HOW),
        *setup(),
        md("""
---
## Part 1: Choose (5–12 min)

| | Challenge | What is wrong | Level |
|---|---|---|---|
| 1 | Unknown maze | It sees only the next squares and gets lost. | easy |
| 2 | Speed against safety | It is fast and falls into the water. | medium |
| 3 | The robot that loops | It walks in circles in a dead end. | medium |
| 4 | Incomplete information | It runs into glass that its sensors do not see. | harder |
| 5 | Improve through learning | It practises a lot and learns nothing. | medium |

**Observe:** go to your challenge in Part 2 and run its cell **without** changing it. Click the picture to see the failed trip again.

**TODO 1, write** together, before you change any code.

| Question | Our answer |
|---|---|
| Which challenge do we take? | |
| Observe: what does the robot do, and at which point does it go wrong? | |
| Which architecture is it now? Which one does the problem need, and why? | |
| Our performance measure: what exactly counts as success? | |
| Predict: what will change, and by how much? | |
"""),
        md("""
---
## Part 2: Repair (12–27 min)

Work only on **your** challenge. The test cell shows two kinds of rows: the conditions you repair the robot for, and rows with **NEW**. The new conditions are for Part 3.

**TODO 2, write** one line for every version you test.

| Version | What we changed | Result | What we learned |
|---|---|---|---|
| 0 | nothing | | |
| 1 | | | |
| 2 | | | |
"""),
        *challenge(1, "The unknown maze", "Easy. Goal: at least 18 of 20 mazes.",
                   "The robot enters a building for the first time. It knows the address of the goal but has no map, and it sees only the squares next to it. A rule for this moment is not enough.",
                   "Compare what each architecture keeps between two percepts. The reflex robot keeps nothing.",
                   "architectures = [ReflexRobot, ModelRobot, GoalRobot]",
                   "The reflex robot arrives in half of the mazes. The model-based robot remembers its squares and arrives in all 20, with about 21 steps. The goal-based robot draws its own map, plans again after every percept, and needs only about 17 steps."),
        *challenge(2, "Speed against safety", "Medium. Goal: the best value of danger for your customer.",
                   "The ground is wet and the short way leads through water. Every step through water can end in a fall. Is the fast robot or the safe robot better? That depends on who waits. Choose a customer, for example a **hospital** that waits for medicine or a **student** who waits for a hot pizza, and write the measure for this customer.",
                   "For the hospital a broken parcel is terrible, so one fall should cost a lot, for example 40. For the pizza every step counts, for example 3. The best value of `danger` follows from your measure.",
                   "return 50 - 1 * trip.steps - 40 * trip.falls          # line 1, for a hospital\ntest_2(CarefulRobot, my_measure, danger=[0, 1, 3, 12])   # line 2",
                   "For the hospital, `danger = 12` is the best on wet ground: about 19 steps and almost no falls. With `50 - 3 * trip.steps - 5 * trip.falls` for the pizza, `danger = 0` wins. The robot is the same, and only the measure is different."),
        *challenge(3, "The robot that loops", "Medium. Goal: 20 of 20 campuses with few extra steps.",
                   "This robot always walks to the square that is nearest to the goal. In a dead end it goes one step back and then in again, until the time is over. It counts its visits but does not use the numbers.",
                   "The robot takes the direction with the lowest number. A square should become more expensive with every visit: a weight times `self.visits[square]`, plus the distance. Try the weights 0.5, 1 and 3.",
                   "            return 3 * self.visits[square] + distance(square, percept.goal)",
                   "With weight 0 the robot arrives in 6 of 20 campuses, with any of the three weights in all 20. The larger campuses show the difference: 13 of 20 with the weight 0.5, and 18 of 20 with the weight 3. If the weight is small, a known dead end still looks better than the way out, and the robot needs many visits to leave it."),
        *challenge(4, "Incomplete information", "Harder. Goal: 20 of 20 campuses.",
                   "Some walls are made of glass. The sensors report a free square, the robot drives, and it bumps. Because its map never changes, it makes the same plan again. The next percept says `bump=True`, but nobody listens.",
                   "You need an `if` with one line under it. After a bump, the square that the robot wanted to reach is blocked. This square is stored in `self.target`.",
                   "        if percept.bump:\n            self.map.walls.add(self.target)",
                   "The bump is the only information about the glass. The robot writes it on its map, and the next plan goes around it. One bump for each glass wall is enough."),
        *challenge(5, "Improve through learning", "Medium. Goal: 10 of 10 robots, with 100 practice runs at most.",
                   "Ten robots practise on the same campus. They have no map and learn from points, as in Lab 4. With these settings none of them finds the way, although they practise a hundred times.",
                   "Remember the experiments of Lab 4: what happened with a very small learning rate, and what happened with a curiosity of 0.9?",
                   "\"alpha\": 0.5,          # line 1\n\"curiosity\": 0.2,      # line 2",
                   "With `alpha = 0.05` the good news from the goal travels too slowly. With `curiosity = 0.9` nine of ten moves are random, so a trip seldom ends at the goal. Fast groups: with `alpha = 1` even 50 practice runs are enough, because nothing on this campus is random."),
        md("""
---
## Part 3: Limits (27–33 min)

A robot that passes your test has passed **your test**. Look at the rows with **NEW**: the world changed a little, and the robot is still the same.

**TODO 3, write.**

| Question | Our answer |
|---|---|
| How does our robot do under the new conditions? Give the numbers. | |
| Why? Which assumption of our robot is no longer true? | |
| What would we change next? | |
"""),
        md("""
**If you have time:** build the campus on which your robot fails, and give it to another group. `G` is the goal, `S` the start, `#` a wall, `?` glass, `~` water. Add `sees="near"` or `slip=0.2` after the map if you need it.
"""),
        code('''
our_campus = """
..........
..........
.....##...
S.....#..G
.....##...
..........
.........."""

watch(GoalRobot, our_campus, title="our robot", sees="near");
'''),
        md("""
---
## Part 4: Present (33–43 min)

### The poster
"""),
        code(TASKS["# TODO poster"][0]),
        md("""
**TODO 4, present.** Two minutes: show the failed trip, the repaired robot, two numbers and one limitation. Every group gets one question from the others.

Do you want to show your problem live? Simulation 4 has a **challenge mode**: draw the campus and start all five agents on it.
"""),
        code('simulator(4, mode="challenge")'),
        md("""
**TODO 5, write** while you listen.

| Group | Their architecture | One thing that our group would do in another way |
|---|---|---|
| | | |
| | | |
"""),
        md("""
---
## Finish (43–45 min)
"""),
        *checkpoint(5),
        md("""
**TODO 6, reflect** on all five labs.

- *An assumption of mine that was wrong:*
- *A situation in which I would choose the simplest agent on purpose:*
- *What I would ask before I let a robot like this drive on our real campus:*
"""),
        submit("the answers of your group, the versions you tested, the last test table and the poster. One notebook for each group, with all names on the poster", [
            ("Problem and choice of the architecture, with a reason (TODO 1)", 3), ("Performance measure, written before the test (TODO 1)", 2), ("Repair: versions, tests, result (TODO 2)", 4), ("New conditions and limitation (TODO 3)", 3), ("Poster and presentation (TODO 4 and 5)", 3)],
            "**Your laboratory notebook:** hand in the notebooks of all five labs together. The reflections count for another 10 marks."),
    ]


TEXT = [
    ("**TODO 1, write** together", """
This copy solves **all five** challenges. The table shows the answers for challenge 4.

| Question | Our answer |
|---|---|
| Which challenge do we take? | 4, incomplete information |
| What does the robot do, and where does it go wrong? | It plans a way through a glass wall, bumps, and makes the same plan again until the time is over. |
| Which architecture is it now? Which one does the problem need? | Goal-based, and that is right. The problem is the map: the robot must correct it with the information from the bump. |
| Our performance measure | Trips that arrive, out of 20. Second: the number of bumps. |
| Predict | Nearly all trips arrive, with about one bump for each glass wall on the way. |
"""),
    ("**TODO 2, write** one line", """
This copy has the results for all five challenges. Your table describes one of them.

| Challenge | Version 0 | What we changed | Result |
|---|---|---|---|
| 1 Unknown maze | Reflex robot: 10 of 20 | `ModelRobot`, then `GoalRobot` | Both 20 of 20. The goal-based robot needs 17.4 steps, the model-based robot 20.9. |
| 2 Speed against safety | `danger = 0`: 12.8 steps, 1.5 falls per trip | A measure for a hospital, then `danger = 12` | 19.5 steps and no falls. Our measure rises from −21.6 to 30.5. |
| 3 The robot that loops | 6 of 20 | `3 * self.visits[square]` | 20 of 20, about 7 steps longer than the best way |
| 4 Incomplete information | 4 of 20, 45 bumps per trip | The bump goes on the map | 20 of 20, 1.2 bumps per trip |
| 5 Improve through learning | 0 of 10 robots | `alpha = 0.5`, `curiosity = 0.2` | 10 of 10 robots with 100 practice runs |
"""),
    ("**TODO 3, write.**", """
| Challenge | New conditions | The assumption that is no longer true | What we would change |
|---|---|---|---|
| 1 | With 2 glass walls only 7 of 20 arrive. | The sensors see every wall. | The repair of challenge 4 |
| 2 | On dry ground `danger = 12` gets 35 points and `danger = 0` gets 41. | The ground is always wet. | Let the robot measure how often it slips, and calculate the price from it. |
| 3 | On larger campuses 18 of 20 arrive, with about 12 extra steps. | A short memory of visits is enough to find the way out. | A map and a plan |
| 4 | On slippery ground 7 of 20 arrive. Without our repair it was 9 of 20, so the repair makes it **worse** here. | A bump always comes from a wall in front of the robot. | Put a wall on the map only after two bumps at the same place. |
| 5 | After the rebuilding 0 of 10 arrive. After 20 more practice runs 10 of 10 do. | The campus stays as it was during the practice. | Keep a little curiosity and practise again when the points fall. A beginner with 20 runs arrives in 0 of 10 cases, so the old experience helps. |
"""),
    ("**TODO 5, write** while", "The answers depend on the presentations in your class. A useful comment names the architecture, the condition and the number, for example: “With 5 glass walls we would also count the bumps, because each one can damage the robot.”"),
    ("**TODO 6, reflect**", """
- *Wrong assumption:* for example “a robot that plans is always better than a robot that only remembers”.
- *The simplest agent on purpose:* a door that opens when somebody stands in front of it. The percept is enough, and a simple rule is quick and easy to test.
- *Questions:* Who can be hurt if it fails? On which conditions was it tested, and which are missing? How does somebody stop it?
"""),
]
CODE = [change for changes in CHANGES.values() for change in changes]

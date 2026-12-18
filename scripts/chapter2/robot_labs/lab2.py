"""Lab 2: Rationality, performance measures and PEAS (45 minutes)."""
from .parts import HOW, art, checkpoint, code, fold, md, report, setup, solution, submit

NAME = "Lab_02_Rationality_and_PEAS"
TASKS = {
    "# TODO practice": ('''
# TODO practice: replace the three dots with your name in quotes. Then run this cell.
my_name = ...

print("Namaste,", my_name)
''', ['"Full solution"']),
    "# TODO Task 2": ('''
# TODO Task 2: replace the three dots ... in lines 1 and 2. Then run this cell.

def measure(scores, weights):
    total = 0
    for name in weights:                         # given: one criterion after the other, for example "time"

        # TODO line 1: the weight of this criterion times the score of the route. Use weights[name] and scores[name]
        total = total + ...

    return total


def best_route(weights):
    # TODO line 2: compare the routes by their total. Use measure( , ) with routes[route] and weights
    return max(routes, key=lambda route: ...)


check_2(measure, best_route, routes)             # given: shows Done, or the line to look at
''', ["weights[name] * scores[name]", "measure(routes[route], weights)"]),
}


def cells():
    return [
        md("""
# Lab 2: Rationality, performance measures and PEAS

**CMP 342 Artificial Intelligence and Neural Network, Chapter 2: Intelligent Agents**<br>
BE Software Engineering, NCIT · 45 minutes · 15 marks

In Lab 1 your robot learned to see and to act. But what is a *good* delivery? Today you decide that. Then you watch how the robot changes its mind when you change the measure.
"""),
        art("journey2", "The path of one robot through five labs. You are at lab 2: it knows what counts as success."),
        md("""
**After this lab you can**

- specify a task with PEAS: performance measure, environment, actuators, sensors,
- write a performance measure as code and say what it rewards,
- judge whether a decision was rational, also when the result was bad,
- classify a task environment and give a reason for each property.

| Time | Part | What you do |
|---|---|---|
| 0–3 min | Start | run the setup |
| 3–13 min | **Part 1** PEAS | describe the delivery robot |
| 13–30 min | **Part 2** The performance measure | predict in Simulation 2, then write 2 lines of Python |
| 30–41 min | **Part 3** The environment | classify in Simulation 3 |
| 41–45 min | Finish | the key question, the checkpoint |
"""),
        md(HOW),
        *setup(),
        code(TASKS["# TODO practice"][0]),
        md("""
---
## Part 1: PEAS (3–13 min)

**The scenario.** A robot delivers parcels on a university campus. Its battery is small. Pedestrians, bicycles and parked scooters are in its way. Every parcel has a deadline. The weather can change during the trip.

### Task 1

> **TODO, Task 1.** Write at least **three** short texts in quotes for each part. **Done when** the cell draws your PEAS card. If it says *Think again*, check the scenario once more.

Start with `Performance`. It says what you want **in the world** (the parcel is at the right door), not what the robot should do (drive fast).
"""),
        code('''
peas = {
    # TODO Performance: what makes a delivery successful?
    "Performance": [..., ..., ...],

    # TODO Environment: what surrounds the robot?
    "Environment": [..., ..., ...],

    # TODO Actuators: with what can it change the world?
    "Actuators": [..., ..., ...],

    # TODO Sensors: with what can it notice something?
    "Sensors": [..., ..., ...],
}

check_peas(peas)
'''),
        md(fold("Hint", """
Go through the scenario sentence by sentence. *Its battery is small*: that is a performance question (how much charge is left?) and also a sensor (how does the robot know?). A camera is a sensor. A brake is an actuator. A pedestrian is part of the environment.
""") + "\n\n" + fold("One possible answer", """
| Part | Example |
|---|---|
| Performance | right parcel at the right door · no collision with people · before the deadline · battery left for the way back |
| Environment | paths, stairs and buildings · pedestrians, bicycles, parked scooters · rain, wet ground · charging station |
| Actuators | wheels and brakes · lock of the parcel box · light, horn and display |
| Sensors | camera and distance sensor for people · GPS position · battery level · rain sensor · clock |
""")),
        md("""
---
## Part 2: The performance measure (13–30 min)

### Background

A **rational** agent chooses the action with the best **expected** result for its performance measure, using what it knows at that moment. It is not the agent that is always lucky.
"""),
        art("scales", "One robot, two measures. The same three routes are weighed twice. If speed counts most, the main road is heaviest. If safety counts most, the service tunnel is heaviest. The robot did not change, only the weights."),
        md("""
### Observe and predict

Simulation 2 shows the same robot before three routes. For each route it imagines 20 deliveries. The pile balances at the **expected score**.

**TODO 1, write.** First fill in *My prediction*: A (main road), B (park path) or C (service tunnel)? Then open the simulation, choose each mission, and note the route of the agent.

| Mission | My prediction | The agent takes | Why does this measure prefer it? |
|---|---|---|---|
| Parcel (safety counts most) | | | |
| Hot lunch (speed counts most) | | | |
| Medicine (safe, and within 20 minutes) | | | |
"""),
        code("simulator(2)"),
        md("""
**TODO 2, write.** Press **Send the robot** a few times with the mission *Parcel*, and look at the board *decision against outcome*. Find a trip that went badly although the choice was rational. How can that be?

*Your answer:*
"""),
        md("""
### Task 2: your own measure

Now you write the measure yourself. Every route has a score from 0 (bad) to 10 (very good) for five criteria. The weights say how important each criterion is.
"""),
        code('''
# 10 is always good: 10 for time means very fast, 10 for cost means very cheap
routes = {
    "Main road":      {"time": 10, "battery": 8, "safety": 3,  "accuracy": 6,  "cost": 7},
    "Park path":      {"time": 6,  "battery": 5, "safety": 7,  "accuracy": 10, "cost": 8},
    "Service tunnel": {"time": 4,  "battery": 7, "safety": 10, "accuracy": 8,  "cost": 4},
}
'''),
        md("""
| Line | In words | Pieces you need |
|---|---|---|
| 1 | Weight of this criterion, times the score of the route. | `weights[name]`, `scores[name]` |
| 2 | Compare the routes by their total. | `measure(...)`, `routes[route]`, `weights` |

> **TODO, Task 2.** Write lines 1 and 2. **Done when** the check shows **Done**. Test yourself first: with time 10 and safety 3, and the weights 1 and 2, the total is 10 + 6 = 16.
"""),
        code(TASKS["# TODO Task 2"][0]),
        md(fold("Hint", "Multiplication is `*`. For line 2: `max(routes, key=...)` asks the function after `key=` for a number for every route and takes the route with the highest number. That number is the total of the route.")
           + "\n\n" + solution(TASKS["# TODO Task 2"], """
- **Line 1** lets an important criterion count more. With weight 0 a criterion does not count at all.
- **Line 2** is the definition of a rational choice as code: take the option with the highest value of the performance measure.
""")),
        md("""
### Experiment with the weights

Change the numbers and run the cell again. The colours show which criterion brings the points.
"""),
        code("try_weights(time=1, battery=1, safety=1, accuracy=1, cost=1)      # TODO: change these numbers"),
        md("""
**TODO 3, write.** Find weights for each row. Use small whole numbers from 0 to 5.

| The robot should take | My weights (time, battery, safety, accuracy, cost) | Which job would need this measure? |
|---|---|---|
| Main road | | |
| Park path | | |
| Service tunnel | | |

**TODO 4, write.** The campus director asks you for **one** set of weights for normal parcels. Which one do you propose, and who could complain about it?

*Your proposal and your reason:*
"""),
        md("""
---
## Part 3: The environment (30–41 min)

### Observe

Simulation 3 asks for the seven properties of a task environment. Do **Chess** first, then one of *Autonomous taxi*, *Medical diagnosis assistant* or *Warehouse robot*. In step 2 you get feedback for every property. In step 3 you change one assumption.
"""),
        code("simulator(3)"),
        md("""
**TODO 5, write.**

| Question | Your answer |
|---|---|
| The chess program cannot see some squares any more (*Fog of war*). Which property changes? What must the program have now that it did not need before? | |
| My second environment, and the property that surprised me | |
| A twist that I tried, and what it changed | |
"""),
        md("""
### Your robot

> **TODO 6.** Classify the environment of the **campus delivery robot**. Write one word and one short reason in quotes for each property. **Done when** every row says *fits*. For two of the properties both words are possible. There your reason decides.
"""),
        code('''
robot_world = {
    # TODO 6: first the word, then your reason
    "observability":  (..., ...),      # "fully" or "partially"
    "determinism":    (..., ...),      # "deterministic" or "stochastic"
    "dependency":     (..., ...),      # "episodic" or "sequential"
    "change":         (..., ...),      # "static" or "dynamic"
    "representation": (..., ...),      # "discrete" or "continuous"
    "agents":         (..., ...),      # "single" or "multi"
    "knowledge":      (..., ...),      # "known" or "unknown"
}

check_world(robot_world)
'''),
        md("""
---
## Finish (41–45 min)

**TODO 7, the key question.** Is the fastest agent necessarily the most rational agent? Use one of your own experiments as evidence.

*My answer:*

**TODO 8, a trap.** A company measures its robots only by the **number of trips per hour**. Describe one way in which a rational robot could get a high score and still do a bad job. Then repair the measure.

*My answer:*
"""),
        *checkpoint(2),
        md("""
**TODO 9, reflect.**

- *The most important thing I learned:*
- *One thing that my measure still forgets:*
"""),
        report("Lab 2", ["Your PEAS table", "Task 2", "The environment"]),
        submit("the PEAS card, the table of missions, your measure with three experiments, the classification with reasons, and your answers", [
            ("PEAS specification of the delivery robot (Task 1)", 4), ("Predictions and reasons for the missions (TODO 1 and 2)", 2), ("The measure as code and three experiments with weights (Task 2, TODO 3 and 4)", 4), ("Classification with a reason for each property (TODO 5 and 6)", 3), ("Key question and the trap (TODO 7 and 8)", 2)],
            "**Next:** in Lab 3 you give the robot five different minds and compare them with one measure."),
    ]


TEXT = [
    ("**TODO 1, write.** First fill", """
| Mission | The agent takes | Why |
|---|---|---|
| Parcel | **C, service tunnel** (expected score about 78) | Safety has half of the weight, and the tunnel has nearly no people and the fewest incidents. |
| Hot lunch | **A, main road** (about 65) | Speed has 75% of the weight. The risk is the same as before, but it counts only a little. |
| Medicine | **B, park path** (about 67) | The tunnel takes 21 minutes, so it misses the deadline of 20 minutes. B is the safest route that is still in time. |
"""),
    ("**TODO 2, write.** Press", "The robot takes the tunnel because it is the best choice on average. Sometimes a maintenance cart blocks it. The robot could not know that before the trip, so the decision was still rational and the result was bad luck. Over many trips the tunnel gives the best average."),
    ("**TODO 3, write.** Find weights", """
| The robot should take | Example (time, battery, safety, accuracy, cost) | Job |
|---|---|---|
| Main road | 3, 1, 1, 1, 1 (totals 54, 48, 41) | Hot food |
| Park path | 1, 1, 1, 3, 1 (totals 46, 56, 49) | Exam papers: the right door matters most |
| Service tunnel | 1, 1, 4, 1, 1 (totals 43, 57, 63) | A fragile instrument, or a busy day with many people |

**TODO 4.** For example 2, 1, 4, 2, 1. People on the campus must be safe first, a late parcel is only annoying. The totals are then 59, 73 and 75, so the robot takes the tunnel. A shop owner could complain that deliveries take longer. With equal weights, all three totals are close together (34, 36, 33), so a small change of the weights changes the decision. That is a good reason to agree on the weights before the robot drives.
"""),
    ("**TODO 5, write.**", """
| Question | Answer |
|---|---|
| Fog of war | Fully observable becomes partially observable. The program now needs a memory, or beliefs about the hidden pieces. |
| Second environment, for example the warehouse robot | It is *known*: the map and the motion model exist before the first trip. It can still be partially observable. The two properties are different. |
| A twist, for example the night shift | An empty warehouse with a camera map becomes fully observable, single-agent and static. |
"""),
    ("**TODO 7, the key question.** Is the fastest", """
**TODO 7.** No. With the mission *Parcel* the agent takes the tunnel, which is the slowest route, and it is rational, because safety counts most there. The fastest agent is the most rational one only if nothing but time counts. With `time=1` and all other weights 0 the robot takes the main road, although its safety score is only 3 of 10.

**TODO 8.** The robot drives many short trips without a parcel, or skips the customers that live far away. Both give many trips per hour. A better measure counts parcels that arrived at the right door in time, and subtracts points for accidents and for parcels that are still waiting.
"""),
    ("**TODO 9, reflect.**", """
- *Learned:* the robot follows the measure exactly. A bad measure gives a bad robot, even if the program is perfect.
- *My measure still forgets:* for example the noise at night, or whether the customer is at home.
"""),
]
CODE = [
    ('"Performance": [..., ..., ...]', '"Performance": ["right parcel at the right door", "no collision with people", "before the deadline", "battery left for the way back"]'),
    ('"Environment": [..., ..., ...]', '"Environment": ["paths, stairs and buildings", "pedestrians, bicycles, parked scooters", "rain and wet ground", "charging station"]'),
    ('"Actuators": [..., ..., ...]', '"Actuators": ["wheels and brakes", "lock of the parcel box", "light, horn and display"]'),
    ('"Sensors": [..., ..., ...]', '"Sensors": ["camera and distance sensor for people", "GPS position", "battery level", "rain sensor", "clock"]'),
    ("try_weights(time=1, battery=1, safety=1, accuracy=1, cost=1)      # TODO: change these numbers",
     "try_weights(time=1, battery=1, safety=1, accuracy=1, cost=1)\ntry_weights(time=3, battery=1, safety=1, accuracy=1, cost=1)\ntry_weights(time=1, battery=1, safety=1, accuracy=3, cost=1)\ntry_weights(time=1, battery=1, safety=4, accuracy=1, cost=1)\ntry_weights(time=2, battery=1, safety=4, accuracy=2, cost=1)"),
    ('"observability":  (..., ...)', '"observability":  ("partially", "the sensors reach only a few metres, buildings hide the rest")'),
    ('"determinism":    (..., ...)', '"determinism":    ("stochastic", "wheels slip on wet ground and people step in the way")'),
    ('"dependency":     (..., ...)', '"dependency":     ("sequential", "a detour now uses battery that is missing later")'),
    ('"change":         (..., ...)', '"change":         ("dynamic", "people move while the robot is thinking")'),
    ('"representation": (..., ...)', '"representation": ("continuous", "position, speed and battery level change smoothly")'),
    ('"agents":         (..., ...)', '"agents":         ("multi", "cyclists and other robots follow their own goals")'),
    ('"knowledge":      (..., ...)', '"knowledge":      ("unknown", "the robot must find out where the paths lead")'),
]

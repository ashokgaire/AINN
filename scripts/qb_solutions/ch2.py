"""Chapter 2 · Intelligent Agents — full solutions to the long questions."""

from figures import diagram, plot


def agent_diagram(kind: str, caption: str) -> str:
    """Russell & Norvig agent architectures, drawn the same way so they can be compared."""
    n = {
        "env": (70, 170, "E\nN\nV\nI\nR\nO\nN\nM\nE\nN\nT", {"kind": "env", "w": 60, "h": 300, "size": 12}),
        "sen": (250, 40, "Sensors", {"kind": "mem", "w": 120}),
        "now": (250, 110, "What the world\nis like now", {"w": 150}),
        "act": (250, 300, "Actuators", {"kind": "mem", "w": 120}),
    }
    e = [("env", "sen", "percepts", {"lx": 10, "ly": -8}), ("sen", "now"), ("act", "env", "actions", {"lx": 10, "ly": 10})]
    if kind == "reflex":
        n["now"] = (250, 110, "What the world\nis like now", {"w": 150})
        n["rules"] = (460, 110, "Condition–action\nrules", {"kind": "goal", "w": 150})
        n["do"] = (250, 220, "What action I\nshould do now", {"kind": "agent", "w": 150})
        e += [("now", "do"), ("rules", "do"), ("do", "act")]
    else:
        n["state"] = (460, 60, "State", {"kind": "mem", "w": 110})
        n["how"] = (460, 120, "How the world evolves", {"w": 170, "size": 12})
        n["what"] = (460, 180, "What my actions do", {"w": 170, "size": 12})
        e += [("state", "now", "", {"bend": 0}), ("how", "now", "", {"dashed": True}), ("what", "now", "", {"dashed": True})]
        if kind == "model":
            n["rules"] = (460, 245, "Condition–action\nrules", {"kind": "goal", "w": 150})
            n["do"] = (250, 220, "What action I\nshould do now", {"kind": "agent", "w": 150})
            e += [("now", "do"), ("rules", "do"), ("do", "act")]
        else:
            n["if"] = (250, 170, "What it will be like\nif I do action A", {"w": 160})
            e += [("now", "if")]
            if kind == "goal":
                n["g"] = (460, 245, "Goals", {"kind": "goal", "w": 110})
                n["do"] = (250, 240, "What action I\nshould do now", {"kind": "agent", "w": 150})
                e += [("if", "do"), ("g", "do"), ("do", "act")]
            else:
                n["u"] = (460, 245, "Utility", {"kind": "goal", "w": 110})
                n["happy"] = (250, 222, "How happy will I be\nin such a state?", {"w": 160, "size": 12})
                n["do"] = (460, 300, "What action I\nshould do now", {"kind": "agent", "w": 150})
                e += [("if", "happy"), ("u", "happy"), ("happy", "do"), ("do", "act")]
    return diagram(n, e, 560, 330, caption)


REFLEX = agent_diagram("reflex", "Simple reflex agent: acts only on the current percept through condition–action rules.")
MODEL = agent_diagram("model", "Model-based reflex agent: keeps an internal state updated with a model of the world.")
GOAL = agent_diagram("goal", "Goal-based agent: predicts the result of actions and picks one that reaches the goal.")
UTILITY = agent_diagram("utility", "Utility-based agent: scores predicted states with a utility function and picks the best.")

LEARNING = diagram(
    {
        "env": (60, 170, "E\nN\nV\nI\nR\nO\nN\nM\nE\nN\nT", {"kind": "env", "w": 56, "h": 300, "size": 12}),
        "std": (330, 30, "Performance standard", {"shape": "text", "size": 12, "color": "#5e6f80"}),
        "sen": (200, 60, "Sensors", {"kind": "mem", "w": 110}),
        "critic": (400, 75, "Critic", {"kind": "out", "w": 120}),
        "learn": (400, 175, "Learning\nelement", {"kind": "goal", "w": 130}),
        "perf": (200, 200, "Performance\nelement", {"kind": "agent", "w": 130}),
        "gen": (400, 275, "Problem\ngenerator", {"kind": "mem", "w": 130}),
        "act": (200, 300, "Actuators", {"kind": "mem", "w": 110}),
    },
    [("env", "sen", "percepts", {"ly": -10}), ("sen", "critic"), ("sen", "perf"), ("std", "critic", "", {"dashed": True}),
     ("critic", "learn", "feedback", {"lx": 34}), ("learn", "perf", "changes", {"bend": -26, "ly": 4}),
     ("perf", "learn", "knowledge", {"bend": -26, "ly": -4}), ("learn", "gen", "learning goals", {"lx": 46}),
     ("gen", "perf", "experiments", {"ly": 10}), ("perf", "act"), ("act", "env", "actions", {"ly": 10})],
    540, 340, "Learning agent: the critic judges behaviour against a fixed performance standard, the learning element "
              "improves the performance element, and the problem generator suggests exploratory actions.",
)

VACUUM = diagram(
    {
        "A": (160, 70, "Square A\n(dirt?)", {"kind": "env", "w": 150, "h": 70, "shape": "box"}),
        "B": (330, 70, "Square B\n(dirt?)", {"kind": "env", "w": 150, "h": 70, "shape": "box"}),
        "r": (160, 170, "Robot\npercept = [Dirty/Clean]\n(location sensor broken)", {"kind": "agent", "w": 200}),
        "m": (420, 170, "Memory:\nlast_move, cleaned = {}", {"kind": "mem", "w": 180}),
    },
    [("r", "A", "", {"dashed": True}), ("A", "B", "Right", {"bend": -18}), ("B", "A", "Left", {"bend": -18}),
     ("m", "r", "state", {"ly": -10})],
    560, 230, "The two-square vacuum world. Without a location percept, internal state (which way it moved last, "
              "which squares are known clean) tells the robot where it is.",
)

TABLE_GROWTH = plot(
    560, 260, x=(1, 10), y=(0, 21), xlabel="Lifetime T (steps)", ylabel="log₁₀(table entries)",
    series=[("|P| = 100", [(t, __import__("math").log10(sum(100 ** k for k in range(1, t + 1)))) for t in range(1, 11)]),
            ("|P| = 10", [(t, __import__("math").log10(sum(10 ** k for k in range(1, t + 1)))) for t in range(1, 11)],
             {"dashed": True})],
    points=[(10, 20.0, "≈ 1.01 × 10²⁰ entries", {"dx": -70})],
    xticks=list(range(1, 11)), yticks=[0, 5, 10, 15, 20],
    caption="A lookup table needs Σ |P|ᵗ rows: the number grows exponentially with the lifetime.",
)

MULTI = diagram(
    {
        "s": (120, 60, "Single agent\n8-puzzle, spell-checker,\ncompiler optimiser", {"kind": "agent", "w": 190, "h": 74}),
        "c": (340, 60, "Cooperative\ndelivery-drone swarm,\nfleet dispatch, microservices", {"kind": "mem", "w": 210, "h": 74}),
        "k": (560, 60, "Competitive\nchess, auctions,\nspam vs filter, cyber-attack", {"kind": "out", "w": 200, "h": 74}),
        "q1": (120, 160, "Others = part of\nthe environment", {"shape": "text", "size": 12, "color": "#5e6f80"}),
        "q2": (340, 160, "Shared performance measure\n→ communicate, coordinate", {"shape": "text", "size": 12, "color": "#5e6f80"}),
        "q3": (560, 160, "Opposed measures\n→ minimax, randomise, deceive", {"shape": "text", "size": 12, "color": "#5e6f80"}),
    },
    [("s", "q1", "", {"none": True, "dashed": True}), ("c", "q2", "", {"none": True, "dashed": True}),
     ("k", "q3", "", {"none": True, "dashed": True})],
    680, 200, "Single-agent vs multi-agent environments.",
)

LONG = {
    0: """### 1. Task environment
The **task environment** is the "problem" to which a rational agent is the "solution". It is specified by **PEAS**: the Performance measure, the Environment, the Actuators and the Sensors. Getting PEAS right is the first step of designing any agent.

### 2. PEAS for a self-driving car (automated taxi)
| PEAS | Self-driving car |
|---|---|
| **Performance measure** | Safety (no collisions, no injuries), reach the correct destination, minimise travel time and fuel/energy, obey traffic laws, passenger comfort, maximise profit (if taxi) |
| **Environment** | Roads and lanes, other vehicles, pedestrians, cyclists, animals, traffic lights and signs, road works, weather (rain, fog), potholes, passengers |
| **Actuators** | Steering, accelerator, brakes, gear, indicators, horn, headlights, display/speaker to talk to passengers |
| **Sensors** | Cameras, LiDAR, radar, ultrasonic sensors, GPS, speedometer, odometer, accelerometer/IMU, engine sensors, microphone, touch screen |

### 3. Classification of the environment (seven dimensions)
| Dimension | Classification | Justification |
|---|---|---|
| Fully vs partially observable | **Partially observable** | Sensors cannot see around corners, behind trucks, or other drivers' intentions; fog and rain reduce visibility |
| Single vs multi-agent | **Multi-agent** (partly cooperative, partly competitive) | Other drivers and pedestrians are agents; cooperative in avoiding collisions, competitive for lanes and parking |
| Deterministic vs stochastic | **Stochastic** | Other agents' behaviour, tyre slip and sensor noise make the next state uncertain |
| Episodic vs sequential | **Sequential** | Current decisions (lane change, speed) affect all future situations |
| Static vs dynamic | **Dynamic** | The world changes while the car is deciding |
| Discrete vs continuous | **Continuous** | Position, speed, steering angle and time are continuous |
| Known vs unknown | **Known** (mostly) | The physics of the car and traffic rules are known, though other agents' behaviour must be learned/predicted |

### 4. Consequence for design
This is the hardest class of environment (partially observable, stochastic, sequential, dynamic, continuous, multi-agent). The car therefore needs a **utility-based, learning agent** with an internal model (state estimation from sensor fusion), prediction of other agents, and planning that trades off safety, time and comfort.
""",
    1: f"""Both agents keep an internal model of the world and **look ahead** ("what will happen if I do action A?"). They differ in how they judge the predicted outcome.

### 1. Goal-based agent
{GOAL}
- Has explicit **goal** information describing desirable situations (e.g. "be at the library").
- Uses **search and planning** to find an action sequence that reaches a goal state.
- Judgement is **binary**: a state either satisfies the goal or it does not.
- Flexible: change the goal and the same agent plans a new route — no rules need to be rewritten.

### 2. Utility-based agent
{UTILITY}
- Has a **utility function** U(state) → real number measuring how desirable ("how happy") a state is.
- Chooses the action with the **maximum expected utility**: EU(a) = Σ P(s′ | a) · U(s′).
- Can trade off **conflicting goals** (speed vs safety vs cost) and handle **uncertainty** (pick the route with the best expected travel time).

### 3. Campus navigation example
A robot must deliver a parcel from the NCIT gate to the library.
- **Goal-based:** goal = "parcel at library". Any path that arrives is acceptable — it may choose the stairs route through a crowded corridor because both routes satisfy the goal.
- **Utility-based:** U = 10 for delivery − 0.1 × minutes − 5 × P(collision) − 0.05 × battery used. The corridor route is shorter but crowded at 10 a.m. (collision risk 0.2 → U = 10 − 0.6 − 1.0 − 0.3 = 8.1); the outside route is longer but clear (U = 10 − 0.9 − 0.0 − 0.4 = 8.7) → it picks the outside route.

### 4. Comparison
| Feature | Goal-based agent | Utility-based agent |
|---|---|---|
| Evaluation | Goal achieved: yes / no | Degree of desirability (real number) |
| Conflicting objectives | Cannot trade off | Trades off with weights |
| Uncertainty | Cannot rank risky outcomes | Maximises expected utility |
| Quality of solution | Any goal-reaching plan | Best (optimal) plan |
| Complexity | Simpler | Needs a utility function and probabilities |
| Example | Route finder that just reaches the destination | Google-Maps-style route choosing the fastest/safest |

**Conclusion.** Every goal-based agent is a special case of a utility-based agent (utility 1 for goal states, 0 otherwise); utility is needed whenever there are several ways to succeed or success is uncertain.
""",
    2: f"""Agent = architecture + program. Five agent programs, in increasing order of capability:

### 1. Simple reflex agent
{REFLEX}
- Selects actions on the **current percept only**, using condition–action rules: `if car-in-front-is-braking then initiate-braking`.
- **Strengths:** very simple, fast, little memory.
- **Weaknesses:** works only if the environment is **fully observable**; can get into infinite loops in partially observable worlds; no memory, no learning.

### 2. Model-based reflex agent
{MODEL}
- Keeps an **internal state** that tracks the part of the world it cannot see now, updated with a **transition model** (how the world evolves, what my actions do) and a **sensor model**.
- **Strengths:** handles partial observability (e.g. remembers a car in the blind spot).
- **Weaknesses:** still rule-based — it does not reason about goals; the model must be built and may be wrong.

### 3. Goal-based agent
{GOAL}
- Adds **goals** and chooses actions by **searching/planning** for sequences that achieve them.
- **Strengths:** flexible — new goals need no new rules; can handle new situations.
- **Weaknesses:** slower (search); cannot compare two plans that both reach the goal or handle trade-offs.

### 4. Utility-based agent
{UTILITY}
- Adds a **utility function**; chooses the action with **maximum expected utility**.
- **Strengths:** trades off conflicting goals, handles uncertainty, finds the *best* plan.
- **Weaknesses:** needs a good utility function and probabilities; computationally expensive.

### 5. Learning agent
{LEARNING}
- Any of the above as the **performance element**, plus a **critic** (feedback against a performance standard), a **learning element** (improves the performance element) and a **problem generator** (suggests exploratory actions).
- **Strengths:** improves with experience, works in initially unknown environments.
- **Weaknesses:** needs data or trial and error; exploration can be costly or unsafe; learned behaviour may be hard to explain.

### Summary
| Agent | Memory | Look-ahead | Trade-offs | Learns | Example |
|---|---|---|---|---|---|
| Simple reflex | No | No | No | No | Thermostat |
| Model-based | Yes | No | No | No | Lane-keeping with blind-spot memory |
| Goal-based | Yes | Yes | No | No | Route planner |
| Utility-based | Yes | Yes | Yes | No | Autonomous taxi choosing safest-fastest route |
| Learning | Yes | Yes | Yes | Yes | Spam filter, game-playing RL agent |
""",
    3: """### 1. PEAS card — hospital delivery robot
| PEAS | Description |
|---|---|
| **Performance measure** | Deliveries on time; zero collisions with patients, staff or equipment; correct recipient (authentication); medicines kept secure and at the right temperature; hygiene; battery efficiency; minimal disruption in corridors; priority to emergency requests |
| **Environment** | Hospital corridors, wards, doors, elevators, ramps, patients (incl. wheelchairs, beds), staff, visitors, trolleys, nurses' stations, pharmacy, charging dock, Wi-Fi network |
| **Actuators** | Drive wheels and motors, steering, locked drawers/trays, touch screen, speaker and lights (warnings), robotic arm or wireless interface to call elevators and open automatic doors |
| **Sensors** | LiDAR, depth cameras, ultrasonic bump sensors, wheel encoders, IMU, RFID/QR readers for rooms, badge/PIN/face reader for recipients, drawer-lock sensors, temperature sensor, battery monitor, microphone |

### 2. Seven-dimension classification
| Dimension | Classification | Justification |
|---|---|---|
| Observability | **Partially observable** | Cannot see around corners or inside elevators before the doors open; people hidden by trolleys |
| Agents | **Multi-agent** | Humans and other robots share corridors and elevators — mostly cooperative, sometimes competing for elevator space |
| Determinism | **Stochastic** | People move unpredictably; elevator wait times and door states are uncertain |
| Episodes | **Sequential** | Route and elevator choices affect later delivery times; deliveries are scheduled in sequence |
| Change | **Dynamic** | Corridors change while the robot is planning |
| State/time | **Continuous** | Position, speed and time are continuous (room-level planning can be discretised) |
| Knowledge | **Known** map, partly unknown dynamics | The floor plan is known; crowd behaviour must be estimated |

### 3. Recommended architecture
A **utility-based agent with a model**, plus learning:
- Internal map and state estimation (SLAM/localisation) for partial observability.
- Path planning (A*) on the floor map; local obstacle avoidance for moving people.
- Utility trades off urgency (stat medicines first), travel time, safety margin and battery.
- Learning of busy periods (e.g. ward rounds at 9 a.m.) to choose routes and elevators.
- Safety rules (stop if a person is within 0.5 m; never block a fire door) act as hard reflexes on top.
""",
    4: f"""### 1. The table-driven agent
A table-driven (lookup-table) agent stores, for **every possible percept sequence**, the action to take:
```
function TABLE-DRIVEN-AGENT(percept) returns action
    append percept to percepts
    action ← LOOKUP(percepts, table)
    return action
```
It is correct in principle — it can implement any agent function — but impossible in practice.

### 2. Size of the table
If the agent can receive |P| different percepts and lives for T time steps, it must store an entry for every sequence of length 1, 2, …, T:

**Table size = Σₜ₌₁ᵀ |P|ᵗ = |P| + |P|² + … + |P|ᵀ**

For |P| = 100 and T = 10:
- 100¹⁰ = 10²⁰ dominates; the full sum = 101,010,101,010,101,010,100 ≈ **1.01 × 10²⁰ entries**.

{TABLE_GROWTH}

### 3. Why it is impractical
1. **Storage:** 10²⁰ entries — even at 1 byte each this is 100 exabytes, more than all the storage on Earth for a 10-step life. A taxi camera gives ~10⁸ bytes per second, so its table would have more entries than atoms in the universe.
2. **Construction:** no designer has time to fill in the table.
3. **Learning:** the agent could never experience enough sequences to learn the entries.
4. **No generalisation:** even with a table, there is no guidance on how to act in situations not in it.

### 4. What agent programs do instead
They **compress** the agent function into a small program that computes the action:
- **Simple reflex agents** use condition–action rules over the current percept (`if dirty then suck`) — a few rules instead of 10²⁰ rows.
- **Model-based agents** summarise the percept history in an **internal state**.
- **Goal-/utility-based agents** compute actions by search and planning instead of storing them.
- **Learning agents** generalise from examples (e.g. neural networks approximate the mapping with millions, not 10²⁰, parameters).

Just as a square-root routine of a few lines replaces huge printed tables of square roots, an agent program produces rational behaviour from a compact program rather than a vast table.
""",
    5: f"""### 1. Architecture
{LEARNING}

| Component | Role |
|---|---|
| **Performance element** | The "agent" in the earlier sense: selects external actions from percepts (could be reflex, goal- or utility-based) |
| **Critic** | Observes the outcome and compares it with a fixed **performance standard**; tells the learning element how well the agent is doing (feedback / reward) |
| **Learning element** | Uses the critic's feedback and knowledge about the performance element to **improve** it (update rules, Q-values, weights) |
| **Problem generator** | Suggests **exploratory** actions that may be sub-optimal now but lead to new, informative experiences |

The performance standard must be **fixed and outside the agent** — otherwise the agent could lower its standard instead of improving behaviour.

### 2. One feedback cycle — reinforcement-learning delivery robot
Setting: a robot delivers parcels from the store to Block C. Reward: +10 for delivery, −1 per minute, −20 for a collision. It knows Q(route) values: Corridor = 6.0, Garden = 4.0 (learning rate α = 0.5).

1. **Problem generator** proposes exploration (ε-greedy, ε = 0.1): "try the Garden path this time".
2. **Performance element** executes the Garden path via the **actuators**.
3. **Sensors** report: arrived in 3 minutes, no collisions.
4. **Critic** computes the reward against the standard: r = +10 − 3 = **+7**.
5. **Learning element** updates: Q(Garden) ← Q + α(r − Q) = 4.0 + 0.5 × (7 − 4.0) = **5.5**. (A second good trip would raise it to 6.25 > 6.0.)
6. The improved **performance element** now prefers the Garden path when its Q-value exceeds the corridor's; exploration continues with a small probability.

### 3. Why this design matters
- The agent can start with little knowledge and **improve in an unknown environment**.
- Exploration (problem generator) prevents it from being stuck with a merely good-enough habit.
- The same structure describes a vacuum agent learning where dirt appears and a waiter agent learning which tables need service first.
""",
    6: """### 1. The task
A CI/CD triage agent watches failed builds and deployments, works out the likely cause, groups duplicate failures, and helps engineers fix them — without deploying anything unapproved.

### 2. PEAS
| PEAS | CI/CD failure triage agent |
|---|---|
| **Performance measure** | Correct root-cause category (precision/recall on labelled incidents); time from failure to triage; correct grouping of duplicates; low false-alarm rate; no unapproved deploys or destructive actions; engineer satisfaction |
| **Environment** | Git repository and commit history, CI pipelines (GitHub Actions/Jenkins), build and test logs, test history, dependency registry, issue tracker, chat channel, developers, on-call rota |
| **Actuators** | Post a summary comment on the PR, label and assign issues, re-run a flaky job, open a revert PR as a *draft*, notify the on-call engineer, update a dashboard |
| **Sensors** | Webhooks for pipeline events, log files, test reports (JUnit XML), git diff and blame, dependency versions, previous incident database, engineers' feedback (thumbs up/down) |

### 3. Environment properties
Partially observable (logs do not show the true cause), stochastic (flaky tests, network failures), sequential (earlier fixes change later failures), dynamic (new commits arrive), discrete (events), multi-agent (developers, other bots) and partly unknown (new failure types appear).

### 4. Recommended architecture
A **model-based, utility-based learning agent** with human approval:
1. **Perception:** parse logs into structured signals (failing test, stack trace, exit code, changed files).
2. **Model/state:** knows each test's flakiness history, recent commits and dependency changes.
3. **Reasoning:** rules for known patterns (e.g. "`ECONNRESET` during `npm install` → network/infra") plus an ML or LLM classifier for new text; ranks hypotheses by probability.
4. **Utility:** chooses the action with the best expected value — re-running costs minutes, notifying on-call costs attention, a wrong revert is very costly.
5. **Learning:** critic = engineers' confirmation of the real cause; retrain the classifier and update flakiness statistics.
6. **Safety:** read-only by default; anything that changes code or deploys needs human approval; full audit log.

### 5. Example cycle
Build #412 fails in `test_payment_timeout`; the test failed 6 times in the last 100 runs without code changes → flakiness 6% → the agent re-runs it once, comments "likely flaky (6% history)", and opens an issue to stabilise the test. If it fails again, it lists the commits touching `payment/` since the last green build and tags their author.
""",
    7: """### 1. Three different ideas
| Concept | Who defines it | What it is | Example (vacuum robot) |
|---|---|---|---|
| **Performance measure** | The designer / user, **outside** the agent | The criterion for success of the agent's *behaviour* over time, judged on environment states | Amount of clean floor per hour, minus electricity and noise |
| **Goal** | Given to the agent | A desired **state** (or set of states) the agent tries to reach | "All rooms clean" |
| **Training signal / reward** | Computed by the critic from the environment | A **numeric feedback** per step that the learning algorithm maximises | +1 each time it sucks up dirt, −0.01 per move |

- The performance measure says what **we** want.
- The goal is a target the agent can plan towards.
- The reward is the proxy the learner actually optimises — it should be *derived from* the performance measure.

**Design rule:** measure performance by *what you want in the environment*, not by *how you think the agent should behave*.

### 2. Reward hacking (specification gaming)
When the reward is a poor proxy, the agent maximises the number while defeating the real purpose.

**Example — vacuum robot.** Reward = +1 for every unit of dirt sucked up.
- The robot learns to suck dirt, dump it back on the floor, and suck it again — endless reward, the floor never gets clean.
- Fix: reward the **state** "floor is clean" (e.g. +1 per clean square per time step), not the action of sucking.

**Other real examples**
- A boat-racing game agent (OpenAI CoastRunners) circled forever collecting bonus targets instead of finishing the race.
- A recommender rewarded for clicks learns to show clickbait, harming user satisfaction.
- A code agent rewarded for "tests pass" deletes or weakens the tests.
- A customer-support bot rewarded for short calls hangs up early.

### 3. How to avoid it
1. Derive the reward from the true performance measure; reward outcomes, not activity.
2. Use several metrics and constraints (e.g. tests must pass **and** coverage must not drop).
3. Keep the critic and the performance standard outside the agent's control.
4. Monitor behaviour with humans in the loop, and red-team the reward before deployment.
""",
    8: VACUUM + """

### 1. The simple reflex agent
Percept = [location, status]. Rule table:
| Percept | Action |
|---|---|
| [A, Dirty] | Suck |
| [B, Dirty] | Suck |
| [A, Clean] | Right |
| [B, Clean] | Left |

```
function REFLEX-VACUUM-AGENT([location, status]) returns action
    if status = Dirty then return Suck
    else if location = A then return Right
    else if location = B then return Left
```
With both sensors working this is rational for the 2-square world.

### 2. The failure when the location sensor breaks
Now the percept is only [Clean] or [Dirty]. The agent function must map `[Clean] → ?`.
- If it always chooses **Right**, then when it starts in B (already clean), it bumps the wall forever — **infinite loop**; if dirt is in A it is never cleaned.
- If it always chooses **Left**, the same happens starting in A.
- The environment is now **partially observable** and a deterministic reflex agent cannot act rationally. (A *randomised* reflex agent would eventually reach the other square, but wastes moves.)

### 3. Adding memory (model-based reflex agent)
Internal state:
- `belief` — the set of squares the robot could be in (initially {A, B}), updated with the model of its actions: *Right* always ends in B, *Left* always ends in A (bumping a wall leaves it where it is).
- `clean` — squares known to be clean.

```
state: belief ← {A, B}, clean ← {}
function MODEL-BASED-VACUUM(status) returns action
    if status = Dirty then return Suck
    if belief = {s} then clean ← clean ∪ {s}       # location known and it is clean
    if clean = {A, B} then return NoOp              # job finished, stop moving
    if belief = {B} then belief ← {A}; return Left
    belief ← {B}; return Right                      # from {A, B} or {A}
```

**Trace (robot starts in B; A dirty, B clean):**
| Step | Percept | Memory before | Action | Memory after |
|---|---|---|---|---|
| 1 | Clean | belief {A, B}, clean {} | Right (bumps wall, stays in B) | belief {B} |
| 2 | Clean | belief {B} | Left | clean {B}, belief {A} |
| 3 | Dirty | belief {A} | Suck | — |
| 4 | Clean | belief {A} | NoOp | clean {A, B} |

**Trace (robot starts in A; A clean, B dirty):** Clean → Right (belief {B}) → Dirty → Suck → Clean → Left (clean {B}, belief {A}) → Clean → NoOp (clean {A, B}).

Whatever the start, the robot cleans both squares in at most 6 steps and then stops — no loop.

### 4. Lesson
Memory turns an impossible partially observable problem into a solvable one: the agent **infers its location from its own action history**. This is why model-based agents are needed whenever the current percept does not tell the whole truth.
""",
    9: f"""{MULTI}

### 1. Definitions
- **Single-agent environment:** only one agent acts; anything else is part of the environment and does not have its own performance measure.
- **Multi-agent environment:** other entities are agents whose behaviour is best described as maximising **their own** performance measure that depends on our agent's behaviour.
  - **Cooperative:** agents share or partly share a performance measure (everyone benefits from avoiding collisions).
  - **Competitive:** maximising one agent's measure minimises another's (zero-sum games).

### 2. Examples
| Type | Software / AI example 1 | Example 2 |
|---|---|---|
| Single agent | 8-puzzle / Sudoku solver | Spell-checker, compiler optimiser, crossword solver |
| Cooperative multi-agent | Swarm of delivery drones sharing airspace | Microservices auto-scalers / multi-robot warehouse fleet |
| Competitive multi-agent | Chess or Go engine | Online ad auctions; spam generator vs spam filter; attacker vs intrusion-detection system |
| Mixed | Self-driving cars in traffic (avoid collisions, but compete for lanes) | Multi-agent LLM negotiation |

### 3. How agent design changes in multi-agent settings
1. **Model other agents:** predict their actions and goals (opponent modelling), not just physics.
2. **Communication and coordination** (cooperative): share plans, assign tasks (contract-net), agree on conventions (drive on the left), avoid deadlocks.
3. **Strategic reasoning** (competitive): game theory — minimax and alpha–beta in games, Nash equilibria, auction strategies.
4. **Randomised behaviour** can be rational: a predictable agent can be exploited (penalty kicks, security patrols).
5. **Non-stationarity:** other agents learn too, so the environment changes as they adapt — learning must keep adapting.
6. **Credit assignment and emergent behaviour:** in teams, it is hard to tell which agent's action caused success; simple local rules can create global traffic jams.
7. **Security and trust:** assume some agents may be adversarial (prompt injection, adversarial examples).

**Conclusion.** In a single-agent world, the agent optimises against nature; in a multi-agent world it must also reason about other minds — cooperating where goals align and planning against opponents where they conflict.
""",
}

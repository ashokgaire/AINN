"""Lab 4: Build and train a learning agent (75 minutes, Google Colab)."""
from .parts import HOW, art, checkpoint, code, fold, md, report, setup, solution, submit

NAME = "Lab_04_Train_a_Learning_Agent"
TASKS = {
    "# TODO practice": ('''
# TODO practice: replace the three dots with your name in quotes. Then run this cell.
my_name = ...

print("Namaste,", my_name)
''', ['"Full solution"']),
    "# TODO Task 1": ('''
# TODO Task 1: replace the three dots ... in lines 1 and 2. Then run this cell.

def choose(Q, state, curiosity):
    if random.random() < curiosity:              # given: sometimes the robot is curious

        # TODO line 1: any action, a random number from 0 to 3. Use random.randrange(4)
        return ...

    # TODO line 2: the action with the highest guess on this square. Use np.argmax( ) and Q[state]
    return ...


check_1(choose)                                  # given: shows Done, or the line to look at
''', ["random.randrange(4)", "np.argmax(Q[state])"]),
    "# TODO Task 2": ('''
# TODO Task 2: replace the three dots ... in lines 1 and 2. Then run this cell.

def learn(Q, state, action, reward, new_state, alpha):
    guess = Q[state, action]                     # given: what the robot expected
    got = reward + 0.95 * Q[new_state].max()     # given: the points now, plus the best guess from the next square

    # TODO line 1: how wrong was the guess? Take what it got, minus the guess.
    surprise = ...

    # TODO line 2: the new guess is the old guess plus alpha times the surprise.
    Q[state, action] = ...


check_2(learn)                                   # given: shows Done, or the line to look at
''', ["got - guess", "guess + alpha * surprise"]),
    "# TODO Task 3": ('''
# TODO Task 3: replace the three dots ... in lines 1 and 2. Then run this cell.

def train(env, episodes=300, alpha=0.5, curiosity=0.2, Q=None):
    Q = np.zeros((70, 4)) if Q is None else Q.copy()     # given: 70 squares, 4 actions, all guesses are 0
    points, steps = [], []

    for episode in range(episodes):                      # given: one practice run after the other
        state, _ = env.reset()                           # given: back to the start
        total, finished = 0, False

        while not finished:
            # TODO line 1: choose an action. Use choose( ) with Q, state and curiosity
            action = ...

            new_state, reward, ended, cut_off, _ = env.step(action)   # given: do it, and see what happens

            # TODO line 2: learn from this step. Use learn( ) with Q, state, action, reward, new_state, alpha
            ...

            state = new_state
            total = total + reward
            finished = ended or cut_off

        points.append(total)                             # given: write down how this run went
        steps.append(env.moves)

    return Q, points, steps


check_3(train)                                           # given: shows Done, or the line to look at
''', ["choose(Q, state, curiosity)", "learn(Q, state, action, reward, new_state, alpha)"]),
    "# TODO Task 4": ('''
# TODO Task 4: replace the three dots ... in lines 1 and 2. Then run this cell.

random.seed(1)                                           # given: the same luck in every run of this cell
Q, points, steps = train(UnknownCampus(), episodes=300)

figure, (left, right) = plt.subplots(1, 2, figsize=(11, 3.4))

# TODO line 1: draw the points per practice run. Use left.plot( ) and smooth(points)
...
left.set(title="Points per practice run", xlabel="practice run")

# TODO line 2: draw the steps per practice run. Use right.plot( ) and smooth(steps)
...
right.set(title="Steps per practice run", xlabel="practice run")

plt.show()
''', ["left.plot(smooth(points))", "right.plot(smooth(steps))"]),
}


def cells():
    return [
        md("""
# Lab 4: Build and train a learning agent

**CMP 342 Artificial Intelligence and Neural Network, Chapter 2: Intelligent Agents**<br>
BE Software Engineering, NCIT · 75 minutes · 25 marks · Google Colab

Until now, somebody gave the robot rules, a memory or a map. Today it gets nothing. It starts on an unknown campus, tries moves, gets points, and becomes better. You write the practice.
"""),
        art("journey4", "The path of one robot through five labs. You are at lab 4: it learns from experience."),
        md("""
**After this lab you can**

- name the four components of a learning agent and find them in running code,
- write a small learning agent with Q-learning in Gymnasium,
- change one setting at a time, predict the effect, and measure it fairly,
- show with a graph and a test that the robot has really learned.

| Time | Part | What you do |
|---|---|---|
| 0–5 min | Start | install Gymnasium, run the setup |
| 5–17 min | **Part 1** The learning agent | observe and predict in Simulation 5 |
| 17–37 min | **Part 2** Build it | write 6 short lines of Python |
| 37–57 min | **Part 3** Experiment | change the settings, one at a time |
| 57–69 min | **Part 4** Evaluate | your graphs, before and after, and a door that opens |
| 69–75 min | Finish | explanation, checkpoint |
"""),
        md(HOW),
        *setup("", before=[code("# In Colab these libraries are usually there already, so this is quick.\n%pip install -q gymnasium matplotlib numpy")]),
        code(TASKS["# TODO practice"][0]),
        md("""
---
## Part 1: The learning agent (5–17 min)

### Background

A learning agent has four components.
"""),
        art("components", "Inside the learning robot. The performance element chooses a move. The campus answers with a new square and points. The critic turns the result into feedback. The learning element corrects the guess. The problem generator sometimes asks for a new move. Under each component stands its line of code."),
        md("""
### Observe

In Simulation 5 another robot learns a maze. Press **Watch one episode** with the speed *Slow*, and look at the component that lights up. Then press **Train ×100**, and **Show learned route**.
"""),
        code("simulator(5)"),
        md("""
**TODO 1, write.** Fill in the second column now. Come back for the third column after Part 2.

| Component | What it does in the simulation | Which line of my code does it? |
|---|---|---|
| Performance element | | |
| Critic | | |
| Learning element | | |
| Problem generator | | |
"""),
        md("""
---
## Part 2: Build it (17–37 min)

### The world

Your campus is a **Gymnasium** environment. Researchers and companies use the same interface for games and robots. The robot gets only two things back: the **number of its square** and a **reward**. No map, no percept of the walls, no address.
"""),
        code("""
env = UnknownCampus()
state, _ = env.reset()
print("start on square", state)

for action in [1, 1, 0]:                                     # 0 = north, 1 = east, 2 = south, 3 = west
    new_state, reward, ended, cut_off, _ = env.step(action)
    print("action", action, "-> square", new_state, "  reward", reward, "  arrived:", ended)
"""),
        md("""
The second move was a bump: the square stayed the same and the reward was −1 − 5 = −6.

The robot writes its experience into a table `Q` with one row per square and one column per action. `Q[state, action]` is a **guess**: if I do this action here, how many points will follow?

### Task 1: choose a move

| Line | In words | Pieces you need |
|---|---|---|
| 1 | Curious: take any of the four actions. | `random.randrange(4)` |
| 2 | Not curious: take the action with the highest guess. | `np.argmax(...)`, `Q[state]` |

> **TODO, Task 1.** Write lines 1 and 2. **Done when** the check shows **Done**.
"""),
        code(TASKS["# TODO Task 1"][0]),
        md(fold("Hint", "`np.argmax([1, 5, 2, 0])` returns 1, because the highest number stands at position 1. `Q[state]` is the row of four guesses for this square.")
           + "\n\n" + solution(TASKS["# TODO Task 1"], """
- **Line 1** is the problem generator. It creates experience that the robot would not get with its favourite moves.
- **Line 2** is the performance element. It uses what the robot knows now.
""")),
        md("""
### Task 2: learn from one move

An example: the guess was 4. The robot gets −1, and from the next square it expects 10. What it got is worth −1 + 0.95 × 10 = **8.5**, so the surprise is **4.5**. With `alpha = 0.5` it believes half of it: the new guess is 4 + 2.25 = **6.25**.

> **TODO, Task 2.** Write lines 1 and 2. **Done when** the check shows **Done**.
"""),
        code(TASKS["# TODO Task 2"][0]),
        md(fold("Hint", "Both lines use only names that are already there: `got`, `guess`, `alpha` and `surprise`.")
           + "\n\n" + solution(TASKS["# TODO Task 2"], """
- **Line 1** is positive if the move was better than expected, and negative if it was worse.
- **Line 2** moves the guess a part of the way. With `alpha = 1` the robot believes only the last try, with `alpha = 0` it never learns.

This update is called **Q-learning**.
""")),
        md("""
### Task 3: practise

Now both functions work together. One practice run ends when the robot arrives, or after 100 steps.

> **TODO, Task 3.** Write lines 1 and 2. **Done when** the check shows **Done**. The check lets your robot practise 120 times.
"""),
        code(TASKS["# TODO Task 3"][0]),
        md(fold("Hint", "Line 1 calls your function from Task 1, line 2 calls your function from Task 2. Copy the names in the brackets from the first line of each function, in the same order.")
           + "\n\n" + solution(TASKS["# TODO Task 3"], """
- **Line 1** asks the robot for an action, with the curiosity that we give to `train`.
- **Line 2** stands directly after the step, because now the robot knows the reward and the new square. `learn` changes the table `Q` itself, so nothing is returned.
""")),
        md("""
---
## Part 3: Experiment (37–57 min)

`experiment(name, values)` trains 10 new robots for every value with **your** functions. Change only **one** setting at a time. Otherwise you cannot say what caused the difference.

**TODO 2, write.** Choose **at least three** rows. Write your prediction first, then run the experiment.

| Setting | Values to compare | My prediction | What happened | Why |
|---|---|---|---|---|
| `"alpha"`, the learning rate | 0.05, 0.5 | | | |
| `"curiosity"`, the exploration rate | 0, 0.2, 0.9 | | | |
| `"goal"`, the reward for the goal | 5, 50, 200 | | | |
| `"bump"`, the penalty for a bump | 0, -5, -20 | | | |
| `"episodes"`, the practice runs | 10, 100, 500 | | | |
"""),
        code('''
# TODO 2: one experiment per run. Change the name and the values.
experiment("alpha", [0.05, 0.5])
'''),
        md("""
**TODO 3, write.** Compare the goal rewards 50 and 200. The points in the test rise a lot. Did the robot get better? Which column of the table tells you?

*My answer:*
"""),
        md("""
---
## Part 4: Evaluate (57–69 min)

### Task 4: your graphs

> **TODO, Task 4.** Write lines 1 and 2. **Done when** you see two curves: the points go up, and the steps go down.
"""),
        code(TASKS["# TODO Task 4"][0]),
        md(fold("Hint", "`left.plot([1, 3, 2])` draws three values. Here the values are `smooth(points)`.")
           + "\n\n" + fold("Solution", "```python\nleft.plot(smooth(points))      # line 1\nright.plot(smooth(steps))      # line 2\n```\n\nThe curves do not become perfectly flat, because the robot stays curious during practice and makes a random move in 20% of the steps.")),
        md("""
### Before and after

A fair test uses only the best known moves: no curiosity and no more learning.
"""),
        code("""
beginner = np.zeros((70, 4))                             # a robot without any experience

test_robot({"before the practice": beginner, "after the practice": Q})
show_route(Q)
"""),
        md("""
**TODO 4, write.** Explain in three or four sentences how the behaviour changed. Use one number from the graphs and one number from the test.

*My explanation:*
"""),
        md("""
### Challenge: a door opens

The robot knows its way of 17 steps. Now a door opens in the wall, and there is a new way with only **11 steps**. The robot practises 300 more runs. Nobody tells it about the door.

**TODO 5, predict.** Which robots will find the door: those with curiosity 0, 0.2 or 0.5?

*My prediction and my reason:*
"""),
        code("door_experiment([0, 0.2, 0.5])"),
        md("""
**TODO 6, write.** What did you see, and what does it say about “it works, so stop exploring”?

*My answer:*
"""),
        md("""
---
## Finish (69–75 min)

### Q-learning is one way to learn

The four components do **not** say *how* an agent learns. Your robot uses points (reinforcement learning). A spam filter is a learning agent too: the performance element sorts the mail, the critic is the user who presses *not spam*, and the learning element changes the weights of words. It uses marked examples and no Q-table.

**TODO 7, write.** Name one more learning agent that does **not** use rewards. What is its critic?

*My answer:*

**TODO 8.** Go back to TODO 1 and fill in the third column.
"""),
        *checkpoint(4),
        md("""
**TODO 9, reflect.**

- *The most important thing I learned:*
- *One situation in which I would not let a robot learn by trying:*
"""),
        report("Lab 4", ["Task 1", "Task 2", "Task 3"]),
        submit("the table of components, your three functions, at least three experiments with prediction and reason, your graphs, the test before and after, and your explanation", [
            ("Four components, in the simulation and in the code (TODO 1 and 8)", 4), ("Working learning agent (Tasks 1 to 3)", 8), ("Three experiments: prediction, result, reason (TODO 2 and 3)", 6), ("Graphs, test and explanation (Task 4, TODO 4)", 4), ("The door and the other learning agent (TODO 5 to 7)", 3)],
            "**Next:** in Lab 5 your group gets a robot that fails. You find out why, and you repair it."),
    ]


TEXT = [
    ("**TODO 1, write.** Fill", """
| Component | In the simulation | In the code |
|---|---|---|
| Performance element | Chooses the move with the highest guess | `choose`, line 2: `np.argmax(Q[state])` |
| Critic | Says how good the result was: points for the goal, a bump or a step | `env.step(action)` returns the `reward`. The fixed standard is in `UnknownCampus`, outside the robot |
| Learning element | Corrects the guess in the table | `learn`, lines 1 and 2 |
| Problem generator | Sometimes asks for a random move | `choose`, line 1: `random.randrange(4)` |
"""),
    ("**TODO 2, write.** Choose", """
The numbers of your run are in the table under each experiment. These are ours.

| Setting | What happened | Why |
|---|---|---|
| alpha 0.05 against 0.5 | Five deliveries in a row from about run 85 against run 13. Both find the way of 17 steps in the end. | With 0.05 the robot believes only 5% of each surprise, so good news travels slowly from the goal back to the start. |
| curiosity 0, 0.2, 0.9 | With 0.9 it never delivers five times in a row during practice, but in the test it knows the way. With 0 it is the quickest here. | 0.9 means nearly always random moves. Zero works on this campus only because every tried move costs points, so an untried move looks better. The door experiment shows the weakness. |
| goal 5, 50, 200 | The steps are the same: 17. Only the points change. | The best way stays the best way. The prize only changes the size of the numbers. |
| bump 0, −5, −20 | Without a penalty it needs about twice as many runs. Between −5 and −20 there is little difference. | A bump then costs only the step, so the robot learns slowly that a wall is useless. |
| episodes 10, 100, 500 | After 10 runs no robot arrives in the test. After 100 runs all do. 500 runs bring nothing more. | Once the guesses along the way are right, more practice does not shorten it. |
"""),
    ("**TODO 3, write.** Compare", "No. The test needs 17 steps in both cases. The points are higher only because the same arrival now pays 200. To compare two settings, use a measure that does not change with the setting: the steps, or the number of robots that arrive."),
    ("**TODO 4, write.** Explain", "At first the robot moves at random, bumps into walls and nearly always gives up after 100 steps. In the graph the points start far below −100 and the steps near 100. After about 15 practice runs the steps fall quickly, and after 50 runs the curve is flat. In the test, the robot with experience delivers 100 of 100 parcels in 17 steps with 33 points, and the beginner delivers none. It learned this from points alone, and nobody showed it the way."),
    ("**TODO 5, predict.**", "The robots with curiosity 0 will not find it. They know a way that works, and they never leave it. The more curious robots have a chance, because a random move can lead them through the door."),
    ("**TODO 6, write.** What did", "With curiosity 0 no robot uses the door. With 0.2 a bit more than half of them do, and with 0.5 nearly all. A robot that stops exploring cannot notice that the world became better. In practice, engineers reduce the curiosity slowly but keep a little of it, or they start exploring again when something changes."),
    ("**TODO 7, write.** Name", "For example a music app that suggests songs from examples: the critic compares the prediction with the songs that the user really played to the end. Or a program that reads handwritten numbers: the critic compares its answer with the correct label."),
    ("**TODO 9, reflect.**", """
- *Learned:* the robot needs no map, but it needs many tries and good points.
- *Not by trying:* a car in real traffic, or a robot in a hospital. Each wrong try could hurt somebody. Practise in a simulation first.
"""),
]
CODE = [('''# TODO 2: one experiment per run. Change the name and the values.
experiment("alpha", [0.05, 0.5])''', '''experiment("alpha", [0.05, 0.5])
experiment("curiosity", [0, 0.2, 0.9])
experiment("goal", [5, 50, 200])
experiment("bump", [0, -5, -20])
experiment("episodes", [10, 100, 500])''')]

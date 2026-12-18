"""Chapter 3, Lab 3: Plan the exam week with local search (75 minutes)."""
from .parts import HOW, art, checkpoint, code, fold, md, part, report, setup, submit

NAME = "Lab_03_Plan_the_Exam_Week_with_Local_Search"
TASKS = {
    "# TODO Task 1": ('''
# TODO Task 1: replace the three dots ... Then run this cell.

class ExamProblem:
    """An exam week. A plan is a list: plan[3] is the slot of exam number 3."""

    def __init__(self, week="small"):
        self.names, self.slots, self.shared = WEEKS[week]          # given: shared[a, b] = students who write a and b

    def random_plan(self):
        return [random.randrange(len(self.slots)) for _ in self.names]

    def cost(self, plan):
        """How many students have two exams at the same time?"""
        total = 0
        for (a, b), students in self.shared.items():               # given: a and b are the numbers of two exams
            # TODO line 1: are both exams in the same slot? Use plan[a] == plan[b]
            if ...:
                total += students
        return total


check_cost(ExamProblem)                              # given: shows Done, or the line to look at
''', ["plan[a] == plan[b]"]),
    "# TODO Task 2": ('''
# TODO Task 2: replace the three dots ... Then run this cell.

class MovableExams(ExamProblem):                     # given: everything from Task 1, and two new methods
    def neighbours(self, plan):
        """All plans in which exactly one exam has another slot."""
        result = []
        for exam in range(len(plan)):
            for slot in range(len(self.slots)):
                if slot != plan[exam]:
                    # TODO line 2: the plan before the exam, the new slot, the plan behind it. Use plan[:exam] + [slot] + plan[exam + 1:]
                    result.append(...)
        return result

    def random_neighbour(self, plan):                # given: only one of them, chosen by chance
        exam = random.randrange(len(plan))
        slot = random.choice([s for s in range(len(self.slots)) if s != plan[exam]])
        return plan[:exam] + [slot] + plan[exam + 1:]


check_neighbours(MovableExams)                       # given: shows Done, or the line to look at
''', ["plan[:exam] + [slot] + plan[exam + 1:]"]),
    "# TODO Task 3": ('''
# TODO Task 3: replace the three dots ... Then run this cell.

def hill_climbing(problem, plan):
    way = [problem.cost(plan)]                       # given: the cost after each step
    while True:
        # TODO line 3: the neighbour with the smallest cost. Use min(problem.neighbours(plan), key=problem.cost)
        best = ...
        # TODO line 4: stop if this neighbour is not better. Use problem.cost(best) >= problem.cost(plan)
        if ...:
            return plan, way
        plan = best
        way.append(problem.cost(plan))


check_climbing(hill_climbing, MovableExams)          # given: shows Done, or the line to look at
''', ["min(problem.neighbours(plan), key=problem.cost)", "problem.cost(best) >= problem.cost(plan)"]),
    "# TODO Task 4": ('''
# TODO Task 4: replace the three dots ... Then run this cell.

def accept(worse, T):
    """Take the new plan? worse = new cost - old cost."""
    if worse <= 0:
        return True                                  # given: better or equal, always yes
    # TODO line 5: worse, so ask chance. Use random.random() < math.exp(-worse / T)
    return ...


def annealing(problem, plan, T=20, cooling=0.997):
    now = problem.cost(plan)
    best, lowest, way = plan, now, [now]             # given: remember the best plan that was ever seen
    while T > 0.5:
        other = problem.random_neighbour(plan)
        new = problem.cost(other)
        if accept(new - now, T):
            plan, now = other, new
        if now < lowest:
            best, lowest = plan, now
        way.append(now)
        # TODO line 6: cool down a little. Use T * cooling
        T = ...
    return best, way


check_annealing(accept, annealing, MovableExams)     # given: shows Done, or the line to look at
''', ["random.random() < math.exp(-worse / T)", "T * cooling"]),
    "# TODO Task 5": ('''
# TODO Task 5: replace the three dots ... Then run this cell.

def crossover(mother, father, cut):
    # TODO line 7: the beginning of the mother and the end of the father. Use mother[:cut] + father[cut:]
    return ...


def fitness(problem, plan):
    # TODO line 8: 1 for a perfect plan, and nearly 0 for a terrible one. Use 1 / (1 + problem.cost(plan))
    return ...


def genetic(problem, size=40, rounds=100):           # given: one round is one generation
    population = [problem.random_plan() for _ in range(size)]
    way = []
    for _ in range(rounds):
        population.sort(key=problem.cost)
        way.append(problem.cost(population[0]))
        if way[-1] == 0:
            break
        chances = [fitness(problem, plan) for plan in population]
        children = population[:2]                    # the two best plans stay alive
        while len(children) < size:
            mother, father = random.choices(population, chances, k=2)
            child = crossover(mother, father, random.randrange(1, len(mother)))
            if random.random() < 0.9:                # mutation: one exam moves
                child = problem.random_neighbour(child)
            children.append(child)
        population = children
    return min(population, key=problem.cost), way


check_genetic(crossover, fitness, MovableExams)      # given: shows Done, or the line to look at
''', ["mother[:cut] + father[cut:]", "1 / (1 + problem.cost(plan))"]),
}

SIMULATIONS = {"climb": {
    "algorithms": ["hill", "anneal"], "lands": ["one", "three", "plateau", "rough"], "land": "one", "start": 12,
    "experiments": [
        {"id": "A", "name": "The first hill", "land": "three", "alg": "hill", "start": 30, "need": ["hill", "many-hill"],
         "observe": "Thick fog. The climber stands at place 30 and sees only the next step to both sides. The rule is: go up, and stop if nothing is higher.",
         "ask": "There are three peaks. How many of 100 random starts will end on the highest one?",
         "options": ["All of them", "About 40", "Fewer than 10"], "answer": 1,
         "steps": ["Press <b>Run</b>. Where does the climber stop? Then switch the fog off.", "Press <b>100 random starts</b>."],
         "explain": "40 of 100. From place 30, the climber ends at place 42, on the peak in the middle. It believes that this is the top, because both neighbours are lower. This is a <b>local maximum</b>. Only the start decides which hill is climbed."},
        {"id": "B", "name": "No way is up", "land": "plateau", "alg": "hill", "start": 12, "need": ["many-hill-0", "many-hill-10", "many-hill-30"],
         "observe": "On the left there is a long flat piece, a <b>plateau</b>. All places on it have the same height.",
         "ask": "The climber may now walk up to 30 steps on flat ground. How many of 100 starts reach the top?",
         "options": ["48, as before", "About 70", "All 100"], "answer": 2,
         "steps": ["Press <b>Run</b>, then <b>100 random starts</b> with 0 steps to the side.", "Move <b>Steps to the side</b> to 10 and press <b>100 random starts</b>. Then do the same with 30."],
         "explain": "Without steps to the side 48 reach the top, with 10 of them 60, and with 30 all 100. The plateau is only 29 places long, so 30 steps are enough to find its end. A small change of the rule, and a very different result."},
        {"id": "C", "name": "Allowed to go down", "land": "rough", "alg": "hill", "start": 20, "t0": 10, "cool": 0.98, "need": ["many-hill", "many-anneal"],
         "observe": "Rough ground with many small hills. Hill climbing stops on the first one. <b>Simulated annealing</b> sometimes goes down, often at the beginning and nearly never at the end.",
         "ask": "Hill climbing reaches the top from 10 of 100 starts. And annealing?",
         "options": ["Also about 10", "About 50", "About 90"], "answer": 2,
         "steps": ["Press <b>100 random starts</b> with <b>Hill climbing</b>.", "Choose <b>Simulated annealing</b> and press <b>Run</b>. Watch the temperature.", "Press <b>100 random starts</b>."],
         "explain": "92 of 100. A small valley is no problem for a climber that may go down a little. But look at the last column: one run needs about 149 steps, and hill climbing only 2. Nothing is free."},
        {"id": "D", "name": "Too much hurry", "land": "three", "alg": "anneal", "start": 12, "t0": 40, "cool": 0.7, "need": ["many-anneal-0.7", "many-anneal-0.98", "many-anneal-0.995"],
         "observe": "The three peaks again, now with annealing. The temperature falls quickly: × 0.7 in each step. Hill climbing reached the top from 40 of 100 starts.",
         "ask": "How many will it be with this quick cooling?",
         "options": ["Fewer than 40", "About 40", "Many more than 40"], "answer": 0,
         "steps": ["Press <b>100 random starts</b> with × 0.7.", "Now cool more slowly: × 0.98 and × 0.995. Press <b>100 random starts</b> each time."],
         "explain": "Only 24. The climber jumps around for a few steps, and then it is cold before it has found a good region. With × 0.98 it is 50 and with × 0.995 it is 72. <b>Slow cooling needs more steps and gives better results.</b>"},
    ]}}

CHECKPOINT = [
    {"type": "mcq", "q": "When does hill climbing stop?", "options": ["When the cost is 0", "When no neighbour is better", "When all plans were tested", "After 100 steps"], "answer": 1,
     "explain": "It knows only its neighbours. If none of them is better, it stops, and this can be a local optimum with a high cost."},
    {"type": "predict", "q": "The new plan is worse by 10. What is the chance to accept it at T = 10?", "code": ["random.random() < math.exp(-worse / T)"],
     "options": ["10%", "37%", "50%", "100%"], "answer": 1, "explain": "math.exp(-10 / 10) is e to the power of -1, about 0.37. At T = 1 it would be practically 0."},
    {"type": "debug", "q": "This annealing never ends. Which line is wrong?", "code": ["while T > 0.5:", "    other = problem.random_neighbour(plan)", "    if accept(problem.cost(other) - problem.cost(plan), T):", "        plan = other", "    T = T * 1"], "answer": 4,
     "explain": "T stays the same for ever. The factor must be smaller than 1, for example 0.997."},
    {"type": "mcq", "q": "For which problem is local search a good choice?", "options": ["Find the cheapest way to Pokhara", "Solve a maze", "Give 400 students a place in 30 groups", "Find the moves that solve a puzzle"], "answer": 2,
     "explain": "Only the finished groups count, and nobody asks in which order they were made. In the other three, the way itself is the answer."},
]


def cells():
    return [
        md("""
# Lab 3: Plan the exam week with local search

**CMP 342 Artificial Intelligence and Neural Network, Chapter 3: Problem Solving and Search**<br>
BE Software Engineering, NCIT · 75 minutes · 25 marks

In Labs 1 and 2 the answer was a **way**. Today nobody asks for the way. The college needs an exam plan in which no student has two exams at the same time. There are 12 exams and 4 days, so there are 4<sup>12</sup> = 16 777 216 plans. You do not test all of them. You take **one** plan and make it better, step by step. This is called **local search**.
"""),
        art("local_search", "Hill climbing takes the best neighbour and stops when nothing is better. Simulated annealing sometimes accepts a worse plan while it is hot. A genetic algorithm mixes two plans into a new one."),
        md("""
**After this lab you can**

- write a planning problem as a plan, a cost and neighbours,
- explain why hill climbing gets stuck, and what helps,
- write hill climbing, simulated annealing and the important parts of a genetic algorithm,
- compare three algorithms fairly and choose one for a real problem.

| Time | Part | What you do |
|---|---|---|
| 0–14 min | **Part 1** You plan the week | a plan by hand, and its cost |
| 14–29 min | **Part 2** A climber in the fog | four experiments in the simulation |
| 29–41 min | **Part 3** Always the best step | neighbours and hill climbing |
| 41–53 min | **Part 4** Sometimes a bad step | simulated annealing |
| 53–61 min | **Part 5** Two parents, one plan | a genetic algorithm |
| 61–70 min | **Part 6** The race | a small week and a large one |
| 70–75 min | Finish | your conclusion, the checkpoint |

**Short of time?** Do the experiments A, C and D in class. B and the challenge can be done at home.
"""),
        md(HOW),
        *setup(),
        md("""
---
## Part 1: You plan the week (5–14 min)

Some students write two of these exams, for example because they repeat one. If both are on the same day, these students have a problem. **The cost of a plan is the number of students with a clash.** The best possible cost is 0.

> **TODO, Task 1.** Write the cost.
"""),
        code(TASKS["# TODO Task 1"][0]),
        md(fold("Hint", "`plan[a]` is the day of exam a, as a number. `plan[b]` is the day of exam b. Two equal signs ask a question, one equal sign stores a value.") + "\n\n"
           + part(TASKS, 1, "The cost is the only thing that the algorithms will ever see. They do not know what an exam is. If you forget something important here, for example that a room is too small, every algorithm will forget it too.")),
        md("""
Now you are the algorithm. Change the days until the cost is as low as possible. You have **four minutes**.
"""),
        code('''
# TODO 1: change the days. Possible are "Sunday", "Monday", "Tuesday" and "Wednesday".
my_plan = {
    "AI": "Sunday",
    "Networks": "Sunday",
    "Databases": "Sunday",
    "Web": "Monday",
    "Security": "Monday",
    "Statistics": "Monday",
    "Graphics": "Tuesday",
    "Design": "Tuesday",
    "Economics": "Tuesday",
    "Cloud": "Wednesday",
    "Robotics": "Wednesday",
    "Ethics": "Wednesday",
}

show_plan(ExamProblem(), my_plan, "My plan")
'''),
        md("""
**TODO 1, write.**

- *My best cost after four minutes: __ . The best cost of the class: __*
- *How did I choose the next change?*
- *At one moment, every single change made it worse:* (yes / no)*. What did I do then?*
"""),
        md("""
---
## Part 2: A climber in the fog (14–29 min)

Imagine that every plan is a place in the mountains. A good plan is high, a bad plan is low. You stand in thick fog and see only the places next to you. How do you find the highest peak?

Do the experiments **A to D**: observe, predict, experiment, explain.
"""),
        code('simulation("climb")'),
        md("""
**TODO 2, write.** One row for each experiment.

| Experiment | My prediction | Result | Why |
|---|---|---|---|
| A The first hill | | __ of 100 | |
| B No way is up | | 0 steps: __ , 10 steps: __ , 30 steps: __ | |
| C Allowed to go down | | hill climbing: __ , annealing: __ | |
| D Too much hurry | | × 0.7: __ , × 0.98: __ , × 0.995: __ | |

*In the simulation high is good. In our exam week low is good. What must be changed in the algorithms?*
"""),
        md("""
---
## Part 3: Always the best step (29–41 min)

A **neighbour** of a plan is the same plan with **one** exam on another day.

**TODO 3, predict.** *There are 12 exams and 4 days. A plan has __ neighbours.*

> **TODO, Task 2.** Write the line that builds one neighbour.
"""),
        code(TASKS["# TODO Task 2"][0]),
        md(fold("Hint", "`plan[:3]` are the first three entries. `plan[4:]` are all entries from number 4 on. Between them, `[slot]` is a list with one entry. Plus puts lists together.") + "\n\n"
           + part(TASKS, 2, "The old plan stays as it is, and a new list is made. This is important: the climber must be able to compare the old plan with all its neighbours.")),
        md("""
> **TODO, Task 3.** Write the two lines of hill climbing. Here the climber goes **down**, because the cost should be low.
"""),
        code(TASKS["# TODO Task 3"][0]),
        md(fold("Hint", """
3. `min(things, key=function)` gives back the thing for which the function is smallest. Write the name of the function without brackets.
4. Stop if the best neighbour costs the same or more. Think about `>` and `>=`: what happens on a plateau?
""") + "\n\n" + part(TASKS, 3, """
- **Line 3** looks at all 36 neighbours and takes the best one. This is called *steepest ascent*, or here steepest descent.
- **Line 4** needs `>=`. With `>` the climber would walk on a plateau for ever.""")),
        code('''
problem = MovableExams("small")

run_once(hill_climbing, problem)

many({"Hill climbing": hill_climbing}, problem)
'''),
        md("""
**TODO 4, write.**

- *In 100 runs, hill climbing finds a perfect plan __ times. One run calculates about __ plans.*
- *Compare this with the 16 777 216 possible plans:*
- *Look at the first timetable. The climber is stuck, although only one clash is left. Write down what happens if you move one of these two exams. Then look for a repair with* two *moves at the same time:*
"""),
        md("""
---
## Part 4: Sometimes a bad step (41–53 min)

**Simulated annealing** takes one random neighbour. A better plan is always accepted. A worse plan is accepted **by chance**: often while the temperature T is high, nearly never when T is low.

> **TODO, Task 4.** Write the chance and the cooling.
"""),
        code(TASKS["# TODO Task 4"][0]),
        md(fold("Hint", "`random.random()` is a number between 0 and 1. It is smaller than 0.3 in 30% of all cases. `math.exp(-worse / T)` is the chance: near 1 if T is large, near 0 if T is small.") + "\n\n"
           + part(TASKS, 4, """
- **Line 5** is the only difference to a careful climber. `worse` is in the numerator, so a very bad step has a smaller chance than a slightly bad one.
- **Line 6** makes the chance smaller in every step. A factor of exactly 1 would never end.""")),
        md("""
**TODO 5, predict.** Fill in the table before you run the next cell. Use: *nearly always, sometimes, nearly never.*

| The new plan is worse by | T = 20 | T = 5 | T = 1 |
|---|---|---|---|
| 1 | | | |
| 15 | | | |
"""),
        code('chance_table(accept)'),
        code('''
run_once(annealing, problem)

many({
    "Hill climbing": hill_climbing,
    "Annealing × 0.9": lambda problem, plan: annealing(problem, plan, cooling=0.9),
    "Annealing × 0.98": lambda problem, plan: annealing(problem, plan, cooling=0.98),
    "Annealing × 0.997": annealing,
}, problem)
'''),
        md("""
**TODO 6, write.**

- *In the curve, the cost goes up again and again. At the beginning* ______ *, at the end* ______ *, because*
- *Annealing with × 0.9 is worse than hill climbing. The reason is*
- *Cooling slowly costs __ calculated plans for each run and not __ .*
"""),
        md("""
---
## Part 5: Two parents, one plan (53–61 min)

A **genetic algorithm** has 40 plans at the same time. Two parents are chosen, good plans more often. The child gets the beginning of one plan and the end of the other one. Then a **mutation** moves one exam.

> **TODO, Task 5.** Write the crossover and the fitness.
"""),
        code(TASKS["# TODO Task 5"][0]),
        md(fold("Hint", """
7. As in Task 2: a list up to the cut, plus a list from the cut on.
8. A low cost is good, but a *high* fitness is good. So the cost stands under the line of the fraction. The 1 below avoids a division by zero.
""") + "\n\n" + part(TASKS, 5, """
- **Line 7** mixes two plans. If the first half of the mother has no clash inside, the child keeps this good piece.
- **Line 8** gives the chance to become a parent. A plan with cost 0 has the fitness 1, a plan with cost 19 has 0.05.""")),
        code('run_once(genetic, problem)'),
        md("""
**TODO 7, experiment.** Find the line with `0.9` in Task 5. Change it to `0.0`, run both cells again, and write down the last cost. Then set it back to `0.9`.

- *Without mutation the cost ends at __ . The curve looks* ______ *, because*
"""),
        md("""
---
## Part 6: The race (61–70 min)

A fair race gives each algorithm the **same number of calculated plans**. Hill climbing needs few plans for one run, so it may start again from a new random plan until its budget is used.

**TODO 8, predict.** *The small week will be won by* ______ *, because*
"""),
        code('race_weeks(hill_climbing, annealing, genetic, MovableExams("small"), budget=2000, races=20)'),
        md("""
Now the whole college writes exams: **30 exams in 6 slots**. There are 6<sup>30</sup> plans, a number with 24 digits. Each algorithm may calculate 40 000 of them. This takes between 5 and 30 seconds.

**TODO 9, predict.** *The large week will be won by* ______ *, because*
"""),
        code('race_weeks(hill_climbing, annealing, genetic, MovableExams("large"), budget=40000, races=5)'),
        md("""
**TODO 10, write.**

- *The winner of the small week and the winner of the large week are* (the same / different)*.*
- *Random restarts were good on the small week and not on the large one. Use the chance of one single run to explain it:*
- *An algorithm returns a plan with cost 8 for the large week. Can you be sure that a better plan exists? Can you be sure if it returns cost 0?*
"""),
        md("""
---
## Finish (70–75 min)

**TODO 11, conclude.** Use your own numbers.

| I would use | when | My proof, a number from today |
|---|---|---|
| Hill climbing with restarts | | |
| Simulated annealing | | |
| A genetic algorithm | | |

**TODO 12.** The head of the department says: “No student should have exams on two days in a row either, but this is less important than a clash.” *How do you change the cost? Which other lines of your code must be changed?*

*My answer:*
"""),
        *checkpoint(3),
        md("""
**TODO 13, reflect.**

- *My prediction that was most wrong, and what I learned from it:*
- *A situation in my life in which I was stuck on a local optimum, and the “bad step” that helped:*
"""),
        md(fold("Challenge for fast students: one more kind of move", """
Hill climbing is often stuck because two exams must move **at the same time**. Give the climber a second kind of neighbour: two exams change their days.

```python
class SwappableExams(MovableExams):
    def neighbours(self, plan):
        result = super().neighbours(plan)                      # all moves of one exam
        for a in range(len(plan)):
            for b in range(a):
                if plan[a] != plan[b]:
                    other = plan.copy()
                    other[a], other[b] = plan[b], plan[a]      # the two exams change their days
                    result.append(other)
        return result


many({"Hill climbing": hill_climbing}, SwappableExams("small"))
```

How many perfect plans do you get now? What is the price? Which of the three problems from the lecture (local maximum, plateau, ridge) does this help against?
""") + "\n\n" + fold("Solution of the challenge", """
81 of 100 runs end with a perfect plan, and before it was 32. The price: every plan has more neighbours, so one run calculates about 540 plans and not 250.

The plan from Part 3 shows why. Only *Databases* and *Design* were left on the same day. If *Web* and *Design* change their days, the plan is perfect. But each of the two moves alone makes it worse: the good way goes **diagonally**, as on a **ridge**. With the second kind of move the climber can walk along the ridge.
""")),
        report("Chapter 3, Lab 3", ["Task 1", "Task 2", "Task 3", "Task 4", "Task 5"]),
        submit("your plan by hand, the table of the experiments, five tasks, the two races and your conclusion", [
            ("The cost and your own plan (Task 1, TODO 1)", 3), ("Four experiments with predictions and reasons (TODO 2)", 6), ("Neighbours and hill climbing (Tasks 2 and 3, TODO 3 and 4)", 4), ("Simulated annealing (Task 4, TODO 5 and 6)", 4), ("Genetic algorithm (Task 5, TODO 7)", 2), ("The two races (TODO 8 to 10)", 3), ("Conclusion and reflection (TODO 11 to 13)", 3)],
            "**Next:** in Lab 4 somebody plays against you, and your program must think about the answers of the other side."),
    ]


TEXT = [
    ("**TODO 1, write.**", """
- Every honest number is a good answer. After four minutes many people have a cost between 3 and 12. The best possible cost is **0**. 72 of the 16 777 216 plans have it.
- Most people take an exam from the largest clash and look for a day where it fits. This is hill climbing.
- Usually yes. Then people move an exam although the cost goes up, or they change two exams at the same time, or they start again. These are the ideas of Parts 4 and 6 and of the challenge.
"""),
    ("**TODO 2, write.** One row", """
| Experiment | Result | Why |
|---|---|---|
| A The first hill | 40 of 100 | The climber ends on the hill on which it started. A local maximum looks like the top, because both neighbours are lower. |
| B No way is up | 0 steps: 48, 10 steps: 60, 30 steps: 100 | On a plateau no neighbour is better. With enough steps to the side the climber finds the end of the flat piece. |
| C Allowed to go down | hill climbing: 10, annealing: 92 | Small valleys stop hill climbing. Annealing can cross them while it is warm. |
| D Too much hurry | × 0.7: 24, × 0.98: 50, × 0.995: 72 | With quick cooling there is no time to find a good region. Slow cooling costs more steps. |

Only the direction of the comparison changes: the smallest cost and not the largest height, and a step is bad if the cost goes **up**.
"""),
    ("**TODO 3, predict.**", "12 exams × 3 other days = **36** neighbours."),
    ("**TODO 4, write.**", """
- **32** of 100 runs. One run calculates about **246** plans.
- 246 of 16 777 216 is about 0.0015%. Hill climbing looks at nearly nothing, and it is still successful in every third run.
- In the picture, only *Databases* and *Design* are on the same day (4 students). Move *Databases*: the cost becomes 10, 15 or 16. Move *Design*: 15, 8 or 12. So no single move helps. But if **Web** goes to Tuesday **and Design** goes to Wednesday, the cost is 0.
"""),
    ("**TODO 5, predict.**", """
| The new plan is worse by | T = 20 | T = 5 | T = 1 |
|---|---|---|---|
| 1 | nearly always (95%) | nearly always (82%) | sometimes (37%) |
| 15 | sometimes (47%) | nearly never (5%) | nearly never (0%) |
"""),
    ("**TODO 6, write.**", """
- At the beginning the cost jumps up and down, because T is high and most bad steps are accepted. At the end it only goes down or stays, because T is low.
- With × 0.9 the loop ends after 36 steps. This is not enough to move 12 exams to good places: 0 of 100 plans are perfect.
- With × 0.997, one run costs **1 229** calculated plans and not 246. In return, 89 of 100 plans are perfect and not 32.
"""),
    ("**TODO 7, experiment.**", "Without mutation the cost ends at **9**. The curve falls for a short time and then stays flat until generation 100. After some rounds all 40 plans are nearly the same, and crossover of two equal plans gives the same plan again. A day that no plan has for an exam can never come back."),
    ("**TODO 8, predict.**", "Hill climbing with restarts and annealing are nearly equal: 17 and 18 of 20 perfect plans. One run of hill climbing succeeds in 32% of the cases and needs about 250 plans, so 2 000 plans are enough for about eight attempts. The genetic algorithm needs more time and reaches 8 of 20."),
    ("**TODO 9, predict.**", "Annealing. Its average cost is 1.8, and 3 of 5 plans are perfect. Hill climbing with restarts has 10.8 on average, the genetic algorithm 19.0."),
    ("**TODO 10, write.**", """
- On the small week two methods are nearly equal. On the large week annealing wins clearly.
- On the small week, one run succeeds with a chance of 32%, so after eight attempts success is nearly certain. On the large week, hardly one run in a hundred succeeds, and the budget is enough for about 15 attempts only. **Restarts help if one attempt already has a fair chance.**
- With cost 8: no. Local search gives no proof, so we do not know whether a better plan exists. With cost 0: yes, we can be sure that nothing is better, because a cost can not be negative.
"""),
    ("**TODO 11, conclude.**", """
| I would use | when | My proof |
|---|---|---|
| Hill climbing with restarts | the problem is small, or one attempt is very cheap | small week: 17 of 20 with about half of the budget |
| Simulated annealing | the problem is large and there is time to cool slowly | large week: average cost 1.8, the others 10.8 and 19.0 |
| A genetic algorithm | pieces of two solutions fit together well, or many computers can work at the same time | here it was not the best choice: 8 of 20 and 0 of 5 |

**TODO 12.** Only the method `cost` changes: for two exams on days next to each other, add a smaller number, for example `0.1 * students` if `abs(plan[a] - plan[b]) == 1`. The neighbours and all three algorithms stay as they are. This is the advantage of a clean formulation.
"""),
    ("**TODO 13, reflect.**", """
- *Most wrong:* for example “the genetic algorithm wins, because evolution is the most intelligent method”. A fair race showed something else.
- *Stuck:* for example a job or a way of studying that is good enough, while every small change feels worse. A step back, such as learning a new method slowly, can lead to a better place.
"""),
]
CODE = [
    ('''    "AI": "Sunday",
    "Networks": "Sunday",
    "Databases": "Sunday",
    "Web": "Monday",
    "Security": "Monday",
    "Statistics": "Monday",
    "Graphics": "Tuesday",
    "Design": "Tuesday",
    "Economics": "Tuesday",
    "Cloud": "Wednesday",
    "Robotics": "Wednesday",
    "Ethics": "Wednesday",''', '''    "AI": "Monday",
    "Networks": "Monday",
    "Graphics": "Monday",
    "Security": "Sunday",
    "Cloud": "Sunday",
    "Ethics": "Sunday",
    "Databases": "Tuesday",
    "Web": "Tuesday",
    "Statistics": "Tuesday",
    "Design": "Wednesday",
    "Economics": "Wednesday",
    "Robotics": "Wednesday",'''),
]

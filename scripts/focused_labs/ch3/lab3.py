from parts import code, header, hints, md, question, stub, submission, task

NAME = "Lab_03_Local_Search_Hill_Climbing_Annealing_Genetic"
REF = "reference_local.py"


def cells(solution):
    q = lambda label, text, answer: question(solution, label, text, answer)
    return [
        *header(3, "Local search: plan the exam week with hill climbing, simulated annealing and a genetic algorithm",
                "The exam office must place **10 exams** into **10 slots**: five days, a morning and an afternoon session each. "
                "No student group may have two exams at the same time, and nobody wants two exams on one day. There is no path to "
                "find here. Only the finished timetable counts. A local search starts from some timetable and improves it step by "
                "step. You write three of them and let them plan the same exam week.",
                [("0–5 min", "The exam week", "nothing: look"),
                 ("5–25 min", "**Part 1** Hill climbing", "`hill_climbing`"),
                 ("25–50 min", "**Part 2** Simulated annealing", "`simulated_annealing`"),
                 ("50–72 min", "**Part 3** Genetic algorithm", "`select`, `crossover`, `mutate`, `genetic_algorithm`"),
                 ("72–75 min", "Finish", "your comparison")]),

        md("""---
## The exam week (0–5 min)

**A timetable is a string of 10 digits.** Digit *i* is the slot of exam *i*, in the order AI, SE, DB, CN, OS, WT, ES, EC, PS, CG. It is the same idea as 8 queens in the lecture, where digit *i* is the row of the queen in column *i*.

| slot | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| day | Sun | Sun | Mon | Mon | Tue | Tue | Wed | Wed | Thu | Thu |
| session | morning | afternoon | morning | afternoon | morning | afternoon | morning | afternoon | morning | afternoon |

So `"0011223344"` puts AI and SE on Sunday morning, DB and CN on Sunday afternoon, and so on.

**The score** (the value of a state, higher is better) starts at 100:

- **−5 for every clash**: a group has two exams in the same slot. Its students cannot write both.
- **−2 for every same-day pair**: a group has two exams on one day.

A perfect timetable has the score 100.

| You ask | You get |
|---|---|
| `problem.value(timetable)` | the score, 0 to 100 |
| `problem.neighbours(timetable)` | the 90 timetables in which **one exam has moved** to another slot |
| `problem.random_neighbour(timetable)` | one of them, at random (Part 2) |
| `problem.random_timetable()` | a random timetable (Part 3) |
| `show_timetable(timetable)` | a picture of any timetable, with its problems |

Run the cell. You see which group writes which exam, and the first timetable of the exam office."""),
        code('''exam_week()

problem = ExamWeek()
print(problem.value("0011223344"), problem.value("0123456789"))
print(len(problem.neighbours("0011223344")), "neighbours, for example", problem.neighbours("0011223344")[:3])'''),
        md("Try it yourself: change one digit of `\"0123456789\"` and look at the score. Can you remove a problem by hand?"),
        code('''show_timetable("0123456789")'''),

        # ---------------------------------------------------------------- Part 1
        md("""---
## Part 1: Hill climbing (5–25 min)

**The steps**

1. Set current = the start state.
2. Look at **all neighbours** of current and take the best one, *next*.
3. If value(next) ≤ value(current), return current and stop: no neighbour is better.
4. Otherwise set current = next and go to step 2.

Here a step means: of all 90 ways to move **one** exam, make the one that raises the score most.

**Rule for your code**: call `problem.neighbours(current)` once in every step. `max(list, key=problem.value)` gives the element with the largest value."""),
        q("Q1 · predict.", "The check starts your climber from 20 random timetables. How many of the 20 will reach a perfect timetable (100)?",
          "Only 4. The other 16 stop at 96 or 98: one or two groups still have two exams on one day, but every single move makes the score worse or keeps it equal."),
        task(solution, "# Part 1: write hill_climbing. Then run this cell.",
             stub("hill_climbing", "problem, start", "Steepest-ascent hill climbing. Return the timetable where it stops."),
             REF, ["hill_climbing"], "check_hill_climbing(hill_climbing)"),
        hints("""A `while True:` loop. In it: the best neighbour, the test of step 3 with `return current`, and `current = best`.""",
              """`best = max(problem.neighbours(current), key=problem.value)`. Use `<=` in the test, so that the climber also stops when the best move does not change the score."""),
        q("Q2 · explain.", "Play the animation, and choose a climber that stops below 100. Read the last timetable: which problem is left? Why can hill climbing not repair it, although a perfect timetable exists?",
          "4 of 20 reach 100; the others stop at 98 or 96. A stuck climber has no clash left, but one or two groups still have two exams on one day. Every move of one exam either makes a new problem or only trades one problem for another, so no neighbour is better. Two moves one after the other would repair it, but the first one does not raise the score, and hill climbing never takes such a step. The timetable is a local maximum."),

        # ---------------------------------------------------------------- Part 2
        md("""---
## Part 2: Simulated annealing (25–50 min)

**The steps**

1. Set current = start and T = a high start temperature.
2. If T is very small (T < T_min), return current and stop.
3. Choose a **random neighbour**, *next*.
4. Compute ΔE = value(next) − value(current).
5. If ΔE > 0, set current = next. Otherwise set current = next only **with probability e<sup>ΔE / T</sup>**.
6. Lower the temperature, T = cooling · T, and go to step 2.

Here a step means: move one random exam to a random slot. A worse timetable is accepted sometimes, more often when T is high.

**Rules for your code**

- Use `problem.random_neighbour(current)` in step 3.
- *With probability p* in Python: `random.random() < p`. And e<sup>x</sup> is `math.exp(x)`.
- The check uses the start values `T=5.0, cooling=0.998, T_min=0.05`: about 2,300 steps."""),
        q("Q3 · predict.", "A move makes a new clash: ΔE = −5. What is the chance to accept it when T = 5? And when T = 1?",
          "e<sup>−5/5</sup> = e<sup>−1</sup> = 0.37 when hot, and e<sup>−5</sup> = 0.007 when cold. Hot, the search accepts a new clash about every third time; cold, it nearly never does."),
        task(solution, "# Part 2: write simulated_annealing. Then run this cell.\nimport math\nimport random",
             stub("simulated_annealing", "problem, start, T=5.0, cooling=0.998, T_min=0.05",
                  "Simulated annealing. Return the timetable where it ends."),
             REF, ["simulated_annealing"], "check_annealing(simulated_annealing)"),
        hints("""The loop is `while T >= T_min:`, and its last line is `T = T * cooling`.""",
              """Step 5 in one line: `if delta > 0 or random.random() < math.exp(delta / T): current = next_state`. Python does not compute `math.exp` when `delta > 0` is already true."""),
        q("Q4 · explain.", "Play the animation. The chart on the right shows the score of current and the temperature. Describe the three phases of the run. What does the check say about worse moves in the hot and in the cold half?",
          "Hot: the score jumps up and down, because worse moves, even new clashes, are often accepted. Cooling: the score stays higher and higher, fewer worse moves are taken, and the clashes disappear. Cold: it accepts almost no worse move and only repairs the last same-day pairs, ending at 100. The check: about 1,600 of 18,000 worse moves accepted in the hot first half, only 3 of 20,000 in the cold second half."),
        md("""### Hill climbing against annealing: which is less work?

The same 20 starts for both. The table also counts the **timetables scored**: every call of `problem.value`. One step of hill climbing scores all 90 neighbours; one step of annealing scores only two timetables."""),
        code('''race(hill_climbing, simulated_annealing)'''),
        q("Q5 · explain.", "How often does each search find a perfect timetable, and how many timetables does each score per run? Hill climbing with **random restarts** starts again from a new random timetable until it finds 100. About how many restarts would it need, and is it then more or less work than annealing?",
          "Hill climbing finds 100 in 4 of 20 runs and scores about 465 timetables per run (5 steps of 90 neighbours). Annealing finds 100 in 20 of 20 but scores about 4,600 (2,300 steps of two). With random restarts hill climbing needs on average 20 ÷ 4 = 5 starts, so about 5 × 465 ≈ 2,300 timetables: less work than annealing here. Annealing needs no restarts, and it wins when local maxima are many and deep."),

        # ---------------------------------------------------------------- Part 3
        md("""---
## Part 3: Genetic algorithm (50–72 min)

Now a whole **population** of timetables searches together. Each timetable is already a string of digits, so crossover and mutation work directly on it, as with 8 queens. The fitness is the score: `problem.value(timetable)`.

**The steps**

1. Create a **population** of k random states, each written as a string.
2. Compute the **fitness** of every state.
3. **Select** two parents. The chance of a state is its fitness ÷ the sum of all fitness values.
4. **Crossover:** choose a random cut point and swap the tails. This gives two children.
5. **Mutation:** with a small probability, change one random digit of each child.
6. Repeat steps 3–5 until there are k children. They are the new population.
7. If a state is good enough or the time is over, return the best state. Otherwise go to step 2.

In the exam week: crossover takes the slots of the first exams from the mother and the rest from the father. Mutation moves one random exam to a random slot: a random digit from `SLOTS = "0123456789"`.

First the three operators, each with its own check."""),
        task(solution, "# Part 3a: write select, crossover and mutate. Then run this cell.\nimport random",
             stub("select", "population, fitness", "Return one timetable. Its chance is its fitness / the sum of all fitness values.") + "\n\n\n" +
             stub("crossover", "mother, father", "Cut both at the same random place, 1 to len - 1. Return two children: (head of mother + tail of father, head of father + tail of mother).") + "\n\n\n" +
             stub("mutate", "child, p_mutation", "With the probability p_mutation, give one random exam a random slot from SLOTS. Return the new string."),
             REF, ["select", "crossover", "mutate"], "check_select(select)\ncheck_crossover(crossover)\ncheck_mutate(mutate)"),
        hints("""`random.choices(population, weights=fitness)` returns a list with one element, chosen by weight. `random.randint(1, len(mother) - 1)` gives a cut. `random.randrange(len(child))` gives a position, `random.choice(SLOTS)` a slot.""",
              """Strings cannot be changed in place. Build a new one: `child[:i] + random.choice(SLOTS) + child[i + 1:]`."""),
        md("""Now the loop. Return the **list of all populations**: the first, random one, and one more for every generation. The animation shows the best timetable of each generation."""),
        task(solution, "# Part 3b: write genetic_algorithm. Then run this cell.",
             stub("genetic_algorithm", "problem, k=40, generations=60, p_mutation=0.1",
                  "Return the list of all populations: [first population, after generation 1, ..., after the last]."),
             REF, ["genetic_algorithm"], "check_genetic_algorithm(genetic_algorithm)"),
        hints("""Before the loop: `population = [problem.random_timetable() for _ in range(k)]` and `history = [population]`.""",
              """In each generation: compute the list `fitness` once, then fill a new list `children` with `while len(children) < k:` (select twice, cross over, mutate both). Then `population = children[:k]` and append it to `history`."""),
        q("Q6 · explain.", "Play the animation. What happens to the bars of the population in the first ten generations? Does the best timetable always reach 100? What does mutation add that crossover cannot?",
          "The bars grow fast and become alike: the mean score rises from about 65 to about 84, because good timetables become parents more often. The best of the last generation is high (87 to 100 in the five runs), but only one run found a perfect timetable. Crossover only mixes slots that the population already has. If no timetable has exam CG on Wednesday, only mutation can bring that slot in."),

        # ---------------------------------------------------------------- Finish
        md("---\n## Finish (72–75 min)"),
        q("Q7 · conclude.", "Use your numbers. The exam office asks you which method to use next semester.\n\n| | perfect timetables | why |\n|---|---|---|\n| Hill climbing | | |\n| Simulated annealing | | |\n| Genetic algorithm | | |",
          "Hill climbing: 4 of 20, it stops on the first local maximum (96 or 98), but each run is very cheap. Simulated annealing: 20 of 20, worse moves at a high temperature let it leave local maxima, and cooling makes it settle at the end. Genetic algorithm: good timetables in every run, perfect in 1 of 5; the population explores many timetables at once, but it is slow at the last small repairs. Recommendation: annealing, or hill climbing with random restarts, which was even less work here. In practice one often finishes a GA with a short hill climb."),
        submission([("Part 1: hill climbing works (Done), Q1, Q2", 6),
                    ("Part 2: annealing works (Done), Q3, Q4, Q5", 9),
                    ("Part 3: the GA works (four times Done), Q6", 7),
                    ("Q7: conclusion with your own numbers", 3)]),
    ]

from parts import code, header, hints, md, question, stub, submission, task

NAME = "Lab_02_Informed_Search_Greedy_and_A_Star"
REF = "reference_grid.py"


def cells(solution):
    q = lambda label, text, answer: question(solution, label, text, answer)
    return [
        *header(2, "Informed search: greedy best-first and A*",
                "The maze now has **mud**: a step into mud costs 5 instead of 1. And the robot gets a sense of direction: "
                "an **estimate** h of how far the goal still is. You write two searches that use this estimate: one that "
                "trusts it completely, and one that also counts what the way has cost so far.",
                [("0–10 min", "The maze with mud", "nothing: look and try"),
                 ("10–35 min", "**Part 1** Greedy best-first search", "`greedy_best_first_search`"),
                 ("35–65 min", "**Part 2** A* search", "`a_star_search`"),
                 ("65–75 min", "Finish", "your comparison")]),

        md("""---
## The maze with mud (0–10 min)

Brown squares `~` are mud. Everything from Lab 1 is still there, and there are two new questions:

| You ask | You get |
|---|---|
| `problem.start`, `problem.is_goal(state)`, `problem.neighbours(state)` | as in Lab 1 |
| `problem.cost(state, next_state)` | the price of this step: **5** into mud, else **1** |
| `problem.h(state)` | the estimate: rows + columns from `state` to the goal (Manhattan distance) |

`h` never says more than the true cost, because every step costs at least 1 and goes at most one row or column nearer. Such an estimate is called **admissible**."""),
        code('''maze("mud")

problem = Maze("mud")
s = problem.start
print("start:", s, " h(start) =", problem.h(s))
for n in problem.neighbours(s):
    print("  step to", n, "costs", problem.cost(s, n), " h =", problem.h(n))'''),
        md("""**A priority queue in Python.** `heapq` keeps a list so that the smallest entry comes out first. Put in pairs `(priority, state)`:

```python
import heapq
queue = []
heapq.heappush(queue, (7, (1, 2)))
heapq.heappush(queue, (3, (4, 4)))
priority, state = heapq.heappop(queue)    # (3, (4, 4)): the smallest priority
```"""),

        # ---------------------------------------------------------------- Part 1
        md("""---
## Part 1: Greedy best-first search (10–35 min)

**The steps**

1. Put the start into a priority queue ordered by **h**.
2. If the queue is empty, return *failure*.
3. Remove the node with the **smallest h**: the one that seems nearest to the goal.
4. If it is the goal, return the path and stop.
5. Mark it as explored. Add every child that is not explored and not in the queue, with its h.
6. Go to step 2.

**Rules for your code**: as in Lab 1. Call `problem.is_goal(state)` when a state leaves the queue, and keep a `parent` dictionary. A state that is a key of `parent` is in the queue or explored. Write `path_to` again (or copy it from Lab 1)."""),
        q("Q1 · predict.", "Look at the maze. The goal is at the bottom right. Will greedy go through the mud or around it? Will its path be cheap?",
          "Greedy goes straight towards the goal, so it takes the way along the top row and through the mud, because h gets smaller there. h does not know that mud is expensive. Its path costs 48, although a path with cost 28 exists."),
        task(solution, "# Part 1: write path_to and greedy_best_first_search. Then run this cell.\nimport heapq",
             stub("path_to", "parent, state", "Follow parent from state back to the start. Return the list [start, ..., state].") + "\n\n\n" +
             stub("greedy_best_first_search", "problem", "Greedy best-first search. Return the path [start, ..., goal], or None."),
             REF, ["path_to", "greedy_best_first_search"], "check_greedy(greedy_best_first_search)"),
        hints("""Start with `frontier = [(problem.h(problem.start), problem.start)]` and `parent = {problem.start: None}`. Inside the loop: `_, state = heapq.heappop(frontier)`.""",
              """For every child: `if child not in parent:` then set `parent[child] = state` and `heapq.heappush(frontier, (problem.h(child), child))`. Then the check *not in the queue and not explored* is one test."""),
        q("Q2 · explain.", "Play the animation. How many squares did greedy visit, and what does its path cost? Why does greedy not find the cheapest path?",
          "37 visits and a path of cost 48. Greedy chooses only by h, the distance that is still left. It never looks at g, what the way has already cost, so a way through the mud looks as good as a way around it."),

        # ---------------------------------------------------------------- Part 2
        md("""---
## Part 2: A* search (35–65 min)

A* sorts by **f = g + h**: *g* is what the way to the state has cost so far, *h* what it will probably still cost.

**The steps**

1. Put the start into a priority queue with g = 0 and **f = g + h**.
2. If the queue is empty, return *failure*.
3. Remove the node with the **smallest f**.
4. If it is the goal, return the path and stop.
5. Mark it as explored. For every child: g(child) = g(node) + step cost, f(child) = g(child) + h(child). Add the child if it is new. If it is in the queue with a **larger f**, replace it.
6. Go to step 2.

**Rules for your code**

- Keep a dictionary `g` with the cheapest known cost of every state, and `parent`.
- *Replace it* is easy with `heapq`: push the child again with its smaller f. Later the old, expensive entry comes out of the queue too. If a state that leaves the queue is **already explored, skip it** (`continue`) before you call `is_goal`.
- Test for the goal when a state **leaves** the queue, not when you add it. Only then is the path the cheapest one."""),
        q("Q3 · predict.", "Will A* visit more or fewer squares than greedy (37)? What will its path cost?",
          "More: 47. A* also looks at states that are expensive so far but may still lead to a cheaper path. Its path costs 28, the cheapest possible, because h is admissible."),
        task(solution, "# Part 2: write a_star_search. Then run this cell.\nimport heapq",
             stub("a_star_search", "problem", "A* search. Return the cheapest path [start, ..., goal], or None."),
             REF, ["a_star_search"], "check_astar(a_star_search)"),
        hints("""Before the loop: `g = {start: 0}`, `parent = {start: None}`, `frontier = [(problem.h(start), start)]`, `explored = set()`.""",
              """For every child: `new_g = g[state] + problem.cost(state, child)`. If the child is not in `g` or `new_g < g[child]`: store `g[child]` and `parent[child]`, and push `(new_g + problem.h(child), child)`."""),
        q("Q4 · explain.", "Play the animation and compare it with greedy. Where does A* look that greedy never looked? Why does it pay to look there?",
          "A* also visits the squares of the lower corridor, around the mud, which look further away by h. There the cost so far is small, so f = g + h stays small. This is how it finds the way around the mud, which costs 28 instead of 48."),
        md("""### A* without an estimate

With `heuristic="zero"`, every `h(state)` is 0. Then f = g, and A* becomes **uniform-cost search** (lowest cost first). `bfs_from_lab1` is a ready BFS for the comparison."""),
        code('''compare([bfs_from_lab1, greedy_best_first_search, a_star_search], ["mud", "trap"])
compare([a_star_search], ["mud", "trap"], heuristic="zero")
show(a_star_search, "mud", heuristic="zero")'''),
        q("Q5 · explain.", "How many squares does A* visit on `mud` with h and without h? What does the estimate save, and what does it not change?",
          "With h 47 visits, without h 92: the estimate saves about half the work, because A* does not look at squares that lead away from the goal. It does not change the result: both find the cheapest path, cost 28. BFS visits 94 squares and finds the path with the fewest steps (24), but it costs 36."),

        # ---------------------------------------------------------------- Finish
        md("---\n## Finish (65–75 min)"),
        q("Q6 · conclude.", "Use your numbers from the two tables.\n\n- *Greedy is the better choice when*\n- *A\\* is the better choice when*\n- *An estimate h must never say more than the true cost, because*",
          "Greedy: when a fast answer is enough and the cost of the path does not matter much; it visits the fewest squares. A*: when the cheapest path is needed; it visits more, but far fewer than uniform-cost search or BFS. If h said more than the true cost, A* could leave the cheap path in the queue because it looks too expensive, and return a more expensive path first."),
        submission([("Part 1: greedy works (Done), Q1, Q2", 8),
                    ("Part 2: A* works (Done), Q3, Q4", 9),
                    ("Q5: A* with and without h", 4),
                    ("Q6: conclusion with your own numbers", 4)]),
    ]

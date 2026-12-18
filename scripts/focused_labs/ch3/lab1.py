from parts import code, header, hints, md, question, stub, submission, task

NAME = "Lab_01_Uninformed_Search_BFS_DFS_IDS"
REF = "reference_grid.py"


def cells(solution):
    q = lambda label, text, answer: question(solution, label, text, answer)
    return [
        *header(1, "Uninformed search: BFS, DFS and iterative deepening",
                "A robot must find its way through a maze. It knows nothing about where the goal is: it can only ask "
                "*which squares are next to me?* and *is this the goal?* You write three searches that use only these two "
                "questions, and you watch each one at work.",
                [("0–10 min", "The maze", "nothing: look and try"),
                 ("10–30 min", "**Part 1** Breadth-first search", "`path_to`, `breadth_first_search`"),
                 ("30–45 min", "**Part 2** Depth-first search", "`depth_first_search`"),
                 ("45–68 min", "**Part 3** Iterative deepening", "`depth_limited_search`, `iterative_deepening_search`"),
                 ("68–75 min", "Finish", "your comparison")]),

        md("""---
## The maze (0–10 min)

`#` is a wall, **S** the start, **G** the goal. A **state** is a square, written `(row, column)`. Row 0 is at the top, column 0 on the left.

| You ask | You get |
|---|---|
| `problem.start` | the start state, for example `(5, 1)` |
| `problem.is_goal(state)` | `True` or `False` |
| `problem.neighbours(state)` | the free squares one step away, always in the order **up, right, down, left** |

This is all a search may use. The maze also **remembers** every call: `is_goal(state)` counts as a **visit**. This is how the animation knows what your code did."""),
        code('''maze("lab")

problem = Maze("lab")
print("start:", problem.start)
print("neighbours of the start:", problem.neighbours(problem.start))
print("is the start the goal?", problem.is_goal(problem.start))'''),

        # ---------------------------------------------------------------- Part 1
        md("""---
## Part 1: Breadth-first search (10–30 min)

**The steps** (lecture and exam)

1. Put the start node into a **queue** (first in, first out). Mark it as reached.
2. If the queue is empty, return *failure*.
3. Remove the node at the **front** of the queue: the oldest one.
4. If it is the goal, return the path to it and stop.
5. Otherwise expand it. Mark every child that is not reached yet, and add it at the **back** of the queue.
6. Go to step 2.

**Rules for your code**

- Call `problem.is_goal(state)` in step 4, when the state **leaves** the queue. It is the visit.
- Keep a dictionary `parent`: `parent[child] = state` when you reach the child, and `parent[start] = None`. A state is *reached* when it is a key of `parent`.
- `path_to(parent, state)` follows `parent` back to the start and returns the list `[start, ..., state]`.
- Return `None` when there is no way.

A queue in Python: `from collections import deque`, then `q = deque([x])`, `q.append(y)` at the back, `q.popleft()` from the front."""),
        q("Q1 · predict.", "The start is `(5, 1)`. Which squares are visits 2 and 3? Will the goal be visit 10, 20 or more than 30? Write it *before* you run your code.",
          "Visit 2 is `(4, 1)` (up), visit 3 is `(5, 2)` (right), because the neighbours come in the order up, right, down, left and the queue keeps this order. The goal is visit 37: BFS visits almost the whole maze, because everything nearer than the goal comes first."),
        task(solution, "# Part 1: write path_to and breadth_first_search. Then run this cell.\nfrom collections import deque",
             stub("path_to", "parent, state", "Follow parent from state back to the start. Return the list [start, ..., state].") + "\n\n\n" +
             stub("breadth_first_search", "problem", "Breadth-first search. Return the path [start, ..., goal], or None if there is no way."),
             REF, ["path_to", "breadth_first_search"], "check_bfs(breadth_first_search)"),
        hints("""`path_to`: begin with an empty list. While `state` is not `None`: append it, then `state = parent[state]`. At the end the list goes from the goal to the start, so return `path[::-1]`.""",
              """`breadth_first_search` needs two variables before the loop: `frontier = deque([problem.start])` and `parent = {problem.start: None}`. Inside `while frontier:` follow steps 3, 4 and 5 one by one. Step 5 is a `for` loop over `problem.neighbours(state)` with an `if child not in parent:`."""),
        q("Q2 · explain.", "Play the animation. The yellow squares are the frontier, the numbers are the order of the visits. Describe how the visited area grows. Why is the first path that BFS finds always a shortest one?",
          "It grows in rings, or here along both corridors at the same speed: first everything 1 step away, then 2 steps, and so on. The queue keeps the states in the order of their distance from the start. So when the goal leaves the queue, no shorter path can exist: all states that are nearer were visited before it."),

        # ---------------------------------------------------------------- Part 2
        md("""---
## Part 2: Depth-first search (30–45 min)

**The steps**

1. Put the start node on a **stack** (last in, first out).
2. If the stack is empty, return *failure*.
3. Pop the node on **top** of the stack: the newest one.
4. If it is the goal, return the path to it and stop.
5. Otherwise push its children that are not reached yet. Push the **right child first**, so that the left child is on top.
6. Go to step 2.

**Rules for your code**: the same as for BFS. A stack in Python is a list: `stack.append(x)` and `stack.pop()`. For step 5, go through `reversed(problem.neighbours(state))`: then *up*, the first neighbour, is pushed last and lies on top. You may use your `path_to` from Part 1."""),
        q("Q3 · predict.", "DFS goes up first. Will its path be shorter than, as long as, or longer than the path of BFS (18 steps)? Will it visit more squares or fewer?",
          "Longer: DFS follows the first corridor (up) to its end and takes the first way it finds, 30 steps. It visits fewer squares (31 instead of 37), because it never looks at the other corridor. Both answers depend on the maze, not on the algorithm alone."),
        task(solution, "# Part 2: write depth_first_search. Then run this cell.",
             stub("depth_first_search", "problem", "Depth-first search. Return the path [start, ..., goal], or None if there is no way."),
             REF, ["depth_first_search"], "check_dfs(depth_first_search)"),
        hints("""Copy your BFS. Change three things: the frontier is a list `[problem.start]`, you take `frontier.pop()`, and you go through `reversed(problem.neighbours(state))`.""",
              """If the check says *"your DFS is right, but it goes left first"*, you forgot `reversed`. If it says *"this is the order of BFS"*, you still take the oldest state."""),
        q("Q4 · explain.", "Play the animation. Why is the path of DFS not the shortest one? Give one kind of maze in which DFS finds the goal with far fewer visits than BFS.",
          "DFS stops at the first path that it finds, and it finds the path of the deepest corridor first, not the shortest one. When the goal lies at the end of the first branch that DFS takes, for example at the end of a long corridor going up from the start, DFS walks straight to it while BFS visits every square that is nearer."),

        # ---------------------------------------------------------------- Part 3
        md("""---
## Part 3: Iterative deepening (45–68 min)

BFS finds the shortest path but keeps a big frontier. DFS keeps only one path but finds long ways. **Iterative deepening** does both: DFS with a depth limit, again and again with limit 0, 1, 2, ...

**Depth-limited search**, written as a function that calls itself. `path` is the way from the start to `state`.

1. If `state` is the goal, return `path`.
2. If `limit == 0`, return `"cutoff"`: we stopped, but there was more below.
3. For every child that is **not on `path`** (no circles): call the search for the child with `limit - 1` and `path + [child]`.
   - If it returns a path, return it.
   - If it returns `"cutoff"`, remember that a cutoff happened.
4. Return `"cutoff"` if a cutoff happened, else `None` (*failure*: there is nothing below, a larger limit does not help).

**Iterative deepening**

1. Set **limit = 0**.
2. Run depth-limited search from the start with this limit.
3. If it returns a path or `None`, return it.
4. If it returns `"cutoff"`, set limit = limit + 1 and go to step 2."""),
        task(solution, "# Part 3a: write depth_limited_search. Then run this cell.",
             stub("depth_limited_search", "problem, state, limit, path",
                  "Return the path to a goal at most limit steps below state, \"cutoff\", or None."),
             REF, ["depth_limited_search"], "check_dls(depth_limited_search)"),
        hints("""Call `problem.is_goal(state)` first, before you look at the limit. A goal at the limit is still a goal.""",
              """Keep `cutoff = False` before the `for` loop. Inside: `result = depth_limited_search(problem, child, limit - 1, path + [child])`. Then `if result == "cutoff": cutoff = True`, `elif result is not None: return result`."""),
        q("Q5 · predict.", "The shortest path to the goal has 18 steps. How many rounds will iterative deepening need? Will it visit more squares than BFS (37), or fewer?",
          "19 rounds, limits 0 to 18. It visits many more squares: 361 in all. Every round visits again everything of the rounds before, and with a path instead of a reached set the same square can be visited on several different paths in one round."),
        task(solution, "# Part 3b: write iterative_deepening_search. Then run this cell.",
             stub("iterative_deepening_search", "problem, max_limit=100",
                  "Depth-limited search with limit 0, 1, 2, ... Return the first path, or None."),
             REF, ["iterative_deepening_search"], "check_ids(iterative_deepening_search)"),
        hints("""A `for limit in range(max_limit + 1):` loop. Start every round with `path = [problem.start]`.""",
              """Return the result as soon as it is not `"cutoff"`: it is then a path or `None`."""),
        q("Q6 · explain.", "In the animation the number on a square says how often it was visited in this round. The start was visited 19 times in all. Why is iterative deepening still a good idea when the tree is big?",
          "Most nodes of a search tree are on its deepest level. With branching factor b, the last level has b times more nodes than all levels above it together, so repeating the upper levels costs only a small part. In return iterative deepening needs memory only for one path, like DFS, and finds the shortest path, like BFS."),

        # ---------------------------------------------------------------- Finish
        md("""---
## Finish (68–75 min)

The same three searches on two mazes: the corridors of `lab`, and `open`, a room without walls. *Largest frontier* is the memory that a search needs."""),
        code('compare([breadth_first_search, depth_first_search, iterative_deepening_search], ["lab", "open"])\nshow(depth_first_search, "open")'),
        q("Q7 · conclude.", "Fill in the table with your numbers, and say for each search when you would use it.\n\n| | finds the shortest path? | visits on `open` | memory | use it when |\n|---|---|---|---|---|\n| BFS | | | | |\n| DFS | | | | |\n| Iterative deepening | | | | |",
          "BFS: yes, 53 visits, frontier up to 8, use it when the goal is near and memory is enough. DFS: no (16 steps instead of 10), 17 visits, frontier up to 16 here, use it when any path is good and the tree is deep but finite. Iterative deepening: yes, 13,864 visits on the open room, memory one path (depth 10), use it when the depth of the goal is unknown and memory is small. On a room full of loops it repeats very much work, because it does not remember visited squares."),
        submission([("Part 1: `path_to` and BFS work (Done), Q1, Q2", 7),
                    ("Part 2: DFS works (Done), Q3, Q4", 6),
                    ("Part 3: depth-limited and iterative deepening work (Done), Q5, Q6", 8),
                    ("Q7: the comparison with your own numbers", 4)]),
    ]

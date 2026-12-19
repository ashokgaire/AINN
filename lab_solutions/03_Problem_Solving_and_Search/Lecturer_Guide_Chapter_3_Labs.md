# Lecturer guide: the Chapter 3 labs

CMP 342 Artificial Intelligence and Neural Network · BE Software Engineering, NCIT

**For the lecturer and lab assistants. Do not give this file or this folder to students: it contains the answers.**

| | Lab 1 | Lab 2 | Lab 3 | Lab 4 |
|---|---|---|---|---|
| **Notebook** | [Uninformed search](../../labs/03_Problem_Solving_and_Search/Lab_01_Uninformed_Search_BFS_DFS_IDS.ipynb) | [Informed search](../../labs/03_Problem_Solving_and_Search/Lab_02_Informed_Search_Greedy_and_A_Star.ipynb) | [Local search](../../labs/03_Problem_Solving_and_Search/Lab_03_Local_Search_Hill_Climbing_Annealing_Genetic.ipynb) | [Adversarial search](../../labs/03_Problem_Solving_and_Search/Lab_04_Adversarial_Search_Minimax_and_Alpha_Beta.ipynb) |
| **Full solution** | [open](Lab_01_Uninformed_Search_BFS_DFS_IDS_full_solution.ipynb) | [open](Lab_02_Informed_Search_Greedy_and_A_Star_full_solution.ipynb) | [open](Lab_03_Local_Search_Hill_Climbing_Annealing_Genetic_full_solution.ipynb) | [open](Lab_04_Adversarial_Search_Minimax_and_Alpha_Beta_full_solution.ipynb) |
| **Syllabus** | 3.2.1 BFS, DFS, IDS | 3.2.2 heuristics, greedy, A* | 3.3 hill climbing, annealing, GA | 3.4 minimax, alpha–beta |
| **Students write** | `path_to`, 4 searches | 2 searches | 6 functions | 4 functions |
| **World** | a maze | the maze with mud | a 32 × 32 landscape | lecture trees, tic-tac-toe |

Each lab is 75 minutes and 25 marks. Every lab needs only its notebook and its tools file (`ch3_labN_tools.py`), no library and no internet.

## 1. The idea of the labs

- **One lab per family, one part per algorithm.** Each part has the same four pieces: the exam-style steps from the slides, an empty function, one check cell, one or two questions. There are no extra simulations, quizzes or side tasks.
- **Students write every algorithm in full.** Only the name, the arguments and the docstring are given. The steps in the notebook are word for word the steps of the slide deck, so the lab is also exam practice.
- **The check shows what *their* code did.** The problem object records every call that the code makes. `is_goal` counts as a visit (Labs 1 and 2), `neighbours` and `random_neighbour` as steps (Lab 3), `is_terminal` as a node (Lab 4). The animation replays exactly these calls. It never shows a model run instead of the student's run, so a wrong search *looks* wrong.
- **Feedback names the first mistake.** The checks know the common wrong versions and say what to change. Examples are below.

## 2. Before the class

- [ ] Run each student notebook once. Without code it shows only **TODO** boxes and no error.
- [ ] Students copy the notebook **and** its tools file into one folder (in Colab, upload the tools file with the folder symbol).
- [ ] The animations need a browser front end: Colab, Jupyter, JupyterLab or VS Code. In JupyterLab, a notebook opened from someone else must be *trusted* before its saved animations play; running the cell again always works.
- [ ] Endless loops stop by themselves inside the checks. If a student calls their own search directly, for example `print(breadth_first_search(Maze()))`, nothing stops it: press **Interrupt**.

## 3. Lab 1: BFS, DFS and iterative deepening

Teach first: the queue and the stack, the parent dictionary, depth-limited search with *cutoff* and *failure*.

| The check says | The student did |
|---|---|
| *this is the order of DFS … BFS takes the oldest* | `pop()` instead of `popleft()` |
| *visit n is …, but you visited it before* | marks states as reached only when popped, so they enter the queue twice |
| *The path must begin with the start* | forgot to reverse the list in `path_to` |
| *your DFS is right, but it goes left first* | no `reversed(...)`: the slide pushes the right child first |
| *this is the order of BFS* (in DFS) | still a queue |
| *you returned None, but the limit was reached* | DLS does not return `"cutoff"` |
| *your first round looks like the round with limit 1* | IDS starts at 1 |

A DFS that marks states when they are *popped* (the other textbook version) is accepted as correct.

Numbers on the lab maze: BFS 37 visits, path 18 steps. DFS 31 visits, path 30 steps. IDS 19 rounds, 361 visits. On the open room IDS needs 13,864 visits, which is good material for Q6/Q7 (repeated work, and no memory of visited squares).

## 4. Lab 2: greedy and A*

Teach first: g, h and f, admissible h, and `heapq` (the notebook has a five-line example).

| The check says | The student did |
|---|---|
| *Greedy takes the smallest h. Do you sort by g + h?* | wrote A* in Part 1 |
| *visit n is … with g + h = … more than … the cost of the best way* | A* without h, that is uniform-cost search |
| *your path costs 48, but the cheapest way costs 28* | A* sorted by h only, or did not update g, or tested the goal when pushing |
| *you visited … twice* | lazy deletion without `if state in explored: continue` |

For A* the check accepts any tie-breaking. It tests the theorem (A* never visits a state with g\* + h > C\*), not one fixed order.

Numbers on `mud`: BFS 94 visits, 24 steps, cost 36. Greedy 37 visits, cost 48. A\* 47 visits, cost 28. A\* with h = 0 (UCS) 92 visits, cost 28.

## 5. Lab 3: hill climbing, simulated annealing, genetic algorithm

Teach first: local maxima, e<sup>ΔE/T</sup>, roulette selection. The landscape is a broad hill covered with small bumps, so every bump is a local maximum.

| The check says | The student did |
|---|---|
| *that is not up / you stopped too early* | wrong stop test in hill climbing |
| *Take the best neighbour* | first better neighbour instead of the best one |
| *Your loop made n steps, but … it must make 1,899* | T not lowered once per step, or a different stop rule |
| *A better neighbour is always accepted* | probability test also for ΔE > 0 |
| *You never accepted a worse neighbour* | hill climbing with random steps |
| *You accepted … nearly all* | `exp(-delta / T)` or ΔE with the wrong sign |
| *not a crossover of two individuals of generation g − 1* | children made from the new population, or random new individuals |
| *The mean fitness grew only …* | parents chosen uniformly |

Annealing is checked statistically over 30 runs: the number of accepted worse steps must match the sum of e<sup>ΔE/T</sup> (within 5 standard deviations). Every run uses a fixed seed, so a student gets the same message each time.

Numbers: hill climbing reaches the top from 3 of 20 starts. Annealing (T = 15, cooling 0.997) reaches it in 19 of 20; with T = 1 only 3 of 20. The GA's best in the last generation is 87 to 100.

## 6. Lab 4: minimax and alpha–beta

Teach first: the slide tree (A = 3, B = 2, C = 2, root 3) and α/β by hand.

| The check says | The student did |
|---|---|
| *Does every node take the largest value?* | `max` at MIN nodes too |
| *chose the move 3, but the best move is 0* | `minimax_decision` returns the value, not the action |
| *you visited every node: nothing was pruned* | no `break`, α/β not updated, or not passed to the children |
| *you visited …, which alpha–beta prunes* | passes −∞, +∞ to the children again |

The alpha–beta check compares the exact list of visited nodes with the model (left to right), so it also proves *which* nodes were pruned. Tree `deep`: value 11, best move B, 6 of 23 nodes pruned (cuts at E, G and C).

Tic-tac-toe, first move from the empty board: minimax visits 549,945 nodes and alpha–beta 18,296, about 30 times fewer and faster. Self-play ends in a draw.

## 7. Marking

Each notebook ends with its mark table. As a guide: about half the marks are for code that reaches **Done**, the rest for the answers to the questions with the student's own numbers. Model answers are in the full solutions, under each question. In a short viva, ask the student to explain one line of their search, for example *why is the goal test done when the state leaves the queue?*

Students can open the tools file. The model code in it is compressed, so it is not easy to copy, but it is not secret. The viva is the real check.

## 8. Changing a lab

Do not edit the `.ipynb` files. Change `scripts/focused_labs/` (the text in `ch3/`, the shared player in `engine/`) and run, from `scripts/`:

```bash
python focused_labs/build.py run ch3
```

This writes the student notebooks, the tools files and the full solutions, and runs them all. The output must say *no errors* eight times. The model code in `reference_*.py` is used both by the checks and as the code of the full solutions, so the two can never disagree.

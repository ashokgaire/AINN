# CMP 342 — Artificial Intelligence and Neural Network

**Program:** BE Software Engineering  
**Institution:** NCIT  
**Syllabus:** Pokhara University, Faculty of Science and Technology  
**Source outline:** [`syllabus/AINN.pdf`](./syllabus/AINN.pdf)

## Live Course Website (GitHub Pages)

> **Currently published on the web:** Chapters **0–3** (set by `MAX_PUBLISHED_CHAPTER` in `.env`; later chapters are released as they are taught).

- **Course Hub:** [https://ashokgaire.github.io/Slides/](https://ashokgaire.github.io/Slides/)
- **Lecture Slides (Ch 0–3):** [https://ashokgaire.github.io/Slides/#chapters](https://ashokgaire.github.io/Slides/#chapters)
- **Labs & Tutorials (Download + Google Colab):** [https://ashokgaire.github.io/Slides/#labs](https://ashokgaire.github.io/Slides/#labs)
- **Search everything (slides, readings, past papers, questions, labs):** [https://ashokgaire.github.io/Slides/search.html](https://ashokgaire.github.io/Slides/search.html) — or press `/` on any page
- **Past Papers, Answered (Pokhara University 2023–2026):** [https://ashokgaire.github.io/Slides/past_papers.html](https://ashokgaire.github.io/Slides/past_papers.html)
- **Question Bank:** [https://ashokgaire.github.io/Slides/question_bank.html](https://ashokgaire.github.io/Slides/question_bank.html)
- **Exam & Question-Answering Guide (Ch 1–3):** [https://ashokgaire.github.io/Slides/exam_guide.html](https://ashokgaire.github.io/Slides/exam_guide.html)
- **Assessments & Rubrics:** [https://ashokgaire.github.io/Slides/assessments.html](https://ashokgaire.github.io/Slides/assessments.html)
- **Minimal Slide Launcher:** [https://ashokgaire.github.io/Slides/lecture_slides.html](https://ashokgaire.github.io/Slides/lecture_slides.html)
- **RL Waiter Playground:** [https://ashokgaire.github.io/Slides/interactive_slides/rl_waiter_playground.html](https://ashokgaire.github.io/Slides/interactive_slides/rl_waiter_playground.html)
- **Syllabus PDF:** [https://ashokgaire.github.io/Slides/syllabus/AINN.pdf](https://ashokgaire.github.io/Slides/syllabus/AINN.pdf)

> **Note for Google Colab users:** Opening a lab notebook in Colab loads only the single `.ipynb` file from GitHub. Upload the matching `ch*_lab*_tools.py` file into Colab's Files panel (or download it with `!wget` from raw GitHub) before running the first cell.

This folder follows the seven chapters and practical/tutorial structure in the supplied syllabus. The syllabus remains authoritative for required content and evaluation. Dates, submission formats, and any approved updates come from the instructor or department.

## Course map

| Chapter | Topic | Lecture hours | Folder |
|---|---|---:|---|
| 1 | Introduction to Artificial Intelligence | 4 | [`01_Introduction_to_AI/`](lectures/01_Introduction_to_AI/) |
| 2 | Intelligent Agents | 5 | [`02_Intelligent_Agents/`](lectures/02_Intelligent_Agents/) |
| 3 | Problem Solving and Search Algorithms | 8 | [`03_Problem_Solving_and_Search/`](lectures/03_Problem_Solving_and_Search/) |
| 4 | Knowledge Representation and Reasoning | 4 | [`04_Knowledge_Representation_and_Reasoning/`](lectures/04_Knowledge_Representation_and_Reasoning/) |
| 5 | Expert System | 4 | [`05_Expert_Systems/`](lectures/05_Expert_Systems/) |
| 6 | Artificial Neural Network | 12 | [`06_Artificial_Neural_Networks/`](lectures/06_Artificial_Neural_Networks/) |
| 7 | Deep Learning | 8 | [`07_Deep_Learning/`](lectures/07_Deep_Learning/) |
|  | **Total theory lecture hours** | **45** | |

Course introduction: [`lectures/00_Course_Orientation/CMP342_First_Class_Final_90min.pptx`](lectures/00_Course_Orientation/CMP342_First_Class_Final_90min.pptx)

Interactive lecture launcher: [`lecture_slides.html`](./lecture_slides.html) — open the standalone Chapter 0, Chapter 2, Chapter 3 or Chapter 4 teaching presentation.

The current HTML pilot covers Chapter 0, Chapter 2, Chapter 3 and Chapter 4 in [`interactive_slides/`](./interactive_slides/). Chapter 0 is limited to course introduction, outline, preparation, what to expect, AI-era careers, and human–AI collaboration. Chapter 2 owns the syllabus agent material: it opens with a lunar lander that imagines nine possible burns before each decision and shows which of them can still land safely. Students compare the agent with the same plan flown “eyes closed”, with their own flying, and with no engine, and can jam a thruster in flight. The simulation uses simplified 2D physics. The chapter distinguishes goals, performance measures and training signals, classifies all seven task-environment dimensions, and covers agent programs and learning-agent feedback. It also develops real-world examples and shows the two 90-minute labs, then ends with an X-ray view of six working agents. Every slide has an expandable spoken draft plus lecturer prompts and board examples. Each chapter is a single, self-contained slide presentation.

Chapter 3 ([`chapter_03_problem_solving_and_search.html`](./interactive_slides/chapter_03_problem_solving_and_search.html)) has 97 slides for the eight syllabus hours, with 24 simulations that run offline. After problem formulation, two picture slides show a state, its actions and their transitions on an 8-puzzle board, and the whole state space of the vacuum world as a graph. After each “Algorithm and diagram” slide follows a pen-and-paper classwork with a new small problem; the full solution is in the lecturer notes, in a block to open only after the students have tried. Under every slide of the interactive decks (Chapters 0, 2, 3 and 4) students see a **Depth reading** panel: a detailed explanation of the slide's concepts, with key terms, worked examples, common mistakes and a check question (the heuristic slides answer what a heuristic is, why we use one and how to build and check one). The lecturer notes and classwork solutions stay in the page but are shown only when it is opened with `?lecturer` at the end of the URL, for example `chapter_03_problem_solving_and_search.html?lecturer`. The readings are written in `scripts/depth_reading/` (one module per chapter, keyed by slide title). Every search algorithm also has its own “Algorithm and diagram” slide: numbered exam-style steps, a drawing of a small worked example and a trace table. This covers BFS, DFS, depth-limited and iterative deepening, lowest cost first, greedy best-first, A*, hill climbing, simulated annealing, the genetic algorithm, minimax and alpha–beta. The class looks for the cheapest route to a health post by hand, fills two jugs, writes a problem as states and actions, and watches breadth-first, depth-first and iterative deepening on the same tree. Informed search goes from g, h and f to lowest cost first, greedy best-first and A*, then all three on a map of the highways of Nepal. After A*, the heuristics slides explain a good guess, how to calculate h (relax the problem, solve the easy version, round down, check), and the 8-puzzle board, followed by the sliding-puzzle simulation. Then the same map is searched with an underestimating h (A* still finds the cheapest road) and with one overestimate (A* returns a dearer road), a slide compares h = 0, admissible h and the true cost h*, and a classwork asks which of two tables is admissible; then the pond. Local search is a climber in the fog, the 8-puzzle heuristic h₂ turned into a hill (one start reaches the top, one gets stuck on a local top), 1000 attempts at eight queens, annealing and a genetic algorithm. The last hour starts with a zero-sum slide (the utilities of both players add up to 0, so one number per leaf is enough, with a small tic-tac-toe tree), then minimax with a step-through diagram: the values travel up the tree one node at a time, with the max/min calculation and the trace row of each step; the game-tree simulations also show these calculations and a trace panel. After the minimax classwork, a chess board shows minimax choosing a real move: the board displays each position the search imagines (White move, Black answer), the tree beside it collects the material values, and the biggest capture (Qxd5, −4) loses to the quiet Nxd5 (+2). Then alpha–beta, and the same chess position again with α and β: 7 of 9 leaves as the moves come, 5 of 9 with the best moves first. The slide on depth limits shows the horizon effect on the same board (depth 1 plays Qxd5). Tic-tac-toe and Bagh-Chal are there to play against. Local search has a real-world simulation, a vaccine round through eleven health posts (hill climbing with 2-opt, random restarts and annealing, compared with the exact best round). A slide on designing a genetic algorithm asks four questions (chromosome, fitness, crossover, mutation) and compares four kinds of chromosome: bits, an order, whole numbers and real numbers, with the classic mistake of one-point crossover on a route (duplicates) next to order crossover. A case lab then runs the same GA on four real problems: the relief truck (bits), the vaccine round (order crossover, with one-point crossover switchable to show invalid rounds), an exam timetable (a day per exam, uniform crossover; 0 clashes possible with 4 days, 21 at least with 3) and a mobile tower (two real numbers, blend crossover; the west of the valley is a local top). Students follow one child through crossover and mutation on the picture, then run the population (`scripts/chapter3_gacases.py`). The genetic algorithm is also played on a real problem: loading a 590 kg relief truck with sixteen kinds of goods. Students pack it by hand first, then watch a population of loads evolve: tournament selection, one-point crossover and mutation step by step, a fitness chart against the exact best load (845) and the greedy load (810), with settings for population, mutation, crossover and elitism (`scripts/chapter3_truck.py`, which also runs the 100-run table on the slide). Four "inside" slides open the hardest steps (`scripts/chapter3_inside.py`). A population of sixteen 8 × 8 pictures evolves towards a target: parents and children side by side, each child coloured by the parent of every pixel and its mutations, a consensus picture that shows the diversity, and a chart with every individual of every generation (the slide quotes 100 measured runs: no mutation never finishes, the roulette wheel rarely does). A roulette wheel shows how one random number and the running sums pick a parent, with a giant and an all-alike population. For minimax and alpha–beta, a call-stack view shows the recursion: every open call with its values, and for alpha–beta its α and β, a number line with the window (α, β), and the rule that applies in each step; its three-level tree has both kinds of cut. The readings of these slides and of the genetic algorithm, minimax and alpha–beta slides are longer study notes (`scripts/depth_reading/ch3d.py`). Each concept slide of local and game search ends with cards on why the method helps, where it works and where it does not, and a table of real-world examples. The chess position, its values and the alpha–beta counts are computed and checked in `scripts/chapter3_chess.py`, the round and its exact optimum in `scripts/chapter3_applied.py`. There are five checkpoints, a final quiz with ten questions, and a slide for the four labs.

Chapter 4 ([`chapter_04_knowledge_representation_and_reasoning.html`](./interactive_slides/chapter_04_knowledge_representation_and_reasoning.html)) has 31 slides for the four syllabus hours. It opens with a robot in a dark monsoon courtyard that may only step where it can prove that no drain is open. The class then works with sentence trees and truth tables, eight possible worlds, quantifiers, the rules at the lab door, clause form and resolution proofs. When the proofs end, the courtyard returns with probabilities, followed by 1000 days of rain for Bayes' rule and a small Bayesian network. The last hour covers inheritance in semantic nets and frames, and an ontology with a reasoner. There are three checkpoints, a chapter assessment, and a slide on what to expect in the tutorial, which uses the same lab door and the same sensor numbers.

## Prescribed practical work

The syllabus specifies 45 practical hours per group and these five implementation activities:

1. Implement search algorithms such as BFS, DFS, and A* in Python — Chapter 3.
2. Develop a simple rule-based expert system — Chapter 5.
3. Build and train a CNN for image classification — Chapter 7.
4. Build and train an RNN for sequence prediction — Chapter 7.
5. Design a neural-network tool for a software-engineering task — Chapter 6.

Chapters 1 and 2 also include guided tutorial activities aligned with the syllabus. They complement, and do not replace, the prescribed practical work.

### Lecturer guides for the labs

Every chapter has a guide for the lecturer in `lab_solutions/`: what is in the notebook, a lesson plan by the minute, what to say and ask, experiments with their results, model answers, common mistakes and a class activity without a computer. The guide of Chapter 2 is in `guides/`, one level above this folder. Do not share these folders with students.

| Chapter | Guide |
|---|---|
| 1 AI and society | [`Lecturer_Guide_Chapter_1_Tutorial.md`](lab_solutions/01_Introduction_to_AI/Lecturer_Guide_Chapter_1_Tutorial.md) |
| 2 Intelligent agents | [`Lecturer_Guide_Chapter_2_Labs.md`](../guides/Lecturer_Guide_Chapter_2_Labs.md), also how to lead and mark a lab in general |
| 3 Search | [`Lecturer_Guide_Chapter_3_Labs.md`](lab_solutions/03_Problem_Solving_and_Search/Lecturer_Guide_Chapter_3_Labs.md) |
| 4 Knowledge and reasoning | [`Lecturer_Guide_Chapter_4_Tutorial.md`](lab_solutions/04_Knowledge_Representation_and_Reasoning/Lecturer_Guide_Chapter_4_Tutorial.md) |
| 5 Expert systems | [`Lecturer_Guide_Chapter_5_Lab.md`](lab_solutions/05_Expert_Systems/Lecturer_Guide_Chapter_5_Lab.md) |
| 6 Neural networks | [`Lecturer_Guide_Chapter_6_Lab.md`](lab_solutions/06_Artificial_Neural_Networks/Lecturer_Guide_Chapter_6_Lab.md) |
| 7 CNN and RNN | [`Lecturer_Guide_Chapter_7_Labs.md`](lab_solutions/07_Deep_Learning/Lecturer_Guide_Chapter_7_Labs.md) |

### Chapter 2 laboratory: one robot, five labs

Chapter 2 has five labs about the same delivery robot. Every lab follows four steps: observe, predict, experiment, explain. Each notebook has one tools file in the same folder, `ch2_lab1_tools.py` to `ch2_lab5_tools.py`, with the campus, the simulation of the slides and the checks. The first code cell imports it. Hand out both files; in Colab, students upload both.

| Lab | Time | Marks | Students write |
|---|---|---:|---|
| [`Lab_01_Explore_and_Build_an_Agent`](labs/02_Intelligent_Agents/Lab_01_Explore_and_Build_an_Agent.ipynb) | 45 min | 10 | the sense–decide–act loop and a reflex rule |
| [`Lab_02_Rationality_and_PEAS`](labs/02_Intelligent_Agents/Lab_02_Rationality_and_PEAS.ipynb) | 45 min | 15 | a PEAS card, a performance measure, a classification |
| [`Lab_03_Five_Agent_Architectures`](labs/02_Intelligent_Agents/Lab_03_Five_Agent_Architectures.ipynb) | 75 min | 25 | six experiments and one decision line for each of five robots |
| [`Lab_04_Train_a_Learning_Agent`](labs/02_Intelligent_Agents/Lab_04_Train_a_Learning_Agent.ipynb) | 75 min | 25 | a Q-learning agent in Gymnasium, parameter experiments, graphs |
| [`Lab_05_Agent_Evaluation_and_Challenge`](labs/02_Intelligent_Agents/Lab_05_Agent_Evaluation_and_Challenge.ipynb) | 45 min | 15 | in groups: repair one of five failing robots and present it |

The laboratory notebook and the reflections add 10 marks, so the total is 100 (suggested). Timetables for one five-hour day and for four 90-minute classes are on the laboratory slides. Labs 1, 2, 3 and 5 use only the Python standard library and IPython. Lab 4 is meant for Google Colab and installs Gymnasium, Matplotlib and NumPy in its first cell.

- [`Tutorial_01_Intelligent_Agent_Design.ipynb`](labs/02_Intelligent_Agents/Tutorial_01_Intelligent_Agent_Design.ipynb) stays as homework before Lab 1 (30 min).
- [`labs/02_Intelligent_Agents/extensions/`](labs/02_Intelligent_Agents/extensions/) has the earlier notebooks for fast students or extra classes: the restaurant with a rule, a language and a learning waiter (LangChain, a small Hugging Face model of about 700 MB and Gymnasium, 90 min, Colab, hand it out together with `restaurant_tools.py`), three robot vacuum agents (90 min, hand it out together with `vacuum_tools.py`), and a small agent that writes notebook files (hand it out together with `notebook_file_agent_tools.py`).
- [`lab_solutions/02_Intelligent_Agents/`](lab_solutions/02_Intelligent_Agents/) has a full solution of every Chapter 2 notebook for the lecturer, with `_full_solution` in its name: all gaps filled, all hidden answers open, the written questions answered and the outputs saved. The solutions of the five labs import the same tools files from `labs/02_Intelligent_Agents/`, so keep the folders `labs/` and `lab_solutions/` next to each other. Do not share this folder before the students have handed in their work.

The sources are in `scripts/`. Do not edit the notebooks themselves, because the next build replaces them.

| Command (in `scripts/`) | What it does |
|---|---|
| `chapter2_robot_labs.py` | writes the five labs and their tools files from `chapter2/robot_labs/` (`lab1.py` to `lab5.py` hold the text, the tasks and the model answers, `world.py` the campus, `tools1.py` to `tools5.py` the checks, `checkpoints.py` the questions). Run it again after a change to a simulation, because the tools files contain a copy |
| `chapter2_solutions.py run` | writes and runs all full solutions. Without `run` it needs only `nbformat`. `chapter2_solutions.py run Lab_0` does only the five labs |
| `chapter2_robot_labs_art.py` | draws the infographics of the five labs (needs Chrome or Chromium, and Pillow) |
| `chapter2_lab04.py`, `chapter2_lab90.py` | write the restaurant and the vacuum extension. The first one also writes `restaurant_tools.py`, a copy of `chapter2/lab04/helpers.py`. The files `vacuum_tools.py` and `notebook_file_agent_tools.py` have no other source: edit them in `labs/` |

#### Memory

Have about **3 GB of free memory** before you start a lab on a local computer. The labs need little of it; the editor and the browser need most. Check the free memory with `free -h` on Linux (column *available*), the Task Manager on Windows or the Activity Monitor on macOS. With less than that, close other programs or use Google Colab.

| Notebook | Highest memory of the Python kernel |
|---|---:|
| Lab 1, Lab 2, Lab 3 | about 65 MB each |
| Lab 4 | about 115 MB |
| Lab 5 | about 105 MB |
| Tutorial 1, vacuum extension | about 60 MB each |

Measured with the full solutions on Linux. The restaurant extension was not measured. It loads a language model of about 700 MB, so run it in Colab.

**If the memory fills up,** the usual reason is a loop that never ends and adds to a list each time. Press **Interrupt** at once, and restart the kernel if that does not help. Then correct the line and run the setup cell again. Such a loop can take all the memory of a computer with 16 GB, and the system then stops the program (exit code 137).

On Linux, you can set a limit when you run the build scripts, so that only the script stops and not the editor:

```bash
systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0 ../../.venv/bin/python chapter2_robot_labs.py
```

### Chapters 3–7 laboratory: write each algorithm yourself and watch it run

One lab per family of algorithms, one part per algorithm. Students write every function **in full** from the steps of the lecture (only the name and docstring are given). The check runs their function on several problems, names the first thing that is wrong in plain words (for example *you flipped the kernel* or *every step started again from h0*), and **animates exactly what their code did**: the problem objects record every call (`is_goal`, `neighbours`, the working memory of the expert system, the weights after every step of training, ...).

| Chapter | Lab | Time | Marks | Students write |
|---|---|---|---:|---|
| 3 | [`Lab_01_Uninformed_Search_BFS_DFS_IDS`](labs/03_Problem_Solving_and_Search/Lab_01_Uninformed_Search_BFS_DFS_IDS.ipynb) | 75 min | 25 | `path_to`, BFS, DFS, depth-limited search, iterative deepening (a maze) |
| 3 | [`Lab_02_Informed_Search_Greedy_and_A_Star`](labs/03_Problem_Solving_and_Search/Lab_02_Informed_Search_Greedy_and_A_Star.ipynb) | 75 min | 25 | greedy best-first, A* (a maze with mud); A* with h = 0 as uniform-cost search |
| 3 | [`Lab_03_Local_Search_Hill_Climbing_Annealing_Genetic`](labs/03_Problem_Solving_and_Search/Lab_03_Local_Search_Hill_Climbing_Annealing_Genetic.ipynb) | 75 min | 25 | hill climbing, simulated annealing, selection, crossover, mutation, a genetic algorithm (one landscape) |
| 3 | [`Lab_04_Adversarial_Search_Minimax_and_Alpha_Beta`](labs/03_Problem_Solving_and_Search/Lab_04_Adversarial_Search_Minimax_and_Alpha_Beta.ipynb) | 75 min | 25 | minimax and alpha–beta (value and decision) on the lecture trees, then tic-tac-toe |
| 4 | [`Lab_01_Logic_and_Bayesian_Reasoning`](labs/04_Knowledge_Representation_and_Reasoning/Lab_01_Logic_and_Bayesian_Reasoning.ipynb) | 75 min | 25 | `pl_true`, truth-table entailment, CNF and resolution, the joint probability and inference by enumeration in a Bayesian network |
| 4 | [`Lab_01_Logic_and_Bayesian_Reasoning_Prolog`](labs/04_Knowledge_Representation_and_Reasoning/Lab_01_Logic_and_Bayesian_Reasoning_Prolog.ipynb) (the Prolog option of Lab 1) | 75 min | 25 | in SWI-Prolog: the release rules as Horn clauses (backward chaining, negation as failure), `needs/2` and `missing/3` (unification, recursion), `joint/2` and `enumeration_ask/3` for the same Bayesian network; the animation is the CALL/EXIT/FAIL/REDO proof tree of their program |
| 5 | [`Lab_01_Expert_System_Forward_Backward_Chaining_Frames`](labs/05_Expert_Systems/Lab_01_Expert_System_Forward_Backward_Chaining_Frames.ipynb) | 75 min | 25 | forward chaining, backward chaining, frames with inheritance (a laptop help-desk expert system) |
| 6 | [`Lab_01_Neural_Networks_from_Scratch`](labs/06_Artificial_Neural_Networks/Lab_01_Neural_Networks_from_Scratch.ipynb) | 75 min | 25 | perceptron, forward pass, backpropagation, training a multilayer perceptron, gradient descent and Adam (numpy only) |
| 6 | [`Lab_02_Bug_Prediction_Evaluation_and_Regularization`](labs/06_Artificial_Neural_Networks/Lab_02_Bug_Prediction_Evaluation_and_Regularization.ipynb) | 75 min | 25 | confusion matrix, precision/recall/F1, k-fold cross-validation, L2 and dropout (a bug predictor for source files) |
| 7 | [`Lab_01_CNN_Digit_Recognition`](labs/07_Deep_Learning/Lab_01_CNN_Digit_Recognition.ipynb) | 75 min | 25 | convolution, ReLU and max pooling in numpy, then a CNN and its training loop in PyTorch (handwritten digits) |
| 7 | [`Lab_02_RNN_LSTM_Server_Load_Forecasting`](labs/07_Deep_Learning/Lab_02_RNN_LSTM_Server_Load_Forecasting.ipynb) | 75 min | 25 | an RNN step and its loop over time, an LSTM cell, then windows, an LSTM forecaster and its training in PyTorch |

- Each lab has a tools file in the same folder (`ch3_lab1_tools.py`, …, `ch7_lab2_tools.py`) and a requirements file. Hand out the notebook together with its tools file. Chapters 3–5 need only the standard library and IPython (the Prolog option of Chapter 4 also needs the program SWI-Prolog, which the notebook installs by itself in Colab); Chapter 6 needs `numpy`; Chapter 7 needs `numpy`, `torch` and (Lab 1) `scikit-learn`. All work offline, in Colab, Jupyter and VS Code.
- [`labs/03_Problem_Solving_and_Search/extensions/Extension_Search_on_a_Small_Graph.ipynb`](labs/03_Problem_Solving_and_Search/extensions/Extension_Search_on_a_Small_Graph.ipynb) has complete code for a trace on paper.
- `lab_solutions/03_…` to `lab_solutions/07_…` have the full solutions (saved with their animations) and a lecturer guide per chapter. Do not share these folders before the students have handed in their work.
- The earlier labs are kept in `archive/chapter3_labs_v1/` (campus, exam week, Bagh-Chal) and `archive/chapters4to7_labs_v1/` (the Chapter 4 tutorial and the first Chapter 5–7 labs).

| Command (in `scripts/`) | What it does |
|---|---|
| `focused_labs/build.py` | writes the notebooks of Chapters 3–7, their tools files, requirements files and full solutions. Per chapter in `focused_labs/chN/`: the text in `labM.py`, the checks and animations in the other modules, the model code in `reference_*.py`. Shared: `engine/` (report boxes, the animation player `player.js`) |
| `focused_labs/build.py run` | also runs every notebook: the solutions are saved with their outputs, the student notebooks are checked for errors (needs IPython, and numpy, torch and scikit-learn for Chapters 6–7). `build.py run ch7` builds only Chapter 7 |
| `chapters3to7_labs.py` | the builder of the archived first versions; its entries are commented out |
| `chapters3to7_labs_art.py` | draws the infographics (needs Chrome or Chromium, and Pillow) |

## Course website, search and past papers

Build order, from `scripts/` (plain `python3` works; the decks need `python-pptx`):

```bash
python3 generate_chapter_web_decks.py   # interactive_slides/*.html (all chapters)
python3 generate_static_site.py         # site pages + search index, run AFTER the decks
python3 check_exam_numbers.py           # recomputes every number quoted in worked answers
```

**Releasing chapters as you teach.** The number of chapters students can see is set in `.env` at the repository root:

```
MAX_PUBLISHED_CHAPTER=3
```

With `MAX_PUBLISHED_CHAPTER=4` the public site shows Chapters 0 (orientation) to 4: their slides, labs, question bank, past-paper questions, exam guide, assessments and search results. To release the next chapter, change the number and rebuild:

```bash
cd scripts
python3 generate_static_site.py
```

A value set in the shell overrides `.env` for one build, e.g. `MAX_PUBLISHED_CHAPTER=5 python3 generate_static_site.py`. `generate_static_site.py` also writes a full preview of every chapter to `review/` (git-ignored; open `review/index.html`). The deck generator reads the same setting for `lecture_slides.html`.

**Student submissions.** The Submit page (`submit.html`) and the Submit buttons on lab cards and assessments open a Google Form owned by the lecturer's NCIT account. The form accepts NCIT accounts only, logs each submission to a Google Sheet, stores the files in Drive and emails each one to the lecturer with the files attached, plus a receipt to the student. The form is created by `scripts/submission_form.gs` (paste it into script.google.com and run `setup()`). Its prefill link is `SUBMISSION_FORM_PREFILL` in `.env`; leave it empty to hide all Submit buttons.

- **Search** (`search.html`, plus a quick-search panel on every page under `/` or Ctrl+K) runs entirely in the browser, so it works offline and on GitHub Pages. `scripts/build_search_index.py` writes `search_index.js` with every slide (including its depth reading, never the lecturer notes), past-paper question and answer, question-bank item, exam-guide entry, lab notebook and assessment section. `assets/cmp342-search.js` ranks with BM25 (title, tags and text weighted), a light stemmer, abbreviations (`cnn`, `a*`, `fopl`, `bfs` ...), prefix and typo-tolerant matching with "did you mean", phrases (`"water jug"`), exclusions (`-word`), `OR`, filters (`ch:3`, `type:past`, `year:2025`) and facet counts. A result opens the exact slide or answer with the words highlighted.
- **Slide links:** every deck slide has its own address (`chapter_06_...html#34`); `?q=word` highlights the word on the slide; `/` inside a deck searches that chapter.
- **Past papers** (`past_papers.html`) come from `scripts/past_papers_data.py`: all questions of the nine CMP 342 papers in `old questions/`, merged when a question returns, with where and how often each was asked, a marks-per-chapter table and a model answer for each.
- **Chapters 6 and 7** are built from `scripts/chapter6_deck.py` / `chapter7_deck.py`, with the hand-worked past-paper slides and the teaching order in `chapter6_refine.py` / `chapter7_refine.py`.

## Folder convention

Each kind of material has its own folder. The chapter folders inside `lectures/`, `labs/` and `lab_solutions/` have the same names.

| Folder | Contents | Give it to students? |
|---|---|---|
| [`labs/`](./labs/) | student notebooks, extensions, student guides and a `..._requirements.txt` file for every notebook | **Yes.** It needs no other folder |
| [`lectures/`](./lectures/) | PowerPoint presentations, Chapter 0 to 7 | Yes |
| [`Assessments/`](./Assessments/), [`syllabus/`](./syllabus/) | take-home task, templates, rubric, syllabus | Your choice. The take-home task contains a marking guide |
| [`lab_solutions/`](./lab_solutions/) | full solutions and lecturer guides | **No** |
| [`interactive_slides/`](./interactive_slides/), [`lecture_slides.html`](./lecture_slides.html) | interactive presentations for the lecturer, with notes, and their launcher | Not during a lab |
| [`scripts/`](./scripts/) | source generators, with the model answers | **No** |

To hand out the labs, copy or zip the folder `labs/`. The simulations and checks of the robot labs are in the `..._tools.py` files next to the notebooks, so keep them together.

## Python setup and generation

The project's virtual environment is one level above this folder at `../.venv`.

From the NCIT workspace root:

```bash
.venv/bin/python -m pip install -r CMP342_AI_Neural_Network/requirements.txt
.venv/bin/python CMP342_AI_Neural_Network/scripts/generate_first_lecture.py
.venv/bin/python CMP342_AI_Neural_Network/scripts/generate_chapter_presentations.py
.venv/bin/python CMP342_AI_Neural_Network/scripts/generate_lecture_web_view.py
.venv/bin/python CMP342_AI_Neural_Network/scripts/generate_syllabus_labs.py
```

The first two commands regenerate the introduction and seven chapter decks in `lectures/`. The web-view command creates a launcher at [`lecture_slides.html`](./lecture_slides.html) and standalone HTML presentations for Chapter 0, Chapter 2, Chapter 3 and Chapter 4 in [`interactive_slides/`](./interactive_slides/). Chapter 0 covers the course outline, preparation, learning activities, careers and work in the AI era. Chapter 2 includes the lunar lander (simplified 2D physics, lookahead planning, manual flight and a speed chart), three virtual 3D rooms where a robot vacuum, a thermostat and a software test agent run the perceive–act loop by themselves (real-time WebGL 2, no libraries, works offline), a structure and state diagram for each of the five agent programs with real-world examples, one table that compares all five, the same diagram for coding assistants such as Claude Code and Codex, the five agent programs as stacked layers over one world, performance-measure distinctions, a delivery-robot town where 20 imagined deliveries per route show expected utility and a board separates rational from lucky, seven environment properties, agent-program types, a visual learning-agent feedback loop, three styles of learning side by side (a perceptron, k-means and Q-learning, four steps each), a reinforcement learning playground in which a robot waiter learns from points that the class can change, five street corners where the class plays against four robots with different curiosity, three styles of reinforcement learning on one floor (values, habits and a map), and real-world missions. The same playground is also a stand-alone page, [`rl_waiter_playground.html`](./interactive_slides/rl_waiter_playground.html), without course or lecturer details; `scripts/generate_rl_page.py` writes it. The lecture has a five-hour pacing plan, and the laboratory slides have a card for each of the five labs with its tasks, its simulation and a checkpoint. Simulation 4 has guided experiments, a challenge mode and a results table that students copy into their notebook. The applications slide opens six working agents (delivery robot, navigation, irrigation, vacuum, test assistant, build triage): one side shows the real world, the other what the agent believes, with human approval where it matters. The visuals are in `scripts/chapter2/js/` (`80`–`97`; `88_room_engine.js` is the small 3D engine, `94_rl_waiter.js` the reinforcement learning playground, `95`–`97` the styles of learning and curiosity, `41_lab_guide.js` and `98_lab_cards.js` the laboratory), and their shared sprites are in `01_sprites.js`. The agent diagrams are in `72_agent_diagrams.js` with `agent_diagrams.css`. The last four slides show what to expect in the five class labs, the two advanced labs and the take-home extensions, with a map of all labs (`lab_expect.py`, `expect.css`, `99_lab_expect.js`). The slides of Chapter 3 are in `scripts/chapter3_deck.py` (text, checkpoints and notes), `scripts/chapter3/js/` and `scripts/chapter3/chapter3.css`. The climber and the game tree are the same files as in Labs 3 and 4 (`scripts/chapters3to7/js/climb.js` and `gametree.js`). The slides of Chapter 4 are in `scripts/chapter4_deck.py` (text, checkpoints and notes), `scripts/chapter4/js/` (`10_logic.js` does all the reasoning, the other files draw the simulations) and `scripts/chapter4/chapter4.css`; they share the basic styles, helpers and the quiz of Chapter 2. All presentations include a spoken draft and teaching notes on every slide. The last command regenerates the notebooks in `labs/`.

The Chapter 6 labs need numpy; the Chapter 7 labs need numpy, PyTorch and (Lab 1) scikit-learn. Every notebook has a requirements file in its folder, for example `labs/02_Intelligent_Agents/ch2_lab4_requirements.txt`. To install the packages of Chapters 6 and 7 together:

```bash
.venv/bin/python -m pip install -r CMP342_AI_Neural_Network/labs/requirements-labs.txt
```

The Chapter 1–5 tutorial/lab notebooks use Python's standard library, except Lab 4 of Chapter 2 and the restaurant extension, which install their libraries in the first cell. In the neural-network notebooks, the Chapter 6 data (pull requests, source-file metrics) and the Chapter 7 server load are synthetic and for instruction only; the Chapter 7 CNN uses scikit-learn's built-in handwritten-digits dataset.

## Assessments

- [`Assessments/Take_Home_Task_01_Search_and_Agent_Analysis.md`](./Assessments/Take_Home_Task_01_Search_and_Agent_Analysis.md) — take-home task and suggested marking guide.
- [`Assessments/Final_Assignment_NepaliGPT/`](./Assessments/Final_Assignment_NepaliGPT/) — the final assignment, NepaliGPT-mini, about four weeks. Students fine-tune Qwen2.5-0.5B for Nepali on one 16 GB GPU, using LoRA, a training loop, perplexity and a top-p sampler that they write themselves. They train on Nepali Wikipedia and then on the Nepali questions of the Aya dataset, and evaluate with a blind human rating. The folder holds the brief with deliverables and a marking guide, the starter notebook with nine checked functions, `nepaligpt_tools.py` and the requirements. The full solution and the lecturer guide, with reference numbers, are in `lab_solutions/Final_Assignment_NepaliGPT/`. `scripts/final_assignment/build.py` regenerates both notebooks.
- [`Assessments/Lab_Report_Template.md`](./Assessments/Lab_Report_Template.md) — reusable report structure.
- [`Assessments/Lab_Assessment_Rubric.md`](./Assessments/Lab_Assessment_Rubric.md) — suggested formative rubric; not a replacement for official course marks.
- [`Assessments/Course_Project_Guide.md`](./Assessments/Course_Project_Guide.md) — project planning and reporting guide.

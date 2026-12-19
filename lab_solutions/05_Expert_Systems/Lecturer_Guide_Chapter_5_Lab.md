# Lecturer guide: the Chapter 5 lab

CMP 342 Artificial Intelligence and Neural Network · BE Software Engineering, NCIT

**For the lecturer and lab assistants. Do not give this file or this folder to students: it contains the answers.**

| | Lab 1 |
|---|---|
| **Notebook** | [Expert system: forward and backward chaining, frames](../../labs/05_Expert_Systems/Lab_01_Expert_System_Forward_Backward_Chaining_Frames.ipynb) |
| **Full solution** | [open](Lab_01_Expert_System_Forward_Backward_Chaining_Frames_full_solution.ipynb) |
| **Syllabus** | 5.2 rule-based systems, inference engine; 5.3 knowledge representation (frames) |
| **Students write** | `forward_chain`, `backward_chain`, `get_value`, `is_kind_of` |
| **World** | a laptop help desk: 13 rules (R0–R12), four cases ('black screen', 'slow after update', 'dead', 'no wifi'), a small frame hierarchy |

75 minutes, 25 marks. The notebook needs only its tools file `ch5_lab1_tools.py`: no library and no internet.

## 1. The idea of the lab

The same pattern as the Chapter 3 labs: the exam steps, an empty function, one check cell. The working memory records every `test` and every `add` that the student's code makes, with the depth of the recursion. The animations replay exactly these calls:

- forward chaining: which rule fired in which pass, and what it added;
- backward chaining: the goal tree, every fact that was looked up, ✓ or ✗;
- frames: the walk up the `is_a` chain until the slot is found.

R0 is a combined rule placed **first** on purpose: a one-pass forward chainer misses what it can conclude.

## 2. Before the class

- [ ] Run the student notebook once: only **TODO** boxes, no error.
- [ ] Students copy the notebook **and** `ch5_lab1_tools.py` into one folder.
- [ ] Revise: forward chaining is data-driven (repeat passes until nothing new); backward chaining is goal-driven (a goal is known, or some rule for it has all conditions provable).

## 3. Part 1: forward chaining

| The check says | The student did |
|---|---|
| *you added … without a rule. Call memory.add(rule.conclusion, rule)* | wrote to the memory directly, so the explanation is lost |
| *… fired, but its condition … was not known yet* | used `any` instead of `all` |
| *… added … a second time … or the loop never stops* | no "conclusion not known yet" test |
| *… was never added, but a rule can derive it. Repeat the pass* | one pass over the rules only (R0 is placed first to catch this) |

Numbers: 'black screen': 2 rules fired → replace the screen cable; 'slow after update': 5 rules → three pieces of advice; 'no wifi': 0 rules fired.

## 4. Part 2: backward chaining

| The check says | The student did |
|---|---|
| *goal …: you returned …, but it is True …* | returned after the first rule failed instead of trying the next rule for the same goal |
| *A rule helps only if all its conditions can be proved* | used `any` over the conditions |
| *Rules C1: b → a and C2: a → b form a circle … (RecursionError)* | no set of goals in progress (`seen`) |

Numbers: 'black screen', replace the screen cable? True after 5 lookups; reseat the RAM? False.

## 5. Part 3: frames

| The check says | The student did |
|---|---|
| *… you returned …, but it is … The nearest frame wins* | went to the top of the chain first (took the farthest value) |
| *No frame on the chain has this slot: return None* | raised `KeyError` or returned a default |
| *Follow is_a up to the top; a frame is also a kind of itself* | compared only the direct parent |

Numbers: Ram's laptop . has_battery = True after looking at 3 frames; can_install_apps = False after 2 (an override on the way up).

## 6. Marking

Part 1 (8), Part 2 (9, including the circle), Part 3 (5), Q7 explanation and representation (3). In a viva ask: *why does forward chaining need more than one pass?* or *what stops your backward chainer in the circle?*

## 7. Changing the lab

Change `scripts/focused_labs/ch5/` (text in `lab1.py`, rules, cases and checks in `expert.py`, model code in `reference_expert.py`) and run, from `scripts/`:

```bash
python focused_labs/build.py run ch5
```

The output must say *no errors* twice.

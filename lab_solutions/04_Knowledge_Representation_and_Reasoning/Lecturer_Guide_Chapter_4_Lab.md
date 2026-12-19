# Lecturer guide: the Chapter 4 lab

CMP 342 Artificial Intelligence and Neural Network · BE Software Engineering, NCIT

**For the lecturer and lab assistants. Do not give this file or this folder to students: it contains the answers.**

| | Lab 1 |
|---|---|
| **Notebook** | [Logic and Bayesian reasoning](../../labs/04_Knowledge_Representation_and_Reasoning/Lab_01_Logic_and_Bayesian_Reasoning.ipynb) |
| **Full solution** | [open](Lab_01_Logic_and_Bayesian_Reasoning_full_solution.ipynb) |
| **Syllabus** | 4.2 propositional logic, inference; 4.4 Bayes' rule, Bayesian networks |
| **Students write** | `pl_true`, `tt_entails`, `resolve`, `pl_resolution`, `joint_probability`, `enumeration_ask` |
| **World** | a release pipeline as a knowledge base (Lint ∧ Unit ⇒ Tests, Tests ∧ Review ⇒ Merge, Merge ∧ ¬Freeze ⇒ Deploy); the burglary alarm network |

75 minutes, 25 marks. The notebook needs only its tools file `ch4_lab1_tools.py`: no library and no internet.

Lab 1 has a **Prolog option** with the same knowledge, the same timing and the same 25 marks: see section 8. Each student does **one** of the two.

## 1. The idea of the lab

The same pattern as the Chapter 3 labs: one part per algorithm, the exam steps from the slides, an empty function, one check cell. The check runs the student's function on several problems, names the first mistake, and animates **what their code did**:

- `tt_entails`: the truth table fills row by row, with only the rows that the student's code really evaluated (the check spies on `pl_true`).
- `pl_resolution`: the proof that the student's search found, clause by clause, down to the empty clause □.
- `enumeration_ask`: the terms of the sum, one per row, as the student's code produced them.

Sentences are nested tuples, for example `("and", "Lint", ("not", "Freeze"))`. The first cell shows how to write and print them.

## 2. Before the class

- [ ] Run the student notebook once: only **TODO** boxes, no error.
- [ ] Students copy the notebook **and** `ch4_lab1_tools.py` into one folder.
- [ ] Revise on the board: a model is one row of the truth table; KB ⊨ α means "α is true in every row where KB is true"; resolution proves KB ⊨ α by refuting KB ∧ ¬α.

## 3. Part 1: truth tables

| The check says | The student did |
|---|---|
| *… with {…}: you returned …, but it is … Look at the operator '⇒'.* | wrote `a ⇒ b` as `a and b`, or as `not a and b`; it is `not a or b` |
| *Your tt_entails never called pl_true(kb, model)* | evaluated the sentences another way, or returned a constant |
| *you returned False, but α is true in every model in which KB is true* | checked α in **all** rows instead of only the rows where KB is true |
| *you returned True, but in the model … KB is true and α is false* | returned True when KB is false somewhere, or stopped after the first row |

Numbers: KB 'release' ⊨ Merge is **True** after all 128 models; ⊨ Deploy is **False** (the counter-example comes after 65 models). The KB is true in only 3 of 128 rows.

## 4. Part 2: resolution

| The check says | The student did |
|---|---|
| *resolve(…) must return a list of clauses (frozensets)* | returned one clause or a set of strings |
| *resolve(…) gave … but …* | removed only one of the complementary pair, or resolved on two pairs at once (that gives a tautology, not a resolvent) |
| *Your pl_resolution never called resolve(ci, cj)* | — |
| *you returned False, but it is entailed. Did you add the clause ¬Merge?* | forgot to add the negated query |
| *Return False when a round brings no new clause* | endless loop, or returned True too early |

Numbers: KB ⊨ Merge after 186 pairs and 22 resolvents (the exact count of pairs depends on the order of the loops; any order that reaches □ is right).

## 5. Part 3: the Bayesian network

| The check says | The student did |
|---|---|
| *P(…) should be …, you got … Multiply P(xi \| parents) for every variable* | forgot a variable, or used P(x) instead of P(x \| parents) |
| *Your two numbers add up to …, not 1: normalise* | returned the unnormalised sums |
| *Sum the joint probability over all values of the hidden variables* | summed over only some hidden variables |

Numbers: P(Burglary \| JohnCalls, MaryCalls) = **0.2842** from 8 terms; P(Alarm \| Earthquake) = 0.2907; P(Earthquake \| Burglary, Alarm) = 0.0020.

## 6. Marking

The mark table is at the end of the notebook: Part 1 (8), Part 2 (8), Part 3 (6), Q7 comparison (3). About half of each part is for **Done**, the rest for the answers with the student's own numbers. In a short viva, ask for one line, for example *why is the empty clause a proof?*

## 7. Changing the lab

Do not edit the `.ipynb` files. Change `scripts/focused_labs/ch4/` (text in `lab1.py`, checks in `logic.py`, model code in `reference_logic.py`) and run, from `scripts/`:

```bash
python focused_labs/build.py run ch4
```

The output must say *no errors* four times (two notebooks for each of the two labs). The model code is used by the checks and as the code of the full solution, so the two can never disagree.

## 8. The Prolog option

| | Lab 1, Prolog option |
|---|---|
| **Notebook** | [Logic and Bayesian reasoning in Prolog](../../labs/04_Knowledge_Representation_and_Reasoning/Lab_01_Logic_and_Bayesian_Reasoning_Prolog.ipynb) |
| **Full solution** | [open](Lab_01_Logic_and_Bayesian_Reasoning_Prolog_full_solution.ipynb) |
| **Syllabus** | 4.2 propositional and predicate logic, unification, inference (resolution as Prolog does it); 4.4 Bayesian networks |
| **Students write** | `tests`, `merge`, `deploy` (Horn clauses); `needs/2`, `missing/3` (recursion); `joint/2`, `enumeration_ask/3` |
| **World** | the same release pipeline; prerequisites of courses; the same burglary alarm network |

**How it runs.** The notebook is a Python notebook, but the students write only Prolog. A cell that begins with `%%prolog release.pl` is saved as `release.pl` and loaded into the real **SWI-Prolog** (`swipl`). Its lines that begin with `?-` are answered as at the Prolog prompt, and for the three task files a check follows. The check asks the student's program questions, also with facts added or removed (`assertz(freeze)`, `retract(review)`), and compares the answers with the model program. The animation is the proof tree of the student's program, port by port (CALL, EXIT, FAIL, REDO, and the clause tried, with θ applied). These are the ports of `trace` in SWI-Prolog. A small meta-interpreter in the tools file records them.

- **Colab**: the first code cell installs SWI-Prolog with `apt-get` (about 30 seconds, once per session).
- **Own computer**: students install SWI-Prolog from https://www.swi-prolog.org/download/stable before the class (Windows: tick *Add swipl to the PATH*). The tools file also looks in the usual install folders, or in the environment variable `SWIPL`.
- The `.pl` files stay next to the notebook. Students can open them in `swipl` or paste them into SWISH (https://swish.swi-prolog.org) and use `trace` themselves.

### Before the class

- [ ] Run the student notebook once: the first cell prints *SWI-Prolog … is ready*, then only **TODO** boxes.
- [ ] Revise on the board: `head :- body` is body ⇒ head (a Horn clause); a question is answered by refuting it (SLD resolution, first goal, first clause, backtracking).

### What the check says

| The check says | The student did |
|---|---|
| *Error while loading … Syntax error: Operator expected* | forgot a comma or a full stop; the line number is the line of the cell |
| *Prolog does not know tests/0* | did not write the rule, or spelt it differently (`require` instead of `requires`) |
| *without the fact review: Prolog answers true to ?- merge … Is merge written as a fact?* | wrote `merge.` instead of a rule |
| *With freeze in the KB, deploy must fail. Did you write \\+ freeze?* | left out the negation |
| *The proof went deeper and deeper until the memory was full … left recursion* | wrote `needs(C, P) :- needs(M, P), requires(C, M).` |
| *Only the direct requirements? Add the recursive clause* | wrote only the base case |
| *Use needs/2, not requires/2* | `missing` with `requires`: only the direct requirements |
| *Your two numbers add up to …, not 1: normalise* | returned the unnormalised sums |
| *should be 0.00062811, your joint/2 gave …* | multiplied over too few variables, for example a base case `product([_], _, 1.0)` |

Numbers: `?- deploy.` is **true** (22 steps in the animation), because `\+ freeze` succeeds by negation as failure. The truth table of the Python lab says KB ⊭ Deploy, and Q1 and Q2 are about this difference. `?- needs(neural_networks, calculus).` takes 68 steps, with backtracking out of the programming and discrete_math branches, and has two proofs (through probability and through linear_algebra), so the prompt says `true ; true.` P(burglary | j, m) = **0.2842** from 8 calls of `joint/2`, P(alarm | earthquake) = 0.2907 from 16, P(earthquake | burglary, alarm) = 0.0020 from 8.

### Marking

Part 1 (7), Part 2 (9), Part 3 (6), Q7 comparison (3). The students also hand in the three `.pl` files. Viva questions: *why does Prolog say true for deploy, when deploy is not entailed?* or *what happens if the recursive call comes first?*

### Changing it

The text is in `scripts/focused_labs/ch4/lab1_prolog.py`, the driver, checks and animation in `prolog.py`, and the model program in `reference_prolog.pl`, one section per file. Build it as above: `python focused_labs/build.py run ch4`. The build needs `swipl` on the PATH, or it cannot check the notebooks.

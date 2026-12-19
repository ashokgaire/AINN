# Lecturer guide: the Chapter 6 labs

CMP 342 Artificial Intelligence and Neural Network · BE Software Engineering, NCIT

**For the lecturer and lab assistants. Do not give this file or this folder to students: it contains the answers.**

| | Lab 1 | Lab 2 |
|---|---|---|
| **Notebook** | [Neural networks from scratch](../../labs/06_Artificial_Neural_Networks/Lab_01_Neural_Networks_from_Scratch.ipynb) | [Bug prediction: evaluation and regularization](../../labs/06_Artificial_Neural_Networks/Lab_02_Bug_Prediction_Evaluation_and_Regularization.ipynb) |
| **Full solution** | [open](Lab_01_Neural_Networks_from_Scratch_full_solution.ipynb) | [open](Lab_02_Bug_Prediction_Evaluation_and_Regularization_full_solution.ipynb) |
| **Syllabus** | 6.2 perceptron, 6.3 MLP and backpropagation, 6.4 gradient descent, Adam | 6.5 evaluation, cross-validation, overfitting, L2, dropout |
| **Students write** | `predict`, `train_perceptron`, `forward`, `backward`, `train_mlp`, `gd_step`, `adam_step` | `confusion_matrix`, `precision_recall_f1`, `k_fold_indices`, `cross_validate`, `l2_penalty`, `dropout` |
| **Data** | 40 pull requests (accepted or not), AND/OR/XOR, 160 XOR points, a narrow valley | 600 source files with five metrics, buggy or not (synthetic) |

Each lab is 75 minutes and 25 marks. Both need only `numpy` and their tools file. No PyTorch: everything is visible.

## 1. The idea of the labs

The same pattern as Chapter 3: steps, an empty function, one check cell. The checks spy on the student's functions and animate **their** run:

- the perceptron line after every example (the history that `train_perceptron` returns);
- the decision surface of the student's MLP while it trains (the check spies on `backward` and copies the parameters each time);
- the path of the student's `gd_step` and `adam_step` through a narrow valley;
- the five folds of the student's cross-validation; the train and validation loss with and without the student's L2 and dropout.

Backpropagation is checked against a **numerical gradient**, so the message says which gradient is wrong and how.

## 2. Before the class

- [ ] Run both student notebooks once: only **TODO** boxes, no error.
- [ ] `pip install numpy` on lab computers (Colab has it).
- [ ] Revise the matrix shapes on the board: X is n × d, W1 is d × h, A1 is n × h.

## 3. Lab 1

| The check says | The student did |
|---|---|
| *Your line moved the wrong way: error = target − prediction* | used prediction − target |
| *w changed correctly, but b did not* | forgot the bias update |
| *You returned … pairs … Append (w, b) after every example* | appended once per epoch, or without `.copy()` |
| *XOR: … training must stop after 25 epochs* | an endless `while` until no mistakes |
| *Use X @ W1 (not W1 @ X)* | shapes swapped |
| *Yours is … times too large: the loss is a mean, so divide dZ2 by n* | forgot `/ n` |
| *The output layer is right, so look at the hidden layer: dZ1 = (dZ2 @ W2.T) * (1 − A1²)* | wrong tanh derivative |
| *For b, sum over the examples: .sum(axis=0)* | db has the shape of dZ |
| *Your first step has the size 0.03, not 0.3: … bias correction* | Adam without m̂ and v̂ |

Numbers: the perceptron separates the 40 pull requests after 3 epochs; AND in 6, OR in 4; XOR stays at 2 of 4. The MLP: loss 0.690 → 0.004, 100 % of 160 points. The race: after 10 steps gradient descent is at about 0.6, Adam at about 1.3; after 60 steps both at 0.006. On a smooth bowl, tuned gradient descent is hard to beat. Students should say *why* Adam is still the default on real networks (Q6).

## 4. Lab 2

| The check says | The student did |
|---|---|
| *FP and FN are swapped* | counted a missed bug as a false positive |
| *A model that flags nothing has TP + FP = 0: return 0* | division by zero |
| *the indices … are in train and test* | the test block was not removed from the training part |
| *the test blocks must be consecutive* | shuffled the indices |
| *You also punished the biases* | L2 over all parameters |
| *… units were switched off, but p = 0.3 means 30 %* | `mask = rng.random(...) < p` |
| *Divide the kept units by (1 − p)* | dropout without inverted scaling |

Numbers: the five cross-validation F1 scores are 0.681, 0.556, 0.737, 0.478, 0.512, mean 0.593 ± 0.100. In the regularization race (validation loss): without regularization lowest 0.565 at epoch 16, at the end 0.954 (train loss 0.000: memorised); L2, λ = 0.03: lowest 0.438 at epoch 17, at the end 0.505; dropout, p = 0.5: lowest 0.512 at epoch 26, at the end 1.274. Only L2 stops the rise here; dropout only delays it. Students should read this from their own table (Q4, Q5).

## 5. Marking

Lab 1: Part 1 (6), Part 2 (11), Part 3 (5), Q7 (3). Lab 2: Part 1 (8), Part 2 (7), Part 3 (7), Q6 (3). In a viva ask for one line of `backward` (*why A1.T?*) or of `cross_validate` (*why may a file never be in both parts?*).

## 6. Changing the labs

Change `scripts/focused_labs/ch6/` (`lab1.py`, `lab2.py`, checks in `neural.py` and `evaluate.py`, model code in `reference_*.py`) and run, from `scripts/`:

```bash
python focused_labs/build.py run ch6
```

The output must say *no errors* four times.

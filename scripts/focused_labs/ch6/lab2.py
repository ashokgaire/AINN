from parts import code, header, hints, md, question, stub, submission, task

NAME = "Lab_02_Bug_Prediction_Evaluation_and_Regularization"
REF = "reference_evaluate.py"


def cells(solution):
    q = lambda label, text, answer: question(solution, label, text, answer)
    return [
        *header(2, "A neural network for software engineering: predicting buggy files",
                "A team wants a tool that warns: *this source file will probably get a bug*. The network is ready (it is "
                "the network of Lab 1). Your job is the part that decides whether the tool can be trusted: **measure** it "
                "honestly, **test** it on files it has never seen, and **stop it from memorising** the training files.",
                [("0–5 min", "The data", "nothing: look"),
                 ("5–28 min", "**Part 1** Confusion matrix, precision, recall, F1", "`confusion_matrix`, `precision_recall_f1`"),
                 ("28–48 min", "**Part 2** k-fold cross-validation", "`k_fold_indices`, `cross_validate`"),
                 ("48–72 min", "**Part 3** Regularization: L2 and dropout", "`l2_penalty`, `dropout`"),
                 ("72–75 min", "Finish", "your recommendation")]),

        md("""---
## The data (0–5 min)

Every row is one source file with five metrics: lines of code, complexity, changes in the last month, number of authors, test coverage (all scaled to mean 0). `y = 1` means a bug was reported in this file within three months.

| Ready for you | It does |
|---|---|
| `bug_data(n)` | `X, y` for n files |
| `train_network(X, y)` | trains the network, returns `net`: `net(X)` predicts 0/1, `net.proba(X)` gives probabilities |
| `quick_model(X, y)` | the same, smaller and faster: a `train_fn` for Part 2 |"""),
        code('''X, y = bug_data(600)
print(X.shape, "buggy files:", y.sum(), "of", len(y))
print(FEATURES)
print(X[:3], y[:3])'''),

        # ---------------------------------------------------------------- Part 1
        md("""---
## Part 1: Confusion matrix, precision, recall, F1 (5–28 min)

*Buggy* is the **positive** class (1). Four kinds of answers:

| | predicted buggy (1) | predicted clean (0) |
|---|---|---|
| **really buggy (1)** | TP: a bug found | FN: a bug missed |
| **really clean (0)** | FP: a false alarm | TN |

- **precision** = TP / (TP + FP): of the files we flagged, how many are really buggy?
- **recall** = TP / (TP + FN): of the buggy files, how many did we flag?
- **F1** = 2 · precision · recall / (precision + recall)

**Rules for your code**: `confusion_matrix` returns a dict `{"TP": ..., "FP": ..., "FN": ..., "TN": ...}`. `precision_recall_f1(cm)` returns a tuple of three numbers. When a denominator is 0, the value is 0."""),
        q("Q1 · predict.", "About one file in five is buggy. A *tool* that always says **clean** has which accuracy, which precision and which recall?",
          "Accuracy about 80 % (79 % on the test files), because four of five files are clean. But TP = 0, so recall is 0 and precision is 0 (nothing flagged). Accuracy alone hides that the tool finds no bug at all."),
        task(solution, "# Part 1: write confusion_matrix and precision_recall_f1. Then run this cell.",
             stub("confusion_matrix", "y_true, y_pred", "A dict with the counts TP, FP, FN, TN.") + "\n\n\n" +
             stub("precision_recall_f1", "cm", "(precision, recall, f1) from a confusion matrix. 0 when a denominator is 0."),
             REF, ["confusion_matrix", "precision_recall_f1"], "check_metrics(confusion_matrix, precision_recall_f1)"),
        hints("""Start with `cm = {"TP": 0, "FP": 0, "FN": 0, "TN": 0}`, then `for t, p in zip(y_true, y_pred):` and four cases.""",
              """`precision = tp / (tp + fp) if tp + fp else 0.0`, the same pattern for recall and F1."""),
        md("The network gives every file a probability. The **threshold** decides when we flag a file. Your functions now measure the network for 19 thresholds:"),
        code("threshold_sweep(confusion_matrix, precision_recall_f1)"),
        q("Q2 · explain.", "Play the animation. What happens to precision and recall when the threshold goes up, and why? The team has time to review 30 files per week, and a missed bug costs much more than a review. Which threshold would you choose?",
          "With a higher threshold fewer files are flagged: the flagged ones are more surely buggy, so precision rises, but more bugs are missed, so recall falls. Accuracy hardly changes, because most files are clean anyway. Since a missed bug is expensive, choose a low threshold with high recall whose number of flagged files still fits the 30 reviews, about 0.2 to 0.3 here."),

        # ---------------------------------------------------------------- Part 2
        md("""---
## Part 2: k-fold cross-validation (28–48 min)

One test split can be lucky or unlucky. **k-fold cross-validation** uses every file once for testing.

**The steps**

1. Cut the indices 0 … n−1 into k consecutive blocks of (almost) equal size.
2. For each block i: train on the other k − 1 blocks, test on block i, and note the score.
3. Report the mean and the spread of the k scores.

**Rules for your code**

- `k_fold_indices(n, k)` returns a list of k pairs `(train, test)` of index arrays. `np.array_split(np.arange(n), k)` gives the blocks; `np.concatenate` joins the others.
- `cross_validate(X, y, k, train_fn)`: `model = train_fn(X[train], y[train])`, then `model(X[test])` gives predictions. Use **your** `confusion_matrix` and `precision_recall_f1`. Return the list of the k F1 scores."""),
        task(solution, "# Part 2a: write k_fold_indices. Then run this cell.\nimport numpy as np",
             stub("k_fold_indices", "n, k", "k pairs (train indices, test indices); the test blocks are consecutive and cover every index once."),
             REF, ["k_fold_indices"], "check_folds(k_fold_indices)"),
        hints("""`blocks = np.array_split(np.arange(n), k)`. For fold i, the test part is `blocks[i]`.""",
              """`train = np.concatenate([blocks[j] for j in range(k) if j != i])`."""),
        task(solution, "# Part 2b: write cross_validate. Then run this cell (it trains 5 networks).",
             stub("cross_validate", "X, y, k, train_fn", "The list of the k F1 scores of k-fold cross-validation."),
             REF, ["cross_validate"], "check_cross_validation(cross_validate)"),
        q("Q3 · explain.", "Play the animation. How different are the five F1 scores? If a colleague had tested only once, on the block with the best score, what would they have reported? Why must a file never be in train and test at the same time?",
          "They range from about 0.48 to 0.74, so one split can be off by more than 0.1 in either direction. The colleague would have reported 0.74, far better than the honest mean of about 0.59. A file in the training data can be memorised; testing on it measures memory, not how well the tool works on new files."),

        # ---------------------------------------------------------------- Part 3
        md("""---
## Part 3: Regularization (48–72 min)

With few files and many useless columns, a large network **overfits**: it memorises the training files, and its loss on new files goes **up** again. Two remedies:

**L2 (weight decay)**: add λ/2 · Σ w² over all **weights** (not the biases) to the loss. Its gradient, λ · W, is added to the gradient of every weight: large weights are pulled towards 0.

**Dropout**: while training, switch off each hidden unit with probability p, a new random choice in every step. Scale the units that stay by 1 / (1 − p), so that the expected value does not change (*inverted dropout*). When the network is used, nothing is switched off.

**Rules for your code**

- `l2_penalty(params, lam)` returns `(penalty, grads)`; `grads` has an entry for every parameter: `lam * W` for `W1`, `W2`, zeros for `b1`, `b2`.
- `dropout(A, p, rng)` returns `(new_A, mask)`; `mask = rng.random(A.shape) >= p`."""),
        task(solution, "# Part 3: write l2_penalty and dropout. Then run this cell.\nimport numpy as np",
             stub("l2_penalty", "params, lam", "(lam / 2 * sum of squared weights, dict of gradients).") + "\n\n\n" +
             stub("dropout", "A, p, rng", "(A with units switched off and the rest scaled by 1 / (1 - p), mask)."),
             REF, ["l2_penalty", "dropout"], "check_l2(l2_penalty)\ncheck_dropout(dropout)"),
        hints("""In `l2_penalty`: `for name, value in params.items():` and `if name.startswith("W"):`. `np.zeros_like(value)` for the biases.""",
              """`dropout`: `return A * mask / (1 - p), mask`. A boolean mask multiplies as 0 and 1."""),
        q("Q4 · predict.", "The network is trained on only 120 files with 30 columns, 25 of them pure noise. What will the training loss and the validation loss do during 400 epochs?",
          "The training loss falls to almost 0: the network memorises the 120 files. The validation loss first falls, then rises again after a few dozen epochs, because the network learns the noise columns."),
        code("compare_regularization(l2_penalty, dropout)"),
        q("Q5 · explain.", "Play the animation and read the table. What did L2 change? What did dropout change, and what did it *not* prevent? What simple rule would stop training at the right time?",
          "Without regularization the validation loss reaches its minimum early (around epoch 15) and then climbs to about 0.95. L2 keeps the weights small: the training loss stays above 0, and the validation loss ends at about 0.5. Dropout gives a lower minimum later in training, but it does not stop the network from memorising in the end. Early stopping: keep the weights of the epoch with the lowest validation loss."),

        # ---------------------------------------------------------------- Finish
        md("---\n## Finish (72–75 min)"),
        q("Q6 · conclude.", "Write three sentences to the team lead: how good is the bug predictor (give the cross-validated F1 with its spread), which threshold you recommend and why, and what must be done before it is trained on the real repository.",
          "Cross-validated F1 is about 0.59 ± 0.1: it finds most buggy files but with false alarms, much better than chance, not good enough to replace reviews. Recommend a low threshold (about 0.25) because a missed bug costs more than a review, and the number of flagged files fits the review time. Before real use: train with regularization or early stopping on a validation set, and evaluate with cross-validation on files from later months than the training files."),
        submission([("Part 1: metrics work (Done), Q1, Q2", 8),
                    ("Part 2: folds and cross-validation work (Done), Q3", 7),
                    ("Part 3: L2 and dropout work (Done), Q4, Q5", 7),
                    ("Q6: recommendation with your numbers", 3)]),
    ]

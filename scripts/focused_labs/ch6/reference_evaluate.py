import numpy as np


def confusion_matrix(y_true, y_pred):
    """Count the four kinds of answers. 1 = buggy (positive), 0 = clean (negative)."""
    cm = {"TP": 0, "FP": 0, "FN": 0, "TN": 0}
    for t, p in zip(y_true, y_pred):
        if p == 1 and t == 1:
            cm["TP"] += 1          # found a real bug
        elif p == 1 and t == 0:
            cm["FP"] += 1          # a false alarm
        elif p == 0 and t == 1:
            cm["FN"] += 1          # a missed bug
        else:
            cm["TN"] += 1
    return cm


def precision_recall_f1(cm):
    """Precision, recall and F1. A division by zero gives 0."""
    tp, fp, fn = cm["TP"], cm["FP"], cm["FN"]
    precision = tp / (tp + fp) if tp + fp else 0.0     # of the files we flagged, how many are buggy?
    recall = tp / (tp + fn) if tp + fn else 0.0        # of the buggy files, how many did we flag?
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return precision, recall, f1


def k_fold_indices(n, k):
    """k pairs (train, test) of index arrays. The test parts are k consecutive blocks that cover 0 .. n-1 once."""
    blocks = np.array_split(np.arange(n), k)
    folds = []
    for i in range(k):
        test = blocks[i]
        train = np.concatenate([blocks[j] for j in range(k) if j != i])
        folds.append((train, test))
    return folds


def cross_validate(X, y, k, train_fn):
    """Train on k − 1 blocks, test on the last one, k times. Return the list of the k F1 scores."""
    scores = []
    for train, test in k_fold_indices(len(X), k):
        model = train_fn(X[train], y[train])               # a function: features -> predictions 0 / 1
        cm = confusion_matrix(y[test], model(X[test]))
        scores.append(precision_recall_f1(cm)[2])
    return scores


def l2_penalty(params, lam):
    """lam / 2 times the sum of all squared weights (not the biases), and its gradient for every parameter."""
    penalty = 0.0
    grads = {}
    for name, value in params.items():
        if name.startswith("W"):
            penalty += lam / 2 * np.sum(value ** 2)
            grads[name] = lam * value
        else:
            grads[name] = np.zeros_like(value)
    return penalty, grads


def dropout(A, p, rng):
    """Switch off each unit with probability p; scale the others by 1 / (1 − p). Return (new A, mask)."""
    mask = rng.random(A.shape) >= p
    return A * mask / (1 - p), mask

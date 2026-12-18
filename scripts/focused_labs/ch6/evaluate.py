# ------------------------------------------------------------------ which source files will have a bug? Evaluate a network honestly.
import numpy as np

FEATURES = ["lines of code", "complexity", "changes last month", "authors", "test coverage"]


def bug_data(n=600, noise_features=0, seed=0):
    """n source files. X: the five metrics, scaled (mean 0, sd 1), plus noise_features columns of pure noise.
    y = 1: a bug was reported in this file within three months (about one file in five)."""
    rng = np.random.default_rng(seed)
    Z = rng.normal(0, 1, (n, 5))
    logit = 0.5 * Z[:, 0] + 1.3 * Z[:, 1] + 1.1 * Z[:, 2] + 0.6 * Z[:, 3] - 1.2 * Z[:, 4] - 2.0 + 0.8 * Z[:, 1] * Z[:, 2]
    y = (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int)
    X = np.c_[Z, rng.normal(0, 1, (n, noise_features))] if noise_features else Z
    return X.round(3), y


class _Net:
    """A small network: inputs -> hidden (tanh) -> 1 (sigmoid), trained with Adam on all the data."""

    def __init__(self, inputs, hidden, seed):
        rng = np.random.default_rng(seed)
        self.p = {"W1": rng.normal(0, 1 / np.sqrt(inputs), (inputs, hidden)), "b1": np.zeros(hidden),
                  "W2": rng.normal(0, 1 / np.sqrt(hidden), (hidden, 1)), "b2": np.zeros(1)}
        self.rng = rng

    def proba(self, X):
        A1 = np.tanh(X @ self.p["W1"] + self.p["b1"])
        return (1 / (1 + np.exp(-(A1 @ self.p["W2"] + self.p["b2"])))).ravel()

    def __call__(self, X, threshold=0.5):
        return (self.proba(X) >= threshold).astype(int)


def _loss(net, X, y):
    out = np.clip(net.proba(X), 1e-9, 1 - 1e-9)
    return float(-np.mean(y * np.log(out) + (1 - y) * np.log(1 - out)))


def train_network(X, y, hidden=16, epochs=300, lr=0.02, l2=None, lam=0.0, dropout=None, p=0.0, seed=0, X_val=None, y_val=None):
    """Train the ready network. l2 and dropout: your functions from Part 3 (or None). Returns the network;
    net(X) gives predictions 0/1, net.proba(X) probabilities, net.history the losses (train, validation) of every epoch."""
    net = _Net(X.shape[1], hidden, seed)
    m = {k: np.zeros_like(v) for k, v in net.p.items()}
    v = {k: np.zeros_like(v) for k, v in net.p.items()}
    yy = y.reshape(-1, 1).astype(float)
    net.history = []
    for t in range(1, epochs + 1):
        raw = np.tanh(X @ net.p["W1"] + net.p["b1"])
        A1, mask = raw, None
        if dropout is not None and p > 0:
            A1, mask = dropout(raw, p, net.rng)             # your function: switch units off while training
        A2 = 1 / (1 + np.exp(-(A1 @ net.p["W2"] + net.p["b2"])))
        dZ2 = (A2 - yy) / len(X)
        g = {"W2": A1.T @ dZ2, "b2": dZ2.sum(0)}
        dA1 = dZ2 @ net.p["W2"].T
        if mask is not None:
            dA1 = dA1 * mask / (1 - p)
        dZ1 = dA1 * (1 - raw ** 2)
        g["W1"], g["b1"] = X.T @ dZ1, dZ1.sum(0)
        if l2 is not None and lam > 0:
            _, extra = l2(net.p, lam)
            g = {k: g[k] + extra[k] for k in g}
        for k in net.p:
            m[k] = 0.9 * m[k] + 0.1 * g[k]
            v[k] = 0.999 * v[k] + 0.001 * g[k] ** 2
            net.p[k] = net.p[k] - lr * (m[k] / (1 - 0.9 ** t)) / (np.sqrt(v[k] / (1 - 0.999 ** t)) + 1e-8)
        net.history.append((_loss(net, X, y), _loss(net, X_val, y_val) if X_val is not None else None))
    return net


def quick_model(X, y):
    """A ready train_fn for cross-validation: trains the network and returns it (a function X -> predictions 0/1)."""
    return train_network(X, y, hidden=8, epochs=150, lr=0.03)


_REF_SOURCE = "REF_SOURCE"
_REF = {"np": np}
exec(_REF_SOURCE, _REF)


# ------------------------------------------------------------------ Part 1: confusion matrix, precision, recall, F1
@_quiet
def check_metrics(confusion_matrix, precision_recall_f1):
    report = _Report("Confusion matrix, precision, recall, F1")
    y_true = [1, 1, 1, 0, 0, 0, 0, 1, 0, 0]
    y_pred = [1, 0, 1, 1, 0, 0, 0, 0, 0, 1]
    ok, cm = _run(report, lambda: confusion_matrix(y_true, y_pred))
    if not ok:
        return report.show()
    want = _REF["confusion_matrix"](y_true, y_pred)
    if not isinstance(cm, dict) or {k: cm.get(k) for k in want} != want:
        swapped = isinstance(cm, dict) and cm.get("FP") == want["FN"] and cm.get("FN") == want["FP"]
        report.fail(f"For 10 files you counted {_esc(cm)}, but it is {want}. " +
                    ("FP and FN are swapped: a false positive is a <b>clean</b> file that we flagged (predicted 1, true 0)." if swapped else
                     "TP: predicted 1 and true 1. FP: predicted 1, true 0. FN: predicted 0, true 1. TN: both 0."))
        return report.show()
    report.ok(f"Confusion matrix of 10 files: {cm}")
    for cm_test in [want, {"TP": 0, "FP": 0, "FN": 3, "TN": 7}, {"TP": 5, "FP": 0, "FN": 0, "TN": 5}]:
        ok, got = _run(report, lambda: precision_recall_f1(cm_test))
        if not ok:
            return report.show()
        exp = _REF["precision_recall_f1"](cm_test)
        if not (isinstance(got, tuple) and len(got) == 3 and np.allclose(got, exp)):
            hint = ("Precision and recall are swapped: precision = TP / (TP + FP), recall = TP / (TP + FN)."
                    if isinstance(got, tuple) and len(got) == 3 and np.allclose(got[:2], exp[1::-1]) else
                    "A model that flags nothing has TP + FP = 0: return 0 instead of dividing by zero." if cm_test["TP"] == 0 else
                    "F1 = 2 · P · R / (P + R).")
            report.fail(f"For {cm_test}: you returned {_esc(got)}, but it is ({exp[0]:.3f}, {exp[1]:.3f}, {exp[2]:.3f}). {hint}")
            return report.show()
    report.ok("Precision, recall and F1 are right, also for a model that never says 'buggy' (no division by zero).")
    report.show()


@_quiet
def threshold_sweep(confusion_matrix, precision_recall_f1):
    """A ready network predicts a probability of a bug for 200 test files. Move the threshold and watch your metrics."""
    report = _Report("Threshold sweep")
    ok, _ = _run(report, lambda: precision_recall_f1(confusion_matrix([1, 0], [1, 1])))
    if not ok:
        return report.show()
    X, y = bug_data(800, seed=1)
    net = train_network(X[:600], y[:600], hidden=12, epochs=250)
    prob = net.proba(X[600:])
    yt = y[600:]
    frames, ps, rs = [], [], []
    for th in np.round(np.arange(0.05, 0.96, 0.05), 2):
        cm = confusion_matrix(list(yt), list((prob >= th).astype(int)))
        p, r, f = precision_recall_f1(cm)
        ps.append(p)
        rs.append(r)
        acc = (cm["TP"] + cm["TN"]) / len(yt)
        box = lambda name, colour: f"<td style='background:{colour};width:110px;height:54px'><b>{name}</b><br>{cm[name]}</td>"
        matrix = (f"<table class='c3t'><tr><th></th><th>predicted buggy</th><th>predicted clean</th></tr>"
                  f"<tr><th>really buggy</th>{box('TP', '#d6f0e2')}{box('FN', '#f8dcd8')}</tr>"
                  f"<tr><th>really clean</th>{box('FP', '#f8e6c8')}{box('TN', '#eef2f5')}</tr></table>")
        bars = "".join(f"<div style='margin:4px 0'><span style='display:inline-block;width:80px'>{n}</span>"
                       f"<span style='display:inline-block;height:14px;width:{int(220 * v)}px;background:{c};vertical-align:middle'></span> {v:.2f}</div>"
                       for n, v, c in [("precision", p, "#1f63ad"), ("recall", r, "#d6781f"), ("F1", f, "#1d8a5b"), ("accuracy", acc, "#9fb3c4")])
        pts = " ".join(f"{20 + 200 * rr:.0f},{220 - 200 * pp:.0f}" for pp, rr in zip(ps, rs))
        curve = (f"<svg width='240' height='240' style='font:11px system-ui'><rect x='20' y='20' width='200' height='200' fill='#fff' stroke='#dfe6ec'/>"
                 f"<polyline points='{pts}' fill='none' stroke='#21374e' stroke-width='2'/><circle cx='{20 + 200 * r:.0f}' cy='{220 - 200 * p:.0f}' r='5' fill='#1f63ad'/>"
                 f"<text x='120' y='236' text-anchor='middle'>recall</text><text x='8' y='120' transform='rotate(-90 8 120)' text-anchor='middle'>precision</text></svg>")
        frames.append({"html": f"<div style='display:flex;gap:20px;flex-wrap:wrap;align-items:center'>{matrix}<div>{bars}</div>{curve}</div>",
                       "info": f"Threshold <b>{th:.2f}</b>: a file is flagged as buggy if the network gives it at least {th:.0%}. "
                               f"{cm['TP'] + cm['FP']} of 200 files flagged."})
    _player({"view": "frames", "title": "Your metrics while the threshold moves from 0.05 to 0.95", "frames": frames, "speed": "slow"})


# ------------------------------------------------------------------ Part 2: k-fold cross-validation
@_quiet
def check_folds(k_fold_indices):
    report = _Report("k-fold indices")
    for n, k in [(10, 5), (11, 3), (600, 5)]:
        ok, folds = _run(report, lambda: k_fold_indices(n, k))
        if not ok:
            return report.show()
        want = _REF["k_fold_indices"](n, k)
        try:
            folds = [(np.asarray(a).tolist(), np.asarray(b).tolist()) for a, b in folds]
        except Exception:
            report.fail("Return a list of k pairs (train indices, test indices).")
            return report.show()
        if len(folds) != k:
            report.fail(f"k_fold_indices({n}, {k}) gave {len(folds)} folds, not {k}.")
            return report.show()
        tested = sorted(i for _, te in folds for i in te)
        for i, ((tr, te), (wtr, wte)) in enumerate(zip(folds, want)):
            if set(tr) & set(te):
                report.fail(f"Fold {i + 1} of k_fold_indices({n}, {k}): the indices {sorted(set(tr) & set(te))[:5]} are in train <b>and</b> test. "
                            "A model must never be tested on files it was trained on.")
                return report.show()
        if tested != list(range(n)):
            report.fail(f"k_fold_indices({n}, {k}): every file must be in the test part exactly once. Use <code>np.array_split(np.arange(n), k)</code>.")
            return report.show()
        if [te for _, te in folds] != [list(w) for _, w in want]:
            report.fail(f"k_fold_indices({n}, {k}): the test blocks must be consecutive, in order: {[list(w) for _, w in want][:2]} …")
            return report.show()
    report.ok("Every index is tested exactly once, never trained and tested in the same fold. Also with n = 11, k = 3 (sizes 4, 4, 3).")
    report.show()


@_quiet
def check_cross_validation(cross_validate):
    """Runs your cross-validation with 5 folds on 600 files and animates the folds."""
    report = _Report("Cross-validation")
    X, y = bug_data(600)
    ok, scores = _run(report, lambda: cross_validate(X, y, 5, quick_model), guard=False)
    if not ok:
        return report.show()
    want = _REF["cross_validate"](X, y, 5, quick_model)
    if not hasattr(scores, "__len__") or len(scores) != 5:
        report.fail("Return a list with one F1 score per fold, 5 in all.")
        return report.show()
    if not np.allclose(scores, want, atol=1e-9):
        report.fail(f"Your scores {np.round(scores, 3)} differ from {np.round(want, 3)}. For each fold: model = train_fn(X[train], y[train]), "
                    "predictions = model(X[test]), then your confusion_matrix with y[test] and the F1 of precision_recall_f1.")
        return report.show()
    report.ok("F1 of the 5 folds: " + ", ".join(f"{s:.3f}" for s in scores) + f". Mean {np.mean(scores):.3f}, spread ± {np.std(scores):.3f}.")
    report.show()
    frames = []
    for i in range(6):
        strip = "".join(f"<span style='display:inline-block;width:110px;height:26px;line-height:26px;text-align:center;margin-right:2px;"
                        f"background:{'#f2b632' if j == i - 1 else '#8fcfcb' if i else '#eef2f5'}'>{'test' if j == i - 1 else 'train' if i else 'files ' + str(120 * j) + '–' + str(120 * j + 119)}</span>"
                        for j in range(5))
        bars = "".join(f"<div><span style='display:inline-block;width:60px'>fold {j + 1}</span><span style='display:inline-block;height:14px;width:{int(300 * s)}px;"
                       f"background:#1d8a5b;vertical-align:middle'></span> {s:.3f}</div>" for j, s in enumerate(scores[:i]))
        frames.append({"html": f"<div>{strip}</div><div style='margin-top:10px'>{bars}</div>",
                       "info": "600 files in 5 blocks of 120." if i == 0 else f"Fold {i}: train on 480 files, test on block {i}: F1 = {scores[i - 1]:.3f}" +
                               (f" · mean of all five: <b>{np.mean(scores):.3f}</b>" if i == 5 else "")})
    _player({"view": "frames", "title": "5-fold cross-validation: what your code did", "frames": frames, "speed": "slow"})


# ------------------------------------------------------------------ Part 3: regularization
@_quiet
def check_l2(l2_penalty):
    report = _Report("L2 penalty")
    params = {"W1": np.array([[1.0, -2.0], [0.5, 0.0]]), "b1": np.array([3.0, 3.0]), "W2": np.array([[2.0], [-1.0]]), "b2": np.array([5.0])}
    ok, got = _run(report, lambda: l2_penalty(params, 0.1))
    if not ok:
        return report.show()
    pen, grads = _REF["l2_penalty"](params, 0.1)
    try:
        my_pen, my_grads = got
        my_pen = float(my_pen)
    except Exception:
        report.fail("Return two things: the penalty (a number) and a dict of gradients.")
        return report.show()
    if abs(my_pen - pen) > 1e-9:
        with_b = 0.05 * sum(float(np.sum(v ** 2)) for v in params.values())
        report.fail(f"The penalty should be {pen:.4f}, you have {my_pen:.4f}. " +
                    ("You also punished the biases: only the weights W1, W2 count." if abs(my_pen - with_b) < 1e-9 else "penalty = λ/2 · (sum of all squared weights)."))
        return report.show()
    for k in params:
        if k not in my_grads or not np.allclose(my_grads[k], grads[k]):
            report.fail(f"The gradient for {k} should be {np.round(grads[k], 3).tolist()}: λ · W for weights, zeros for biases.")
            return report.show()
    report.ok(f"penalty = {pen:.4f}, gradients λ · W for W1 and W2, zero for the biases.")
    report.show()


@_quiet
def check_dropout(dropout):
    report = _Report("Dropout")
    A = np.ones((2000, 10))
    ok, got = _run(report, lambda: dropout(A, 0.3, np.random.default_rng(0)), guard=False)
    if not ok:
        return report.show()
    try:
        out, mask = got
        out, mask = np.asarray(out, float), np.asarray(mask)
    except Exception:
        report.fail("Return two things: the new activations and the mask.")
        return report.show()
    off = 1 - mask.mean()
    if out.shape != A.shape:
        report.fail("The output must have the same shape as A.")
    elif abs(off - 0.3) > 0.02:
        report.fail(f"{off:.0%} of the units were switched off, but p = 0.3 means 30 %. mask = rng.random(A.shape) &gt;= p.")
    elif abs(out.mean() - 1) > 0.03:
        report.fail(f"The mean activation became {out.mean():.2f} instead of 1. Divide the kept units by (1 − p): inverted dropout keeps the expected value.")
    elif np.any(out[~mask.astype(bool)] != 0):
        report.fail("Switched-off units must be exactly 0.")
    else:
        report.ok(f"{off:.1%} of the units off, the others scaled by 1/0.7, the mean stays {out.mean():.3f}.")
    report.show()


@_quiet
def compare_regularization(l2_penalty, dropout):
    """Few files and many noisy columns: the network overfits. Train it three times and watch the validation loss."""
    report = _Report("Regularization")
    ok, _ = _run(report, lambda: (l2_penalty({"W1": np.ones((2, 2)), "b1": np.zeros(2)}, 0.1), dropout(np.ones((2, 2)), 0.5, np.random.default_rng(0))))
    if not ok:
        return report.show()
    X, y = bug_data(700, noise_features=25, seed=4)
    Xt, yt, Xv, yv = X[:120], y[:120], X[120:], y[120:]
    runs = [("no regularization", dict(), "#c0392b"), ("L2, λ = 0.03", dict(l2=l2_penalty, lam=0.03), "#1f63ad"),
            ("dropout, p = 0.5", dict(dropout=dropout, p=0.5), "#1d8a5b")]
    series, rows = [], []
    for name, kw, colour in runs:
        net = train_network(Xt, yt, hidden=64, epochs=400, lr=0.01, seed=1, X_val=Xv, y_val=yv, **kw)
        tr, va = zip(*net.history)
        series.append({"name": name + " (val)", "values": [round(v, 4) for v in va[::4]], "colour": colour})
        if not kw:
            series.append({"name": "no reg. (train)", "values": [round(v, 4) for v in tr[::4]], "colour": "#e8a29a"})
        f1 = _REF["precision_recall_f1"](_REF["confusion_matrix"](yv, net(Xv)))[2]
        rows.append((name, f"{tr[-1]:.3f}", f"{va[-1]:.3f}", f"{min(va):.3f} (epoch {int(np.argmin(va)) + 1})", f"{f1:.3f}"))
    head = ("training", "train loss", "validation loss at the end", "lowest validation loss", "validation F1")
    _show_html("<table style='border-collapse:collapse;font:14px system-ui'><tr>" +
               "".join(f"<th style='padding:3px 10px;border-bottom:2px solid #9fb3c4'>{h}</th>" for h in head) + "</tr>" +
               "".join("<tr>" + "".join(f"<td style='padding:3px 10px'>{v}</td>" for v in r) + "</tr>" for r in rows) + "</table>",
               "\n".join("  ".join(r) for r in [head, *rows]))
    _player({"view": "chart", "title": "Loss on the validation files while training (120 training files, 30 columns, 25 of them noise)",
             "series": series, "xlabel": "epoch (× 4)", "low": 0, "speed": "fast",
             "infos": [f"Epoch {4 * k}" for k in range(100)]})

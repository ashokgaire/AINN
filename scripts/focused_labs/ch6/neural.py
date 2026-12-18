# ------------------------------------------------------------------ neural networks from scratch, with numpy
import numpy as np


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def bce_loss(out, y):
    """The mean binary cross-entropy of the outputs out (probabilities) and the labels y (0 or 1)."""
    out = np.clip(out, 1e-9, 1 - 1e-9)
    return float(-np.mean(y * np.log(out) + (1 - y) * np.log(1 - out)))


def init_params(hidden=8, seed=0):
    """Small random weights for the network 2 -> hidden -> 1."""
    rng = np.random.default_rng(seed)
    return {"W1": rng.normal(0, 1, (2, hidden)), "b1": np.zeros(hidden),
            "W2": rng.normal(0, 1, (hidden, 1)) * 0.5, "b2": np.zeros(1)}


def review_data():
    """40 pull requests: x[0] = test coverage, x[1] = size of the change (both scaled to -1 .. 1). y = 1: accepted."""
    rng = np.random.default_rng(3)
    X = rng.uniform(-1, 1, (60, 2))
    score = X[:, 0] - 0.6 * X[:, 1] - 0.1
    keep = np.abs(score) > 0.15                          # a clear margin: the classes can be separated by a line
    X = X[keep][:40]
    return X.round(2), (X[:, 0] - 0.6 * X[:, 1] - 0.1 > 0).astype(int)


GATES = {name: (np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float), np.array(out))
         for name, out in [("AND", [0, 0, 0, 1]), ("OR", [0, 1, 1, 1]), ("XOR", [0, 1, 1, 0])]}


def xor_data(n=160, seed=1):
    """Four clouds: top right and bottom left are class 0, the other two class 1. No line can separate them."""
    rng = np.random.default_rng(seed)
    centres = np.array([[1, 1], [-1, -1], [1, -1], [-1, 1]]) * 1.1
    labels = np.array([0, 0, 1, 1])
    k = rng.integers(0, 4, n)
    X = centres[k] + rng.normal(0, 0.38, (n, 2))
    return X, labels[k].reshape(-1, 1).astype(float)


def _grid(xr, yr, res):
    xs, ys = np.linspace(*xr, res), np.linspace(*yr, res)
    gx, gy = np.meshgrid(xs, ys)          # row r = y value r (from the bottom)
    return np.c_[gx.ravel(), gy.ravel()]


def _field_of(fn, xr, yr, res=40):
    """The map as a string, one printable character per cell: chr(35 + level), level 0 .. 90 (small for the notebook file)."""
    return "".join(chr(35 + int(round(90 * min(1.0, max(0.0, float(v)))))) for v in fn(_grid(xr, yr, res)))


def show_data(name="review"):
    """Show a data set: 'review' (pull requests), 'xor'."""
    X, y = review_data() if name == "review" else xor_data()
    y = np.ravel(y)
    xr = yr = [-1.2, 1.2] if name == "review" else [-2.4, 2.4]
    _player({"view": "field", "title": f"Data set '{name}': orange = class 1, blue = class 0", "res": 2, "field": [50] * 4,
             "xr": xr, "yr": yr, "points": [[float(a), float(b), int(c)] for (a, b), c in zip(X, y)], "infos": [""]})


_REF_SOURCE = "REF_SOURCE"
_REF = {"sigmoid": sigmoid, "bce_loss": bce_loss, "init_params": init_params, "np": np}
exec(_REF_SOURCE, _REF)


# ------------------------------------------------------------------ Part 1: the perceptron
@_quiet
def check_predict(predict):
    report = _Report("predict")
    for w, b, x, want in [([1, 1], -1.5, [1, 1], 1), ([1, 1], -1.5, [1, 0], 0), ([2, -1], 0, [1, 2], 0), ([0.5, 0.5], 0, [-1, -1], 0),
                          ([1, 0], -0.5, [0.7, 9], 1)]:
        ok, got = _run(report, lambda: predict(np.array(w, float), b, np.array(x, float)))
        if not ok:
            return report.show()
        if got != want:
            report.fail(f"predict(w={w}, b={b}, x={x}): w · x + b = {np.dot(w, x) + b:g}, so the answer is {want}, but you returned {_esc(got)}. "
                        "Return 1 only when w · x + b is <b>greater</b> than 0.")
            return report.show()
    report.ok("Five points, also one exactly on the line (w · x + b = 0 gives 0).")
    report.show()


@_quiet
def check_perceptron(train_perceptron):
    """Trains your perceptron on the pull requests and on three logic gates, and animates how the line moves."""
    report = _Report("Perceptron")
    X, y = review_data()
    ok, hist = _run(report, lambda: train_perceptron(X, y, epochs=20, lr=0.1))
    if not ok:
        return report.show()
    ref = _REF["train_perceptron"](X, y, epochs=20, lr=0.1)
    try:
        mine = [(np.asarray(w, float), float(b)) for w, b in hist]
    except Exception:
        report.fail("Return a list of pairs (w, b): the start, and one pair after every example.")
        return report.show()
    for i, ((w1, b1), (w2, b2)) in enumerate(zip(mine, ref)):
        if not (np.allclose(w1, w2) and abs(b1 - b2) < 1e-9):
            if i == 0:
                report.fail(f"The first pair must be the start: w = [0, 0], b = 0. You have w = {w1}, b = {b1}.")
            else:
                d_mine, d_ref = mine[i][0] - mine[i - 1][0], ref[i][0] - ref[i - 1][0]
                db_mine, db_ref = mine[i][1] - mine[i - 1][1], ref[i][1] - ref[i - 1][1]
                if np.allclose(d_mine, -d_ref) and np.any(d_ref):
                    why = "Your line moved the wrong way: error = target − prediction, and w = w + lr · error · x."
                elif np.allclose(d_mine, d_ref) and db_ref and not db_mine:
                    why = "w changed correctly, but b did not: also b = b + lr · error."
                elif np.any(d_mine) and not np.any(d_ref):
                    why = "The prediction was right here, so nothing should change (error = 0)."
                else:
                    why = "After every example: error = target − predict(w, b, x); then w and b change by lr · error · x and lr · error."
                report.fail(f"Pair {i + 1} (after example {(i - 1) % len(X) + 1} of epoch {(i - 1) // len(X) + 1}): you have w = {np.round(w1, 3)}, "
                            f"b = {b1:.3f}, but it should be w = {np.round(w2, 3)}, b = {b2:.3f}. {why}")
            _perceptron_movie(X, y, mine[:i + 1], "Perceptron: what your code did, up to the first difference")
            return report.show()
    if len(mine) != len(ref):
        report.fail(f"You returned {len(mine)} pairs, but {len(ref)} were expected. Append (w, b) after <b>every</b> example, "
                    "and stop after the first epoch without a mistake.")
        return report.show()
    epochs = (len(ref) - 1) // len(X)
    report.ok(f"Pull requests: the line separates all 40 after {epochs} epochs ({len(ref) - 1} examples).")
    for gate, (Xg, yg) in GATES.items():
        ok, hist = _run(report, lambda: train_perceptron(Xg, yg, epochs=25, lr=0.1))
        if not ok:
            return report.show()
        w, b = hist[-1]
        right = sum(_REF["predict"](np.asarray(w), b, x) == t for x, t in zip(Xg, yg))
        if gate == "XOR":
            if len(hist) != 25 * 4 + 1:
                report.fail(f"XOR: there is no line, so training must stop after 25 epochs (101 pairs). You returned {len(hist)}.")
                return report.show()
            report.info(f"XOR: after 25 epochs still only {right} of 4 right. No line can separate XOR: Part 2 needs a hidden layer.")
        else:
            report.ok(f"{gate}: {right} of 4 right after {(len(hist) - 1) // 4} epochs.")
    report.show()
    _perceptron_movie(X, y, mine, "Perceptron on the pull requests: what your code did")


def _perceptron_movie(X, y, hist, title):
    xr = yr = [-1.2, 1.2]
    step = max(1, len(hist) // 150)
    picks = list(range(0, len(hist), step))
    if picks[-1] != len(hist) - 1:
        picks.append(len(hist) - 1)
    fields, infos, wrong = [], [], []
    for i in picks:
        w, b = hist[i]
        fields.append(_field_of(lambda G: (G @ w + b > 0).astype(float), xr, yr))
        bad = int(sum((np.dot(w, x) + b > 0) != t for x, t in zip(X, y)))
        wrong.append(bad)
        where = "start" if i == 0 else f"epoch {(i - 1) // len(X) + 1}, example {(i - 1) % len(X) + 1}"
        infos.append(f"{where} · w = [{w[0]:.2f}, {w[1]:.2f}], b = {b:.2f} · <b>{bad}</b> of {len(X)} on the wrong side")
    _player({"view": "field", "title": title, "res": 40, "fields": fields, "xr": xr, "yr": yr, "contour": True,
             "points": [[float(a), float(c), int(t)] for (a, c), t in zip(X, y)], "infos": infos,
             "chart": {"series": [{"name": "wrong side", "values": wrong, "colour": "#c0392b"}], "xlabel": "step", "low": 0},
             "legend": "x: test coverage → · y: size of the change ↑ · orange = accepted, blue = rejected · the line: w · x + b = 0"})


# ------------------------------------------------------------------ Part 2: a multilayer perceptron with backpropagation
def _example_params(hidden=5, seed=7):
    rng = np.random.default_rng(seed)
    return {"W1": rng.normal(0, 1, (2, hidden)), "b1": rng.normal(0, .5, hidden),
            "W2": rng.normal(0, 1, (hidden, 1)), "b2": rng.normal(0, .5, 1)}


@_quiet
def check_forward(forward):
    report = _Report("Forward pass")
    params = _example_params()
    X, _ = xor_data(6, seed=4)
    ok, got = _run(report, lambda: forward(params, X))
    if not ok:
        return report.show()
    want, cache = _REF["forward"](params, X)
    if not (isinstance(got, tuple) and len(got) == 2 and isinstance(got[1], dict)):
        report.fail("Return two things: the output A2 and a dict cache, for example <code>return A2, {\"A1\": A1, \"A2\": A2}</code>.")
        return report.show()
    out, c = got
    out = np.asarray(out)
    if out.shape != want.shape:
        report.fail(f"The output has the shape {out.shape}, but it must be {want.shape}: one probability per example. Use X @ W1 (not W1 @ X).")
    elif not np.allclose(out, want, atol=1e-6):
        hint = ("Your outputs are not between 0 and 1: use sigmoid at the end." if out.min() < 0 or out.max() > 1 else
                "Use tanh in the hidden layer and sigmoid at the output, and add b1 and b2.")
        report.fail(f"For the first example the output is {float(out[0, 0]):.4f}, but it should be {want[0, 0]:.4f}. {hint}")
    elif "A1" not in c or not np.allclose(c["A1"], cache["A1"]):
        report.fail("The cache must contain A1 = tanh(X @ W1 + b1): backward needs it.")
    else:
        report.ok(f"6 examples, 5 hidden units: the outputs and A1 are right, for example {float(out[0, 0]):.4f}.")
    report.show()


@_quiet
def check_backward(backward):
    """Compares your gradients with numerical gradients: (L(p + h) − L(p − h)) / 2h for every single number."""
    report = _Report("Backpropagation")
    params = _example_params()
    X, y = xor_data(8, seed=5)
    _, cache = _REF["forward"](params, X)
    ok, grads = _run(report, lambda: backward(params, X, y, {k: v.copy() for k, v in cache.items()}))
    if not ok:
        return report.show()
    if not isinstance(grads, dict):
        report.fail("Return a dict with the gradients: <code>{\"W1\": dW1, \"b1\": db1, \"W2\": dW2, \"b2\": db2}</code>.")
        return report.show()

    def loss(p):
        return bce_loss(_REF["forward"](p, X)[0], y)
    h = 1e-5
    for name in ["W2", "b2", "W1", "b1"]:
        num = np.zeros_like(params[name])
        for idx in np.ndindex(params[name].shape):
            p1 = {k: v.copy() for k, v in params.items()}
            p2 = {k: v.copy() for k, v in params.items()}
            p1[name][idx] += h
            p2[name][idx] -= h
            num[idx] = (loss(p1) - loss(p2)) / (2 * h)
        mine = np.asarray(grads.get(name, np.nan), float)
        if mine.shape != num.shape:
            report.fail(f"d{name} has the shape {mine.shape}, but {name} has the shape {num.shape}. The gradient has the shape of its parameter."
                        + (" For b, sum over the examples: <code>.sum(axis=0)</code>." if name.startswith("b") else " Check the transposes: dW2 = A1.T @ dZ2."))
            return report.show()
        err = np.max(np.abs(mine - num)) / (np.max(np.abs(num)) + 1e-12)
        if err > 1e-4:
            ratio = np.sum(mine * num) / (np.sum(num * num) + 1e-12)
            if abs(ratio - X.shape[0]) < 0.05 * X.shape[0]:
                why = f"Yours is {X.shape[0]} times too large: the loss is a mean, so divide dZ2 by n."
            elif abs(ratio + 1) < 0.05:
                why = "Yours has the wrong sign: dZ2 = A2 − y."
            elif name in ("W1", "b1"):
                why = "The output layer is right, so look at the hidden layer: dZ1 = (dZ2 @ W2.T) * (1 − A1²)."
            else:
                why = "dZ2 = (A2 − y) / n, dW2 = A1.T @ dZ2, db2 = dZ2.sum(axis=0)."
            report.fail(f"d{name} differs from the numerical gradient (relative error {err:.2g}). {why}")
            return report.show()
        report.ok(f"d{name} agrees with the numerical gradient (relative error {err:.1e}).")
    report.show()


@_quiet
def check_train_mlp(train_mlp):
    """Trains your network on the XOR clouds and animates the decision boundary while it learns."""
    report = _Report("Training the network")
    X, y = xor_data()
    snaps = []
    original = _with_spy(train_mlp, "backward", snaps, copy=lambda a: ({k: np.array(v, float) for k, v in a[0].items()},))
    if original is None:
        report.missing("Write and run <code>backward</code> first: train_mlp calls it.")
        return report.show()
    try:
        ok, got = _run(report, lambda: train_mlp(X, y, hidden=8, epochs=2000, lr=0.5), guard=False)
    finally:
        _restore(train_mlp, "backward", original)
    if not ok:
        return report.show()
    try:
        params, losses = got
        losses = [float(l) for l in losses]
    except Exception:
        report.fail("Return two things: the parameters and the list of losses, <code>return params, losses</code>.")
        return report.show()
    if len(losses) != 2000:
        report.fail(f"The list has {len(losses)} losses, but there were 2000 epochs: append the loss once per epoch.")
        return report.show()
    if not snaps:
        report.fail("Your train_mlp never called <code>backward</code>.")
        return report.show()
    acc = float(np.mean((_REF["forward"](params, X)[0] > 0.5) == y))
    if losses[-1] > losses[0] * 0.5:
        report.fail(f"The loss went only from {losses[0]:.3f} to {losses[-1]:.3f}. Subtract lr · gradient from every parameter: "
                    "<code>params[name] = params[name] - lr * grads[name]</code>.")
    elif acc < 0.9:
        report.fail(f"Only {acc:.0%} of the points are right after training.")
    else:
        report.ok(f"Loss from {losses[0]:.3f} down to {losses[-1]:.3f}. {acc:.0%} of the 160 points are on the right side.")
        report.info("The perceptron could not learn XOR. The hidden layer bends the boundary.")
    report.show()
    xr = yr = [-2.4, 2.4]
    picks = sorted(set(list(range(0, min(200, len(snaps)), 5)) + list(range(200, len(snaps), 40)) + [len(snaps) - 1]))
    fields, infos, cursor = [], [], []
    for i in picks:
        p = snaps[i][0][0]
        fields.append(_field_of(lambda G: _REF["forward"](p, G)[0].ravel(), xr, yr))
        infos.append(f"Epoch {i + 1} · loss {losses[min(i, len(losses) - 1)]:.3f}")
        cursor.append(i)
    _player({"view": "field", "title": "Your network learning XOR: the colour is the output probability", "res": 40, "fields": fields,
             "xr": xr, "yr": yr, "contour": True, "points": [[float(a), float(b), int(c)] for (a, b), c in zip(X, y.ravel())],
             "infos": infos, "chart": {"series": [{"name": "loss", "values": [round(l, 4) for l in losses[::10]], "colour": "#1f63ad"}],
                                       "xlabel": "epoch (× 10)", "low": 0, "cursor": [c // 10 for c in cursor]},
             "legend": "orange = class 1, blue = class 0 · the line is where the output is 0.5"})


# ------------------------------------------------------------------ Part 3: gradient descent and Adam
_ROT = np.array([[np.cos(0.61), -np.sin(0.61)], [np.sin(0.61), np.cos(0.61)]])
_A = _ROT @ np.diag([10.0, 0.25]) @ _ROT.T           # a long, narrow, tilted valley: 40 times steeper across than along
_START = np.array([-2.6, 2.4])


def valley_loss(w):
    return float(0.5 * w @ _A @ w)


def valley_grad(w):
    return _A @ w


@_quiet
def check_gd_step(gd_step):
    report = _Report("Gradient descent step")
    ok, got = _run(report, lambda: gd_step(np.array([1.0, 2.0]), np.array([0.5, -1.0]), 0.1))
    if not ok:
        return report.show()
    if not np.allclose(got, [0.95, 2.1]):
        report.fail(f"gd_step([1, 2], grad=[0.5, −1], lr=0.1) should be [0.95, 2.1], you returned {_esc(got)}. Go <b>against</b> the gradient: w − lr · grad.")
    else:
        report.ok("gd_step([1, 2], grad=[0.5, −1], lr=0.1) = [0.95, 2.1]")
    report.show()


@_quiet
def check_adam_step(adam_step):
    report = _Report("Adam step")
    w, state = _START.copy(), {"m": np.zeros(2), "v": np.zeros(2), "t": 0}
    rw, rstate = _START.copy(), {"m": np.zeros(2), "v": np.zeros(2), "t": 0}
    for i in range(30):
        g = valley_grad(w)
        ok, w_new = _run(report, lambda: adam_step(w, g, state, 0.3), guard=False)
        if not ok:
            return report.show()
        rw = _REF["adam_step"](rw, valley_grad(rw), rstate, 0.3)
        w = np.asarray(w_new, float)
        if not np.allclose(w, rw, atol=1e-8):
            if state.get("t", 0) == 0:
                why = "state['t'] is still 0: add 1 to it at the start of every step."
            elif i == 0 and np.allclose(np.abs(w - _START), 0.03 * np.abs(np.sign(g)), atol=1e-3):
                why = "Your first step has the size 0.03, not 0.3: did you forget the bias correction m / (1 − β1<sup>t</sup>) and v / (1 − β2<sup>t</sup>)?"
            else:
                why = "m = β1·m + (1 − β1)·g, v = β2·v + (1 − β2)·g², the bias correction, then w − lr · m̂ / (√v̂ + ε). Store m, v, t in state."
            report.fail(f"Step {i + 1}: you have w = {np.round(w, 5)}, but it should be {np.round(rw, 5)}. {why}")
            return report.show()
    report.ok(f"30 steps on the valley are right. Start {_START}, after 30 steps {np.round(w, 3)}.")
    report.show()


@_quiet
def race_optimizers(gd_step, adam_step, steps=60, lr_gd=0.18, lr_adam=0.3):
    """Both optimizers start at the same point of the valley. Watch their paths."""
    xr, yr = [-3.2, 3.2], [-3.2, 3.2]
    grid = _grid(xr, yr, 50)
    values = 0.5 * np.einsum("ij,jk,ik->i", grid, _A, grid)
    top = np.log1p(values).max()
    field = [int(100 * np.log1p(v) / top) for v in values]
    paths, losses = {}, {}
    for name, fn in [("gd", lambda w, g, s: gd_step(w, g, lr_gd)), ("adam", lambda w, g, s: adam_step(w, g, s, lr_adam))]:
        report = _Report(name)
        w, state, path = _START.copy(), {"m": np.zeros(2), "v": np.zeros(2), "t": 0}, [_START.copy()]
        for _ in range(steps):
            ok, w = _run(report, lambda: np.asarray(fn(w, valley_grad(w), state), float), guard=False)
            if not ok:
                return report.show()
            path.append(w)
        paths[name], losses[name] = path, [valley_loss(p) for p in path]
    infos = [f"Step {k} · gradient descent: loss {losses['gd'][k]:.3f} · Adam: loss {losses['adam'][k]:.3f}" for k in range(steps + 1)]
    _player({"view": "field", "title": "Gradient descent (red) and Adam (blue) in a narrow valley", "res": 50, "field": field, "cmap": "height",
             "xr": xr, "yr": yr, "mark": [0, 0], "infos": infos,
             "trails": [{"pts": [[float(a), float(b)] for a, b in paths["gd"]], "colour": "#c0392b"},
                        {"pts": [[float(a), float(b)] for a, b in paths["adam"]], "colour": "#1f63ad"}],
             "chart": {"series": [{"name": "GD", "values": [round(np.log10(l + 1e-6), 3) for l in losses["gd"]], "colour": "#c0392b"},
                                  {"name": "Adam", "values": [round(np.log10(l + 1e-6), 3) for l in losses["adam"]], "colour": "#1f63ad"}],
                       "xlabel": "step (y: log10 of the loss)"},
             "legend": "Dark = high loss, light = low · ★ the minimum", "speed": "slow"})

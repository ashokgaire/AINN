# ------------------------------------------------------------------ recurrent networks: memory over time, server load forecasting
import torch
from torch import nn


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def server_load(hours=24 * 60, seed=0):
    """CPU load of a web server in percent, one value per hour for 60 days: a daily rhythm, quiet weekends, noise."""
    rng = np.random.default_rng(seed)
    t = np.arange(hours)
    day = np.sin(2 * np.pi * (t % 24 - 8) / 24).clip(-0.4, None)
    week = np.where((t // 24) % 7 >= 5, 0.5, 1.0)
    load = 30 + 40 * week * day + 5 * np.sin(2 * np.pi * t / (24 * 30))
    noise = np.zeros(hours)
    for k in range(1, hours):
        noise[k] = 0.6 * noise[k - 1] + rng.normal(0, 4)
    return load + noise


def show_load(days=14):
    s = server_load()[:24 * days]
    _show_html(f"<style>{_PLAYER_CSS}</style><div class='c3p'><div class='c3p-frame'><b>Server load, the first {days} days</b> (hour by hour, in % CPU)<br>"
               f"{_svg_lines([('load', list(s), '#1f63ad')], width=760, height=220, xlabel='hour')}</div></div>", f"{len(server_load())} hours of load")


_REF_SOURCE = "REF_SOURCE"
_REF = {}
exec(_REF_SOURCE, _REF)


def _weights(n, d, seed):
    rng = np.random.default_rng(seed)
    return rng.normal(0, 0.8, (n, d)), rng.normal(0, 0.6, (n, n)), rng.normal(0, 0.3, n)


# ------------------------------------------------------------------ Part 1: the simple RNN
@_quiet
def check_rnn_step(rnn_step):
    report = _Report("One RNN step")
    for seed, (n, d) in enumerate([(3, 2), (4, 1), (2, 3)]):
        Wx, Wh, b = _weights(n, d, seed)
        rng = np.random.default_rng(10 + seed)
        x, h = rng.normal(0, 1, d), rng.normal(0, 0.5, n)
        ok, got = _run(report, lambda: rnn_step(x, h, Wx, Wh, b))
        if not ok:
            return report.show()
        want = _REF["rnn_step"](x, h, Wx, Wh, b)
        got = np.asarray(got, float)
        if got.shape != want.shape:
            report.fail(f"With {n} hidden units the new h has {n} numbers, but yours has the shape {got.shape}. Use <code>Wx @ x</code> and <code>Wh @ h</code> (matrix times vector).")
            return report.show()
        if not np.allclose(got, want):
            z = Wx @ x + Wh @ h + b
            why = ("You forgot the tanh: the hidden state must stay between −1 and 1." if np.allclose(got, z) else
                   "That is the sigmoid; the simple RNN uses tanh." if np.allclose(got, _REF["sigmoid"](z)) else
                   "The old state h is missing: <code>Wh @ h</code> is how the RNN remembers." if np.allclose(got, np.tanh(Wx @ x + b)) else
                   "The bias b is missing." if np.allclose(got, np.tanh(Wx @ x + Wh @ h)) else
                   "new h = tanh(Wx @ x + Wh @ h + b).")
            report.fail(f"With {n} hidden units the first number of the new h should be {want[0]:.4f}, you have {got[0]:.4f}. {why}")
            return report.show()
    report.ok("Right for three sizes of x and h.")
    report.show()


@_quiet
def check_rnn_forward(rnn_forward):
    """Tests your loop over time and animates the hidden state while the RNN reads a sequence."""
    report = _Report("The RNN over a sequence")
    Wx, Wh, _ = _weights(4, 1, 7)
    Wx = Wx * 2
    Q, _ = np.linalg.qr(Wh)
    Wh = Q @ np.diag([0.5, 0.6, 0.7, 0.8]) @ Q.T             # the memory fades: every step keeps 50-80 % of it
    b = np.zeros(4)
    xs = [np.array([v]) for v in [0, 1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 0]]
    h0 = np.zeros(4)
    ok, got = _run(report, lambda: rnn_forward(xs, h0, Wx, Wh, b))
    if not ok:
        return report.show()
    want = _REF["rnn_forward"](xs, h0, Wx, Wh, b)
    if isinstance(got, np.ndarray) and got.ndim == 1:
        report.fail("You returned one vector. Return the list of all hidden states h1 … hT: append h after every step.")
        return report.show()
    got = [np.asarray(g, float) for g in got]
    if len(got) != len(want):
        why = " The start state h0 is not part of the list." if len(got) == len(want) + 1 else ""
        report.fail(f"The sequence has {len(xs)} steps, so there are {len(want)} hidden states, but your list has {len(got)}.{why}")
        return report.show()
    for t, (g, w) in enumerate(zip(got, want)):
        if not np.allclose(g, w):
            fresh = _REF["rnn_step"](xs[t], h0, Wx, Wh, b)
            why = (" Every step started again from h0: the state must be carried, <code>h = rnn_step(x, h, ...)</code>." if np.allclose(g, fresh) else
                   " Did you append the same array object every time? Append the new h of each step.")
            report.fail(f"h{t + 1} should start with {w[0]:.4f}, yours with {g[0]:.4f}.{why}")
            return report.show()
    report.ok(f"All {len(want)} hidden states are right. The same three weight matrices were used at every step.")
    report.show()
    H = np.array(got).T
    frames = []
    for t in range(len(xs) + 1):
        shown = np.full(H.shape, np.nan)
        shown[:, :t] = H[:, :t]
        xrow = np.full((1, len(xs)), np.nan)
        xrow[0, :t] = [x[0] for x in xs[:t]]
        info = ("Press <b>Play</b>. The input is 0, except a +1 at step 2 and a −1 at step 7." if t == 0 else
                f"Step {t}: h{t} = tanh(Wx · x{t} + Wh · h{t - 1} + b), x{t} = {xs[t - 1][0]:g}")
        frames.append({"html": f"<div><b>input x</b><br>{_cells(xrow, -1, 1, fmt='{:.0f}', size=30, colour=(33, 55, 78))}"
                               f"<br><br><b>your hidden states</b> (one column per step, 4 units)<br>"
                               f"{_cells(shown * 100, -100, 100, mark={(r, t - 1) for r in range(4)} if t else (), size=30, colour=(214, 120, 40))}"
                               f"<div style='font:12px system-ui;color:#5b6b7b'>values × 100</div></div>", "info": info})
    _player({"view": "frames", "title": "Your RNN reads 12 steps", "frames": frames, "speed": "slow"})


# ------------------------------------------------------------------ Part 2: the LSTM cell
@_quiet
def check_lstm_step(lstm_step):
    report = _Report("One LSTM step")
    for seed, (n, d) in enumerate([(3, 2), (2, 1), (4, 3)]):
        rng = np.random.default_rng(20 + seed)
        W, U, b = rng.normal(0, 0.8, (4 * n, d)), rng.normal(0, 0.6, (4 * n, n)), rng.normal(0, 0.5, 4 * n)
        x, h, c = rng.normal(0, 1, d), rng.normal(0, 0.5, n), rng.normal(0, 1, n)
        ok, got = _run(report, lambda: lstm_step(x, h, c, W, U, b))
        if not ok:
            return report.show()
        if not isinstance(got, tuple) or len(got) != 2:
            report.fail("Return two things: <code>return h, c</code>.")
            return report.show()
        gh, gc = (np.asarray(v, float) for v in got)
        wh, wc = _REF["lstm_step"](x, h, c, W, U, b)
        if gh.shape != wh.shape or gc.shape != wc.shape:
            report.fail(f"With {n} hidden units, h and c have {n} numbers each, but yours have the shapes {gh.shape} and {gc.shape}. Cut z into four parts of {n}: <code>z[:n]</code>, <code>z[n:2*n]</code>, …")
            return report.show()
        if np.allclose(gh, wc) and np.allclose(gc, wh):
            report.fail("h and c are the wrong way round: <code>return h, c</code>.")
            return report.show()
        if not np.allclose(gc, wc):
            z = W @ x + U @ h + b
            f, i, g = _REF["sigmoid"](z[:n]), _REF["sigmoid"](z[n:2 * n]), np.tanh(z[3 * n:])
            why = ("The input gate is missing: write only i · g into the memory." if np.allclose(gc, f * c + g) else
                   "The forget gate is missing: keep only f · c of the old memory." if np.allclose(gc, c + i * g) else
                   "Check the order of the four parts: forget, input, output, candidate; sigmoid for the gates, tanh for the candidate.")
            report.fail(f"With {n} units the new c should start with {wc[0]:.4f}, yours with {gc[0]:.4f}. c = f · c + i · g. {why}")
            return report.show()
        if not np.allclose(gh, wh):
            o = _REF["sigmoid"]((W @ x + U @ h + b)[2 * n:3 * n])
            why = "You forgot the tanh: h = o · tanh(c)." if np.allclose(gh, o * wc) else "h = o · tanh(c) with the NEW c."
            report.fail(f"c is right, but h should start with {wh[0]:.4f}, yours with {gh[0]:.4f}. {why}")
            return report.show()
    report.ok("h and c are right for three sizes.")
    report.show()


@_quiet
def memory_race(rnn_step, lstm_step, steps=40):
    """A signal at step 1, then only zeros. Who still remembers it 40 steps later?"""
    report = _Report("Memory race")
    xs = [np.array([1.0])] + [np.array([0.0])] * (steps - 1)
    Wx, Wh, b = np.array([[1.5]]), np.array([[0.9]]), np.zeros(1)
    W, U, bl = np.array([[0.0], [10.0], [0.0], [2.0]]), np.zeros((4, 1)), np.array([8.0, -5.0, 5.0, 0.0])
    h_r, h_l, c_l = np.zeros(1), np.zeros(1), np.zeros(1)
    rnn, cell = [0.0], [0.0]
    for x in xs:
        ok, h_r = _run(report, lambda: rnn_step(x, h_r, Wx, Wh, b))
        if not ok:
            return report.show()
        ok, out = _run(report, lambda: lstm_step(x, h_l, c_l, W, U, bl))
        if not ok:
            return report.show()
        h_l, c_l = out
        rnn.append(round(float(np.asarray(h_r)[0]), 4))
        cell.append(round(float(np.asarray(c_l)[0]), 4))
    report.ok(f"After {steps} steps the RNN state is {rnn[-1]:.3f}; the LSTM memory c is {cell[-1]:.3f}.")
    report.show()
    _player({"view": "chart", "title": "Memory race: one +1 at step 1, then only zeros",
             "series": [{"name": "RNN h", "values": rnn, "colour": "#c0392b"}, {"name": "LSTM c", "values": cell, "colour": "#1d8a5b"}],
             "xlabel": "step", "low": 0, "high": 1,
             "infos": [f"Step {k}: RNN h = {rnn[k]:.3f} · LSTM c = {cell[k]:.3f}" for k in range(steps + 1)]})


# ------------------------------------------------------------------ Part 3: forecasting the load
WIDTH = 48


@_quiet
def check_windows(make_windows):
    report = _Report("Windows")
    series = np.arange(10.0)
    ok, got = _run(report, lambda: make_windows(series, 3))
    if not ok:
        return report.show()
    if not isinstance(got, tuple) or len(got) != 2:
        report.fail("Return two arrays: <code>return X, y</code>.")
        return report.show()
    X, y = np.asarray(got[0], float), np.asarray(got[1], float)
    if X.shape != (7, 3) or y.shape != (7,):
        why = (" The last window 7, 8, 9 has no next value: there are len(series) − width windows." if len(X) == 8 else "")
        report.fail(f"The series 0 … 9 with width 3 gives 7 windows: X has the shape (7, 3) and y (7,). Yours: {X.shape} and {y.shape}.{why}")
        return report.show()
    if not np.allclose(X[0], [0, 1, 2]) or not np.allclose(X[-1], [6, 7, 8]):
        report.fail(f"The first window should be [0, 1, 2] and the last [6, 7, 8]; yours are {X[0].tolist()} and {X[-1].tolist()}.")
        return report.show()
    if not np.allclose(y, np.arange(3, 10)):
        why = " That is the last value inside the window; the target is the value right after it." if np.allclose(y, np.arange(2, 9)) else ""
        report.fail(f"After [0, 1, 2] comes 3: y should be 3, 4, …, 9. Yours: {y.tolist()}.{why}")
        return report.show()
    report.ok(f"0 … 9 with width 3: 7 windows, [0, 1, 2] → 3, …, [6, 7, 8] → 9. The load series gives {len(server_load()) - WIDTH} windows of {WIDTH} hours.")
    report.show()


@_quiet
def check_forecaster(Forecaster):
    report = _Report("The forecaster")
    torch.manual_seed(0)
    ok, model = _run(report, lambda: Forecaster(), guard=False)
    if not ok:
        return report.show()
    x = torch.randn(5, WIDTH, 1)
    try:
        with torch.no_grad():
            out = model(x)
            x2 = x.clone()
            x2[0] += 1
            out2 = model(x2)
    except RuntimeError as e:
        report.fail(f"The forward pass fails: <code>{_esc(str(e).splitlines()[0][:160])}</code>. The input is (batch, {WIDTH}, 1): one feature per hour, so <code>input_size=1</code>.")
        return report.show()
    if tuple(out.shape) != (5, 1):
        report.fail(f"For 5 windows the output must be 5 × 1 (one forecast each), but it is {tuple(out.shape)}. Take the last step, <code>out[:, -1]</code>, then the Linear layer.")
        return report.show()
    if not torch.allclose(out[1:], out2[1:]):
        report.fail("Changing window 0 changed the forecast of window 1: the windows got mixed. nn.LSTM expects (time, batch, …) "
                    "unless you write <code>batch_first=True</code>.")
        return report.show()
    n = sum(p.numel() for p in model.parameters())
    report.ok(f"5 windows of {WIDTH} hours → 5 forecasts. The windows do not mix. {n:,} parameters"
              + (" (LSTM 4 · 32 · (1 + 32 + 2) = 4,480, Linear 33)." if n == 4513 else "."))
    report.show()


@_quiet
def check_forecast(Forecaster, make_windows, train_model, epochs=15):
    """Trains your forecaster on 46 days and lets it predict the hours of the last 12 days."""
    report = _Report("Forecasting the load")
    load = server_load()
    mean, std = load[:1150].mean(), load[:1150].std()
    z = (load - mean) / std
    ok, got = _run(report, lambda: make_windows(z, WIDTH))
    if not ok:
        return report.show()
    X = torch.tensor(np.asarray(got[0]), dtype=torch.float32).unsqueeze(-1)
    y = torch.tensor(np.asarray(got[1]), dtype=torch.float32).unsqueeze(-1)
    cut, show = 1100, 120
    torch.manual_seed(0)
    ok, model = _run(report, lambda: Forecaster(), guard=False)
    if not ok:
        return report.show()
    preds = []

    def evaluate():
        was = model.training
        model.eval()
        with torch.no_grad():
            preds.append(model(X[cut:]).squeeze(-1).numpy() * std + mean)
        model.train(was)
    loader = _Loader(X[:cut], y[:cut], batch=64, seed=0, on_epoch=evaluate)
    ok, losses = _run(report, lambda: train_model(model, loader, epochs=epochs, lr=0.01), guard=False)
    if not ok:
        return report.show()
    evaluate()
    if not isinstance(losses, list) or len(losses) != epochs:
        report.fail(f"Return a list with the mean loss of every epoch: {epochs} numbers.")
        return report.show()
    truth = y[cut:].squeeze(-1).numpy() * std + mean
    last = X[cut:, -1, 0].numpy() * std + mean
    mae = lambda p: float(np.abs(p - truth).mean())
    model_err, last_err, day_err = mae(preds[-1]), mae(last), mae(X[cut:, -24, 0].numpy() * std + mean)
    if model_err >= last_err:
        report.fail(f"Your forecaster is off by {model_err:.1f} % on average, but simply repeating the last hour is off by only {last_err:.1f} %. "
                    "The loss went from {:.3f} to {:.3f}. Check the four lines of the training loop, and the loss: <code>nn.MSELoss()</code>.".format(losses[0], losses[-1]))
    else:
        report.ok(f"On the {len(truth)} hours of the last 12 days your forecaster is off by <b>{model_err:.1f} %</b> CPU on average. "
                  f"Repeating the last hour: {last_err:.1f} %. Repeating yesterday: {day_err:.1f} %.")
    report.show()
    frames = []
    for k, p in enumerate(preds):
        svg = _svg_lines([("real load", list(truth[:show]), "#1f63ad"), ("your forecast", list(p[:show]), "#d6782a")],
                         width=720, height=240, low=min(truth[:show].min(), 0) - 5, high=truth[:show].max() + 10, xlabel="hour of the test days")
        frames.append({"html": svg, "info": (f"Epoch {k}: off by {mae(p):.1f} % on average" + (f", training loss {losses[k - 1]:.3f}" if k else " (random weights)"))})
    _player({"view": "frames", "title": "Your forecaster after every epoch: the first 5 test days", "frames": frames, "speed": "slow"})

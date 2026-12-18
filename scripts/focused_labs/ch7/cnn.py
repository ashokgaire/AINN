# ------------------------------------------------------------------ convolutional networks: handwritten digits, 8 x 8 pixels
import torch
from torch import nn

_DIGITS = None


def digits():
    """1797 handwritten digits of 8 x 8 pixels (values 0 .. 1), and their labels 0 .. 9."""
    global _DIGITS
    if _DIGITS is None:
        from sklearn.datasets import load_digits
        d = load_digits()
        _DIGITS = (d.images / 16.0, d.target)
    return _DIGITS


KERNELS = {"vertical edge": np.array([[1, 0, -1], [1, 0, -1], [1, 0, -1]], float),
           "horizontal edge": np.array([[1, 1, 1], [0, 0, 0], [-1, -1, -1]], float),
           "blur": np.full((3, 3), 1 / 9),
           "diagonal": np.array([[2, 1, 0], [1, 0, -1], [0, -1, -2]], float)}


def show_digit(i=7):
    images, labels = digits()
    _show_html(f"<style>{_PLAYER_CSS}</style><div class='c3p'><div class='c3p-frame'><b>Digit {labels[i]}</b> (image {i}), pixel values × 10:<br>"
               f"{_cells(images[i] * 10, 0, 10, colour=(33, 55, 78))}</div></div>", str(images[i]))


_REF_SOURCE = "REF_SOURCE"
_REF = {}
exec(_REF_SOURCE, _REF)


# ------------------------------------------------------------------ Part 1: convolution
@_quiet
def check_conv2d(conv2d):
    """Tests your convolution and animates the kernel sliding over a digit."""
    report = _Report("Convolution")
    rng = np.random.default_rng(0)
    for shape, kshape in [((5, 5), (3, 3)), ((6, 4), (2, 3)), ((4, 4), (1, 1))]:
        image, kernel = rng.integers(-3, 4, shape).astype(float), rng.integers(-2, 3, kshape).astype(float)
        ok, got = _run(report, lambda: conv2d(image, kernel))
        if not ok:
            return report.show()
        want = _REF["conv2d"](image, kernel)
        got = np.asarray(got, float)
        if got.shape != want.shape:
            report.fail(f"A {shape[0]} × {shape[1]} image and a {kshape[0]} × {kshape[1]} kernel give an output of {want.shape[0]} × {want.shape[1]} "
                        f"(H − kh + 1, W − kw + 1), but yours is {got.shape[0]} × {got.shape[1]}.")
            return report.show()
        if not np.allclose(got, want):
            flipped = _REF["conv2d"](image, kernel[::-1, ::-1])
            why = ("You flipped the kernel. That is the convolution of mathematics; CNNs use the kernel as it is (cross-correlation)."
                   if np.allclose(got, flipped) else
                   "out[r, c] = sum of image[r:r+kh, c:c+kw] * kernel: the window starts at row r and column c.")
            report.fail(f"Image {shape[0]} × {shape[1]}, kernel {kshape[0]} × {kshape[1]}: out[0, 0] should be {want[0, 0]:g}, you have {got[0, 0]:g}. {why}")
            return report.show()
    report.ok("Three images, also a kernel that is not square and a 1 × 1 kernel.")
    report.show()
    images, _ = digits()
    img, k = images[7] * 10, KERNELS["vertical edge"]
    ok, out = _run(_Report(""), lambda: np.asarray(conv2d(img, k), float))
    want = _REF["conv2d"](img, k)
    frames = []
    for step in range(want.size + 1):
        shown = np.full(want.shape, np.nan)
        wrong = set()
        for j in range(step):
            r, c = divmod(j, want.shape[1])
            shown[r, c] = out[r, c]
            if abs(out[r, c] - want[r, c]) > 1e-6:
                wrong.add((r, c))
        if step:
            r, c = divmod(step - 1, want.shape[1])
            window = {(r + i, c + j) for i in range(3) for j in range(3)}
            terms = " + ".join(f"{img[r + i, c + j]:.0f}·" + (f"{k[i, j]:.0f}" if k[i, j] > 0 else f"({k[i, j]:.0f})".replace("-", "−")) for i in range(3) for j in range(3) if k[i, j])
            info = f"out[{r}, {c}] = {terms} = <b>{out[r, c]:.0f}</b>"
        else:
            window, info = set(), "Press <b>Play</b>: the kernel slides over the digit, row by row."
        html = (f"<div style='display:flex;gap:24px;flex-wrap:wrap;align-items:flex-start'><div><b>image</b><br>{_cells(img, 0, 10, mark=window, colour=(33, 55, 78))}</div>"
                f"<div><b>kernel</b><br>{_cells(k, -1, 1)}</div><div><b>your output</b><br>{_cells(shown, -25, 25, mark={divmod(step - 1, want.shape[1])} if step else (), wrong=wrong, colour=(214, 120, 40))}</div></div>")
        frames.append({"html": html, "info": info})
    _player({"view": "frames", "title": "Your conv2d: the vertical-edge kernel on the digit 7", "frames": frames, "speed": "normal"})


@_quiet
def show_feature_maps(conv2d):
    """Your conv2d with four kernels on the same digit: four feature maps."""
    images, _ = digits()
    img = images[7] * 10
    blocks = []
    for name, k in KERNELS.items():
        report = _Report(name)
        ok, out = _run(report, lambda: np.asarray(conv2d(img, k), float))
        if not ok:
            return report.show()
        top = max(1.0, np.abs(out).max())
        blocks.append(f"<div style='margin:0 14px 10px 0'><b>{name}</b><br>{_cells(out, -top, top, size=24, colour=(214, 120, 40))}</div>")
    _show_html(f"<style>{_PLAYER_CSS}</style><div class='c3p'><div class='c3p-frame' style='display:flex;flex-wrap:wrap'>"
               f"<div style='margin:0 14px 10px 0'><b>digit</b><br>{_cells(img, 0, 10, size=24, colour=(33, 55, 78))}</div>{''.join(blocks)}</div></div>", "feature maps")


# ------------------------------------------------------------------ Part 2: ReLU and max pooling
@_quiet
def check_pooling(relu, max_pool):
    report = _Report("ReLU and max pooling")
    x = np.array([[-2.0, 3.0], [0.5, -0.1]])
    ok, got = _run(report, lambda: relu(x))
    if not ok:
        return report.show()
    if not np.allclose(got, [[0, 3], [0.5, 0]]):
        report.fail(f"relu({x.tolist()}) should be [[0, 3], [0.5, 0]], you have {np.asarray(got).tolist()}. ReLU keeps positive values and makes negative ones 0: <code>np.maximum(0, x)</code>.")
        return report.show()
    report.ok("relu keeps positive values and makes negative ones 0.")
    rng = np.random.default_rng(1)
    for shape, size in [((4, 4), 2), ((6, 6), 3), ((5, 5), 2)]:
        f = rng.integers(0, 10, shape).astype(float)
        ok, got = _run(report, lambda: max_pool(f, size))
        if not ok:
            return report.show()
        want = _REF["max_pool"](f, size)
        got = np.asarray(got, float)
        if got.shape != want.shape:
            report.fail(f"A {shape[0]} × {shape[1]} map with size {size} gives {want.shape[0]} × {want.shape[1]} (blocks do not overlap; a leftover row is dropped), but yours is {got.shape[0]} × {got.shape[1]}.")
            return report.show()
        if not np.allclose(got, want):
            avg = np.array([[f[r * size:(r + 1) * size, c * size:(c + 1) * size].mean() for c in range(want.shape[1])] for r in range(want.shape[0])])
            report.fail(f"max_pool of a {shape[0]} × {shape[1]} map: the first block should give {want[0, 0]:g}, you have {got[0, 0]:g}. " +
                        ("That is the average; max pooling takes the largest value." if np.allclose(got, avg) else "Take <code>.max()</code> of fmap[r*size:(r+1)*size, c*size:(c+1)*size]."))
            return report.show()
    report.ok("max_pool is right, also with size 3 and with a 5 × 5 map.")
    report.show()
    images, _ = digits()
    fmap = _REF["relu"](_REF["conv2d"](images[7] * 10, KERNELS["vertical edge"]))
    ok, out = _run(_Report(""), lambda: np.asarray(max_pool(fmap, 2), float))
    frames = []
    for step in range(out.size + 1):
        shown = np.full(out.shape, np.nan)
        for j in range(step):
            shown[divmod(j, out.shape[1])] = out[divmod(j, out.shape[1])]
        if step:
            r, c = divmod(step - 1, out.shape[1])
            block = {(2 * r + i, 2 * c + j) for i in range(2) for j in range(2)}
            info = f"Block rows {2 * r}–{2 * r + 1}, columns {2 * c}–{2 * c + 1}: the largest value is <b>{out[r, c]:.0f}</b>"
        else:
            block, info = set(), "The ReLU of the vertical-edge map: 6 × 6. Pooling keeps the largest value of each 2 × 2 block."
        frames.append({"html": f"<div style='display:flex;gap:24px'><div><b>feature map after ReLU</b><br>{_cells(fmap, 0, 25, mark=block, colour=(214, 120, 40))}</div>"
                               f"<div><b>your max_pool</b><br>{_cells(shown, 0, 25, colour=(214, 120, 40))}</div></div>", "info": info})
    _player({"view": "frames", "title": "Your max_pool: 6 × 6 → 3 × 3", "frames": frames, "speed": "slow"})


# ------------------------------------------------------------------ Part 3: a CNN in PyTorch
def _split():
    images, labels = digits()
    X = torch.tensor(images, dtype=torch.float32).unsqueeze(1)
    y = torch.tensor(labels)
    return X[:1400], y[:1400], X[1400:], y[1400:]


@_quiet
def check_model(DigitCNN):
    report = _Report("The network")
    torch.manual_seed(0)
    ok, model = _run(report, lambda: DigitCNN(), guard=False)
    if not ok:
        return report.show()
    x = torch.zeros(5, 1, 8, 8)
    try:
        with torch.no_grad():
            out = model(x)
    except RuntimeError as e:
        msg = str(e).split("\n")[0]
        why = ("<code>x.flatten()</code> also flattens the batch: all 5 images become one long row. Use <code>x.flatten(1)</code>."
               if "1x" in msg else
               "After two poolings the 8 × 8 image is 2 × 2 with 16 channels: flatten gives 16 · 2 · 2 = 64 numbers for the Linear layer.")
        report.fail(f"The forward pass fails: <code>{_esc(msg[:160])}</code>. {why}")
        return report.show()
    if tuple(out.shape) != (5, 10):
        report.fail(f"For 5 images the output must be 5 × 10 (ten scores per image), but it is {tuple(out.shape)}.")
        return report.show()
    n = sum(p.numel() for p in model.parameters())
    report.ok(f"5 images → output 5 × 10. The network has {n:,} parameters" + (" (the same as the plan: 80 + 1,168 + 650)." if n == 1898 else "."))
    report.show()


@_quiet
def check_training(DigitCNN, train_model, epochs=15):
    """Trains your network with your train_model and shows how the accuracy on 397 new digits grows."""
    report = _Report("Training the CNN")
    Xtr, ytr, Xte, yte = _split()
    torch.manual_seed(0)
    ok, model = _run(report, lambda: DigitCNN(), guard=False)
    if not ok:
        return report.show()
    accs = []

    def evaluate():
        was = model.training
        model.eval()
        with torch.no_grad():
            accs.append(float((model(Xte).argmax(1) == yte).float().mean()))
        model.train(was)
    loader = _Loader(Xtr, ytr, batch=64, seed=0, on_epoch=evaluate)
    ok, losses = _run(report, lambda: train_model(model, loader, epochs=epochs, lr=0.01), guard=False)
    if not ok:
        return report.show()
    evaluate()
    if not isinstance(losses, list) or len(losses) != epochs:
        report.fail(f"Return a list with the mean loss of every epoch: {epochs} numbers.")
        return report.show()
    if len(accs) != epochs + 1:
        report.fail(f"Your train_model went over the data {len(accs) - 1} times, but epochs = {epochs}.")
        return report.show()
    if losses[-1] > losses[0] * 0.6 or accs[-1] < 0.85:
        report.fail(f"The loss went from {losses[0]:.3f} to {losses[-1]:.3f} and the test accuracy is {accs[-1]:.0%}. In every batch: "
                    "<code>optimizer.zero_grad()</code>, loss, <code>loss.backward()</code>, <code>optimizer.step()</code>.")
    else:
        report.ok(f"Loss from {losses[0]:.3f} to {losses[-1]:.3f}. Accuracy on 397 digits it has never seen: {accs[0]:.0%} before training, <b>{accs[-1]:.1%}</b> after.")
    report.show()
    _player({"view": "chart", "title": "Your training: loss (training digits) and accuracy (new digits) per epoch",
             "series": [{"name": "loss", "values": [None] + [round(float(l), 4) for l in losses], "colour": "#c0392b"},
                        {"name": "accuracy", "values": [round(a, 4) for a in accs], "colour": "#1d8a5b"}],
             "xlabel": "epoch", "low": 0, "speed": "slow",
             "infos": [f"Epoch {k}: accuracy on new digits {accs[k]:.1%}" + (f", mean loss {losses[k - 1]:.3f}" if k else " (random weights)") for k in range(epochs + 1)]})
    model.eval()
    with torch.no_grad():
        pred = model(Xte).argmax(1).numpy()
        maps = torch.relu(model.conv1(Xte[:1]))[0].numpy() if hasattr(model, "conv1") else None
    cm = np.zeros((10, 10))
    for t, p in zip(yte.numpy(), pred):
        cm[t, p] += 1
    head = "<div style='font:12px system-ui'>rows: the true digit 0–9 · columns: the prediction 0–9</div>"
    part = f"<div style='margin-right:20px'><b>Confusion matrix</b>{head}{_cells(cm, 0, cm.max(), size=26)}</div>"
    if maps is not None:
        part += ("<div><b>The 8 feature maps of conv1 for the first test digit</b><br>" +
                 "".join(f"<span style='display:inline-block;margin:0 10px 10px 0'>{_cells(m, 0, max(1e-6, m.max()), fmt='', size=11, colour=(214, 120, 40))}</span>" for m in maps) + "</div>")
    _show_html(f"<style>{_PLAYER_CSS}</style><div class='c3p'><div class='c3p-frame' style='display:flex;flex-wrap:wrap'>{part}</div></div>", "confusion matrix")

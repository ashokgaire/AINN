"""Chapter 6 · Artificial Neural Networks — full solutions to the long questions."""

import math
import re

from figures import diagram, matrices, plot
from past_papers_data import QUESTIONS

PP = {q["id"]: q["answer"] for q in QUESTIONS}
sig = lambda z: 1 / (1 + math.exp(-z))

# ---------------------------------------------------------------- figures
CONFUSION = matrices(
    [("Predicted →  A   B   C   (rows = actual A, B, C)", [[150, 25, 15], [20, 130, 30], [10, 35, 155]], {"heat": True})],
    "Confusion matrix as a heat map: the diagonal holds correct predictions; the B↔C cells (35 and 30) are the "
    "largest errors.", cell=64,
)

NEURON = diagram(
    {
        "x1": (50, 40, "x₁", {"shape": "circle", "w": 40, "kind": "env"}), "x2": (50, 110, "x₂", {"shape": "circle", "w": 40, "kind": "env"}),
        "xn": (50, 180, "xₙ", {"shape": "circle", "w": 40, "kind": "env"}),
        "sum": (250, 110, "Σ wᵢxᵢ + b", {"shape": "circle", "w": 96, "kind": "mem"}),
        "act": (410, 110, "φ(z)\nactivation", {"kind": "goal", "w": 110}),
        "y": (560, 110, "output a", {"kind": "agent", "w": 100}),
        "b": (250, 20, "bias b", {"shape": "text", "size": 12, "color": "#5e6f80"}),
        "bio": (300, 205, "dendrites → synapse weights → soma (sum) → threshold → axon", {"shape": "text", "size": 11.5, "color": "#5e6f80"}),
    },
    [("x1", "sum", "w₁"), ("x2", "sum", "w₂"), ("xn", "sum", "wₙ"), ("b", "sum", "", {"dashed": True}), ("sum", "act", "z"),
     ("act", "y")],
    620, 225, "Artificial neuron and its biological counterpart.",
)

PERCEPTRON_BOUNDARY = plot(
    460, 320, x=(-0.3, 1.6), y=(-0.3, 1.6), xlabel="x₁", ylabel="x₂",
    points=[(0, 0, "0", {"color": "#b8323e"}), (0, 1, "0", {"color": "#b8323e"}), (1, 0, "0", {"color": "#b8323e"}),
            (1, 1, "1", {"color": "#206962", "shape": "s"})],
    lines=[(0.75, 1.5, 1.5, 0.0, {"color": "#3a5fb0", "label": "0.2x₁ + 0.1x₂ = 0.3", "at": (0.9, 1.42), "anchor": "start"})],
    xticks=[0, 1], yticks=[0, 1],
    caption="Learned AND perceptron: only (1, 1) lies on the 'fire' side (z ≥ 0; it sits exactly on the line, z = 0).",
)

XOR_PLOT = plot(
    460, 320, x=(-0.3, 1.4), y=(-0.3, 1.4), xlabel="x₁", ylabel="x₂",
    points=[(0, 0, "0", {"color": "#b8323e"}), (1, 1, "0", {"color": "#b8323e"}),
            (0, 1, "1", {"color": "#206962", "shape": "s"}), (1, 0, "1", {"color": "#206962", "shape": "s"})],
    lines=[(-0.2, 0.7, 0.7, -0.2, {"color": "#3a5fb0", "label": "h₁: x₁+x₂ = 0.5", "dashed": True}),
           (0.3, 1.2, 1.2, 0.3, {"color": "#c0612b", "label": "h₂: x₁+x₂ = 1.5", "dashed": True, "at": (0.62, 1.22), "anchor": "end"})],
    xticks=[0, 1], yticks=[0, 1],
    caption="XOR: no single line separates the squares (1) from the circles (0); two lines (two hidden neurons) do.",
)

XOR_NET = diagram(
    {
        "x1": (60, 50, "x₁", {"shape": "circle", "w": 42, "kind": "env"}), "x2": (60, 160, "x₂", {"shape": "circle", "w": 42, "kind": "env"}),
        "h1": (260, 50, "h₁ (OR)\nb = −0.5", {"shape": "circle", "w": 84, "kind": "mem"}),
        "h2": (260, 160, "h₂ (NAND)\nb = +1.5", {"shape": "circle", "w": 84, "kind": "mem"}),
        "y": (460, 105, "y (AND)\nb = −1.5", {"shape": "circle", "w": 84, "kind": "agent"}),
    },
    [("x1", "h1", "+1", {"ly": -8}), ("x2", "h1", "+1", {"lx": -30, "ly": -14}), ("x1", "h2", "−1", {"lx": -30, "ly": 14}),
     ("x2", "h2", "−1", {"ly": 8}), ("h1", "y", "+1"), ("h2", "y", "+1")],
    540, 210, "A 2–2–1 network of step neurons that computes XOR = (x₁ OR x₂) AND NOT(x₁ AND x₂).",
)

FIT_CURVE = plot(
    600, 280, x=(0, 10), y=(0, 10), xlabel="Model complexity / training epochs", ylabel="Error",
    series=[("training error", [(x / 10, 8.5 * math.exp(-x / 28) + 0.6) for x in range(0, 101)]),
            ("validation error", [(x / 10, 8.5 * math.exp(-x / 28) + 0.6 + 0.045 * (x / 10) ** 2.4) for x in range(0, 101)],
             {"dashed": True})],
    lines=[(4.3, 0, 4.3, 10, {"color": "#6b7d10", "dashed": True, "label": "best: stop here"})],
    notes=[(2.1, 2.4, "underfitting (high bias)"), (7.6, 4.4, "overfitting (high variance)")],
    xticks=[], yticks=[],
    caption="Training error keeps falling, validation error is U-shaped. Regularisation and early stopping keep the "
            "model near the minimum of the validation curve.",
)

_lr = {name: [(t, (4 * (1 - 2 * eta) ** t) ** 2) for t in range(0, 13)] for name, eta in
       (("η = 0.05 (too small)", 0.05), ("η = 0.4 (good)", 0.4), ("η = 1.05 (too large)", 1.05))}
LR_PLOT = plot(
    600, 280, x=(0, 12), y=(0, 30), xlabel="Iteration t", ylabel="Loss L(w) = w²",
    series=[(k, [(t, min(v, 30)) for t, v in pts]) for k, pts in _lr.items()],
    xticks=[0, 2, 4, 6, 8, 10, 12], yticks=[0, 10, 20, 30],
    caption="Gradient descent on L(w) = w² from w₀ = 4 (update w ← w − η·2w). Too small: slow; good: fast; "
            "too large: each step overshoots and the loss grows (divergence).",
)

RBF_NET = diagram(
    {
        "x": (60, 110, "input x", {"kind": "env", "w": 90}),
        "h1": (250, 40, "φ₁ = e^(−‖x−c₁‖²/2σ²)", {"kind": "mem", "w": 190}),
        "h2": (250, 110, "φ₂ (centre c₂)", {"kind": "mem", "w": 190}),
        "h3": (250, 180, "φₖ (centre cₖ)", {"kind": "mem", "w": 190}),
        "y": (470, 110, "y = Σ wⱼφⱼ + b\n(linear)", {"kind": "agent", "w": 150}),
    },
    [("x", "h1"), ("x", "h2"), ("x", "h3"), ("h1", "y", "w₁"), ("h2", "y", "w₂"), ("h3", "y", "wₖ")],
    560, 220, "RBF network: a hidden layer of Gaussian 'bumps' around centres, a linear output layer.",
)

EVAL_PIPELINE = diagram(
    {
        "data": (70, 60, "Labelled files\n5% buggy", {"kind": "env", "w": 120}),
        "split": (230, 60, "Stratified split\n80% dev / 20% test", {"kind": "mem", "w": 160}),
        "cv": (420, 60, "Stratified 5-fold CV\non the dev set", {"kind": "mem", "w": 170}),
        "fit": (420, 160, "Per fold: fit scaler +\nmodel on train folds only", {"kind": "goal", "w": 200}),
        "met": (200, 160, "Confusion matrix,\nP / R / F1, PR-AUC", {"kind": "out", "w": 170}),
        "test": (620, 110, "Final model →\nevaluate ONCE\non the test set", {"kind": "agent", "w": 150, "h": 64}),
    },
    [("data", "split"), ("split", "cv"), ("cv", "fit"), ("fit", "met"), ("met", "cv", "choose model,\nthreshold", {"bend": 30, "ly": -6}),
     ("cv", "test")],
    700, 210, "A leak-free evaluation pipeline for an imbalanced classifier.",
)


# ---------------------------------------------------------------- computed example (1–1–1 backprop)
def _bp():
    x, t, eta = 0.5, 1.0, 0.5
    w1, b1, w2, b2 = 0.4, 0.1, 0.7, -0.2
    z1 = w1 * x + b1; a1 = sig(z1); z2 = w2 * a1 + b2; y = sig(z2); L = 0.5 * (y - t) ** 2
    d2 = (y - t) * y * (1 - y); d1 = d2 * w2 * a1 * (1 - a1)
    g = {"w2": d2 * a1, "b2": d2, "w1": d1 * x, "b1": d1}
    nw = {"w1": w1 - eta * g["w1"], "b1": b1 - eta * g["b1"], "w2": w2 - eta * g["w2"], "b2": b2 - eta * g["b2"]}
    y_new = sig(nw["w2"] * sig(nw["w1"] * x + nw["b1"]) + nw["b2"])
    return dict(x=x, t=t, eta=eta, w1=w1, b1=b1, w2=w2, b2=b2, z1=z1, a1=a1, z2=z2, y=y, L=L, d2=d2, d1=d1, g=g, nw=nw,
                y_new=y_new, L_new=0.5 * (y_new - t) ** 2)


BP = _bp()
BP_NET = diagram(
    {"x": (60, 60, f"x = {BP['x']}", {"kind": "env", "w": 90}),
     "h": (280, 60, f"hidden\nz₁={BP['z1']:.2f}, a₁={BP['a1']:.4f}", {"kind": "mem", "w": 170}),
     "o": (520, 60, f"output\nz₂={BP['z2']:.4f}, ŷ={BP['y']:.4f}", {"kind": "agent", "w": 180}),
     "t": (520, 140, f"target t = 1\nL = {BP['L']:.4f}", {"kind": "out", "w": 140})},
    [("x", "h", f"w₁={BP['w1']}\nb₁={BP['b1']}", {"ly": -18}), ("h", "o", f"w₂={BP['w2']}\nb₂={BP['b2']}", {"ly": -18}),
     ("o", "t", "", {"dashed": True}), ("t", "h", "δ flows back", {"dashed": True, "bend": -20, "ly": 10})],
    640, 175, "1–1–1 network: forward values above the arrows, error signal flowing backwards.",
)

_overfit = re.sub(r"```\nerror.*?```\n", "", PP["c6-overfitting"], flags=re.S)

LONG = {
    0: CONFUSION + "\n\n" + PP["c6-confusion-3class"],
    1: NEURON + "\n\n" + PP["c6-bnn-ann"],
    2: PERCEPTRON_BOUNDARY + "\n\n" + PP["c6-perceptron-and"],
    3: BP_NET + f"""

### 1. Backpropagation in an MLP
Backpropagation computes ∂L/∂w for every weight by applying the **chain rule** backwards from the loss, layer by layer, so that gradient descent can update all weights. One training step:
1. **Forward pass:** z = w·a_prev + b, a = σ(z) layer by layer, up to the prediction ŷ.
2. **Loss:** L = ½(ŷ − t)².
3. **Output delta:** δ₂ = ∂L/∂z₂ = (ŷ − t)·σ′(z₂), with σ′(z) = σ(z)(1 − σ(z)).
4. **Hidden delta:** δ₁ = δ₂·w₂·σ′(z₁) (error passed back through the weight).
5. **Gradients:** ∂L/∂w₂ = δ₂·a₁, ∂L/∂b₂ = δ₂, ∂L/∂w₁ = δ₁·x, ∂L/∂b₁ = δ₁.
6. **Update:** w ← w − η·∂L/∂w (after all deltas are computed).

### 2. Numerical example (1 input, 1 hidden, 1 output; sigmoid; η = {BP['eta']})
Given x = {BP['x']}, target t = {BP['t']:g}, w₁ = {BP['w1']}, b₁ = {BP['b1']}, w₂ = {BP['w2']}, b₂ = {BP['b2']}.

**Forward pass**
| Quantity | Computation | Value |
|---|---|---|
| z₁ | {BP['w1']} × {BP['x']} + {BP['b1']} | {BP['z1']:.4f} |
| a₁ | σ({BP['z1']:.2f}) | {BP['a1']:.4f} |
| z₂ | {BP['w2']} × {BP['a1']:.4f} + ({BP['b2']}) | {BP['z2']:.4f} |
| ŷ | σ({BP['z2']:.4f}) | **{BP['y']:.4f}** |
| L | ½({BP['y']:.4f} − 1)² | **{BP['L']:.4f}** |

**Backward pass**
| Quantity | Computation | Value |
|---|---|---|
| δ₂ | (ŷ − t)·ŷ(1 − ŷ) = ({BP['y']:.4f} − 1)({BP['y']:.4f})({1 - BP['y']:.4f}) | {BP['d2']:.4f} |
| δ₁ | δ₂·w₂·a₁(1 − a₁) = ({BP['d2']:.4f})({BP['w2']})({BP['a1']:.4f})({1 - BP['a1']:.4f}) | {BP['d1']:.4f} |
| ∂L/∂w₂ | δ₂·a₁ | {BP['g']['w2']:.4f} |
| ∂L/∂b₂ | δ₂ | {BP['g']['b2']:.4f} |
| ∂L/∂w₁ | δ₁·x | {BP['g']['w1']:.4f} |
| ∂L/∂b₁ | δ₁ | {BP['g']['b1']:.4f} |

**Weight updates (w ← w − η·gradient)**
| Weight | Old | New |
|---|---|---|
| w₂ | {BP['w2']} | {BP['nw']['w2']:.4f} |
| b₂ | {BP['b2']} | {BP['nw']['b2']:.4f} |
| w₁ | {BP['w1']} | {BP['nw']['w1']:.4f} |
| b₁ | {BP['b1']} | {BP['nw']['b1']:.4f} |

**Check:** a new forward pass gives ŷ = {BP['y_new']:.4f} and L = {BP['L_new']:.4f} (was {BP['L']:.4f}) — the output moved towards the target, the loss fell. Repeating this over many examples and epochs trains the network.

### 3. Notes
- All deltas are computed with the **old** weights, then all weights are updated.
- Deep networks with sigmoid suffer **vanishing gradients** (σ′ ≤ 0.25 multiplies at every layer); ReLU, good initialisation and batch normalisation help.
- In practice the update uses mini-batches (SGD) and optimisers such as Adam.

### 4. A larger example
""" + "**Worked example (2–2–1 network)**" + PP["c6-backprop"].split("**Worked example**", 1)[1],
    4: PP["c6-ml-types"],
    5: FIT_CURVE + "\n\n" + _overfit + ("" if "early stopping" in PP["c6-overfitting"].lower() else """

**Early stopping:** monitor the validation loss each epoch; stop when it has not improved for *patience* epochs (e.g. 5) and restore the best weights. It limits the effective capacity without changing the model."""),
    6: LR_PLOT + """

### 1. Loss function
A loss function L(ŷ, y) turns the difference between prediction and target into one number; training minimises the average loss J(w) over the data. It defines what "good" means and provides the starting gradient ∂L/∂ŷ for backpropagation. Common choices: **MSE** for regression, **binary / categorical cross-entropy** for classification (cross-entropy keeps gradients large when a sigmoid/softmax output is confidently wrong).

### 2. Gradient descent
The gradient ∇J(w) points uphill; step the opposite way:
**w ← w − η · ∇J(w)**, with learning rate η.
| Variant | Gradient computed on | Behaviour |
|---|---|---|
| Batch GD | All N examples | Exact, smooth, slow per step, memory heavy |
| Stochastic GD (SGD) | One example | Very noisy, cheap; noise can escape shallow minima |
| Mini-batch SGD | 32–512 examples | Standard compromise; uses GPU parallelism |

### 3. Momentum and Adam
- **Momentum:** v ← βv + ∇J(w); w ← w − ηv (β ≈ 0.9). Accumulates velocity in consistent directions, damps zig-zagging in narrow valleys.
- **Adam** (adaptive moments):
  - m ← β₁m + (1 − β₁)g (mean of gradients, β₁ = 0.9)
  - v ← β₂v + (1 − β₂)g² (mean of squared gradients, β₂ = 0.999)
  - m̂ = m/(1 − β₁ᵗ), v̂ = v/(1 − β₂ᵗ) (bias correction)
  - w ← w − η·m̂ / (√v̂ + ε)
  Each parameter gets its own step size: large where gradients are small and consistent, small where they are large or noisy. Default η = 0.001; works well with little tuning.

### 4. Effect of the learning rate (example in the figure)
Minimise L(w) = w² from w₀ = 4. The gradient is 2w, so w ← w(1 − 2η).
| η | Factor (1 − 2η) | w after 3 steps | Result |
|---|---|---|---|
| 0.05 (too small) | 0.9 | 2.92 | converges very slowly |
| 0.4 (good) | 0.2 | 0.032 | converges fast |
| 1.05 (too large) | −1.1 | −5.32 | overshoots, oscillates and **diverges** |

**Practice:** start with a standard value (Adam 1e-3), use a learning-rate finder or schedule (warm-up, step decay, cosine), and watch the training loss: a loss that explodes or becomes NaN means η is too large; a flat, slowly falling loss means it is too small.
""",
    7: XOR_PLOT + "\n\n" + XOR_NET + "\n\n" + PP["c6-slp-mlp"] + """

### Why a single perceptron cannot solve XOR
A perceptron outputs 1 when w₁x₁ + w₂x₂ + b ≥ 0 — one straight line. Suppose it worked:
- (0,0) → 0: b < 0
- (0,1) → 1: w₂ + b ≥ 0
- (1,0) → 1: w₁ + b ≥ 0
- (1,1) → 0: w₁ + w₂ + b < 0

Adding the middle two: w₁ + w₂ + 2b ≥ 0 → w₁ + w₂ + b ≥ −b > 0, which contradicts the last line. No weights exist: XOR is **not linearly separable**.

### A 2-hidden-neuron MLP that solves XOR (step activation, output 1 if net ≥ 0)
| x₁ | x₂ | h₁ = step(x₁ + x₂ − 0.5) (OR) | h₂ = step(−x₁ − x₂ + 1.5) (NAND) | y = step(h₁ + h₂ − 1.5) (AND) | XOR |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 1 | 0 | 0 |
| 0 | 1 | 1 | 1 | 1 | 1 |
| 1 | 0 | 1 | 1 | 1 | 1 |
| 1 | 1 | 1 | 0 | 0 | 0 |

The hidden layer maps the four points into a new space (h₁, h₂) where they *are* linearly separable, so the output neuron can draw a single line. This is exactly why hidden layers (and backpropagation to train them) are needed.
""",
    8: RBF_NET + "\n\n" + PP["c6-rbf"] + "\n\n### Alternative answer: Hopfield network\n\n" + PP["c6-hopfield"],
    9: EVAL_PIPELINE + """

### 1. Why accuracy misleads on imbalanced data
Suppose 1,000 source files, of which 50 (5%) are buggy. A useless "model" that always predicts *clean*:
| | Predicted buggy | Predicted clean |
|---|---|---|
| Actually buggy | TP = 0 | FN = 50 |
| Actually clean | FP = 0 | TN = 950 |
- Accuracy = 950/1,000 = **95%** — looks excellent.
- Recall on bugs = 0/50 = **0%** — it never finds a bug; precision undefined; F1 = 0.

Accuracy is dominated by the majority class, so it hides failure on the class we care about.

### 2. Better metrics
- **Precision** = TP/(TP + FP): of the files flagged, how many are really buggy (wasted review effort).
- **Recall** = TP/(TP + FN): of the buggy files, how many we catch (missed bugs).
- **F1** = 2PR/(P + R); **PR curve / PR-AUC** across thresholds; MCC or balanced accuracy as single numbers.
- Example of a real model: TP = 35, FN = 15, FP = 40, TN = 910 → accuracy 94.5% (lower than the dummy!) but recall 70%, precision 46.7%, F1 0.56 — far more useful.

### 3. Evaluation pipeline
1. **Stratified hold-out split** (e.g. 80/20) that keeps 5% buggy files in both parts; for code, also split by **time or project** so the model is tested on future/unseen code.
2. **Stratified k-fold cross-validation** (k = 5) on the development set: each fold keeps the 5% ratio; report mean ± std of P, R, F1.
3. **No data leakage:** fit scaling, feature selection and resampling (SMOTE / undersampling) **inside each training fold only**, never on validation or test data (use a `Pipeline`).
4. **Handle imbalance:** class weights, resampling, or threshold tuning on the validation folds (e.g. choose the threshold that gives recall ≥ 0.8).
5. **Compare with baselines:** majority-class dummy, simple logistic regression.
6. **Final test once:** retrain on all development data, evaluate a single time on the untouched test set and report the confusion matrix, P, R, F1 and PR-AUC.

```
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
model = make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced"))
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
scores = cross_validate(model, X_dev, y_dev, cv=cv, scoring=["precision", "recall", "f1"])
```

### 4. Conclusion
For rare-event problems such as bug prediction, report **precision, recall and F1 (or PR-AUC) from stratified, leak-free cross-validation**, and choose the operating threshold according to the cost of a missed bug versus a wasted review.
""",
}

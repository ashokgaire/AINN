"""Chapter 6 expansion deck: worked examples, practice drills, board exercises,
comparison tables, myth-busting, glossary, lab prep and exam practice.

Spliced into build_chapter6_slides() between the §6.7 content slide and the
chapter summary, taking the deck from 28 to 83+ slides. Every slide carries its
own depth reading via the "reading" key (apply_reading uses it as a fallback).
"""

from chapter2_deck import mcq, note, quiz, render_notes


def _n(say, example, analogy, ask, answer, myth, transition):
    return render_notes(note(say, example, analogy, ask, answer, myth, transition))


def _slide(title, body, notes, demo="", reading=""):
    d = {"title": title, "body": body, "notes": notes, "demo": demo}
    if reading:
        d["reading"] = reading
    return d


def _rd(text):
    """Depth-reading markup for a generated slide."""
    return text


# ---------------------------------------------------------------------------
# Worked examples (hand calculations the exam expects)
# ---------------------------------------------------------------------------

WE1 = """
<div class="k5-story"><strong>Setup.</strong> A neuron with inputs x = (1.0, 0.5), weights w = (0.8, −0.4), bias b = 0.1, activation σ (sigmoid). Compute the output by hand.</div>
<div class="c2-cols">
  <div class="k5-sim-panel"><h4>Step 1 — weighted sum</h4>
    <div class="c2-formula">z = Σ wᵢxᵢ + b<br>z = (0.8 × 1.0) + (−0.4 × 0.5) + 0.1<br>z = 0.8 − 0.2 + 0.1 = <strong>0.7</strong></div>
  </div>
  <div class="k5-sim-panel"><h4>Step 2 — activation</h4>
    <div class="c2-formula">a = σ(z) = 1/(1 + e⁻ᶻ)<br>a = 1/(1 + e⁻⁰·⁷)<br>a = 1/(1 + 0.497) = <strong>0.668</strong></div>
  </div>
</div>
<p class="c2-small">Check it live: open Experiment 2 (Live neuron) and type these exact values — the boundary and output must agree.</p>
"""

WE2 = """
<div class="k5-story"><strong>Setup.</strong> Same inputs x = (1.0, 0.5), w = (0.8, −0.4), b = 0.1, but now activation = ReLU. Then repeat with b = −1.0.</div>
<div class="c2-cols">
  <div class="k5-sim-panel"><h4>b = +0.1 (ReLU)</h4>
    <div class="c2-formula">z = 0.7<br>a = max(0, 0.7) = <strong>0.7</strong><br>ReLU passes z unchanged when z &gt; 0.</div>
  </div>
  <div class="k5-sim-panel"><h4>b = −1.0 (ReLU)</h4>
    <div class="c2-formula">z = 0.8 − 0.2 − 1.0 = −0.4<br>a = max(0, −0.4) = <strong>0</strong><br>The neuron is <em>dead</em> for this input — output exactly zero.</div>
  </div>
</div>
<p class="c2-small">Notice: with ReLU the bias decides whether a neuron fires at all. With sigmoid it only scales the output. Try both in Experiment 2.</p>
"""

WE3 = """
<div class="k5-story"><strong>Setup.</strong> Perceptron rule w ← w + η(t − ŷ)x, b ← b + η(t − ŷ), with ŷ = 1 if z ≥ 0 else 0. Train AND from w = (0.2, 0.4), b = −0.1, η = 0.2. (The long trace asked in past papers is on the "Past paper 6 • Perceptron learns AND" slide.)</div>
<div class="c2-table-wrap"><table class="c2-table">
<thead><tr><th>Epoch</th><th>x</th><th>t</th><th>z = w·x + b</th><th>ŷ</th><th>t − ŷ</th><th>Update</th></tr></thead>
<tbody>
<tr><td>1</td><td>(0,0)</td><td>0</td><td>−0.1</td><td>0</td><td>0</td><td>none</td></tr>
<tr style="background:#fff4e0"><td>1</td><td>(0,1)</td><td>0</td><td>0.4 − 0.1 = 0.3</td><td>1</td><td>−1</td><td>w₂ = 0.4 − 0.2 = 0.2; b = −0.1 − 0.2 = −0.3</td></tr>
<tr><td>1</td><td>(1,0)</td><td>0</td><td>0.2 − 0.3 = −0.1</td><td>0</td><td>0</td><td>none</td></tr>
<tr><td>1</td><td>(1,1)</td><td>1</td><td>0.2 + 0.2 − 0.3 = 0.1</td><td>1</td><td>0</td><td>none</td></tr>
<tr><td>2</td><td colspan="6">z = −0.3, −0.1, −0.1, 0.1 → ŷ = 0, 0, 0, 1: every row correct, training stops.</td></tr>
</tbody></table></div>
<p class="c2-small">Final weights w = (0.2, 0.2), b = −0.3: the line 0.2x₁ + 0.2x₂ = 0.3 separates (1,1) from the rest. The rule only changes weights on a <strong>misclassified</strong> row — that is why it converges for linearly separable data and cycles on XOR.</p>
"""

WE4 = """
<div class="k5-story"><strong>Setup.</strong> Try the same rule on XOR: (0,0)→0, (0,1)→1, (1,0)→1, (1,1)→0. Watch it oscillate forever.</div>
<div class="c2-cols">
  <div class="k5-sim-panel"><h4>Why it fails</h4>
    <ul>
      <li>XOR has no single straight boundary — the positive class sits on the <em>off-diagonal</em>.</li>
      <li>Every update fixes one point and breaks another; the rule cycles.</li>
      <li>Minsky &amp; Papert (1969) proved this generally for single-layer perceptrons.</li>
    </ul>
  </div>
  <div class="k5-sim-panel"><h4>The fix: hidden layer</h4>
    <ul>
      <li>h₁ = AND(x₁,x₂), h₂ = OR(x₁,x₂) → XOR = h₁ AND NOT h₂.</li>
      <li>Two hidden neurons carve the input space into the right regions.</li>
      <li>Backpropagation finds those weights automatically — no hand design needed.</li>
    </ul>
  </div>
</div>
<p class="c2-small">Run Experiment 3 (Backprop trainer) with 1 hidden neuron, then 2 — watch the loss plateau, then fall.</p>
"""
WE5 = """
<div class="k5-story"><strong>Setup.</strong> One weight, MSE loss, ŷ = w·x with x = 1, target y = 1, starting w = 0, η = 0.1. Take three gradient steps by hand.</div>
<div class="c2-table-wrap"><table class="c2-table">
<thead><tr><th>Step</th><th>w</th><th>ŷ</th><th>e = ŷ − y</th><th>∂L/∂w = e·x</th><th>w ← w − η·∂L/∂w</th></tr></thead>
<tbody>
<tr><td>0</td><td>0.00</td><td>0.00</td><td>−1</td><td>−1</td><td>0 + 0.1 = 0.10</td></tr>
<tr><td>1</td><td>0.10</td><td>0.10</td><td>−0.90</td><td>−0.90</td><td>0.10 + 0.09 = 0.19</td></tr>
<tr><td>2</td><td>0.19</td><td>0.19</td><td>−0.81</td><td>−0.81</td><td>0.19 + 0.081 = 0.271</td></tr>
</tbody></table></div>
<p class="c2-small">The error shrinks geometrically (×0.9 per step) as w approaches 1. With η = 1.9 the same recursion diverges — the optimizer-race lesson in one table.</p>
"""

WE6 = """
<div class="k5-story"><strong>Setup.</strong> Binary cross-entropy by hand. True label y = 1; model outputs ŷ = 0.9, then 0.1, then 0.01.</div>
<div class="c2-cols">
  <div class="k5-sim-panel"><h4>Confident &amp; correct</h4>
    <div class="c2-formula">L = −log(0.9) = <strong>0.105</strong><br>Small loss — the model is rewarded.</div>
  </div>
  <div class="k5-sim-panel"><h4>Confident &amp; wrong</h4>
    <div class="c2-formula">ŷ = 0.1: L = −log(0.1) = <strong>2.303</strong><br>ŷ = 0.01: L = −log(0.01) = <strong>4.605</strong><br>Loss grows without bound.</div>
  </div>
</div>
<p class="c2-small">MSE on the same cases gives 0.81 for ŷ = 0.1 — bounded and gentler. Cross-entropy's unbounded penalty is why it drives classification hard, and why confidently-wrong predictions produce large gradients that pull the model back fast.</p>
"""

WE7 = """
<div class="k5-story"><strong>Setup.</strong> BugNet tests 200 NCIT modules; 24 are truly buggy. Compute every metric from the confusion matrix.</div>
<div class="c2-table-wrap"><table class="c2-table">
<thead><tr><th></th><th>Predicted buggy</th><th>Predicted clean</th></tr></thead>
<tbody>
<tr><td><strong>Actually buggy (24)</strong></td><td>TP = 18</td><td>FN = 6</td></tr>
<tr><td><strong>Actually clean (176)</strong></td><td>FP = 10</td><td>TN = 166</td></tr>
</tbody></table></div>
<div class="c2-formula">
Precision = TP/(TP+FP) = 18/28 = <strong>0.643</strong> · Recall = TP/(TP+FN) = 18/24 = <strong>0.750</strong><br>
F1 = 2PR/(P+R) = <strong>0.692</strong> · Accuracy = 184/200 = <strong>0.920</strong>
</div>
<p class="c2-small">Accuracy looks excellent (92%) but hides 6 escaped bugs. On a 1% fraud rate, "always predict clean" scores 99% accuracy with recall 0 — compute that matrix yourself as practice.</p>
"""
WE8 = """
<div class="k5-story"><strong>Setup.</strong> Momentum update by hand: v ← βv + η∇L; w ← w − v, with β = 0.9, η = 0.1, constant gradient ∇L = −1. Compare with vanilla GD over 5 steps.</div>
<div class="c2-table-wrap"><table class="c2-table">
<thead><tr><th>Step</th><th>GD w</th><th>Momentum v</th><th>Momentum w</th></tr></thead>
<tbody>
<tr><td>0</td><td>0.00</td><td>0.000</td><td>0.000</td></tr>
<tr><td>1</td><td>0.10</td><td>0.100</td><td>0.100</td></tr>
<tr><td>2</td><td>0.20</td><td>0.190</td><td>0.290</td></tr>
<tr><td>3</td><td>0.30</td><td>0.271</td><td>0.561</td></tr>
<tr><td>4</td><td>0.40</td><td>0.344</td><td>0.905</td></tr>
<tr><td>5</td><td>0.50</td><td>0.410</td><td>1.314</td></tr>
</tbody></table></div>
<p class="c2-small">Momentum reaches w = 1.31 in five steps where GD, taking a fixed step of 0.1, reaches only 0.50 — the velocity term compounds. Overshoot past the target is the trade-off; that is why momentum needs a learning-rate schedule too.</p>
"""

WE9 = """
<div class="k5-story"><strong>Setup.</strong> Count trainable parameters: MLP 784 → 128 → 64 → 10, versus one FC layer 784 → 10.</div>
<div class="c2-table-wrap"><table class="c2-table">
<thead><tr><th>Layer</th><th>Weights</th><th>Biases</th><th>Total</th></tr></thead>
<tbody>
<tr><td>784 → 128</td><td>100,352</td><td>128</td><td>100,480</td></tr>
<tr><td>128 → 64</td><td>8,192</td><td>64</td><td>8,256</td></tr>
<tr><td>64 → 10</td><td>640</td><td>10</td><td>650</td></tr>
<tr><td><strong>MLP total</strong></td><td colspan="2"></td><td><strong>109,386</strong></td></tr>
<tr><td>784 → 10 (single FC)</td><td>7,840</td><td>10</td><td>7,850</td></tr>
</tbody></table></div>
<p class="c2-small">The first hidden layer costs 13× the whole single-layer model. Depth is expensive at the input connection, cheap afterwards — which is exactly why CNNs (weight sharing, §7.1) exist: a 3×3 kernel is 9 weights reused hundreds of times.</p>
"""

WE10 = """
<div class="k5-story"><strong>Setup.</strong> Vanishing gradients in one table: σ'(z) = σ(z)(1−σ(z)) ≤ 0.25. Chain ten saturated sigmoid layers.</div>
<div class="c2-table-wrap"><table class="c2-table">
<thead><tr><th>Depth</th><th>Per-layer factor</th><th>Cumulative</th></tr></thead>
<tbody>
<tr><td>1</td><td>0.25</td><td>0.25</td></tr>
<tr><td>2</td><td>0.25</td><td>0.0625</td></tr>
<tr><td>5</td><td>0.25</td><td>≈ 1e−3</td></tr>
<tr><td>10</td><td>0.25</td><td>≈ 1e−6</td></tr>
<tr><td>20</td><td>0.25</td><td>≈ 1e−12</td></tr>
</tbody></table></div>
<p class="c2-small">Early layers receive gradients a million times smaller than late ones and effectively stop learning. Fixes: ReLU (derivative exactly 1 for z &gt; 0), careful initialisation, residual connections (§7.3), normalisation.</p>
"""

WE11 = """
<div class="k5-story"><strong>Setup.</strong> Dropout by hand. During training a unit is kept with probability p = 0.8; inverted-dropout scaling keeps expectations correct. Show why inference must NOT drop units.</div>
<div class="c2-cols">
  <div class="k5-sim-panel"><h4>Training (drop 20%)</h4>
    <div class="c2-formula">kept units fire at 0.8 on average<br>E[output] unchanged — the network cannot rely on any single unit, so it learns redundant features.</div>
  </div>
  <div class="k5-sim-panel"><h4>Inference (keep all)</h4>
    <div class="c2-formula">All units fire: use full weights.<br>If you kept dropping at inference, the output would be noisy and systematically smaller — a classic deployment bug.</div>
  </div>
</div>
<p class="c2-small">Dropout is regularisation by ensemble: each training step trains a thinned network; at inference you scale all of them back. Forgetting the scaling at deployment is one of the most common student lab bugs.</p>
"""

WE12 = """
<div class="k5-story"><strong>Setup.</strong> Learning-rate diagnosis. Given three loss-curve symptoms, decide what went wrong and what to change.</div>
<div class="c2-table-wrap"><table class="c2-table">
<thead><tr><th>Curve</th><th>Symptom</th><th>Diagnosis</th><th>Fix</th></tr></thead>
<tbody>
<tr><td>A</td><td>Loss flat at start, never moves</td><td>η too small, or dead ReLU init</td><td>Raise η; use He init</td></tr>
<tr><td>B</td><td>Loss oscillates / spikes to NaN</td><td>η too large — divergence</td><td>Lower η; gradient clipping</td></tr>
<tr><td>C</td><td>Train loss ↓, validation loss ↑</td><td>Overfitting</td><td>Regularise (λ, dropout), more data, early stop</td></tr>
</tbody></table></div>
<p class="c2-small">These three curves cover 90% of real training failures. Learn to read them — the exam loves "diagnose the curve" questions, and so does every ML job interview.</p>
"""
DRILLS = [
    ("Drill 6.A • ML foundations & paradigms (§6.1–6.2)", "Five questions. Predict before clicking — this drill mirrors PU short-question style.", [
        mcq("Mitchell's definition says a program learns from experience E when…", ["It stores more data", "Its performance at tasks T, measured by P, improves with E", "It runs faster", "It uses more layers"], 1,
            "Learning is defined by improvement on a performance measure — which is exactly what §6.6 evaluates."),
        mcq("Which is a supervised learning task?", ["Cluster 10,000 unlabelled tickets by topic", "Predict bug count from labelled commit history", "Let a robot learn by trial and reward", "Reduce dimensionality of logs"], 1,
            "Labels come from the past: every commit/ticket already knows buggy or not."),
        mcq("Anomaly detection in network traffic with no labelled intrusions is usually…", ["Supervised classification", "Unsupervised anomaly detection", "Reinforcement learning", "Forward chaining"], 1,
            "No labels for unseen intrusions — the data's own structure is the signal."),
        mcq("A chatbot improves from user feedback scores. The paradigm is…", ["Unsupervised", "Supervised", "Reinforcement learning", "CBR"], 2,
            "Reward signal shapes a policy — the same agent-environment loop as Chapter 2."),
        mcq("Which dataset shape would NOT suit a plain MLP of Chapter 6?", ["Tabular ticket features", "784-dim flattened image", "Raw 28×28 pixel grid with spatial structure", "Word count features"], 2,
            "Flattening destroys spatial locality — that is the CNN's job (§7.1)."),
    ]),
    ("Drill 6.B • Neuron & activations (§6.3.1–6.3.2.2)", "Five questions on the neuron equation and activation functions.", [
        mcq("The bias term b in z = Σwᵢxᵢ + b…", ["Scales the inputs", "Shifts the decision boundary", "Adds noise", "Regularises the weights"], 1,
            "Weights control orientation of the boundary; bias translates it."),
        mcq("Why is ReLU preferred in deep hidden layers over sigmoid?", ["It is bounded", "Its derivative is 1 for z>0, avoiding saturation", "It has more parameters", "It normalises outputs"], 1,
            "Saturated sigmoids multiply gradients by ≤0.25 per layer — vanishing gradients (Worked example 6.10)."),
        mcq("A ReLU neuron outputs exactly 0 when…", ["z = 0", "z < 0", "z > 0", "always"], 1,
            "max(0, z) zeroes negative inputs; the 'dead ReLU' risk is init-related."),
        mcq("Softmax belongs where?", ["On every hidden layer", "On the output layer for multi-class probabilities", "On the input layer", "Inside the loss only"], 1,
            "Softmax turns logits into a probability distribution; cross-entropy then measures it (§6.4.2)."),
        mcq("A single neuron with step activation can learn…", ["XOR", "AND", "parity of 3 bits", "anything with enough data"], 1,
            "AND is linearly separable; XOR is not (Worked examples 6.3–6.4)."),
    ]),
    ("Drill 6.C • Architectures & backprop (§6.3.3–6.3.4)", "Five questions on MLPs, the XOR fix and the chain rule.", [
        mcq("Backpropagation computes…", ["The loss only", "∂Loss/∂w for every weight via the chain rule", "The optimal learning rate", "The architecture"], 1,
            "It is the chain rule applied layer by layer, output → input."),
        mcq("XOR fails for a single-layer perceptron because…", ["It needs more data", "It is not linearly separable", "The bias is zero", "sigmoid saturates"], 1,
            "No single straight boundary separates the off-diagonal class."),
        mcq("Adding a hidden layer fixes XOR because…", ["It adds data", "Each hidden neuron draws one line; together they carve non-linear regions", "It removes the bias", "It speeds convergence"], 1,
            "Depth = composition of linear boundaries + non-linearity."),
        mcq("In h = σ(Wx + b), for 2 inputs and 3 hidden neurons, W must be…", ["3×2 so Wx is defined", "2×3 always", "1×2", "2×2"], 0,
            "Shape discipline: (hidden × input) · (input) = (hidden). Getting W's shape wrong is the #1 coding bug."),
        mcq("Feedforward means…", ["Signals flow one way: input → hidden → output", "Signals flow backwards only", "Weights are shared across positions", "No activations are used"], 0,
            "No cycles — that is what separates MLPs from RNNs (§7.2)."),
    ]),
]
DRILLS2 = [
    ("Drill 6.D • The training loop (§6.4.1–6.4.2)", "Five questions on forward/backward propagation and loss functions.", [
        mcq("The correct order of one training iteration is…", ["Update → forward → loss → backward", "Forward → loss → backward → update", "Backward → update → forward → loss", "Loss → forward → update → backward"], 1,
            "You must compute the prediction before you can score it, and the gradients before you can move the weights."),
        mcq("MSE loss is preferred for…", ["Binary classification", "Regression targets", "Multi-class probabilities", "Ranking"], 1,
            "MSE measures squared distance to a continuous target; cross-entropy measures distribution mismatch."),
        mcq("Cross-entropy with softmax output has gradient…", ["(ŷ − y) — beautifully simple", "Always zero", "Infinite", "Random"], 0,
            "The softmax+CE pair cancels to (predicted − true), which is why frameworks fuse them."),
        mcq("If the loss is NaN after a few steps, the first suspect is…", ["Too many layers", "Learning rate too large (divergence)", "Too much data", "ReLU"], 1,
            "Divergence overshoots into inf/NaN; lower η or clip gradients (Worked example 6.12)."),
        mcq("The backward pass computes gradients using…", ["The chain rule", "Gradient descent", "The loss value only", "Random search"], 0,
            "Backward = chain rule; descent = the update rule that consumes those gradients. Two different jobs."),
    ]),
    ("Drill 6.E • Regularisation & optimisation (§6.4.3, §6.5)", "Five questions on overfitting, L1/L2, dropout and optimisers.", [
        mcq("Train error 0.01, validation error 0.35. The diagnosis is…", ["Underfitting", "Overfitting", "Good generalisation", "Data leakage"], 1,
            "The gap between train and validation is the overfitting signature."),
        mcq("L2 regularisation adds to the loss…", ["λ·Σ|w|", "λ·Σw²", "λ·count(layers)", "λ·log(w)"], 1,
            "L2 (weight decay) shrinks weights smoothly; L1 (Σ|w|) drives many weights exactly to zero — sparsity."),
        mcq("Dropout at inference time should…", ["Keep dropping 20%", "Drop nothing (scale kept)", "Double the weights", "Reset weights"], 1,
            "Dropping at inference adds noise and shrinks outputs — a classic deployment bug (Worked example 6.11)."),
        mcq("Adam differs from vanilla GD mainly by…", ["Using no gradients", "Per-parameter adaptive learning rates", "Skipping the backward pass", "Fixed η forever"], 1,
            "Adam tracks first and second moments; the effective step adapts per weight."),
        mcq("BatchNorm mainly helps by…", ["Adding non-linearity", "Stabilising layer inputs so gradients stay healthy", "Reducing dataset size", "Removing biases"], 1,
            "Normalising activations keeps distributions in the healthy range of the activation function."),
    ]),
    ("Drill 6.F • Evaluation & the SE lifecycle (§6.6–6.7)", "Five questions on metrics, cross-validation and neural nets in software engineering.", [
        mcq("Precision answers…", ["Of actual positives, how many did we catch?", "Of predicted positives, how many are right?", "Overall correctness", "Training speed"], 1,
            "Precision looks down the predicted-positive column; recall looks across the actual-positive row."),
        mcq("k-fold cross-validation mainly protects against…", ["Slow training", "A lucky/unlucky single train-test split", "Overfitting the fold order", "Bad initialisation"], 1,
            "Every point validates exactly once; the spread across folds reveals instability."),
        mcq("On a 1%-positive fraud dataset, 'always predict clean' gives…", ["Recall 1.0", "Accuracy 0.99, recall 0", "F1 = 1", "Precision 0.99"], 1,
            "Accuracy is meaningless under heavy imbalance — compute Worked example 6.7's variant yourself."),
        mcq("Bug prediction from commit history is which §6.7 application?", ["Code generation", "Testing & debugging (defect prediction)", "Requirements", "Deployment"], 1,
            "It prioritises where to test — classic ML-for-SE."),
        mcq("Which metric pair would you report for a bug-prediction model where missed bugs are costly?", ["Accuracy only", "Recall and F1", "Training loss", "Runtime"], 1,
            "Missing a real bug (FN) is the expensive error — recall matters most; F1 balances it with precision."),
    ]),
]
BOARD = [
    ("Board exercise 6.1 • Draw the neuron", "On paper: draw one artificial neuron with 3 inputs, label weights, bias, weighted sum, activation and output. Then write the equation from your diagram.",
     "The diagram-to-equation drill is the highest-yield 2 minutes in the whole exam. If you can draw it and write z = Σwᵢxᵢ + b, a = φ(z) from memory, §6.3.2 is banked.",
     "Students who can only recite the equation from memory freeze when asked to 'draw and label'. Drawing forces you to commit to what each symbol means.",
     "Misconception check: is the bias an input with weight 1, or a separate additive term? (Both descriptions are equivalent — b·1.)"),
    ("Board exercise 6.2 • Perceptron rule trace", "Given w = (0,0), b = 0, η = 1, trace the perceptron rule on AND for all four inputs. Show every update (or non-update).",
     "Worked example 6.3 shows the answer table. Reproduce it from scratch, then predict what happens on XOR before checking Worked example 6.4.",
     "The rule only updates on misclassification — that is why it converges on separable data and cycles on XOR.",
     "Misconception check: does the perceptron rule guarantee convergence on XOR? (No — Minsky & Papert 1969.)"),
    ("Board exercise 6.3 • One backprop step", "Network: 2 inputs → 1 hidden (sigmoid) → 1 output (sigmoid). Target y = 1, weights all 0.5, η = 0.1. Compute one full gradient step by hand.",
     "Forward: h = σ(0.5x₁+0.5x₂+0.5); ŷ = σ(...); then δ_out = (ŷ−y)·ŷ(1−ŷ); δ_h = δ_out·w·h(1−h); update each weight. Worked example 6.5's table is the 1-D version of this.",
     "Backprop is just the chain rule twice — once for the output weight, once (through the hidden activation) for the input weights.",
     "Misconception check: does backprop need the loss function's derivative? (Yes — it seeds the backward pass.)"),
    ("Board exercise 6.4 • Design an architecture", "NCIT wants to (a) classify ticket text, (b) predict server load, (c) read whiteboard photos. For each: choose an architecture family and justify in one sentence.",
     "Text → RNN/LSTM (§7.2); load → RNN/LSTM time-series (§7.2.4); photos → CNN (§7.1). Architecture follows data shape — the chapter's central lesson.",
     "This is the interview question version of the whole course: given a data shape, name the architecture and why.",
     "Misconception check: can one architecture do all three? (A transformer can, but only with positional information and lots of data.)"),
    ("Board exercise 6.5 • Confusion matrix → verdict", "Given TP=18, FP=10, FN=6, TN=166 (Worked example 6.7), compute all four metrics, then answer: should NCIT lower the threshold to catch more bugs?",
     "Worked example 6.7 has the arithmetic. The verdict depends on cost: if a missed bug costs more than a false alarm, lower the threshold and accept more FP.",
     "Metrics are not opinions — but the threshold IS a business decision. That distinction is what §6.6 teaches.",
     "Misconception check: does raising the threshold always improve F1? (No — F1 trades precision against recall.)"),
    ("Board exercise 6.6 • Diagnose the curve", "Sketch three loss curves: (a) flat, (b) oscillating to NaN, (c) train↓ validation↑. Label diagnosis and fix for each.",
     "Worked example 6.12's table is the answer key. Draw all three from memory — exam questions describe symptoms and ask for the fix.",
     "Every ML practitioner's day starts with reading a loss curve. Learn the three signatures now.",
     "Misconception check: is a flat loss curve always 'learning rate too small'? (Could also be dead ReLUs or a disconnected layer.)"),
]
MYTHS = [
    ("Myth 6.1 • 'More neurons always means a better model'", "Depth and shape matter more than width. A well-shaped CNN with 1M parameters beats a flat MLP with 100M on images. Capacity must match data structure.",
     "The XOR lesson: one perceptron fails not from too few neurons but from the wrong architecture. Adding a hidden layer fixes it with almost no extra capacity."),
    ("Myth 6.2 • 'Neural networks need enormous data'", "Transfer learning (§7.3.1) and the Final Assignment prove otherwise: LoRA fine-tunes Qwen2.5-0.5B on a few thousand Nepali Q–A pairs. Data hunger depends on what you already know.",
     "Chapter 7's transfer lab: transfer learning wins by a mile at N = 100 labelled samples; from-scratch needs ~1000× more."),
    ("Myth 6.3 • 'Training accuracy is the score that matters'", "Training accuracy measures memorisation. Validation/cross-validated accuracy measures learning. k-fold cross-validation (§6.6.1) exists because one split lies.",
     "Overfitting is defined BY the gap between train and validation error — you cannot see it with training accuracy alone."),
    ("Myth 6.4 • 'Deep learning replaces feature engineering'", "Good features still decide outcomes. Bug prediction from raw commit logs needs sensible encodings; a CNN's early layers ARE learned feature engineering.",
     "Chapter 4's representation lesson returns: the same fact in five representations gives five different learning difficulties."),
    ("Myth 6.5 • 'AI = neural networks'", "Chapter 5's expert systems, Chapter 3's search, Chapter 2's agents are all AI. Neural networks are one tool — powerful for perception, weak at explicit explanation (DocByte's Why/How).",
     "The neuro-symbolic hybrid (§5.6, §6.7) combines rules and networks — the best of both."),
    ("Myth 6.6 • 'A trained network is done'", "Models drift: NCIT's ticket mix changes, server hardware upgrades, users change language. Deployment is the start of maintenance (§6.7), not the end.",
     "Drift detection, retraining schedules and evaluation on fresh data are lifecycle jobs — exactly like any other software component."),
]

TABLES = [
    ("Table 6.1 • Activation functions side by side", [
        ["Function", "Formula", "Range", "Derivative max", "Use"],
        ["Step", "1 if z≥0 else 0", "{0,1}", "0 (a.e.)", "Classic perceptron only"],
        ["Sigmoid", "1/(1+e⁻ᶻ)", "(0,1)", "0.25", "Binary output; saturates in depth"],
        ["Tanh", "(eᶻ−e⁻ᶻ)/(eᶻ+e⁻ᶻ)", "(−1,1)", "1", "Zero-centred RNN hidden states"],
        ["ReLU", "max(0,z)", "[0,∞)", "1 (z>0)", "Default for hidden layers"],
        ["Softmax", "eᶻᵢ/Σeᶻⱼ", "probabilities", "—", "Multi-class output layer"],
    ], "Memorise the derivative column: it explains vanishing gradients (Worked example 6.10) in one glance."),
    ("Table 6.2 • Loss functions side by side", [
        ["Loss", "Formula", "Task", "Gradient behaviour"],
        ["MSE", "½(y−ŷ)²", "Regression", "Linear in error; gentle near target"],
        ["MAE", "|y−ŷ|", "Regression (robust)", "Constant magnitude; sign only"],
        ["Binary CE", "−[y log ŷ + (1−y) log(1−ŷ)]", "Binary classification", "(ŷ−y) with sigmoid — unbounded penalty"],
        ["Categorical CE", "−Σ yᵢ log ŷᵢ", "Multi-class", "(ŷ−y) with softmax"],
    ], "CE's unbounded penalty is why confidently-wrong predictions produce the largest gradients — the model is pulled back hardest exactly when most wrong."),
    ("Table 6.3 • Optimisers side by side", [
        ["Optimiser", "Update idea", "Strength", "Weakness"],
        ["Vanilla GD", "w ← w − η∇L", "Simple, exact direction", "Oscillates in ravines; one η for all"],
        ["Momentum", "v ← βv + η∇L; w ← w − v", "Damps oscillation, accelerates", "Still one global η; overshoot"],
        ["RMSProp", "Per-weight scaled by 2nd moment", "Adapts per direction", "More hyper-parameters"],
        ["Adam", "1st + 2nd moment estimates", "Fast, robust default", "Can generalise slightly worse than tuned SGD+momentum"],
    ], "Start with Adam (it works); graduate to SGD+momentum with a schedule when you need the last 1%."),
]
GLOSSARY = [
    ("Glossary 6.1 • A–E", [
        ("Activation function", "φ(z) — the non-linearity applied to a neuron's weighted sum (step, sigmoid, tanh, ReLU, softmax)."),
        ("Adam", "Optimiser combining first- and second-moment estimates for per-parameter adaptive learning rates."),
        ("Backpropagation", "The chain rule applied layer-by-layer to compute ∂Loss/∂w for every weight."),
        ("Bias (b)", "Learnable offset that shifts a neuron's decision boundary; lets activation fire with zero inputs."),
        ("Cross-entropy", "Classification loss −Σ y log ŷ; unbounded penalty pairs with softmax."),
        ("Epoch", "One full pass over the training set."),
    ]),
    ("Glossary 6.2 • F–O", [
        ("Feedforward", "Architecture with no cycles: signals flow input → hidden → output only."),
        ("F1 score", "Harmonic mean of precision and recall: 2PR/(P+R)."),
        ("Gradient descent", "w ← w − η∇L — move weights opposite the loss gradient."),
        ("Learning rate (η)", "Step size of each gradient update; too small = slow, too large = divergence."),
        ("Loss function", "Measures the gap between prediction and target (MSE, cross-entropy)."),
        ("Momentum", "Optimizer that accumulates a velocity term to damp oscillation."),
        ("MSE", "Mean squared error ½(y−ŷ)² — the regression loss."),
        ("Overfitting", "Memorising training noise: low train error, high validation error."),
    ]),
    ("Glossary 6.3 • P–Z", [
        ("Perceptron", "Single-layer linear classifier with step activation; cannot learn XOR."),
        ("Precision", "TP/(TP+FP) — of predicted positives, how many are right?"),
        ("Recall", "TP/(TP+FN) — of actual positives, how many did we catch?"),
        ("Regularisation", "Any technique that fights overfitting: L1, L2, dropout, early stopping, batch norm."),
        ("ReLU", "max(0, z) — the modern default activation; derivative exactly 1 for z>0."),
        ("Softmax", "Turns logits into a probability distribution over classes."),
        ("Underfitting", "Model too simple: high train AND validation error."),
        ("Weight decay", "L2 regularisation — shrinks weights, penalises complexity."),
    ]),
]
LABPREP = [
    ("Lab prep 6.1 • What you will build", "Two 75-minute notebooks, numpy only. Lab 1 (Neural Networks from Scratch): train_perceptron, forward, backward, train_mlp on XOR, gd_step and adam_step. Lab 2 (Bug Prediction): confusion_matrix with precision/recall/F1, k_fold_indices and cross_validate, then L2 and dropout on a bug predictor for source files.",
     "Every function is written in full from the lecture steps; the check names the first thing that is wrong and animates what your code did.",
     "Bring the slides of §6.3.4 (perceptron rule), §6.4.1 (backprop by hand), §6.5 (Adam's five lines) and §6.6 (metrics) — the functions are those slides in code.",
     "Misconception: 'the check failed, so the whole function is wrong'. Read its message: it names one line (for example a missing bias update)."),
    ("Lab prep 6.2 • Common pitfalls & fixes", "Five bugs that eat lab marks: (1) updating the perceptron bias with x instead of 1; (2) computing hidden δ with weights already updated; (3) using row totals for precision (it is the column); (4) forgetting Adam's bias correction m/(1 − β₁ᵗ); (5) dropping units at test time.",
     "Each pitfall maps to a slide: the perceptron trace (§6.3.4), backprop by hand (§6.4.1), the confusion matrix (§6.6.1), Adam (§6.5.2), dropout (§6.4.3).",
     "Write the fix list on paper BEFORE the lab; tick each one as you verify it in code.",
     "Misconception: 'more hidden neurons will fix it'. No — a shape or sign error stays wrong at any size."),
    ("Lab prep 6.3 • From lab to exam", "The lab is exam revision: the perceptron trace is the most-asked Chapter 6 calculation, the backprop step is the classic long answer, and the confusion matrix question appeared in Fall 2025.",
     "Write in your notebook: the final perceptron weights, one backprop step with numbers, the per-class metrics and the cross-validated mean ± spread.",
     "Peer-review swap: trade notebooks and find the other person's overfitting signature in Lab 2.",
     "Misconception: 'the reflection questions are busywork'. They are the exam's 'explain why' questions."),
]

EXAMPREP = [
    ("Exam practice 6.1 • Define and illustrate", "Q: Define a neuron and illustrate with a diagram. (6 marks)",
     "Definition: computational unit computing a = φ(Σwᵢxᵢ + b). Diagram: inputs x₁..xₙ → weights wᵢ → summing junction with bias b → activation φ → output. Label every part; 1 mark per labelled part + 2 for the equation.",
     "Examiners award marks for LABELLED diagrams — an unlabelled sketch loses half the marks."),
    ("Exam practice 6.2 • Compare and contrast", "Q: Compare sigmoid, tanh and ReLU activations. When would you choose each? (8 marks)",
     "Sigmoid: (0,1), saturates, derivative ≤0.25 → binary output only. Tanh: (−1,1), zero-centred → RNN hidden states. ReLU: unbounded above, derivative 1 for z>0 → default hidden layer; dead-neuron risk. 2 marks per function + 2 for the choice rationale.",
     "'Compare' questions want a table or parallel bullets — parallel structure earns full marks."),
    ("Exam practice 6.3 • Calculate", "Q: A perceptron has w=(0.5,−0.2), b=0.1, step activation. Compute the output for x=(1,1) and x=(1,0). (4 marks)",
     "z₁ = 0.5−0.2+0.1 = 0.4 → step → 1. z₂ = 0.5+0+0.1 = 0.6 → 1. Show z first, then the activation; marks split 2+2.",
     "Always show the weighted sum before the activation — the method marks live there."),
    ("Exam practice 6.4 • Explain why", "Q: Explain why a single-layer perceptron cannot learn XOR and how an MLP fixes it. (6 marks)",
     "XOR is not linearly separable (draw the 2×2 grid: positives on the off-diagonal). A single layer draws ONE straight boundary → impossible. MLP: hidden layer draws multiple boundaries; composition carves the non-linear region. Backprop finds the weights. 2+2+2.",
     "Draw the grid — a picture earns the separability marks instantly."),
    ("Exam practice 6.5 • Evaluate", "Q: Given a confusion matrix, compute precision, recall, F1 and advise on the threshold for a bug-prediction system. (8 marks)",
     "Worked example 6.7 is the template: state formulas, substitute, interpret. Advice: missed bugs are costly → favour recall → lower threshold; report F1 as the balance. 2 marks per metric + 2 for justified advice.",
     "'Advise' questions want a recommendation WITH a reason — the reason earns the mark."),
    ("Exam practice 6.6 • Long answer", "Q: Describe the complete training loop of a neural network, including forward pass, loss, backward pass and weight update. (10 marks)",
     "Forward: z = Wx+b, a = φ(z), ŷ. Loss: L(ŷ,y). Backward: chain rule → ∂L/∂w for every weight. Update: w ← w − η·∂L/∂w (or momentum/Adam variant). Loop over batches/epochs; monitor validation. 2 marks per stage + 2 for the loop/monitoring.",
     "Long answers are mark schemes in prose — one paragraph per named stage, in order."),
]
HISTORY = [
    ("Timeline 6.1 • From perceptron to deep learning", [
        ("1943", "McCulloch & Pitts: first mathematical neuron."),
        ("1958", "Rosenblatt's Perceptron — hardware + learning rule; the first AI hype wave."),
        ("1969", "Minsky & Papert prove single-layer perceptrons cannot do XOR — funding freezes (AI Winter I)."),
        ("1986", "Rumelhart, Hinton & Williams popularise backpropagation — MLPs return."),
        ("1998", "LeCun's LeNet-5 reads cheque digits with CNNs — deployed commercially at scale."),
        ("2012", "AlexNet wins ImageNet by a huge margin — GPU deep learning begins."),
        ("2015–2017", "ResNet, mature LSTM/GRU, Transformer ('Attention is All You Need', 2017)."),
        ("2020s", "Pretrained foundation models + LoRA/transfer — the Final Assignment's world."),
    ], "Each winter was over-promising meeting under-delivered compute/data. The revival came from three forces meeting: data, GPUs, better training (backprop + init + optimisers)."),
    ("Timeline 6.2 • Why the same ideas keep returning", [
        ("Perceptron (1958)", "Single layer, step activation, perceptron rule — fails on XOR."),
        ("MLP (1986)", "Hidden layers + backprop — the XOR fix; still the workhorse for tabular data."),
        ("CNN (1998→)", "Weight sharing for grids — the cracked-screen photo's answer (§7.1)."),
        ("RNN/LSTM (1997→)", "Gated memory for sequences — server-load forecasting (§7.2)."),
        ("Transfer (2018→)", "Freeze + fine-tune pretrained weights — LoRA in the Final Assignment (§7.3.1)."),
    ], "The pattern: a limitation kills the hype, the fix is a structural change (more layers, sharing, gates, transfer), then deployment proves it. Exam answer gold for 'describe the cycle of AI progress'."),
]

APPLICATIONS = [
    ("Applications 6.1 • ML across the software lifecycle", [
        ("Requirements", "Topic modelling of user feedback clusters feature requests (unsupervised)."),
        ("Design", "Load forecasting sizes server fleets before launch (§7.2.4 preview)."),
        ("Development", "LLM code completion; bug prediction from commit history (§6.7)."),
        ("Testing", "Test-case prioritisation; flaky-test detection from run logs."),
        ("Deployment", "Anomaly detection on live traffic; drift monitoring."),
        ("Maintenance", "Ticket clustering routes help-desk load (the BugNet story)."),
    ], "Map one NCIT system you have used onto this table — that mapping is a first-class exam answer and a portfolio line."),
    ("Applications 6.2 • Careers that run on this chapter", [
        ("ML engineer", "Trains and evaluates models — this chapter is the interview baseline."),
        ("Data scientist", "Framing, metrics (§6.6), honest evaluation — precision/recall questions are guaranteed."),
        ("MLOps engineer", "Training pipelines, drift, retraining schedules (§6.7 lifecycle)."),
        ("Product/SE lead", "Choosing rule vs model vs hybrid (DocByte vs BugNet) — the architecture decision skill."),
    ], "Every role above is asked about backprop, overfitting and metrics. The chapter is role-agnostic on purpose."),
    ("Applications 6.3 • Case study: BugNet at NCIT (the story so far)", [
        ("Problem", "Help-desk tickets arrive faster than juniors can triage; Bikram Dai's knowledge left with him."),
        ("Data", "10 years of tickets: text, module, severity, resolution time — tabular + text features."),
        ("Model", "MLP on engineered features (Ch 6) → CNN on screenshots (Ch 7) → LSTM on load series (Ch 7)."),
        ("Evaluation", "Precision/recall/F1 per module class; 5-fold CV; threshold set by cost of missed bugs."),
        ("Outcome", "Routine tickets auto-triaged; humans handle escalations — the §6.7 human-in-the-loop lesson."),
    ], "Retell this case in 60 seconds from memory — it is the narrative spine of the exam's scenario questions."),
]
MISTAKES = [
    ("Common mistake 6.1 • 'Accuracy is the metric'", "On imbalanced data accuracy flatters the model. Worked example 6.7 shows 92% accuracy hiding 6 escaped bugs; a 1%-positive fraud set gives 99% accuracy with recall 0.",
     "Always report precision, recall and F1 alongside accuracy; choose the threshold from the COST of each error type, not from a default 0.5."),
    ("Common mistake 6.2 • 'Bigger model, better result'", "Capacity must match data structure. A flat MLP on raw pixels underperforms a small CNN; an over-parameterised model on 200 tickets memorises noise.",
     "Start small, measure, then add capacity where the error lives (Worked example 6.9's parameter count is the budget view)."),
    ("Common mistake 6.3 • 'One train/test split is enough'", "A single split can land on an easy or hard slice by luck; you cannot see variance.",
     "Use k-fold cross-validation (§6.6.1) — the spread across folds is your first stability check."),
    ("Common mistake 6.4 • 'The loss curve is decoration'", "The curve is the diagnostic: flat = η too small or dead layers; oscillating/NaN = η too large; train↓ validation↑ = overfitting (Worked example 6.12).",
     "Log train AND validation loss every epoch; diagnose before you tune anything else."),
]

FORMULAS = [
    ("Formula sheet 6.1 • The six you must own", [
        ("Neuron", "z = Σ wᵢxᵢ + b;  a = φ(z)"),
        ("Sigmoid / ReLU", "σ(z) = 1/(1+e⁻ᶻ);  ReLU(z) = max(0, z)"),
        ("Perceptron rule", "w ← w + η(y − ŷ)x on misclassification only"),
        ("MSE / Binary CE", "L = ½(y−ŷ)²;  L = −[y log ŷ + (1−y) log(1−ŷ)]"),
        ("GD / Momentum / Adam", "w ← w − η∇L;  v ← βv + η∇L, w ← w − v;  Adam: adaptive per-weight steps"),
        ("Metrics", "Precision = TP/(TP+FP);  Recall = TP/(TP+FN);  F1 = 2PR/(P+R)"),
    ], "Memorise the left column names, derive the right column on demand. Every formula here appeared as a worked example (Worked examples 6.1–6.12) — if you can do the worked example, you can reproduce the formula."),
    ("Formula sheet 6.2 • Shapes and counts", [
        ("Layer output", "h = σ(Wx + b): W is (hidden × input)"),
        ("MLP parameters", "Σ (in × out + out) over all connections"),
        ("Conv output (preview)", "O = ⌊(I + 2P − K)/S⌋ + 1  (Chapter 7, §7.1.2)"),
        ("RNN recurrence (preview)", "hₜ = φ(W_hh hₜ₋₁ + W_xh xₜ)  (Chapter 7, §7.2.1)"),
        ("Cross-entropy gradient", "∂L/∂z = ŷ − y (with softmax)"),
        ("Vanishing factor", "σ'(z) ≤ 0.25 → depth-d factor ≤ 0.25ᵈ"),
    ], "The two preview rows are the bridge to Chapter 7 — learn them now and the CNN/RNN shape questions are half-done before they start."),
]

INTERVIEW = [
    ("Interview drill 6.1 • The 60-second answers", [
        ("What is backpropagation?", "The chain rule applied layer-by-layer to compute ∂Loss/∂w; it seeds gradient descent. One sentence + one diagram."),
        ("Why does XOR need a hidden layer?", "It is not linearly separable; one straight boundary cannot split the off-diagonal class. Hidden neurons compose multiple boundaries."),
        ("Precision vs recall?", "Precision: of predicted positives, how many are right. Recall: of actual positives, how many did we catch. F1 balances them."),
        ("When would you NOT use a neural network?", "Tiny data, hard audit requirements, or when explicit rules explain better (DocByte, Chapter 5)."),
    ], "Practise each answer in 60 seconds aloud. Interviewers score clarity and structure, not length."),
    ("Interview drill 6.2 • The design questions", [
        ("Design bug prediction from commit logs.", "Features: churn, author tenure, file size, test coverage. Labels: post-release defects. Model: MLP/GBM baseline first; evaluate with recall-focused metrics; monitor drift."),
        ("Your model overfits. What do you try?", "More/augmented data → regularisation (L2, dropout) → simpler model → early stopping → CV to verify. In that order, measuring each."),
        ("How do you choose a threshold?", "From the cost matrix of FP vs FN, not from 0.5 by default; show the precision-recall trade-off curve."),
        ("Rule engine or neural net for licence compliance?", "Rules — auditable, exact, cheap to change. Neural nets earn their keep on perception/patterns (the DocByte vs BugNet lesson)."),
    ], "Design questions reward structure: restate the problem → data → baseline → evaluation → risks. Always name the metric before the model."),
]

PROJECTS = [
    ("Project 6.1 • Mini capstone: ticket triage", "Build BugNet-lite: classify 500 NCIT-style tickets (you can synthesise them) into 3 severity classes with an MLP. Deliverables: architecture diagram, train/val curves, confusion matrix, F1 per class, one diagnosis paragraph.",
     "This is Lab 06 extended — the same pipeline the Final Assignment generalises to text."),
    ("Project 6.2 • Mini capstone: load forecaster", "Forecast next-day server load from 90 days of synthetic load curves with a small MLP or (Chapter 7) an LSTM. Deliverables: windowing choice, MSE/MAE report, one overfitting experiment (Experiment 4 style).",
     "The windowing decision (many→one vs many→many) is the §7.2.4 concept in miniature."),
]
from html import escape


def _tbl(rows):
    """Render a list-of-rows (first row = header) as a styled table."""
    head = rows[0]
    h = "".join(f"<th>{escape(str(c))}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{escape(str(c))}</td>" for c in row) + "</tr>" for row in rows[1:])
    return f'<div class="c2-table-wrap"><table class="c2-table"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def _kv(pairs):
    """Render (label, text) pairs as a two-column table."""
    rows = [["", ""]] + [[t, d] for t, d in pairs]
    return _tbl(rows)



def _n(say, example, analogy, ask, answer, myth, transition):
    return render_notes(note(say, example, analogy, ask, answer, myth, transition))


def _slide(title, body, notes, demo=""):
    return {"title": title, "body": body, "notes": notes, "demo": demo}


def _reading_md(title, body):
    return None  # depth reading handled by apply_reading fallback; expansion slides rely on notes


WE_TITLES = [
    ("Worked example 6.1 • One neuron by hand (sigmoid)", WE1),
    ("Worked example 6.2 • ReLU and the dead-neuron case", WE2),
    ("Worked example 6.3 • Perceptron rule on AND", WE3),
    ("Worked example 6.4 • Why XOR breaks the perceptron", WE4),
    ("Worked example 6.5 • One gradient step by hand", WE5),
    ("Worked example 6.6 • Cross-entropy by hand", WE6),
    ("Worked example 6.7 • Confusion matrix → all metrics", WE7),
    ("Worked example 6.8 • Momentum update by hand", WE8),
    ("Worked example 6.9 • Counting MLP parameters", WE9),
    ("Worked example 6.10 • Vanishing gradients table", WE10),
    ("Worked example 6.11 • Dropout: train vs inference", WE11),
    ("Worked example 6.12 • Diagnose the loss curve", WE12),
]


def build_ch6_worked_examples():
    """Twelve hand-computation slides, one per worked example (WE1-WE12)."""
    out = []
    for title, body in WE_TITLES:
        out.append(_slide(title, body, _n(
            f"{title} - walk the table row by row before revealing the final answer.",
            "Each worked example mirrors a calculation that appears in the exam.",
            "Hand computation is the exam's native language - practise it until it is automatic.",
            "Predict the next row before reading it.",
            "Check the table, then redo the calculation from scratch without looking.",
            "Memorising the final number without the method loses most of the marks.",
            "Carry this technique into the drills and board exercises.",
        )))
    return out


def build_ch6_drills():
    """Six five-question MCQ drill banks (Drills 6.A-6.F)."""
    out = []
    for title, intro, items in DRILLS + DRILLS2:
        out.append(_slide(title, quiz(intro, items), _n(
            f"{title} - fingers-vote first, then reveal each answer and its explanation.",
            "The drills mirror Pokhara University short-question style.",
            "Five questions per drill: quick recall, then application.",
            "Which question tripped you up?",
            "Re-read the explanation, then retry the drill from memory.",
            "Getting the answer is not enough - explain why the distractors are wrong.",
            "Move to the next drill bank.",
        ), demo="quiz"))
    return out


def build_ch6_board():
    """Six board-exercise slides."""
    out = []
    for title, prompt, answer, insight, myth in BOARD:
        body = (
            f'<div class="k6-story"><strong>Board task.</strong> {prompt}</div>'
            f'<div class="c2-callout tip"><strong>Model answer.</strong> {answer}</div>'
            f'<div class="c2-callout"><strong>Insight.</strong> {insight}</div>'
            f'<div class="c2-callout warn"><strong>Misconception check.</strong> {myth}</div>'
        )
        out.append(_slide(title, body, _n(
            f"{title} - let students attempt on paper first, then compare.",
            "Board exercises are the exam's draw/explain/calculate questions in miniature.",
            "Paper first, discussion second - the struggle is where learning happens.",
            "What would you add to the model answer for full marks?",
            "The model answer above; marks follow the labelled parts and reasoning.",
            "Copying the answer without reproducing it loses the method marks.",
            "Keep this exercise in mind for long-answer questions.",
        )))
    return out


def build_ch6_myths_tables():
    """Six myth-busting slides and three comparison-table slides."""
    out = []
    for title, claim, truth in MYTHS:
        body = (
            f'<div class="k6-story"><strong>{title}</strong></div>'
            f'<div class="c2-callout warn"><strong>The myth.</strong> {claim}</div>'
            f'<div class="c2-callout tip"><strong>The reality.</strong> {truth}</div>'
        )
        out.append(_slide(title, body, _n(
            f"{title} - ask the class to vote myth or reality first.",
            "Each myth is a real misconception students arrive with.",
            "Naming the myth makes it stick; the reality replaces it.",
            "Have you believed one of these before today?",
            "The reality above; be able to state why the myth is wrong.",
            "Myths persist because they are partly true - know the boundary.",
            "On to the comparison tables.",
        )))
    for title, rows, footnote in TABLES:
        body = _tbl(rows) + f'<p class="c2-small">{footnote}</p>'
        out.append(_slide(title, body, _n(
            f"{title} - read the table columns aloud, then cover it and recall.",
            "Comparison tables are the exam's compare-and-contrast format.",
            "Tables compress a whole section into one glance.",
            "Which row would you add from your own experience?",
            "The table above; the footnote is the exam-ready summary.",
            "Memorising rows without the reasoning column loses the marks.",
            "Use these tables as your revision index.",
        )))
    return out


def build_ch6_glossary_lab_exam():
    """Glossary, lab-prep, exam-practice, formula, history, applications, mistakes, interview and project slides."""
    out = []
    for title, rows in GLOSSARY:
        body = _tbl([["Term", "Definition"]] + [list(r) for r in rows])
        out.append(_slide(title, body, _n(
            f"{title} - the exam vocabulary list.",
            "Each term maps to a slide in the deck.",
            "Definitions are the exam's define-questions.",
            "Define three terms aloud without looking.",
            "The definitions above.",
            "Reciting without understanding fails application questions.",
            "Next glossary block.",
        )))
    for title, intro, point1, point2, myth in LABPREP:
        body = (
            f'<p class="c2-lead">{intro}</p>'
            f'<div class="c2-callout tip"><strong>{point1}</strong></div>'
            f'<div class="c2-callout tip"><strong>{point2}</strong></div>'
            f'<div class="c2-callout warn"><strong>Misconception.</strong> {myth}</div>'
        )
        out.append(_slide(title, body, _n(
            f"{title} - walk the lab steps before the session.",
            "Lab prep prevents the classic mark-losing bugs.",
            "Each step exists because a real pipeline needs it.",
            "Which step would you skip under time pressure? (None.)",
            "The steps above; the misconception column is the rubric.",
            "Skipping prep is the most expensive shortcut in the lab.",
            "Exam practice next.",
        )))
    for title, question, answer, insight in EXAMPREP:
        body = (
            f'<div class="k6-story"><strong>{question}</strong></div>'
            f'<div class="c2-callout tip"><strong>Model answer.</strong> {answer}</div>'
            f'<div class="c2-callout"><strong>Marking insight.</strong> {insight}</div>'
        )
        out.append(_slide(title, body, _n(
            f"{title} - attempt closed-book first, then compare.",
            "Exam-practice slides are the written exam's question types.",
            "Marks are shown so students can budget time.",
            "How many marks would you award for a partial answer?",
            "The model answer; partial credit follows the mark split.",
            "Writing only the final answer loses method marks.",
            "History and applications next.",
        )))
    for title, rows, footnote in FORMULAS:
        body = _tbl([["Concept", "Formula"]] + [list(r) for r in rows]) + f'<p class="c2-small">{footnote}</p>'
        out.append(_slide(title, body, _n(
            f"{title} - cover the right column and test recall.",
            "These are the formulas the exam expects you to reproduce.",
            "Derive each from the weighted sum when in doubt.",
            "Which formula would you forget under pressure?",
            "The sheet above; the footnote is the memory hook.",
            "Memorising without deriving fails show-your-working questions.",
            "Interview and project slides close the chapter.",
        )))
    for title, rows, footnote in HISTORY:
        body = _tbl([["Year / Era", "Milestone"]] + [list(r) for r in rows]) + f'<p class="c2-small">{footnote}</p>'
        out.append(_slide(title, body, _n(
            f"{title} - history explains current practice.",
            "Know the two AI winters and what ended each.",
            "Dates are low-mark but easy points.",
            "Which era would you expand into a long answer?",
            "The timeline above.",
            "History without the mechanism is trivia.",
            "Applications next.",
        )))
    for title, rows, footnote in APPLICATIONS:
        body = _tbl([["Aspect", "Detail"]] + [list(r) for r in rows]) + f'<p class="c2-small">{footnote}</p>'
        out.append(_slide(title, body, _n(
            f"{title} - map one NCIT system onto this table.",
            "Applications show the syllabus in industry.",
            "Each row is a portfolio line.",
            "Which application would you demo in an interview?",
            "The table above.",
            "Listing applications without the metric is half an answer.",
            "Mistakes and interview drills close the chapter.",
        )))
    for title, claim, truth in MISTAKES:
        body = (
            f'<div class="k6-story"><strong>{title}</strong></div>'
            f'<div class="c2-callout warn"><strong>The mistake.</strong> {claim}</div>'
            f'<div class="c2-callout tip"><strong>The fix.</strong> {truth}</div>'
        )
        out.append(_slide(title, body, _n(
            f"{title} - the mistake and its fix.",
            "Each mistake is a real mark-losing pattern.",
            "Naming the mistake makes it stick.",
            "Have you made this mistake in a lab?",
            "The fix above.",
            "Knowing the mistake is not enough - avoid it in practice.",
            "Interview drills next.",
        )))
    for title, rows, footnote in INTERVIEW:
        body = _tbl([["Question", "Answer"]] + [list(r) for r in rows]) + f'<p class="c2-small">{footnote}</p>'
        out.append(_slide(title, body, _n(
            f"{title} - practise each answer in 60 seconds aloud.",
            "Interview questions reward structure, not length.",
            "Restate, data, baseline, evaluation, risks.",
            "Which question would you add?",
            "The drill above.",
            "Memorising answers without understanding fails follow-ups.",
            "Project briefs close the chapter.",
        )))
    for title, brief, deliverables in PROJECTS:
        body = (
            f'<div class="k6-story"><strong>{brief}</strong></div>'
            f'<div class="c2-callout tip"><strong>Deliverables.</strong> {deliverables}</div>'
        )
        out.append(_slide(title, body, _n(
            f"{title} - the mini capstone brief.",
            "Projects extend the labs into portfolio work.",
            "Deliverables mirror real ML project reports.",
            "Which project would you extend further?",
            "The brief above.",
            "Scope creep kills projects - deliver the brief first.",
            "End of Chapter 6 expansion.",
        )))
    return out


# ---------------------------------------------------------------------------
# Depth readings for the expansion slides (type-specific templates)
# ---------------------------------------------------------------------------

_TEMPLATES = {
    "Worked example": lambda t: f"**{t}**\n\nWork the calculation by hand first — write every line before checking the slide. Reproduce it from memory before the exam.\n\n?? Which line would you compute differently if the numbers changed? || The method never changes — only the substitution. That is the point of a worked example.",
    "Drill": lambda t: f"**{t}**\n\nPredict every answer before clicking. The explanation after each question is the study material — read why the distractors are wrong, not just why the answer is right.\n\n?? Which question tripped you up? || Re-read its explanation, then retry the drill from memory.",
    "Board exercise": lambda t: f"**{t}**\n\nAttempt on paper first, then compare with the model answer. The struggle of producing the answer is where the learning happens.\n\n?? What would you add to the model answer for full marks? || The labelled parts and the reasoning — examiners mark method, not just the final result.",
    "Myth": lambda t: f"**{t}**\n\nVote myth or reality with the class first, then read the reality. Naming a misconception makes it stick.\n\n?? Have you believed one of these before today? || Most students have — that is why the myth survives.",
    "Table": lambda t: f"**{t}**\n\nRead the table columns aloud, then cover it and recall. Comparison tables are the exam's compare-and-contrast format.\n\n?? Which row would you add from your own experience? || A row you add yourself is a row you will never forget.",
    "Glossary": lambda t: f"**{t}**\n\nDefine three terms aloud without looking. The glossary is the exam vocabulary list — each term maps to a slide in the deck.\n\n?? Which term is hardest to define in one sentence? || The one you skip is the one the exam asks.",
    "Lab prep": lambda t: f"**{t}**\n\nWalk the checklist before the lab session. Each step exists because a real pipeline needs it; the misconception column is the grading rubric.\n\n?? Which step would you skip under time pressure? || None — skipping prep is the most expensive shortcut in the lab.",
    "Exam practice": lambda t: f"**{t}**\n\nAttempt closed-book first, then compare with the model answer and the marking insight. Marks show how much depth the written exam expects.\n\n?? How many marks would you award for a partial answer? || Follow the mark split: method marks need the working, not just the result.",
    "Formula sheet": lambda t: f"**{t}**\n\nCover the formula column and test recall; derive each formula from the weighted sum when in doubt.\n\n?? Which formula would you forget under pressure? || Derive it once from first principles and it becomes yours.",
    "Timeline": lambda t: f"**{t}**\n\nLink each era to the technique it introduced — history explains current practice.\n\n?? Which era would you expand into a long answer? || The one whose mechanism you can draw.",
    "Applications": lambda t: f"**{t}**\n\nMap one NCIT system onto this table — that mapping is a first-class exam answer.\n\n?? Which application would you demo in an interview? || The one whose metric column you can defend.",
    "Common mistake": lambda t: f"**{t}**\n\nRead the mistake, then the fix. Naming a mistake makes it stick; avoiding it in practice is the only real cure.\n\n?? Have you made this mistake in a lab? || If yes, write the fix on your lab notebook cover.",
    "Interview drill": lambda t: f"**{t}**\n\nPractise each answer in 60 seconds aloud. Interviewers score structure and trade-offs, not jargon density.\n\n?? Which question would you add? || The one your next interview will actually ask.",
    "Project": lambda t: f"**{t}**\n\nRead the brief, then the deliverables. Scope creep kills projects — deliver the brief first, extend later.\n\n?? Which project would you extend further? || The one that maps to your portfolio goal.",
}


def _attach_readings(slides):
    for s in slides:
        if s.get("reading"):
            continue
        title = s["title"]
        for prefix, tmpl in _TEMPLATES.items():
            if title.startswith(prefix):
                s["reading"] = tmpl(title)
                break
        else:
            s["reading"] = f"**{title}**\n\nStudy this slide, close it, and recall its key points from memory.\n\n?? What is the one idea here you must be able to explain aloud? || If you cannot explain it simply, you do not own it yet."
    return slides


def build_chapter6_expansion():
    """All Chapter 6 expansion slides in teaching order, each with a depth reading."""
    return _attach_readings(
        build_ch6_worked_examples()
        + build_ch6_drills()
        + build_ch6_board()
        + build_ch6_myths_tables()
        + build_ch6_glossary_lab_exam()
    )

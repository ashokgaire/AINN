"""Chapter 6 (Artificial Neural Networks) interactive deck: BugNet — the NCIT help desk learns from data.

Story continuation: DocByte (Chapter 5) proved that explicit rules shine when experts can state them —
and fail exactly where they cannot (pixels, speech, noisy bug patterns). In Chapter 6 NCIT stops writing
rules and starts *learning* them: BugNet trains on 10 years of help-desk tickets.

Covers 100% of the Pokhara University CMP 342 syllabus (12 lecture hours):
  6.1 Introduction to Machine Learning
  6.2 Types of Machine Learning (6.2.1 Supervised, 6.2.2 Unsupervised, 6.2.3 Reinforcement)
  6.3 Introduction to Neural Network (6.3.1 Biological inspiration, 6.3.2 Structure of a Neuron,
      6.3.2.1 ANN, 6.3.2.2 weights/biases/activations, 6.3.3 Architectures: feedforward/convolution/
      recurrent, 6.3.4 Perceptrons: single layer, MLP, backpropagation)
  6.4 Training Neural Network (6.4.1 Forward & backward propagation, 6.4.2 Loss functions: MSE &
      cross-entropy, 6.4.3 Regularization: over/underfitting, L1, L2, Dropout, BatchNorm)
  6.5 Neural Network Optimization Techniques (6.5.1 Gradient Descent, 6.5.2 Adam)
  6.6 Model Evaluation (6.6.1 Cross-validation & confusion matrix, 6.6.2 Precision/recall/F1)
  6.7 Neural Networks in Software Engineering (testing & debugging, code generation, maintenance)

Reuses chapter2_deck helpers (mcq, note, quiz, render_notes, sim), section_break, and
scripts/chapter2/js/{00_common,01_sprites,70_teaching}.js plus chapter5.css (k5-sim-panel).
"""

from pathlib import Path

from chapter2_deck import mcq, note, quiz, render_notes, sim
from section_break import section_break
from chapter6_expansion import build_chapter6_expansion
from chapter6_refine import improve_readings, organise, refined_slides

SCRIPTS = Path(__file__).resolve().parent
SHARED_JS = ["00_common.js", "01_sprites.js", "70_teaching.js"]


def chapter6_assets():
    """Return (css, js): shared Chapter 2 toolkit, Chapter 5 panels, then Chapter 6 files."""
    read = lambda p: p.read_text(encoding="utf-8")
    css = [SCRIPTS / "chapter2" / "chapter2.css", SCRIPTS / "chapter5" / "chapter5.css", SCRIPTS / "chapter6" / "chapter6.css"]
    js = [SCRIPTS / "chapter2" / "js" / name for name in SHARED_JS] + sorted((SCRIPTS / "chapter6" / "js").glob("*.js"))
    return "\n".join(map(read, css)), "\n".join(map(read, js))


SECTIONS = [
    ("6.1", "Introduction to ML"),
    ("6.2", "Types of ML"),
    ("6.3", "Neural Networks"),
    ("6.4", "Training"),
    ("6.5", "Optimization"),
    ("6.6", "Evaluation"),
    ("6.7", "SE Applications"),
]


# ---------------------------------------------------------------------------
# Slide Bodies
# ---------------------------------------------------------------------------

COVER = """
<div class="c2-cover">
  <div>
    <p class="c2-lead">In Chapter 5, <strong>DocByte</strong> answered with rules a human expert could write. Today the rules run out — pixels, speech and noisy bug patterns cannot be captured in IF–THEN sentences. So NCIT builds <strong>BugNet</strong>: a neural network that <em>learns</em> the patterns from 10 years of help-desk tickets.</p>
    <div class="c2-pills"><span class="c2-pill">12 lecture hours</span><span class="c2-pill">6 interactive experiments</span><span class="c2-pill">section checkpoints</span><span class="c2-pill">one continuous story</span></div>
    <p class="c2-small">CMP 342 · Pokhara University · NCIT BE Software Engineering · Chapter 6 of 7</p>
  </div>
  <div class="c2-cover-map">
    <div><b>6.1</b> Introduction to Machine Learning</div>
    <div><b>6.2</b> Types of ML (supervised / unsupervised / RL)</div>
    <div><b>6.3</b> Neurons, ANN &amp; Architectures</div>
    <div><b>6.4</b> Training: propagation, loss, regularization</div>
    <div><b>6.5</b> Optimization: GD &amp; Adam</div>
    <div><b>6.6–6.7</b> Evaluation &amp; SE applications</div>
  </div>
</div>
"""

STORY = """
<div class="k6-story">
  <p class="k5-kicker">Chapter 6 Continuous Story · From Rules to Learning</p>
  <p class="c2-lead" style="margin:0"><strong>Bikram Dai's parting lesson:</strong> "DocByte is brilliant — as long as the fault fits a rule I can write. But last month a student brought a laptop with a <em>cracked screen</em>. No rule I ever wrote could recognise that from a photo. If the pattern cannot be written down, it must be <strong>learned</strong>."</p>
</div>
<div class="k6-grid-3 k5-grid-3">
  <div class="k5-pill-card"><h4>What changed from Chapter 5</h4><p>DocByte stored <strong>explicit rules</strong>. BugNet stores <strong>numerical weights</strong> learned from data — nobody can read them back as rules, but they generalise to inputs no human could describe.</p></div>
  <div class="k5-pill-card amber"><h4>The new data</h4><p>NCIT's help desk has <strong>10 years of tickets</strong>: fault descriptions, resolutions, server-load logs. Data NCIT already owns becomes the training set.</p></div>
  <div class="k5-pill-card blue"><h4>What you will build</h4><p>Every experiment in this chapter is a working BugNet component: a triage game, a live neuron, an XOR trainer, an overfitting lab, an optimizer race and an evaluation bench.</p></div>
</div>
<div class="c2-callout tip"><strong>Ask the class:</strong> Which NCIT jobs could DocByte never do — and why is "learn from examples" the right answer for those?</div>
"""
ROUTE = """
<p class="c2-lead"><strong>Syllabus aim:</strong> design, implement and evaluate neural networks — and apply them to software testing and debugging (§6.7).</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Hour</th><th>Syllabus Section</th><th>BugNet Milestone</th><th>Hands-on Activity</th></tr></thead>
<tbody>
<tr><td>1–2</td><td><strong>6.1</strong> Introduction to ML<br><strong>6.2</strong> Types of ML</td><td>Sort NCIT jobs into supervised / unsupervised / RL</td><td>Exp 1: ML Triage game</td></tr>
<tr><td>3–5</td><td><strong>6.3</strong> Neural Network (6.3.1–6.3.4)</td><td>From biological neuron to MLP; XOR breaks the single-layer perceptron</td><td>Exp 2: Live neuron · Exp 3: Backprop trainer</td></tr>
<tr><td>6–8</td><td><strong>6.4</strong> Training<br><strong>6.5</strong> Optimization</td><td>Loss functions, regularization, GD vs momentum vs Adam</td><td>Exp 4: Overfitting lab · Exp 5: Optimizer race</td></tr>
<tr><td>9–12</td><td><strong>6.6</strong> Evaluation<br><strong>6.7</strong> SE applications</td><td>Judge BugNet honestly: precision, recall, F1; where NNs help software engineering</td><td>Exp 6: Evaluation bench + Summary</td></tr>
</tbody></table></div>
<div class="c2-callout"><strong>One sentence to remember:</strong> A neural network is a stack of <strong>learnable weighted sums + non-linear activations</strong>; training is just <strong>gradient descent</strong> moving those weights until the <strong>loss</strong> stops falling.</div>
"""

ML_INTRO = """
<p class="c2-lead"><strong>Machine learning</strong> is the study of programs that <em>improve a performance measure with experience</em> (Tom Mitchell) — instead of having every rule written by a human, the <strong>weights</strong> are fitted from data.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th></th><th>Chapter 5: DocByte (expert system)</th><th>Chapter 6: BugNet (machine learning)</th></tr></thead>
<tbody>
<tr><td><strong>Knowledge lives in</strong></td><td>Human-written IF–THEN rules</td><td>Numerical weights learned from examples</td></tr>
<tr><td><strong>Can explain "Why?"</strong></td><td>Yes — rule trace</td><td>Harder — needs interpretation methods (§6.7)</td></tr>
<tr><td><strong>Handles raw pixels / speech</strong></td><td>No — rules cannot be written</td><td><strong>Yes</strong> — that is the whole point</td></tr>
<tr><td><strong>Data needed</strong></td><td>Expert interviews (small)</td><td>Many labelled examples (or clever tricks: §7.3.1)</td></tr>
<tr><td><strong>Failure mode</strong></td><td>Brittle outside its rules</td><td>Overfits, biased data → biased model</td></tr>
</tbody></table></div>
<div class="k5-grid-2">
  <div class="c2-callout tip"><strong>ML pipeline (memorise):</strong> data → features → model → loss → optimizer → evaluation → deploy → monitor. Every experiment this chapter is one stage of this pipeline.</div>
  <div class="c2-callout warn"><strong>Common misconception:</strong> "more data always fixes everything." No — <em>relevant, clean, representative</em> data beats raw volume. Garbage in, garbage out.</div>
</div>
"""

ML_TYPES = """
<p class="c2-lead">The syllabus lists three canonical learning paradigms (§6.2). The test question to ask about any NCIT job: <strong>who provides the signal — a label, a structure, or a reward?</strong></p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Paradigm</th><th>Signal</th><th>NCIT example</th><th>Classic algorithms</th></tr></thead>
<tbody>
<tr><td><strong>6.2.1 Supervised</strong></td><td>Labelled examples (input → correct output)</td><td>Predict buggy modules from ticket history; spam filter</td><td>Perceptron, MLP, CNN, regression</td></tr>
<tr><td><strong>6.2.2 Unsupervised</strong></td><td>Structure in unlabelled data</td><td>Cluster 10,000 tickets by hidden topic; anomaly detection</td><td>K-means, PCA, autoencoders</td></tr>
<tr><td><strong>6.2.3 Reinforcement</strong></td><td>Reward / penalty after actions (Chapter 2 callback!)</td><td>Teach a chatbot by user-feedback scores; robot vacuum</td><td>Q-learning, policy gradients</td></tr>
</tbody></table></div>
<div class="c2-callout"><strong>Bridge to Chapter 2:</strong> the reflex agent + learning element loop you built there <em>is</em> reinforcement learning. BugNet's supervised head is the same agent with a different learner inside.</div>
"""
NEURON_BIO = """
<p class="c2-lead"><strong>§6.3.1 Biological inspiration:</strong> a biological neuron collects electrochemical signals through dendrites, fires an action potential down its axon if the sum crosses a threshold, and strengthens or weakens its <strong>synapses</strong> with use. Learning = changing synaptic weights.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Biology</th><th>Artificial analogue (§6.3.2)</th><th>Role</th></tr></thead>
<tbody>
<tr><td>Dendrites</td><td>Inputs x₁…xₙ</td><td>Carry the evidence in</td></tr>
<tr><td>Synaptic strength</td><td>Weights w₁…wₙ</td><td>How much each input matters — <strong>learned</strong></td></tr>
<tr><td>Sum + threshold (firing)</td><td>z = Σwᵢxᵢ + b, then activation a = φ(z)</td><td>Decide the output</td></tr>
<tr><td>Axon</td><td>Output a → next layer</td><td>Passes the signal on</td></tr>
<tr><td>Synaptic plasticity (LTP/LTD)</td><td>Weight update rule (gradient descent, §6.4)</td><td>How learning happens</td></tr>
</tbody></table></div>
<div class="k5-grid-2">
  <div class="c2-callout tip"><strong>The bias b</strong> is the neuron's own threshold: it shifts <em>when</em> the neuron fires, independent of the inputs. Without b, every decision boundary must pass through the origin.</div>
  <div class="c2-callout warn"><strong>Why non-linearity matters:</strong> stack only linear steps and the whole network collapses to one linear map — it could never solve XOR (§6.3.4). The activation function φ is what makes depth powerful.</div>
</div>
"""

ACTIVATIONS = """
<p class="c2-lead"><strong>§6.3.2.2 Components:</strong> weights, biases and activation functions. The activation decides the neuron's output given its weighted sum z.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Activation</th><th>Formula</th><th>Range</th><th>Use &amp; behaviour</th></tr></thead>
<tbody>
<tr><td><strong>Step</strong> (perceptron)</td><td>1 if z ≥ 0 else 0</td><td>{0, 1}</td><td>Historic; hard to train (zero gradient elsewhere)</td></tr>
<tr><td><strong>Sigmoid</strong></td><td>σ(z) = 1/(1+e⁻ᶻ)</td><td>(0, 1)</td><td>Classic; output layer for binary classification; vanishing gradients in deep stacks</td></tr>
<tr><td><strong>Tanh</strong></td><td>(eᶻ−e⁻ᶻ)/(eᶻ+e⁻ᶻ)</td><td>(−1, 1)</td><td>Zero-centred; RNN hidden states</td></tr>
<tr><td><strong>ReLU</strong></td><td>max(0, z)</td><td>[0, ∞)</td><td>Default for hidden layers of deep nets: cheap, sparse, avoids vanishing gradients</td></tr>
</tbody></table></div>
<div class="c2-callout"><strong>Exam favourite:</strong> why ReLU took over deep networks? (1) No expensive exponentials, (2) gradients don't vanish for positive z, (3) sparse activations (about half the neurons output 0). Its weakness: "dying ReLU" — a large negative z gives zero gradient forever.</div>
"""

ARCHITECTURES = """
<p class="c2-lead"><strong>§6.3.3 Neural Network Architectures:</strong> the wiring pattern encodes what the data <em>is</em>. Feedforward for tabular data, convolution for grids (images), recurrent for sequences.</p>
<div class="k5-grid-3">
  <div class="k5-pill-card"><h4>6.3.3.1 Feedforward (MLP)</h4><p>Every neuron connects only to the next layer; no cycles. BugNet's ticket classifier is an MLP. Data flows one way: input → hidden → output.</p></div>
  <div class="k5-pill-card amber"><h4>6.3.3.2 Convolution (CNN)</h4><p>Small learned kernels slide over a grid — weight sharing + local connectivity. The star of Chapter 7 (§7.1): images, spectrograms.</p></div>
  <div class="k5-pill-card blue"><h4>6.3.3.3 Recurrent (RNN)</h4><p>Output feeds back as next-step memory — the hidden state hₜ. Sequences, text, server-load forecasting (§7.2).</p></div>
</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Architecture</th><th>Data shape</th><th>Key idea</th><th>Chapter 6/7 home</th></tr></thead>
<tbody>
<tr><td>Feedforward / MLP</td><td>Fixed-size feature vector</td><td>Layers of weighted sums + activations</td><td>§6.3.4 perceptron → MLP</td></tr>
<tr><td>Convolution</td><td>Grids (H×W×C)</td><td>Shared kernels scan locally; pooling shrinks</td><td>§7.1 CNN</td></tr>
<tr><td>Recurrent</td><td>Sequences (time)</td><td>Hidden state carries memory across steps</td><td>§7.2 RNN/LSTM/GRU</td></tr>
</tbody></table></div>
"""

PERCEPTRON = """
<p class="c2-lead"><strong>§6.3.4 Perceptrons:</strong> Rosenblatt's 1958 single-layer learner — the first network that could <em>train</em>. It draws one straight line (hyperplane) through feature space.</p>
<div class="k5-grid-2">
  <div class="k5-pill-card"><h4>6.3.4.1 Single layer</h4><p>Can learn any <strong>linearly separable</strong> function (AND, OR). The perceptron convergence rule: w ← w + η(t − ŷ)x per mistake.</p></div>
  <div class="k5-pill-card amber"><h4>6.3.4.2 MLP + 6.3.4.3 Backprop</h4><p>Adding a hidden layer breaks the linear ceiling — XOR becomes learnable. Backpropagation computes ∂Loss/∂w for <em>every</em> weight via the chain rule, in one backward sweep.</p></div>
</div>
<div class="c2-callout warn"><strong>The 1969 moment:</strong> Minsky &amp; Papert proved a single-layer perceptron cannot compute XOR, and funding for NN research nearly vanished for a decade. Depth + backprop is the answer Minsky himself helped popularise later — a great exam anecdote.</div>
<div class="c2-formula">XOR truth table: (0,0)→0 · (0,1)→1 · (1,0)→1 · (1,1)→0 — no single straight line separates the 1s from the 0s.</div>
"""
TRAINING = """
<p class="c2-lead"><strong>§6.4 Training a neural network</strong> is one loop repeated millions of times: <strong>forward</strong> pass computes the prediction, the <strong>loss</strong> scores it, <strong>backward</strong> pass computes gradients, and the <strong>optimizer</strong> moves the weights.</p>
<div class="k5-timeline">
  <div class="k5-tl-item"><b>1</b><span>Forward propagation (§6.4.1.1)</span>Push inputs through every layer: a = φ(Wz + b). Save the activations.</div>
  <div class="k5-tl-item"><b>2</b><span>Loss (§6.4.2)</span>Score the output against targets: MSE for regression, cross-entropy for classification.</div>
  <div class="k5-tl-item"><b>3</b><span>Backward propagation (§6.4.1.2)</span>Chain rule from output to input: every weight gets ∂Loss/∂w.</div>
  <div class="k5-tl-item"><b>4</b><span>Weight update (§6.5)</span>w ← w − η·∂Loss/∂w (GD), or momentum/Adam versions.</div>
  <div class="k5-tl-item"><b>5</b><span>Repeat over epochs</span>Watch train vs validation loss to catch overfitting (§6.4.3).</div>
</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Loss (§6.4.2)</th><th>Formula</th><th>Task</th><th>Why</th></tr></thead>
<tbody>
<tr><td><strong>MSE</strong> (§6.4.2.2)</td><td>(1/n)Σ(y − ŷ)²</td><td>Regression (server-load forecasting)</td><td>Punishes big errors quadratically; gradient shrinks as ŷ→y</td></tr>
<tr><td><strong>Cross-entropy</strong> (§6.4.2.3)</td><td>−Σ y·log(ŷ)</td><td>Classification (buggy vs clean)</td><td>Matches softmax probabilities; strong gradient when confidently wrong</td></tr>
</tbody></table></div>
<div class="c2-callout tip"><strong>Rule of thumb:</strong> classification → softmax + cross-entropy; regression → linear output + MSE. Using MSE with sigmoid classification still works but trains slower (gradient vanishes at saturation).</div>
"""

REGULARISATION = """
<p class="c2-lead"><strong>§6.4.3 Regularization:</strong> the difference between memorising the training set and learning the pattern. BugNet must generalise to tickets it has never seen.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Technique</th><th>What it does</th><th>Intuition</th></tr></thead>
<tbody>
<tr><td><strong>L1</strong> (lasso)</td><td>Adds λΣ|w| to the loss</td><td>Pushes many weights to exactly 0 → sparse model, automatic feature selection</td></tr>
<tr><td><strong>L2</strong> (ridge / weight decay)</td><td>Adds λΣw² to the loss</td><td>Shrinks all weights → smoother function, less noise memorised</td></tr>
<tr><td><strong>Dropout</strong></td><td>Randomly zeroes hidden units each batch</td><td>Forces redundancy; like training an ensemble of sub-networks</td></tr>
<tr><td><strong>Batch Normalisation</strong></td><td>Standardises each layer's inputs per batch</td><td>Stabilises training, allows higher learning rates</td></tr>
<tr><td><strong>Early stopping</strong></td><td> Halt when validation loss rises</td><td>Cheapest regulariser — stop before overfitting sets in</td></tr>
</tbody></table></div>
<div class="k5-grid-2">
  <div class="c2-callout warn"><strong>Overfitting (§6.4.3.1):</strong> train loss → 0 while validation loss climbs. The model memorised noise. Fix: more/cleaner data, smaller model, L1/L2, dropout, early stopping.</div>
  <div class="c2-callout"><strong>Underfitting:</strong> both losses stay high. The model is too simple or undertrained. Fix: more capacity, more epochs, better features, lower regularisation.</div>
</div>
"""

OPTIMISATION = """
<p class="c2-lead"><strong>§6.5 Optimisation:</strong> the learning rate η and the update rule decide whether training converges fast, oscillates, or diverges.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Optimizer</th><th>Update rule</th><th>Behaviour</th></tr></thead>
<tbody>
<tr><td><strong>6.5.1 Gradient descent</strong></td><td>w ← w − η·∇L</td><td>Simple; slow in narrow valleys; η too large → divergence</td></tr>
<tr><td><strong>Momentum</strong></td><td>v ← βv − η∇L; w ← w + v</td><td>Accumulates velocity — rolls through small bumps, damps oscillation</td></tr>
<tr><td><strong>6.5.2 Adam</strong></td><td>Adaptive per-weight step sizes (β₁=0.9, β₂=0.999)</td><td>Default choice: combines momentum + per-parameter scaling; robust to η miss-selection</td></tr>
</tbody></table></div>
<div class="c2-callout"><strong>Learning-rate intuition:</strong> too small → training crawls; too large → loss explodes or bounces. The optimizer race experiment shows all three failures live — set η = 1.5 on the bumpy surface and watch vanilla GD diverge while Adam survives.</div>
<div class="k5-grid-2">
  <div class="c2-callout tip"><strong>Batch sizes:</strong> full-batch GD = stable but slow per epoch; mini-batch (32–256) = noisy but fast, and the noise itself helps escape shallow minima; SGD + momentum is the classic deep-learning workhorse.</div>
  <div class="c2-callout warn"><strong>Local minima vs saddles:</strong> in high dimensions the real enemy is saddle points and plateaus, not deep local minima. Momentum and Adam both help escape them.</div>
</div>
"""
EVALUATION = """
<p class="c2-lead"><strong>§6.6 Model evaluation:</strong> a model that scores 99% "accuracy" on an imbalanced problem can be useless. Judge BugNet with the right metrics on the right data split.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Metric (§6.6.2)</th><th>Formula</th><th>Question it answers</th></tr></thead>
<tbody>
<tr><td><strong>Accuracy</strong></td><td>(TP+TN)/all</td><td>Overall correct rate — <em>misleading</em> when classes are imbalanced</td></tr>
<tr><td><strong>Precision</strong></td><td>TP/(TP+FP)</td><td>Of the modules BugNet flagged, how many really were buggy? (false-alarm cost)</td></tr>
<tr><td><strong>Recall</strong></td><td>TP/(TP+FN)</td><td>Of the truly buggy modules, how many did BugNet catch? (missed-bug cost)</td></tr>
<tr><td><strong>F1-score</strong></td><td>2·P·R/(P+R)</td><td>Harmonic mean — the single number to optimise when you need both</td></tr>
</tbody></table></div>
<div class="k5-grid-2">
  <div class="c2-callout"><strong>§6.6.1 Cross-validation:</strong> split data into k folds; train on k−1, test on the held-out fold, rotate. Gives a mean ± spread instead of one lucky split. Never tune on the test fold!</div>
  <div class="c2-callout warn"><strong>Confusion matrix:</strong> always draw the 2×2 (TP/FP/FN/TN) before quoting any metric. The threshold slider in the evaluation bench shows accuracy staying high while recall collapses to 0 — the classic imbalanced-data trap.</div>
</div>
"""

SE_APPLICATIONS = """
<p class="c2-lead"><strong>§6.7 Neural networks in software engineering:</strong> BugNet's real job — making the NCIT help desk and the codebase itself easier to maintain.</p>
<div class="k5-grid-3">
  <div class="k5-pill-card"><h4>6.7.1 Testing &amp; debugging</h4><p>Bug prediction from commit history (the evaluation bench!), log anomaly detection, test-prioritisation, fuzzing seed generation. NNs find patterns in code that no rule list covers.</p></div>
  <div class="k5-pill-card amber"><h4>6.7.2 Code generation</h4><p>LLMs (Chapter 5's hybrid, scaled up) draft code, tests and docs from prompts. The Final Assignment fine-tunes one (Qwen2.5 → NepaliGPT) — transfer learning in §7.3.1 is exactly its training recipe.</p></div>
  <div class="k5-pill-card blue"><h4>6.7.3 Maintenance</h4><p>Duplicate-bug clustering (unsupervised §6.2.2), automated review comments, legacy-code summarisation, deprecation detection.</p></div>
</div>
<div class="c2-callout tip"><strong>Honest engineering view:</strong> NN predictions are probabilistic — pair them with the deterministic checks of Chapter 5 (rules, tests, CI gates). Neuro-symbolic = fluent + auditable.</div>
<div class="k6-quote"><strong>Bikram Dai's second parting lesson:</strong> "I write rules; the network writes <em>me</em> — thousands of tiny weight adjustments nobody chose individually. Trust it the way you trust a test suite: measure it (§6.6), version it, and keep a human in the loop."</div>
"""
SUMMARY = """
<div class="k5-summary-grid">
  <div class="k5-sum-box"><h4>6.1–6.2 What &amp; types of ML</h4><p>ML fits weights from data instead of human rules. Three paradigms: <strong>supervised</strong> (labels), <strong>unsupervised</strong> (structure), <strong>reinforcement</strong> (reward — Chapter 2 callback).</p></div>
  <div class="k5-sum-box"><h4>6.3 Neuron &amp; architectures</h4><p>Neuron: z = Σwᵢxᵢ + b, a = φ(z). Activations: step, sigmoid, tanh, ReLU. Architectures: <strong>feedforward</strong> (tabs), <strong>convolution</strong> (grids), <strong>recurrent</strong> (sequences). Single-layer perceptron fails on XOR → MLP + backprop.</p></div>
  <div class="k5-sum-box"><h4>6.4 Training</h4><p>Forward → loss → backward (chain rule) → update. Losses: <strong>MSE</strong> (regression), <strong>cross-entropy</strong> (classification). Regularise: L1, L2, dropout, BatchNorm, early stopping.</p></div>
  <div class="k5-sum-box"><h4>6.5 Optimisation</h4><p>GD → momentum → <strong>Adam</strong> (default). Learning rate is the #1 hyperparameter; too large diverges, too small crawls.</p></div>
  <div class="k5-sum-box"><h4>6.6 Evaluation</h4><p>Cross-validation for honest estimates; confusion matrix → precision, recall, <strong>F1</strong>. Accuracy alone lies on imbalanced data.</p></div>
  <div class="k5-sum-box"><h4>6.7 SE applications</h4><p>Bug prediction, log anomalies, code generation (LLMs → Final Assignment), duplicate detection, maintenance. Keep humans + deterministic gates in the loop.</p></div>
</div>
<div class="c2-callout"><strong>Bridge to Chapter 7:</strong> BugNet's MLP handles fixed-size features. But a <em>cracked screen photo</em> is a grid, and <em>server load</em> is a sequence — Chapter 7 builds the architectures made for them: CNNs and RNNs/LSTMs.</div>
"""

REVIEW = """
<p class="c2-lead">Exam-style review — the questions Pokhara University asks most often on Chapter 6.</p>
<div class="k5-rule-list">
  <div class="k5-rule-row"><b>Q1</b><span>Draw and label an artificial neuron (inputs, weights, bias, summer, activation, output). [6 marks]</span></div>
  <div class="k5-rule-row"><b>Q2</b><span>Why can a single-layer perceptron not compute XOR, and how does an MLP fix it? [6 marks]</span></div>
  <div class="k5-rule-row"><b>Q3</b><span>Explain backpropagation with the chain rule for a 2-layer network. [8 marks]</span></div>
  <div class="k5-rule-row"><b>Q4</b><span>Compare MSE and cross-entropy loss: when is each used? [6 marks]</span></div>
  <div class="k5-rule-row"><b>Q5</b><span>What is overfitting? List four regularisation techniques and explain each. [8 marks]</span></div>
  <div class="k5-rule-row"><b>Q6</b><span>Compare gradient descent, momentum and Adam. [6 marks]</span></div>
  <div class="k5-rule-row"><b>Q7</b><span>Define precision, recall and F1; why is accuracy misleading on imbalanced data? [6 marks]</span></div>
  <div class="k5-rule-row"><b>Q8</b><span>Describe three ways neural networks help software engineering (§6.7). [6 marks]</span></div>
</div>
<div class="c2-callout tip"><strong>Highest-yield classics:</strong> Q1 (neuron diagram) and Q3 (backprop chain rule) appear in almost every paper — practise drawing them from memory.</div>
"""
CHECK_62 = [
    mcq("Which learning paradigm would you use to group 10,000 unlabelled NCIT help-desk tickets by hidden topic?", ["Supervised learning", "Unsupervised learning", "Reinforcement learning", "Semi-supervised hashing"], 1,
        "No labels exist — clustering is unsupervised learning (§6.2.2)."),
    mcq("A chatbot improves as user-feedback scores arrive after each answer. Which paradigm is this?", ["Supervised", "Unsupervised", "Reinforcement learning", "Transfer learning"], 2,
        "Reward-based improvement from interaction is reinforcement learning (§6.2.3) — the same loop as the Chapter 2 learning agent."),
    mcq("Predicting 'will this commit contain a bug?' from 10 years of labelled ticket history is:", ["Supervised classification", "Unsupervised clustering", "Dimensionality reduction", "Policy search"], 0,
        "Labels exist (buggy or not), so it is supervised classification (§6.2.1)."),
    mcq("Tom Mitchell's definition of machine learning is best summarised as:", ["A program that writes rules for humans", "A program that improves a performance measure with experience", "A database of weights", "A search algorithm over code"], 1,
        "ML = improvement with experience (§6.1); the 'performance measure' part is what §6.6 evaluation measures."),
]

CHECK_63 = [
    mcq("In the artificial neuron z = Σwᵢxᵢ + b, what does the bias b do?", ["Scales the inputs", "Shifts when the neuron fires (its threshold)", "Adds non-linearity", "Normalises the output"], 1,
        "The bias moves the decision boundary away from the origin — without it, boundaries must pass through (0,0)."),
    mcq("Why does a single-layer perceptron fail on XOR?", ["XOR has too many inputs", "XOR is not linearly separable — no single straight line separates the classes", "The learning rate is too small", "XOR needs unsupervised learning"], 1,
        "Minsky & Papert (1969): one hyperplane cannot split XOR; hidden layers + non-linear activations fix it (§6.3.4)."),
    mcq("Which activation function is the default choice for hidden layers of deep networks, and why?", ["Step — because it is simplest", "Sigmoid — because it outputs probabilities", "ReLU — cheap, sparse, avoids vanishing gradients for z>0", "Tanh — because it is zero-centred"], 2,
        "ReLU: max(0,z) has constant gradient 1 for positive inputs — no expensive exponentials, no saturation (§6.3.2.2)."),
    mcq("Stacking many linear layers WITHOUT a non-linear activation gives you:", ["A deep network with huge capacity", "Exactly one equivalent linear map", "An RNN", "A CNN"], 1,
        "Composition of linear maps is linear — depth is useless without non-linearity; that is why φ matters."),
]
CHECK_64 = [
    mcq("Which loss function pairs with a softmax output for multi-class classification?", ["MSE", "Cross-entropy", "Hinge only", "MAE"], 1,
        "Cross-entropy matches softmax probabilities and keeps gradients strong when confidently wrong (§6.4.2.3)."),
    mcq("During training, train loss keeps falling but validation loss rises. This is:", ["Underfitting", "Overfitting", "Convergence", "Batch normalisation"], 1,
        "The model is memorising training noise (§6.4.3.1). Fix: more data, L1/L2, dropout, early stopping."),
    mcq("L2 regularisation (weight decay) works by:", ["Zeroing irrelevant weights exactly", "Adding λΣw² to the loss, shrinking all weights", "Randomly dropping neurons", "Normalising each batch"], 1,
        "L2 penalises large weights → smoother, smaller-magnitude weights → better generalisation. (L1 is the one that zeroes weights.)"),
    mcq("Backpropagation computes:", ["The loss directly", "∂Loss/∂w for every weight via the chain rule", "The optimal learning rate", "The number of hidden neurons"], 1,
        "Backward pass = chain rule from output loss back to every weight (§6.4.1.2); the optimizer then uses those gradients."),
]

CHECK_656 = [
    mcq("Only 12% of NCIT modules are truly buggy. BugNet predicts 'clean' for everything. Accuracy is:", ["~0%", "About 88% — high, but recall is 0", "50%", "Undefined"], 1,
        "Accuracy is misleading on imbalanced data — precision/recall/F1 (§6.6.2) expose the useless model."),
    mcq("F1-score is:", ["The harmonic mean of precision and recall", "The average of accuracy and F1", "False-positive rate", "The final layer of a network"], 0,
        "F1 = 2PR/(P+R) — optimise it when you need both precision and recall (§6.6.2)."),
    mcq("Adam is preferred over vanilla gradient descent mainly because it:", ["Needs no learning rate", "Adapts per-weight step sizes and combines momentum", "Guarantees the global minimum", "Removes the need for data"], 1,
        "Adam = momentum + adaptive second-moment scaling (§6.5.2); robust to η miss-selection."),
    mcq("k-fold cross-validation gives you:", ["One lucky test score", "A mean ± spread estimate by rotating the held-out fold", "A smaller model", "Faster training"], 1,
        "CV (§6.6.1) reduces variance of the estimate; never tune hyperparameters on the test fold."),
]
FINAL_CH6 = [
    mcq("In DocByte (Ch 5) knowledge lived in human-written rules; in BugNet (Ch 6) knowledge lives in:", ["Bigger IF–THEN files", "Numerical weights fitted from data", "Working memory", "Ontologies"], 1,
        "That shift — from stated rules to learned weights — is the essence of §6.1."),
    mcq("The perceptron learning rule w ← w + η(t − ŷ)x updates weights:", ["Randomly", "Only on mistakes, proportional to error × input", "Once per epoch", "Using a second-moment estimate"], 1,
        "Classic perceptron update (§6.3.4.1); SGD generalises it with gradients of a loss."),
    mcq("Which architecture is designed for grid-shaped data such as images?", ["Feedforward MLP", "Convolutional (CNN)", "Recurrent (RNN)", "Perceptron"], 1,
        "CNNs use local receptive fields + shared kernels (§6.3.3.2, detailed in §7.1)."),
    mcq("Backpropagation is an application of:", ["Bayes' theorem", "The chain rule of calculus", "Minimax search", "Gradient-free optimisation"], 1,
        "Chain rule from output loss back to every weight (§6.4.1.2)."),
    mcq("Which pair correctly matches loss to task?", ["MSE → classification; cross-entropy → regression", "MSE → regression; cross-entropy → classification", "Both → regression", "Both → clustering"], 1,
        "§6.4.2: squared error for continuous targets, cross-entropy with softmax for classes."),
    mcq("Dropout regularisation works by:", ["Deleting training data", "Randomly zeroing hidden units each batch, forcing redundancy", "Reducing the learning rate", "Adding L1 penalties"], 1,
        "Dropout ≈ training an ensemble of sub-networks (§6.4.3.2)."),
    mcq("Precision of BugNet measures:", ["Of flagged modules, how many were truly buggy", "Of buggy modules, how many were flagged", "Overall accuracy", "Training speed"], 0,
        "Precision = TP/(TP+FP) — the false-alarm side (§6.6.2). Recall is the missed-bug side."),
    mcq("Which combination best prepares BugNet for Chapter 7's CNN/RNN work?", ["More rules in DocByte", "Transfer learning from pretrained models + sequence/grid architectures", "Bigger learning rate only", "Removing the bias term"], 1,
        "Chapter 7 covers CNNs (§7.1), RNN/LSTM (§7.2) and transfer learning (§7.3.1) — the natural next step."),
]
# ---------------------------------------------------------------------------
# Deck Assembly
# ---------------------------------------------------------------------------

def build_chapter6_slides():
    s = []

    def add(title, body, notes, demo=""):
        s.append({"title": title, "body": body, "notes": render_notes(notes), "demo": demo})

    def add_break(done, **kw):
        s.append(section_break(SECTIONS, done, **kw))

    # Intro
    add("Artificial Neural Networks", COVER, note(
        "Welcome to Chapter 6. In Chapter 5 DocByte answered with rules Bikram Dai could write. Today the rules run out — cracked screens, speech, noisy bug patterns cannot be captured in IF–THEN sentences. NCIT's answer: BugNet, a neural network that learns the patterns from 10 years of help-desk tickets.",
        "Every modern AI product — spam filters, recommendation feeds, voice assistants — is a neural network trained the same way BugNet will be.",
        "DocByte was a checklist written by an expert; BugNet is an apprentice who learns by seeing thousands of examples.",
        "Name one NCIT job where you cannot write the rules but can recognise the answer when you see it.",
        "Image/speech/pattern recognition, bug prediction from commit history, anomaly detection in logs.",
        "Neural networks are magic black boxes. They are transparent math: weighted sums, activations, gradients — every piece is derivable on an exam sheet.",
        "Let's start with §6.1: what machine learning actually is.",
    ))

    add("Opening story • From rules to learning!", STORY, note(
        "Read Bikram Dai's parting quote aloud — it is the bridge from Chapter 5. The story arc of this chapter: NCIT stops writing rules and starts learning weights. Every experiment is one BugNet component: triage game, live neuron, XOR trainer, overfitting lab, optimizer race, evaluation bench.",
        "Institutional knowledge loss: when a senior engineer leaves, the patterns in their head leave too — unless a model learns them from the ticket archive.",
        "DocByte is the recipe book; BugNet is the apprentice who learns by tasting.",
        "Which knowledge at NCIT lives only in people's heads?",
        "Troubleshooting intuition, 'this error sounds like that module', load-spike patterns.",
        "Learning replaces the expert entirely. No — BugNet handles routine patterns and escalates; humans stay in the loop (§6.7).",
        "Here is the 12-hour route through all seven syllabus sections.",
    ))

    add("Chapter route • Twelve lecture hours (6.1–6.7)", ROUTE, note(
        "Walk the route table: hours 1–2 cover what ML is and its three paradigms; hours 3–5 build the neuron, architectures and the XOR breakthrough; hours 6–8 handle training, loss, regularisation and optimisers; hours 9–12 do honest evaluation and software-engineering applications.",
        "Same structure as a real ML project: understand the problem shape → choose architecture → train → tune → evaluate → deploy.",
        "Four acts: what to learn, how neurons learn, how to train well, how to judge honestly.",
        "Which hour block do you think is hardest in exams?",
        "Usually backpropagation (chain rule) and the optimiser comparison — both have live experiments here.",
        "Chapter 6 is only theory. No — every section has a working experiment you operate live.",
        "Section 6.1 first: what is machine learning, really?",
    ))
    # Section 6.1 & 6.2
    add("§6.1 What is machine learning? • DocByte vs BugNet", ML_INTRO, note(
        "Walk the comparison table row by row. The key shift from Chapter 5: knowledge moves from human-written rules into numerical weights fitted from data. Emphasise the Mitchell definition — 'improve a performance measure with experience' — because the performance measure is exactly what §6.6 evaluates.",
        "Spam filters: nobody can write perfect spam rules, but everyone recognises spam — classic ML territory.",
        "DocByte is a checklist written by an expert; BugNet is an apprentice who learns by seeing thousands of examples.",
        "Which NCIT jobs are rule-shaped and which are pattern-shaped?",
        "Rules: licence checks, policy compliance. Patterns: bug prediction, log anomalies, image recognition.",
        "ML needs huge data always. Not always — transfer learning (§7.3.1) and few-shot methods work with small data.",
        "Now sort real NCIT jobs into the three learning paradigms of §6.2.",
    ))

    add("Experiment 1 • ML Triage: supervised, unsupervised or RL?", sim("k6-ml-triage",
        "Nine NCIT jobs scroll past. Vote <strong>Supervised</strong>, <strong>Unsupervised</strong> or <strong>Reinforcement</strong> for each — then read why. The signal question: who provides the label, the structure, or the reward?"), note(
        "Run all nine cards. The contested ones are gold: 'flag strange network traffic' is unsupervised anomaly detection (no labels for intrusions you have never seen), while 'chatbot improves from user feedback' is RL — the same loop as the Chapter 2 learning agent.",
        "Tie each card back to a real NCIT system: ticket clustering, load forecasting, feedback-trained chatbot.",
        "Supervised = labelled homework; unsupervised = sorting without a teacher; RL = training a pet with treats.",
        "Is 'predict next week's server load' supervised or unsupervised?",
        "Supervised regression — historical load curves provide the labels.",
        "Unsupervised means 'no computer involved'. No — it means no <em>labels</em>; the data's own structure is the signal.",
        "Quick checkpoint on §6.1–6.2 before we build the neuron.",
        moves=["Let students vote with fingers before revealing each card.", "Ask: which card would be hardest to label, and why?"],
    ), demo="k6-ml-triage")

    add("Checkpoint 6.1–6.2 • ML and its paradigms", quiz("Four quick questions on §6.1 and §6.2. Predict before clicking!", CHECK_62), note(
        "Fingers-vote first, then reveal. Q4 (Mitchell definition) is a favourite PU short question.",
        "Mirrors the style of Pokhara University conceptual questions.",
        "A quick pit stop after Act 1 of the BugNet story.",
        "Which answer surprised you?",
        "Often the RL-vs-supervised distinction for feedback-trained chatbots.",
        "The three paradigms are mutually exclusive in industry. Real systems combine them (e.g., RL fine-tuning of a supervised model).",
        "Open the hood: §6.3 — from biological neuron to artificial network.",
    ), demo="quiz")

    add_break(1,
        can_now=["define machine learning (Mitchell) and contrast it with expert systems", "sort NCIT jobs into supervised / unsupervised / reinforcement", "name classic algorithms for each paradigm"],
        question="How does a biological neuron become an artificial one — and what makes a network deep?",
        coming=["Biological inspiration: dendrites, synapses, firing (§6.3.1)", "Neuron structure: weights, bias, activation (§6.3.2)", "Architectures: feedforward, convolution, recurrent (§6.3.3)", "Perceptrons, MLP and the XOR problem (§6.3.4)"],
        link="You can now choose the learning paradigm; §6.3 chooses the architecture that fits the data shape.",
        check=("Why does a single-layer perceptron fail on XOR while an MLP succeeds?", "XOR is not linearly separable; hidden neurons bend the space so a line can separate the classes."))
    # Section 6.3
    add("§6.3.1–6.3.2 From brain to neuron • weights, bias, activation", NEURON_BIO, note(
        "Map the biology table onto the math table: dendrites→inputs, synapses→weights, firing threshold→bias+activation, plasticity→the update rule. The bias is the piece students forget — draw a decision boundary with and without it to show why b matters (boundary must pass through the origin without it).",
        "A real neuron fires ~200 times/second; an artificial neuron computes in nanoseconds — same architecture, different substrate.",
        "The synapse is a volume knob on the importance of each input; learning turns the knobs.",
        "What happens to a neuron's decision boundary if you delete the bias?",
        "It is forced through the origin — it can no longer shift the threshold independently of the inputs.",
        "The activation function is optional decoration. No — without non-linearity, any depth collapses to one linear map (§6.3.2.2).",
        "See the neuron work live: Experiment 2 draws its decision boundary as you move the weights.",
    ))

    add("Experiment 2 • Live neuron: move the weights, watch the boundary", sim("k6-neuron-sim",
        "Two NCIT module features (lines changed, author churn) are plotted. Slide <strong>w₁, w₂, bias</strong> and the activation selector — the red decision boundary sweeps in real time and the accuracy counter updates."), note(
        "Start with the sigmoid default (10/10 correct), then switch to Step activation and show the hard line. Set w₂ negative and watch the boundary flip orientation. The XOR-style trap: no single straight line can separate interleaved classes — foreshadow Experiment 3.",
        "This is exactly what a perceptron training loop automates: nudge weights until the boundary separates the classes.",
        "The boundary is a curtain across the feature space; weights decide its angle, the bias decides where it sits.",
        "What weight settings make the boundary vertical? Horizontal?",
        "Vertical: w₂ = 0 (boundary depends only on x₁). Horizontal: w₁ = 0.",
        "More neurons always means better accuracy. Not always — capacity must match data; too much capacity overfits (§6.4.3).",
        "Architecture time: §6.3.3 — feedforward, convolution, recurrent.",
        moves=["Drag w₁ while students predict the boundary direction.", "Switch activation to Step and discuss why gradients vanish."],
    ), demo="k6-neuron-sim")

    add("§6.3.2.2 Components • weights, biases, activation functions", ACTIVATIONS, note(
        "Compare the four activations on three axes: range, gradient behaviour, compute cost. The exam-ready summary: step is historic, sigmoid/tanh saturate (vanishing gradients in deep stacks), ReLU is the deep-learning default with the dying-ReLU caveat.",
        "ReLU's gradient is exactly 1 for z>0 — no exponential, no saturation; that is why 2012's AlexNet era took off.",
        "Sigmoid squeezes everything into (0,1) like a dimmer stuck near the ends; ReLU is a gate that is either open (linear) or closed (zero).",
        "Why does sigmoid cause vanishing gradients in deep networks?",
        "Its derivative σ'(z) ≤ 0.25, so each layer multiplies the gradient by at most ¼ — after 10 layers the signal is ~1e-6.",
        "Tanh and sigmoid are interchangeable everywhere. Tanh is zero-centred (better for hidden states); sigmoid is for output probabilities.",
        "Now wire neurons into architectures: §6.3.3.",
    ))
    add("§6.3.3 Architectures • feedforward, convolution, recurrent", ARCHITECTURES, note(
        "The wiring pattern encodes the data shape: MLP for fixed feature vectors, CNN for grids, RNN for sequences. Point ahead: Chapter 7 is entirely §6.3.3.2 and §6.3.3.3 in depth — CNNs see the cracked-screen photos, RNN/LSTM forecast server load.",
        "BugNet's ticket classifier is an MLP on tabular features; NCIT's screenshot triage would be a CNN; load forecasting an RNN (§7.2).",
        "Architecture is like choosing a vehicle: bicycle for flat tabs, truck for grids, train for sequences — same engine (weighted sums), different chassis.",
        "Which architecture would you use for: (a) ticket text, (b) screenshot photos, (c) hourly load logs?",
        "(a) MLP or RNN/transformer, (b) CNN, (c) RNN/LSTM.",
        "One architecture fits all data. No — the data shape dictates the inductive bias of the architecture.",
        "The classical failure that forced hidden layers into existence: the XOR problem (§6.3.4).",
    ))

    add("§6.3.4 Perceptrons • single layer, MLP, backpropagation", PERCEPTRON, note(
        "Tell the 1969 Minsky & Papert story: the single-layer perceptron provably cannot compute XOR, funding dried up for a decade, and the fix — hidden layers trained by backpropagation — is exactly what Experiment 3 lets students run live.",
        "XOR is the 'hello world' of neural networks: the smallest problem that kills a linear model.",
        "A single-layer perceptron is a straight line; hidden neurons are folds that bend the space so a line can finally cut.",
        "Draw the XOR truth table and explain why no line separates it.",
        "The 1s sit on opposite corners of the unit square — any straight line leaves at least one point on the wrong side.",
        "Backpropagation is a special neural-network-only algorithm. No — it is the chain rule of calculus applied to any computation graph.",
        "Watch the MLP learn XOR live in Experiment 3.",
    ))

    add("Experiment 3 • Backprop trainer: watch an MLP learn XOR", sim("k6-backprop-trainer",
        "A real MLP trains on XOR before your eyes. Press <strong>▶ Train</strong> and watch the loss curve fall; drag the <strong>hidden neurons H</strong> slider and the learning rate η to see when training stalls or diverges."), note(
        "The default (H=2, η=0.5) converges in a few hundred epochs — the loss chip row shows each of the four XOR outputs approaching its target. Set H=1 and note the trainer cannot fit XOR with a single linear boundary... actually with sigmoid hidden units H=1 still fails: demonstrate it. Then raise η to 2.0 and watch oscillation/divergence — foreshadowing §6.5.",
        "This is the exact training loop of §6.4: forward → loss → backward → update, repeated.",
        "Gradient descent is a ball rolling downhill in weight space; the loss curve is its altitude trace.",
        "Why does the loss sometimes rise before falling with a large η?",
        "Overshooting the minimum — the ball bounces to a higher point before settling.",
        "More hidden neurons always trains faster. Not always — too many can overfit small data (§6.4.3).",
        "Training raises the deeper question: what exactly are we minimising? Loss functions, §6.4.2.",
        moves=["Let one student drive the η slider while the class calls 'faster/slower'.", "Reset and compare H=1 vs H=4 convergence."],
    ), demo="k6-backprop-trainer")

    add("Checkpoint 6.3 • Neurons and architectures", quiz("Four questions on §6.3: bias, XOR, activations, depth.", CHECK_63), note(
        "Fingers-vote first. Q2 (XOR) and Q4 (linear collapse) are the conceptual core of the section.",
        "PU past papers ask the XOR/linear-separability question in some form almost every year.",
        "Section 6.3 complete — the network exists; now teach it properly.",
        "Which question needed the most thought?",
        "Usually the activation/gradient one.",
        "Depth alone guarantees intelligence. Depth without non-linearity is a single linear map in disguise.",
        "Section 6.4: the training loop, loss functions and regularisation.",
    ), demo="quiz")

    add_break(2,
        can_now=["map biology to artificial neurons (weights, bias, activation)", "explain why a single-layer perceptron fails on XOR", "choose between feedforward, convolution and recurrent architectures"],
        question="How does a network actually learn — and how do we stop it memorising noise?",
        coming=["Forward & backward propagation, with one full step by hand (§6.4.1)", "The role of the loss: MSE & cross-entropy (§6.4.2)", "Regularisation: over/underfitting, L1, L2, Dropout, BatchNorm (§6.4.3)"],
        link="The architecture is wired; §6.4 supplies the learning engine — loss, gradients, regularisation.",
        check=("Why must the loss function match the task (MSE vs cross-entropy)?", "The loss shapes the gradient: MSE suits continuous targets, cross-entropy suits probabilities — mismatched pairs train slowly or saturate."))
    # Section 6.4 & 6.5
    add("§6.4.1–6.4.2 The training loop • propagation & loss", TRAINING, note(
        "Walk the 5-step timeline: forward pass saves activations, loss scores them, backward pass applies the chain rule, optimizer moves weights, repeat per epoch. Then the loss table: MSE for regression (BugNet's load forecasting), cross-entropy for classification (buggy vs clean). Emphasise WHY each loss fits its task — the gradient shape is the story.",
        "Cross-entropy with softmax is why confident wrong answers get punished hardest — the log term explodes as ŷ→0 for the true class.",
        "The loss is the exam score; backprop is the marking scheme; the optimizer is the study strategy.",
        "Why is cross-entropy a better fit than MSE for a softmax output?",
        "Its gradient (ŷ − y) stays strong when confidently wrong; MSE's gradient vanishes through the saturated sigmoid.",
        "The loss function is arbitrary — any works the same. No — loss shape determines gradient behaviour and convergence speed.",
        "How do we stop the model from memorising? Regularisation, §6.4.3 — see it live in Experiment 4.",
    ))

    add("Experiment 4 • Overfitting lab: memorising vs generalising", sim("k6-overfit-lab",
        "Fit a polynomial to noisy NCIT server-load data. Drag <strong>degree D</strong>, <strong>L2 penalty λ</strong> and <strong>points N</strong> — watch the fit curve, the train-vs-held-out error curves, and the verdict flip between overfitting, underfitting and healthy."), note(
        "The money moment: D=10 with N=6 and λ=0 — the curve snakes through every noise point (overfitting), held-out error explodes. Raise λ or drop D and the fit smooths. Then N=60 with D=1 — underfitting. This is §6.4.3 made visible.",
        "L2 is the λ slider; dropout would be randomly hiding training points; early stopping is watching the held-out curve turn up.",
        "Overfitting is a student who memorises past papers but fails the new exam; regularisation teaches the pattern instead.",
        "Which knob fixes overfitting fastest here?",
        "Lower D or raise λ — both reduce effective capacity.",
        "More data always hurts overfitting. More data helps; it is one of several fixes (capacity, regularisation, early stopping).",
        "Speed of descent is the next lever: §6.5 optimisation — race it in Experiment 5.",
        moves=["Set D=12, N=6, λ=0 and let the class shout 'overfit!'.", "Sweep λ from 0 to 1 while watching the held-out curve."],
    ), demo="k6-overfit-lab")

    add("Experiment 5 • Optimizer race: GD vs Momentum vs Adam", sim("k6-optimizer-race",
        "Three runners start from the same point on a loss surface. Press <strong>▶ Race</strong> and compare vanilla gradient descent, momentum and Adam live; switch the surface (smooth bowl / bumpy ravine / saddle) and push η to 1.0 to break them."), note(
        "On the bumpy surface with high η, vanilla GD oscillates or diverges while momentum rolls through and Adam adapts per-direction. The saddle surface shows why plain GD can stall — zero gradient in one direction. The loss legend chips show final values; the status line flags divergence.",
        "This is the real reason Adam is the default in PyTorch: robust to η miss-selection.",
        "Momentum is a heavy ball smoothing the trail; Adam is a trail runner who also recalibrates stride per muscle group.",
        "What does the bumpy surface teach about local minima?",
        "In high dimensions saddles/plateaus matter more than deep minima; momentum helps escape both.",
        "Adam needs no tuning at all. It still needs an η — just a wider safe range.",
        "Now judge BugNet honestly: §6.6 evaluation, with the confusion-matrix bench in Experiment 6.",
        moves=["Run all three surfaces; ask which optimizer wins on each.", "Break vanilla GD with η=1.5 and discuss the divergence flag."],
    ), demo="k6-optimizer-race")
    add("Checkpoint 6.4–6.5 • Training and optimisation", quiz("Four questions on loss functions, overfitting, regularisation and optimisers.", CHECK_64), note(
        "Fingers-vote first. Q1 (loss-task pairing) and Q3 (L2 vs L1) are the classic exam traps.",
        "Mirrors PU 6–8 mark questions on training.",
        "Two sections done in one checkpoint — training and optimisation are two halves of one loop.",
        "Which question needed the most thought?",
        "Often the L1-vs-L2 sparsity distinction.",
        "Regularisation is only for big networks. It matters at every scale — the overfitting lab uses a 12th-degree polynomial on 6 points!",
        "Section 6.6: how do we judge BugNet honestly?",
    ), demo="quiz")

    add_break(4,
        can_now=["describe the forward → loss → backward → update loop", "choose MSE vs cross-entropy for a task", "list four regularisation techniques and explain over/underfitting", "compare GD, momentum and Adam"],
        question="When BugNet claims 99% accuracy on NCIT's imbalanced bug data — should we believe it?",
        coming=["Cross-validation & confusion matrix (§6.6.1)", "Precision, recall, F1 (§6.6.2)", "The three-class confusion matrix of PU Fall 2025"],
        link="A trained model is only as good as its evaluation — §6.6 supplies the honesty.",
        check=("Why can accuracy be misleading on imbalanced data?", "A model predicting the majority class scores high accuracy while catching zero of the rare class — precision/recall/F1 expose it."))

    # Section 6.6 & 6.7 & Wrap-up
    add("§6.6 Model evaluation • precision, recall, F1", EVALUATION, note(
        "Draw the 2×2 confusion matrix on the board before revealing the metric table. Then the imbalanced-data story: with 12% buggy modules, an all-clean predictor scores 88% accuracy and 0% recall. Experiment 6 lets students feel the threshold trade-off live.",
        "Medical screening and fraud detection have the same asymmetry: missing a real case costs more than a false alarm.",
        "Precision is 'of the alarms, how many were real'; recall is 'of the real cases, how many did we catch'.",
        "Which metric would you optimise for BugNet if missing a buggy module is costly?",
        "Recall (or F1) — missed bugs are the expensive error.",
        "Accuracy is the best single number. On imbalanced data it is often the worst.",
        "Where do all these models plug into real software engineering? §6.7.",
    ))

    add("Experiment 6 • Evaluation bench: the imbalanced-data trap", sim("k6-eval-lab",
        "120 NCIT modules, only 12% truly buggy. Slide the <strong>decision threshold</strong> and watch the confusion matrix, precision/recall/F1 and the score histogram react live — including the moment recall collapses to zero."), note(
        "Push the threshold to 0.80: accuracy stays ~88% while recall hits 0 — the warning banner fires. Drop it to 0.20: recall rises, precision falls, F1 peaks somewhere in between. This is §6.6.2 as a feeling, not a formula.",
        "The same trade-off drives real triage policy: how many false alarms can developers tolerate before they ignore the tool?",
        "The threshold is a dial between two costs: missed bugs vs wasted review time.",
        "At which threshold does F1 peak for this data?",
        "Somewhere near 0.4–0.6 — have students find it by sliding.",
        "A high threshold is always safer. Safer for precision, deadlier for recall — 'safe' depends on the cost matrix.",
        "Finally: where do neural networks fit in the software engineering lifecycle? §6.7.",
        moves=["Set threshold 0.80 and read the recall=0 warning aloud.", "Find the F1 peak together by sweeping the slider."],
    ), demo="k6-eval-lab")
    add("Checkpoint 6.6 • Evaluation", quiz("Four questions on accuracy traps, F1, Adam and cross-validation.", CHECK_656), note(
        "Fingers-vote first. Q1 (the 88% accuracy trap) is the section's whole point in one question.",
        "PU past papers pair precision/recall with a scenario — this quiz mirrors that style.",
        "Last checkpoint before the wrap-up.",
        "Which question needed the most thought?",
        "Usually the F1 harmonic-mean vs arithmetic-mean distinction.",
        "Cross-validation is only for small data. It is for <em>honest estimation</em> at any scale — it reduces variance of the score.",
        "Final content section: §6.7 — where neural networks live in real software engineering.",
    ), demo="quiz")

    add("§6.7 Neural networks in software engineering", SE_APPLICATIONS, note(
        "Close the story loop: BugNet now serves the help desk (bug prediction §6.7.1), the codebase (code generation §6.7.2 — the Final Assignment fine-tunes Qwen into NepaliGPT using exactly the transfer-learning recipe of §7.3.1) and maintenance (duplicate clustering §6.7.3). Read Bikram Dai's second parting quote aloud.",
        "Every large codebase already runs NN-adjacent tools: linters with learned rules, review bots, commit-message generators.",
        "Neural networks are a new kind of test oracle — probabilistic, so pair them with deterministic gates.",
        "Why should a probabilistic model sit beside deterministic CI gates rather than replace them?",
        "CI gates are auditable and exact; NNs generalise. Together they cover each other's blind spots.",
        "LLMs remove the need for testing. No — they raise the volume of code to test; verification becomes MORE important.",
        "One-page summary time — then the mixed assessment.",
    ))

    add_break(6,
        can_now=["compute precision, recall and F1 from a confusion matrix", "explain why accuracy misleads on imbalanced data", "describe k-fold cross-validation", "name the optimiser trade-offs (GD, momentum, Adam)", "place neural networks in the SE lifecycle (§6.7)"],
        question="What does the next chapter change about <em>how data is shaped</em> — grids and sequences?",
        coming=["Chapter 7: CNNs for images (§7.1)", "RNNs, LSTM & GRU for sequences (§7.2)", "Transfer learning, GANs & RL+NN advanced topics (§7.3)"],
        link="Chapter 6 built the general machine; Chapter 7 builds the specialised architectures for grids (images) and sequences (time).",
        check=("Which Chapter 6 concept reappears inside an LSTM's gates?", "The gated cell state is a learnable, multiplicative weight path — gradient flow control is backprop through time."))
    add("Chapter summary • One-page cheat sheet (6.1–6.7)", SUMMARY, note(
        "Pause two minutes for students to read/screenshot the six summary cards. Celebrate the story beat: BugNet is trained, evaluated and deployed — and the bridge to Chapter 7 is the data shape (grids and sequences).",
        "Handy revision snapshot the night before the Pokhara University exam.",
        "All 12 hours condensed into six memorable boxes.",
        "In 10 seconds, name one thing you could NOT do before today's chapter.",
        "Draw a labelled neuron, derive the XOR fix, compute F1 from a confusion matrix, or name three optimiser differences.",
        "Neural networks make expert systems obsolete. They complement them — the neuro-symbolic hybrid of §6.7 and the Final Assignment.",
        "Let's close with the eight-question mixed Chapter 6 assessment.",
    ))

    add("Chapter 6 assessment • Mixed checkpoint", quiz("Eight questions across all seven syllabus sections (6.1–6.7). Aim for 6+ / 8!", FINAL_CH6), note(
        "Give students 8–10 minutes alone or in pairs, then review the two trickiest on the board.",
        "Mirrors the style of Pokhara University short & conceptual exam questions.",
        "Final practice run before the labs and the exam.",
        "Which question needed the most thought?",
        "Often Q2 (perceptron update rule), Q4 (backprop = chain rule) or Q7 (precision vs recall).",
        "Memorising definitions is enough. Be ready to draw a neuron and trace one gradient step by hand!",
        "Finally, exam-style review questions and your bridge to Chapter 7: Deep Learning.",
    ), demo="quiz")

    # Expansion block: worked examples, drills, board exercises, myths, tables,
    # glossary, lab prep, exam practice, history, applications, mistakes,
    # interview drills and project briefs (chapter6_expansion.py).
    s.extend(improve_readings(build_chapter6_expansion()))
    s.extend(refined_slides())
    add_break(3,
        can_now=["run a forward and a backward pass by hand", "explain the role of the loss and choose MSE or cross-entropy", "tell overfitting from underfitting and name the regularisers"],
        question="The gradient says which way is downhill — how big a step should each weight take?",
        coming=["Batch, stochastic and mini-batch gradient descent (§6.5.1)", "Momentum, by hand", "Adam's five equations (§6.5.2)", "Experiment 5: the optimizer race"],
        link="Backpropagation supplies the gradient; the optimiser turns it into a weight update.",
        check=("What does Adam add to momentum?", "A per-weight step size from the running mean of squared gradients, plus bias correction."))
    add_break(5,
        can_now=["compute accuracy, precision, recall and F1 for two or three classes", "describe k-fold cross-validation", "explain why accuracy misleads on imbalanced data"],
        question="Where do neural networks earn their keep in the software lifecycle?",
        coming=["Testing & debugging: defect prediction, log anomalies (§6.7.1)", "AI-driven code generation (§6.7.2)", "Automated maintenance (§6.7.3)"],
        link="Honest evaluation is what makes a model safe to put inside a software process.",
        check=("Which metric matters most for a bug predictor that must not miss defects?", "Recall (with F1 to keep precision in view)."))

    add("Review questions and transition to Chapter 7", REVIEW, note(
        "Point students to the Chapter 6 Question Bank for full exam practice, and preview Chapter 7: Deep Learning — CNNs for the cracked-screen photos DocByte could never read, RNN/LSTM for server-load forecasting, and transfer learning as the recipe for the Final Assignment.",
        "Connects directly to `question_bank.html` and Lab 3/4 (CNN and RNN implementation).",
        "BugNet hands the baton to its deep relatives — the same weighted sums, now with specialised shapes for grids and sequences.",
        "Which of these eight exam questions would you practice writing first tonight?",
        "Q1 (neuron diagram) and Q3 (backprop chain rule) are the highest-yield classics.",
        "Chapter 7 is just 'more neural networks'. It is the same machinery with architectures matched to data shape — grids, sequences, pretrained transfer.",
        "See you in Chapter 7: Deep Learning!",
    ))

    return organise(s)

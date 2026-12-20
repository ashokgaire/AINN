"""Chapter 6 refinement: the syllabus slides that were missing, the past-paper worked examples,
and the teaching order of the whole deck.

Before this module, §6.2 (types of ML), §6.4.3 (regularisation), §6.5 (GD & Adam) and §6.6.1
(cross-validation) had no teaching slide, and the 60 expansion slides were appended after the
chapter summary. build_chapter6_slides() now passes every slide through organise() below, which
places each worked example, drill and board exercise inside the section it belongs to and moves
the study kit (formula sheets, glossary, myths, exam practice, ...) after the last section.

Every number on these slides is recomputed by scripts/check_exam_numbers.py.
"""

from chapter2_deck import note, render_notes


def _slide(title, body, notes, reading, demo=""):
    return {"title": title, "body": body, "notes": render_notes(notes), "demo": demo, "reading": reading}


# ---------------------------------------------------------------------------
# §6.2 Types of machine learning
# ---------------------------------------------------------------------------

ML_TYPES_FULL = """
<p class="c2-lead">The syllabus lists three learning paradigms (§6.2). Ask one question about any task: <strong>who provides the learning signal — a label, the structure of the data, or a reward?</strong></p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Characteristic</th><th>6.2.1 Supervised</th><th>6.2.2 Unsupervised</th><th>6.2.3 Reinforcement</th></tr></thead>
<tbody>
<tr><td><strong>Data</strong></td><td>Labelled pairs (x, y)</td><td>Unlabelled x only</td><td>No dataset: states, actions, rewards from interaction</td></tr>
<tr><td><strong>Goal</strong></td><td>Learn the mapping x → y</td><td>Find groups, structure, compressed features</td><td>Learn a policy that maximises total reward</td></tr>
<tr><td><strong>Feedback</strong></td><td>Immediate, exact (the correct answer)</td><td>None — only similarity in the data</td><td>Delayed, scalar (good / bad, often many steps later)</td></tr>
<tr><td><strong>Typical tasks</strong></td><td>Classification, regression</td><td>Clustering, dimensionality reduction, anomaly detection</td><td>Control, games, recommendation, robot navigation</td></tr>
<tr><td><strong>Algorithms</strong></td><td>Perceptron, MLP, CNN, linear regression, decision tree</td><td>k-means, hierarchical clustering, PCA, autoencoder</td><td>Q-learning, SARSA, DQN, policy gradient</td></tr>
<tr><td><strong>How it is judged</strong></td><td>Accuracy, precision, recall, F1, MSE on test data</td><td>Cluster cohesion, silhouette, usefulness to a human</td><td>Average return per episode</td></tr>
<tr><td><strong>NCIT example</strong></td><td>Predict buggy / clean from labelled ticket history</td><td>Group 10,000 tickets by hidden topic</td><td>Chatbot improves from users' thumbs-up / down</td></tr>
</tbody></table></div>
<div class="c2-callout"><strong>Also asked:</strong> <em>semi-supervised</em> learning (a few labels + many unlabelled examples) and <em>self-supervised</em> learning (the data labels itself, e.g. predict the next word — how LLMs are pretrained) sit between the first two columns.</div>
"""

KMEANS = """
<div class="k5-story"><strong>Past-paper question:</strong> "What is unsupervised learning? How is it trained with data?" — the answer is an algorithm that improves an objective <em>without labels</em>. k-means is the one to show.</div>
<div class="c2-cols">
  <div class="k5-sim-panel"><h4>k-means in four steps</h4>
    <ol>
      <li>Choose k and k starting centres.</li>
      <li><strong>Assign</strong> every point to its nearest centre (Euclidean distance).</li>
      <li><strong>Update</strong> each centre to the mean of its points.</li>
      <li>Repeat 2–3 until no point changes cluster.</li>
    </ol>
    <p class="c2-small">Objective: minimise the within-cluster sum of squared distances. No label is ever used.</p>
  </div>
  <div class="k5-sim-panel"><h4>Six tickets, k = 2, start C1 = (1,1), C2 = (2,1)</h4>
    <div class="c2-table-wrap"><table class="c2-table">
    <thead><tr><th>Ticket (replies, hours)</th><th>Iter 1</th><th>Iter 2</th><th>Iter 3</th></tr></thead>
    <tbody>
    <tr><td>T1 (1,1)</td><td>C1</td><td>C1</td><td>C1</td></tr>
    <tr><td>T2 (2,1)</td><td>C2</td><td><strong>C1</strong></td><td>C1</td></tr>
    <tr><td>T3 (1,3)</td><td>C1</td><td>C1</td><td>C1</td></tr>
    <tr><td>T4 (5,4)</td><td>C2</td><td>C2</td><td>C2</td></tr>
    <tr><td>T5 (6,5)</td><td>C2</td><td>C2</td><td>C2</td></tr>
    <tr><td>T6 (4,6)</td><td>C2</td><td>C2</td><td>C2</td></tr>
    <tr><td><em>new C1</em></td><td>(1.0, 2.0)</td><td>(1.33, 1.67)</td><td>unchanged</td></tr>
    <tr><td><em>new C2</em></td><td>(4.25, 4.0)</td><td>(5.0, 5.0)</td><td>unchanged → stop</td></tr>
    </tbody></table></div>
  </div>
</div>
<p class="c2-small">Iteration 1 puts T2 with the far group because the starting centres were poor; one update of the means repairs it. That is <em>training</em> in unsupervised learning: repeated assign-and-update until the objective stops falling. Result: "quick tickets" {T1, T2, T3} and "long tickets" {T4, T5, T6}.</p>
"""

# ---------------------------------------------------------------------------
# §6.3.1 Biological vs artificial neuron
# ---------------------------------------------------------------------------

BNN_ANN = """
<p class="c2-lead"><strong>§6.3.1 Synapse:</strong> the junction where one neuron's axon terminal meets another neuron's dendrite. A signal crosses it chemically (neurotransmitters), and its <strong>strength</strong> can grow or shrink with use — that strength is what an artificial <strong>weight</strong> imitates.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Aspect</th><th>Biological neural network (BNN)</th><th>Artificial neural network (ANN)</th></tr></thead>
<tbody>
<tr><td><strong>Unit</strong></td><td>Neuron: dendrites, soma, axon</td><td>Node: inputs, weighted sum + bias, activation</td></tr>
<tr><td><strong>Connection strength</strong></td><td>Synaptic strength</td><td>Weight wᵢ</td></tr>
<tr><td><strong>Firing</strong></td><td>All-or-none spike when the membrane potential crosses a threshold</td><td>Activation φ(z): step, sigmoid, tanh, ReLU</td></tr>
<tr><td><strong>Size</strong></td><td>~86 billion neurons, ~10¹⁴–10¹⁵ synapses</td><td>From a few to billions of parameters</td></tr>
<tr><td><strong>Speed</strong></td><td>Milliseconds per spike, massively parallel</td><td>Nanoseconds per operation, parallel on GPUs</td></tr>
<tr><td><strong>Learning</strong></td><td>Synaptic plasticity (Hebbian: "fire together, wire together")</td><td>Gradient descent with backpropagation</td></tr>
<tr><td><strong>Energy</strong></td><td>About 20 W for the whole brain</td><td>Kilowatts to megawatts for large models</td></tr>
<tr><td><strong>Fault tolerance</strong></td><td>High: neurons die daily without loss of function</td><td>Moderate: dropout trains some redundancy</td></tr>
<tr><td><strong>Signal</strong></td><td>Electrochemical spikes over time</td><td>Real numbers passed layer by layer</td></tr>
</tbody></table></div>
<div class="c2-callout warn"><strong>Exam phrasing:</strong> ANNs are <em>inspired</em> by the brain, not models of it. Similarities: units, weighted connections, a threshold, learning by changing connection strength. Differences: scale, speed, energy, learning rule, and the spiking signal.</div>
"""

# ---------------------------------------------------------------------------
# §6.3.4 Perceptron on AND — the full trace
# ---------------------------------------------------------------------------

def _perceptron_rows():
    """The trace for w = (0.3, −0.1), b = −0.2, η = 0.1, ŷ = 1 if z ≥ 0 (verified by the check script)."""
    rows = [
        (1, "0,0", 0, "0.3, −0.1, −0.2", "−0.2", 0, 0, "—"),
        (1, "0,1", 0, "0.3, −0.1, −0.2", "−0.3", 0, 0, "—"),
        (1, "1,0", 0, "0.3, −0.1, −0.2", "0.1", 1, -1, "0.2, −0.1, −0.3"),
        (1, "1,1", 1, "0.2, −0.1, −0.3", "−0.2", 0, 1, "0.3, 0.0, −0.2"),
        (2, "0,0", 0, "0.3, 0.0, −0.2", "−0.2", 0, 0, "—"),
        (2, "0,1", 0, "0.3, 0.0, −0.2", "−0.2", 0, 0, "—"),
        (2, "1,0", 0, "0.3, 0.0, −0.2", "0.1", 1, -1, "0.2, 0.0, −0.3"),
        (2, "1,1", 1, "0.2, 0.0, −0.3", "−0.1", 0, 1, "0.3, 0.1, −0.2"),
        (3, "0,0", 0, "0.3, 0.1, −0.2", "−0.2", 0, 0, "—"),
        (3, "0,1", 0, "0.3, 0.1, −0.2", "−0.1", 0, 0, "—"),
        (3, "1,0", 0, "0.3, 0.1, −0.2", "0.1", 1, -1, "0.2, 0.1, −0.3"),
        (3, "1,1", 1, "0.2, 0.1, −0.3", "0.0", 1, 0, "—"),
    ]
    out = []
    for ep, x, t, w, z, y, e, new in rows:
        cls = ' style="background:#fff4e0"' if e else ""
        es = f"{e:+d}" if e else "0"
        out.append(f"<tr{cls}><td>{ep}</td><td>({x})</td><td>{t}</td><td>{w}</td><td>{z}</td><td>{y}</td><td>{es}</td><td>{new}</td></tr>")
    return "".join(out)


PERCEPTRON_AND = f"""
<div class="k5-story"><strong>Asked in PU 2023, 2024 and 2025:</strong> "Discuss and demonstrate the learning algorithm of the perceptron with the example of logical AND." Start: w₁ = 0.3, w₂ = −0.1, bias b = −0.2, η = 0.1, output ŷ = 1 if z ≥ 0 else 0.</div>
<div class="c2-cols">
  <div class="k5-sim-panel"><h4>Algorithm</h4>
    <ol>
      <li>Initialise weights and bias (small values).</li>
      <li>For each training pair: z = w₁x₁ + w₂x₂ + b, ŷ = step(z).</li>
      <li>Error e = t − ŷ.</li>
      <li>If e ≠ 0: wᵢ ← wᵢ + η·e·xᵢ and b ← b + η·e.</li>
      <li>Repeat epochs until one full epoch has no error.</li>
    </ol>
  </div>
  <div class="k5-sim-panel"><h4>Trace (highlighted rows update)</h4>
  <div class="c2-table-wrap"><table class="c2-table" style="font-size:.78rem">
  <thead><tr><th>Ep</th><th>x</th><th>t</th><th>w₁, w₂, b</th><th>z</th><th>ŷ</th><th>e</th><th>new w₁, w₂, b</th></tr></thead>
  <tbody>{_perceptron_rows()}</tbody></table></div>
  </div>
</div>
<p class="c2-small"><strong>Epoch 4</strong> (w = 0.2, 0.1, b = −0.3): z = −0.3, −0.2, −0.1, 0.0 → ŷ = 0, 0, 0, 1 — no errors, so training stops. The final line 0.2x₁ + 0.1x₂ − 0.3 = 0 separates (1,1) from the other three points. Convergence is guaranteed because AND is linearly separable (perceptron convergence theorem).</p>
"""

# ---------------------------------------------------------------------------
# §6.4.1 Backpropagation by hand
# ---------------------------------------------------------------------------

BACKPROP_HAND = """
<div class="k5-story"><strong>Network 2–2–1, sigmoid everywhere, loss L = ½(t − y)².</strong> Input x = (1, 0), target t = 1, η = 0.5. Hidden: w₁₁ = 0.2, w₂₁ = 0.4, b₁ = 0.1 (to h₁); w₁₂ = −0.3, w₂₂ = 0.1, b₂ = 0.1 (to h₂). Output: v₁ = 0.5, v₂ = −0.4, c = 0.2.</div>
<div class="k5-grid-3">
  <div class="k5-sim-panel"><h4>1 · Forward pass</h4>
    <div class="c2-formula">z₁ = 0.2·1 + 0.4·0 + 0.1 = 0.30 → h₁ = σ(0.30) = 0.5744<br>z₂ = −0.3·1 + 0.1·0 + 0.1 = −0.20 → h₂ = 0.4502<br>z_o = 0.5·0.5744 − 0.4·0.4502 + 0.2 = 0.3072<br>y = σ(0.3072) = <strong>0.5762</strong><br>L = ½(1 − 0.5762)² = <strong>0.0898</strong></div>
  </div>
  <div class="k5-sim-panel"><h4>2 · Backward pass (chain rule)</h4>
    <div class="c2-formula">δ_o = (y − t)·y(1 − y) = −0.4238·0.2442 = <strong>−0.1035</strong><br>δ₁ = δ_o·v₁·h₁(1 − h₁) = −0.0126<br>δ₂ = δ_o·v₂·h₂(1 − h₂) = +0.0102<br>∂L/∂v₁ = δ_o·h₁ = −0.0595<br>∂L/∂v₂ = δ_o·h₂ = −0.0466<br>∂L/∂w₁₁ = δ₁·x₁ = −0.0126</div>
  </div>
  <div class="k5-sim-panel"><h4>3 · Update w ← w − η·∂L/∂w</h4>
    <div class="c2-formula">v₁ = 0.5 + 0.5·0.0595 = 0.5297<br>v₂ = −0.4 + 0.5·0.0466 = −0.3767<br>c = 0.2 + 0.5·0.1035 = 0.2517<br>w₁₁ = 0.2063, b₁ = 0.1063<br>w₁₂ = −0.3051, b₂ = 0.0949<br>w₂₁, w₂₂ unchanged (x₂ = 0)</div>
  </div>
</div>
<p class="c2-small"><strong>Check:</strong> a new forward pass gives y = 0.5961 and L = 0.0816 — the loss fell from 0.0898. Note the order: compute <em>all</em> δ values with the old weights, then update. δ₂ is positive because v₂ is negative: raising h₂ would lower y.</p>
"""

# ---------------------------------------------------------------------------
# §6.4.2.1 Role of the loss function
# ---------------------------------------------------------------------------

LOSS_ROLE = """
<p class="c2-lead"><strong>§6.4.2.1 Role of the loss function:</strong> the loss turns "how wrong is the network?" into one number. Training is nothing but making that number smaller — so the loss decides <em>what</em> the network learns and <em>how strongly</em> each mistake pushes the weights.</p>
<div class="k5-grid-3">
  <div class="k5-pill-card"><h4>1 · It measures</h4><p>L(ŷ, y) ≥ 0, and 0 only when the prediction is perfect. Averaged over a batch, it is the score we monitor on the training and validation curves.</p></div>
  <div class="k5-pill-card amber"><h4>2 · It drives backpropagation</h4><p>Backprop starts from ∂L/∂ŷ. Every weight gradient is that seed multiplied by the chain rule. A different loss gives different gradients, so a different network.</p></div>
  <div class="k5-pill-card blue"><h4>3 · It encodes priorities</h4><p>MSE punishes large errors quadratically; cross-entropy punishes confident wrong probabilities without bound; class weights make a missed bug cost more than a false alarm.</p></div>
</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Same mistake: t = 1, prediction ŷ</th><th>MSE ½(t − ŷ)²</th><th>∂MSE/∂z (sigmoid)</th><th>Cross-entropy −log ŷ</th><th>∂CE/∂z (sigmoid)</th></tr></thead>
<tbody>
<tr><td>ŷ = 0.9 (nearly right)</td><td>0.005</td><td>−0.009</td><td>0.105</td><td>−0.1</td></tr>
<tr><td>ŷ = 0.5 (unsure)</td><td>0.125</td><td>−0.125</td><td>0.693</td><td>−0.5</td></tr>
<tr><td>ŷ = 0.01 (confidently wrong)</td><td>0.490</td><td>−0.0098</td><td>4.605</td><td>−0.99</td></tr>
</tbody></table></div>
<div class="c2-callout tip"><strong>Read the last row:</strong> with MSE and a sigmoid output, the gradient almost vanishes exactly when the network is most wrong (σ′ ≈ 0 at saturation). Cross-entropy cancels σ′, leaving ∂L/∂z = ŷ − t: the worst mistake gets the strongest push. That is why classification uses cross-entropy.</div>
"""

# ---------------------------------------------------------------------------
# §6.4.3 Regularisation — formulas added to the existing table
# ---------------------------------------------------------------------------

REGULARISATION_FULL = """
<p class="c2-lead"><strong>§6.4.3 Regularization:</strong> the difference between memorising the training set and learning the pattern. BugNet must generalise to tickets it has never seen.</p>
<div class="k5-grid-2">
  <div class="c2-callout warn"><strong>Overfitting (§6.4.3.1):</strong> training loss keeps falling while validation loss rises — the model memorised noise. High variance. Causes: too many parameters for the data, too many epochs, noisy labels.</div>
  <div class="c2-callout"><strong>Underfitting:</strong> training and validation loss both stay high — the model is too simple or under-trained. High bias. Fix with more capacity, more epochs, better features, less regularisation.</div>
</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Method (§6.4.3.2)</th><th>Formula / mechanism</th><th>Effect</th></tr></thead>
<tbody>
<tr><td><strong>L1</strong> (lasso)</td><td>L = L₀ + λΣ|wᵢ|</td><td>Constant pull toward 0 → many weights become exactly 0: a sparse model and automatic feature selection</td></tr>
<tr><td><strong>L2</strong> (ridge / weight decay)</td><td>L = L₀ + λΣwᵢ²; update w ← w(1 − 2ηλ) − η∂L₀/∂w</td><td>Shrinks every weight in proportion to its size → smoother function, less noise memorised</td></tr>
<tr><td><strong>Elastic net</strong></td><td>L = L₀ + λ₁Σ|wᵢ| + λ₂Σwᵢ²</td><td>Sparsity of L1 with the stability of L2 (asked in older papers)</td></tr>
<tr><td><strong>Dropout</strong></td><td>During training, keep each hidden unit with probability p, scale survivors by 1/p; use all units at test time</td><td>No unit can rely on another → redundant features; like averaging many thinned networks</td></tr>
<tr><td><strong>Batch normalisation</strong></td><td>x̂ = (x − μ_B)/√(σ²_B + ε), then y = γx̂ + β (γ, β learned)</td><td>Keeps each layer's inputs in a healthy range → faster, more stable training; mild regularising noise</td></tr>
<tr><td><strong>Early stopping</strong></td><td>Stop when validation loss has not improved for k epochs; keep the best weights</td><td>The cheapest regulariser</td></tr>
<tr><td><strong>More / augmented data</strong></td><td>Flip, crop, add noise, collect more</td><td>Attacks the cause instead of the symptom</td></tr>
</tbody></table></div>
"""

# ---------------------------------------------------------------------------
# §6.5 Optimisation — GD variants and Adam's equations
# ---------------------------------------------------------------------------

OPTIMISATION_FULL = """
<p class="c2-lead"><strong>§6.5 Optimization:</strong> the loss is a surface over all the weights; the optimiser decides how to walk downhill. The learning rate η sets the step size.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>§6.5.1 Gradient descent variant</th><th>Gradient computed on</th><th>Trade-off</th></tr></thead>
<tbody>
<tr><td><strong>Batch GD</strong></td><td>All N examples per step</td><td>Exact direction, smooth curve; slow and memory-hungry on big data</td></tr>
<tr><td><strong>Stochastic GD (SGD)</strong></td><td>One example per step</td><td>Fast, noisy steps; the noise can escape shallow minima but the curve zig-zags</td></tr>
<tr><td><strong>Mini-batch GD</strong></td><td>B examples (32–256) per step</td><td>The practical default: GPU-friendly and stable enough</td></tr>
<tr><td><strong>Momentum</strong></td><td>v ← βv + η∇L; w ← w − v</td><td>Builds velocity along consistent directions, damps oscillation</td></tr>
</tbody></table></div>
<div class="c2-cols">
  <div class="k5-sim-panel"><h4>§6.5.2 Adam (adaptive moment estimation)</h4>
    <div class="c2-formula">g = ∇L(w)<br>m ← β₁m + (1 − β₁)g &nbsp;&nbsp;<em>(mean of gradients: momentum)</em><br>v ← β₂v + (1 − β₂)g² &nbsp;&nbsp;<em>(mean of squared gradients)</em><br>m̂ = m/(1 − β₁ᵗ), v̂ = v/(1 − β₂ᵗ) &nbsp;&nbsp;<em>(bias correction)</em><br>w ← w − η·m̂/(√v̂ + ε)</div>
    <p class="c2-small">Defaults: η = 0.001, β₁ = 0.9, β₂ = 0.999, ε = 10⁻⁸.</p>
  </div>
  <div class="k5-sim-panel"><h4>Why Adam is the default</h4>
    <ul>
      <li>Each weight gets its own step size: η/√v̂ is large where gradients are small and steady, small where they are large or noisy.</li>
      <li>The first moment m acts like momentum.</li>
      <li>Bias correction makes the first steps sensible although m and v start at 0.</li>
      <li>Works well with little tuning; SGD + momentum with a schedule can still generalise slightly better.</li>
    </ul>
  </div>
</div>
<div class="c2-callout warn"><strong>Learning rate:</strong> too small → training crawls; too large → the loss oscillates or becomes NaN. Experiment 5 shows all three on the same surface.</div>
"""

# ---------------------------------------------------------------------------
# §6.6.1 Cross-validation & the confusion matrix
# ---------------------------------------------------------------------------

CROSS_VALIDATION = """
<p class="c2-lead"><strong>§6.6.1 Cross-validation:</strong> one train/test split can be lucky or unlucky. k-fold cross-validation uses every example for testing exactly once and reports the mean and spread.</p>
<div class="c2-cols">
  <div class="k5-sim-panel"><h4>5-fold cross-validation</h4>
    <div class="c2-table-wrap"><table class="c2-table" style="text-align:center">
    <thead><tr><th>Round</th><th>F1</th><th>F2</th><th>F3</th><th>F4</th><th>F5</th><th>Test F1-score</th></tr></thead>
    <tbody>
    <tr><td>1</td><td style="background:#ffe7c2"><b>test</b></td><td>train</td><td>train</td><td>train</td><td>train</td><td>0.71</td></tr>
    <tr><td>2</td><td>train</td><td style="background:#ffe7c2"><b>test</b></td><td>train</td><td>train</td><td>train</td><td>0.68</td></tr>
    <tr><td>3</td><td>train</td><td>train</td><td style="background:#ffe7c2"><b>test</b></td><td>train</td><td>train</td><td>0.74</td></tr>
    <tr><td>4</td><td>train</td><td>train</td><td>train</td><td style="background:#ffe7c2"><b>test</b></td><td>train</td><td>0.66</td></tr>
    <tr><td>5</td><td>train</td><td>train</td><td>train</td><td>train</td><td style="background:#ffe7c2"><b>test</b></td><td>0.71</td></tr>
    </tbody></table></div>
    <p class="c2-small">Report <strong>0.70 ± 0.03</strong> (mean ± standard deviation), not the best fold.</p>
  </div>
  <div class="k5-sim-panel"><h4>The confusion matrix (binary)</h4>
    <div class="c2-table-wrap"><table class="c2-table" style="text-align:center">
    <thead><tr><th>Actual \\ Predicted</th><th>Positive</th><th>Negative</th></tr></thead>
    <tbody>
    <tr><th>Positive</th><td><b>TP</b> (hit)</td><td><b>FN</b> (miss, type II)</td></tr>
    <tr><th>Negative</th><td><b>FP</b> (false alarm, type I)</td><td><b>TN</b> (correct rejection)</td></tr>
    </tbody></table></div>
    <p class="c2-small">Rows = truth, columns = prediction. Precision reads down the predicted-positive column; recall reads across the actual-positive row. For k classes the matrix is k × k and the diagonal holds the correct predictions.</p>
  </div>
</div>
<div class="k5-grid-3">
  <div class="k5-pill-card"><h4>Stratified k-fold</h4><p>Each fold keeps the class ratio — essential when only 5 % of modules are buggy.</p></div>
  <div class="k5-pill-card amber"><h4>Leave-one-out</h4><p>k = N: every example is a fold. Nearly unbiased, very expensive.</p></div>
  <div class="k5-pill-card blue"><h4>Hold-out discipline</h4><p>Tune on validation folds; touch the final test set once. Tuning on test data is leakage.</p></div>
</div>
"""

CM_3CLASS = """
<div class="k5-story"><strong>PU Fall 2025, Q5(a), 8 marks.</strong> A three-class image classifier is tested; the confusion matrix (rows = actual, columns = predicted) is below. The paper says 600 samples, but the cells add up to <strong>570</strong> — use 570 and say so in your answer.</div>
<div class="c2-cols">
  <div class="k5-sim-panel"><h4>Matrix and totals</h4>
    <div class="c2-table-wrap"><table class="c2-table" style="text-align:center">
    <thead><tr><th>Actual \\ Pred</th><th>A</th><th>B</th><th>C</th><th>Row total</th></tr></thead>
    <tbody>
    <tr><th>A</th><td><b>150</b></td><td>25</td><td>15</td><td>190</td></tr>
    <tr><th>B</th><td>20</td><td><b>130</b></td><td>30</td><td>180</td></tr>
    <tr><th>C</th><td>10</td><td>35</td><td><b>155</b></td><td>200</td></tr>
    <tr><th>Column total</th><td>180</td><td>190</td><td>200</td><td>570</td></tr>
    </tbody></table></div>
    <div class="c2-formula">(i) Accuracy = (150 + 130 + 155)/570 = 435/570 = <strong>0.763 (76.3 %)</strong></div>
  </div>
  <div class="k5-sim-panel"><h4>(ii) Per-class metrics</h4>
    <div class="c2-table-wrap"><table class="c2-table" style="text-align:center">
    <thead><tr><th>Class</th><th>Precision = TP/column</th><th>Recall = TP/row</th><th>F1 = 2PR/(P+R)</th></tr></thead>
    <tbody>
    <tr><td>A</td><td>150/180 = 0.833</td><td>150/190 = 0.789</td><td>0.811</td></tr>
    <tr><td>B</td><td>130/190 = <b>0.684</b></td><td>130/180 = <b>0.722</b></td><td><b>0.703</b></td></tr>
    <tr><td>C</td><td>155/200 = 0.775</td><td>155/200 = 0.775</td><td>0.775</td></tr>
    </tbody></table></div>
    <p class="c2-small">Macro averages: P = 0.764, R = 0.762, F1 = 0.763.</p>
  </div>
</div>
<div class="c2-callout warn"><strong>(iii) Worst class: B.</strong> It has the lowest precision (0.684), recall (0.722) and F1 (0.703). B is confused in both directions: 50 B images were predicted as A or C (30 of them as C), and 60 A/C images were wrongly called B (35 of them actually C). The B–C boundary is the weakest part of the model.</div>
"""

OLDER_SYLLABUS = """
<p class="c2-lead">Papers set under the <strong>previous syllabus</strong> (2023–2024) also ask about four networks that are no longer listed. Know one paragraph and one diagram of each.</p>
<div class="k5-grid-2">
  <div class="k5-pill-card"><h4>Adaline (Widrow &amp; Hoff, 1960)</h4><p>Adaptive Linear Neuron: same structure as the perceptron, but it learns from the <em>linear</em> output z before the threshold, minimising MSE with the delta (LMS) rule w ← w + η(t − z)x. The error is continuous, so it learns even when the class is right — the ancestor of gradient descent.</p></div>
  <div class="k5-pill-card amber"><h4>Radial basis function (RBF) network</h4><p>Three layers: input → hidden RBF units φⱼ(x) = exp(−‖x − cⱼ‖²/2σ²) → linear output. Each hidden unit responds to inputs near its centre cⱼ. Centres often come from k-means; output weights from least squares. Used for function approximation, time-series prediction and classification; trains fast.</p></div>
  <div class="k5-pill-card blue"><h4>Hopfield network (1982)</h4><p>A single layer of fully connected binary neurons with symmetric weights (wᵢⱼ = wⱼᵢ, wᵢᵢ = 0). Patterns are stored with the Hebbian rule wᵢⱼ = Σₚ xᵢᵖxⱼᵖ. Given a noisy or partial pattern, neurons update until the network settles in the nearest stored pattern: <em>content-addressable (associative) memory</em>. Each update lowers an energy E = −½ΣΣwᵢⱼxᵢxⱼ. Capacity ≈ 0.14 N patterns. Uses: pattern completion, noise removal, optimisation.</p></div>
  <div class="k5-pill-card"><h4>Elastic net</h4><p>Regularised regression with both penalties: L = MSE + λ₁Σ|w| + λ₂Σw². L1 selects features (sparsity), L2 keeps correlated features stable. It reduces overfitting when there are many correlated inputs.</p></div>
</div>
<div class="c2-callout"><strong>How to answer:</strong> definition → diagram → learning rule → one application. That structure earns full marks for a 5-mark short note.</div>
"""

# ---------------------------------------------------------------------------
# Depth readings for the slides above
# ---------------------------------------------------------------------------

R_TYPES = """
The three paradigms differ in **where the learning signal comes from**: labels (supervised), the structure of the data itself (unsupervised), or rewards from acting in an environment (reinforcement).

## How to tell them apart
- Is there a correct answer stored with every example? → **supervised**.
- Is there no answer at all, only data to organise? → **unsupervised**.
- Does the system act, and learn later whether the action was good? → **reinforcement**.

## Writing the 7-mark comparison
1. Define machine learning (Mitchell: improves at task T, measured by P, with experience E).
2. One paragraph per paradigm: data, goal, feedback, one algorithm, one real example.
3. A comparison table with at least five rows: data, feedback, goal, tasks, algorithms, evaluation.
4. One line on semi-supervised / self-supervised learning for extra credit.

> Example: Gmail's spam filter (supervised: users label spam), Google News grouping stories (unsupervised clustering), AlphaGo (reinforcement: reward = win).

?? A model groups customers into segments, and an analyst then names each segment. Which paradigm? || Unsupervised — the clusters are found without labels; naming them afterwards is human interpretation, not training data.
"""

R_KMEANS = """
Unsupervised learning still **trains**: it repeatedly improves an objective computed from the data alone. In k-means the objective is the total squared distance of every point to its cluster centre.

## The two alternating steps
1. **Assignment**: each point joins the nearest centre.
2. **Update**: each centre moves to the mean of its points.
Each step can only lower the objective, so the algorithm always stops — but possibly in a poor local optimum that depends on the start.

## Practical points
- Choose k with the elbow method (plot the objective against k).
- Run several random starts (or k-means++) and keep the best.
- Scale the features first: a feature in thousands dominates one in units.

> Example: in the slide, the bad start puts T2 with the far group; one update of the means repairs it. Show distances in a table in the exam — the method marks are there.

?? Why does k-means need the number k in advance, while hierarchical clustering does not? || k-means optimises a fixed number of centres; hierarchical clustering builds the whole merge tree and you cut it at any level afterwards.
"""

R_BNN = """
A **synapse** is the gap between an axon terminal and the next neuron's dendrite; neurotransmitters carry the signal across. Its strength changes with experience — **synaptic plasticity** — and that is the biological fact behind artificial weights.

## Biological neuron, part by part
- **Dendrites** receive signals from thousands of other neurons.
- **Soma** (cell body) sums them.
- **Axon hillock** fires a spike when the sum crosses a threshold.
- **Axon** carries the spike to the synapses of the next neurons.

## The mapping
dendrites :: inputs xᵢ
synaptic strength :: weight wᵢ
soma summation :: z = Σwᵢxᵢ + b
threshold firing :: activation φ(z)
axon :: output to the next layer
plasticity :: weight update during training

> Remember: the brain learns with local rules (Hebbian); ANNs learn with a global error signal (backpropagation). That difference is a favourite "differences" point.

?? Give two similarities and two differences between a BNN and an ANN. || Similar: weighted connections, threshold-like activation (also: learning by changing connection strength). Different: scale (86 billion neurons), energy (20 W), spikes vs real numbers, Hebbian plasticity vs backpropagation.
"""

R_PERCEPTRON = """
The perceptron learning rule changes the weights **only when the prediction is wrong**, and always in the direction that reduces that error: w ← w + η(t − ŷ)x, b ← b + η(t − ŷ).

## How to lay out the exam answer
1. Draw the perceptron (inputs, weights, bias, summation, step, output).
2. Write the algorithm in numbered steps.
3. Give the AND truth table and the initial values.
4. Trace in a table: epoch, input, target, weights, z, ŷ, error, new weights.
5. Stop after an epoch with no error and state the final line w₁x₁ + w₂x₂ + b = 0.

## Why it converges
AND is **linearly separable**: one straight line puts (1,1) on one side and the rest on the other. The perceptron convergence theorem guarantees that the rule finds such a line in a finite number of updates. XOR is not separable, so the same rule cycles forever.

> Mistake: forgetting to update the bias, or using the new weights before finishing the current row. Update after each row, with that row's input.

?? Train OR with the same start (w = 0.3, −0.1; b = −0.2; η = 0.1). Which input is misclassified first? || (0,1): z = −0.1 − 0.2 = −0.3 → ŷ = 0 but t = 1, so w₂ and b increase by 0.1.
"""

R_BACKPROP = """
Backpropagation computes the gradient of the loss for **every** weight by applying the chain rule from the output back to the input, reusing each layer's δ for the layer below.

## The algorithm in steps
1. **Forward pass**: compute and store every z and activation.
2. **Output error**: δ_o = ∂L/∂z_o; for sigmoid + ½(t − y)²: δ_o = (y − t)·y(1 − y).
3. **Hidden errors**: δⱼ = (Σ δ_next·w_next)·φ′(zⱼ); for sigmoid φ′ = h(1 − h).
4. **Gradients**: ∂L/∂w = δ (of the receiving neuron) × activation (of the sending neuron).
5. **Update**: w ← w − η·∂L/∂w, after all δ have been computed.
6. Repeat for the next example or batch.

> Formula: ∂L/∂w₁₁ = ∂L/∂y · ∂y/∂z_o · ∂z_o/∂h₁ · ∂h₁/∂z₁ · ∂z₁/∂w₁₁ — five factors, the whole idea of the chain rule.

## Why it matters
Without backpropagation, each of millions of gradients would need its own forward pass. Backprop gets all of them for the price of about two passes.

?? In the slide, why does w₂₁ not change? || Its gradient is δ₁·x₂ and x₂ = 0 — an input that is zero carries no blame for the error.
"""

R_LOSS = """
The **loss function** is the objective of training: a single number that says how wrong the network is. Backpropagation differentiates it, and the optimiser lowers it.

## Three roles
1. **Measure**: compare prediction and target on every example.
2. **Guide**: its derivative is the seed of every gradient.
3. **Express priorities**: choose the loss (and class weights) that matches what an error costs.

## Choosing a loss
- Regression → **MSE** (1/n)Σ(y − ŷ)² (or MAE when outliers must not dominate).
- Binary classification → sigmoid + **binary cross-entropy** −[y log ŷ + (1 − y) log(1 − ŷ)].
- Multi-class → softmax + **categorical cross-entropy** −Σ yₖ log ŷₖ.

> Example: a network predicts 0.01 for a buggy module (t = 1). Cross-entropy loss is 4.6 and the gradient −0.99 pulls hard; MSE gives a gradient of only −0.0098 — the network would barely react.

?? Why is accuracy not used as the training loss? || It is a step function of the weights: a tiny weight change usually changes no prediction, so its gradient is zero almost everywhere.
"""

R_REG = """
**Regularisation** is any change to training that lowers the validation error, even at the cost of a slightly higher training error. It fights **overfitting** (high variance).

## Diagnosing from the curves
- Training ↓, validation ↓ then ↑ → overfitting: regularise, add data, stop early.
- Both high → underfitting: bigger model, more epochs, better features, less λ.

## L1 vs L2 in one picture
L1's penalty has a constant slope, so small weights are pushed all the way to zero (sparse). L2's slope is proportional to the weight, so large weights shrink most and small weights barely move (smooth).

## Dropout and BatchNorm
- **Dropout** randomly removes units during training only; at test time all units are used (inverted dropout already rescaled during training).
- **BatchNorm** normalises each layer's inputs per mini-batch, then rescales with learned γ, β. It mainly speeds and stabilises training; its batch noise also regularises a little.

?? A model has 99 % training accuracy and 70 % validation accuracy. Name three things to try, in order. || More (or augmented) data, then stronger regularisation (L2, dropout), then a smaller model or early stopping — measuring after each change.
"""

R_OPT = """
**Gradient descent** moves every weight a small step against its gradient: w ← w − η∇L. The variants differ in how much data each gradient uses and how the step is scaled.

## Batch, stochastic, mini-batch
- **Batch**: exact gradient, one step per epoch.
- **Stochastic**: one example per step, noisy but fast.
- **Mini-batch**: the compromise used in practice.

## Adam in words
Adam keeps two running averages per weight: **m**, the average gradient (direction, like momentum), and **v**, the average squared gradient (how large and noisy it is). The step is m̂/√v̂ — so steady small gradients get bigger steps and noisy large ones get smaller steps. Bias correction fixes the start, when m and v are still near 0.

> Formula: w ← w − η·m̂/(√v̂ + ε), with β₁ = 0.9, β₂ = 0.999, η = 0.001.

?? Why can a learning rate that works for SGD be too small for Adam, or the reverse? || Adam's step is roughly η per weight regardless of gradient size, while SGD's step is η times the gradient — the same η means different step lengths.
"""

R_CV = """
**Cross-validation** estimates how well a model will do on new data, and how much that estimate varies. The **confusion matrix** shows which mistakes the model makes.

## k-fold, step by step
1. Shuffle and split the data into k equal folds (stratified for classification).
2. For i = 1..k: train on the other k − 1 folds, test on fold i.
3. Report the mean and standard deviation of the k scores.
4. Retrain the chosen model on all the data for deployment.

## Reading a confusion matrix
TP :: predicted positive, actually positive
FP :: predicted positive, actually negative (false alarm)
FN :: predicted negative, actually positive (missed case)
TN :: predicted negative, actually negative

> Mistake: normalising or selecting features on the whole dataset before splitting. The test fold then leaks into training — do every preprocessing step inside each fold.

?? With 1,000 examples and 10-fold CV, how many models are trained and how large is each test fold? || Ten models; each test fold has 100 examples and each training set 900.
"""

R_CM3 = """
For **k classes**, the confusion matrix is k × k. Each class is treated as "positive" in turn: its TP is the diagonal cell, its FP is the rest of its **column**, its FN the rest of its **row**.

## Recipe for the exam
1. Add row and column totals; check the grand total against the question.
2. Accuracy = trace / total.
3. For each class: precision = diagonal / column total, recall = diagonal / row total, F1 = 2PR/(P + R).
4. Macro-average = plain mean over classes; weighted average uses class sizes.
5. Name the worst class using F1, and explain which confusions cause it.

> Remember: in this paper the cells add to 570, not 600. Write "the matrix totals 570, so 570 is used" — examiners reward noticing it.

?? If 20 extra B images had been predicted correctly instead of as C, how would B's recall change? || 150/180 = 0.833 instead of 0.722.
"""

R_OLDER = """
These four topics come from the previous syllabus but still appear in question banks and older papers. Learn each as definition → diagram → learning rule → application.

## Quick contrasts
- Perceptron vs **Adaline**: both linear units; the perceptron learns from the thresholded output, Adaline from the linear output (delta / LMS rule).
- MLP vs **RBF**: MLP hidden units are global (weighted sums); RBF units are local (respond near a centre).
- Feedforward vs **Hopfield**: Hopfield is recurrent and fully connected; it recalls stored patterns instead of mapping input to output.
- L1 / L2 vs **elastic net**: elastic net combines both penalties.

?? A Hopfield network with 100 neurons: roughly how many random patterns can it store reliably? || About 0.14 × 100 = 14.
"""


# ---------------------------------------------------------------------------
# Slides
# ---------------------------------------------------------------------------

def refined_slides():
    """New Chapter 6 slides, keyed by title (organise() places them)."""
    return [
        _slide("§6.2 Types of machine learning • label, structure or reward", ML_TYPES_FULL, note(
            "Walk the table column by column, then row by row. The single question that sorts any task: who provides the learning signal — a label, the structure of the data, or a reward?",
            "Spam filter (supervised), news grouping (unsupervised), game-playing agent (reinforcement).",
            "A teacher with an answer key, a librarian sorting books with no catalogue, a puppy learning from treats.",
            "Classify: predicting tomorrow's server load from labelled history.",
            "Supervised regression — every past day has its true load.",
            "Unsupervised means 'no training'. It still trains: it optimises an objective such as cluster compactness.",
            "Next: how an unsupervised algorithm actually trains, by hand.",
        ), R_TYPES),
        _slide("§6.2.2 Unsupervised learning by hand • k-means on six tickets", KMEANS, note(
            "Do iteration 1 on the board: distances from each ticket to (1,1) and (2,1). Then move the centres to the means and repeat.",
            "Customer segmentation, grouping duplicate bug reports, compressing colours in an image.",
            "Two magnets pulling iron filings, then moving to the centre of what they caught.",
            "What happens if both starting centres are inside the left group?",
            "One cluster still captures the right group after the first update, because the far points are nearest to the centre that moved right.",
            "k-means finds the global best clustering. It finds a local optimum; restart from several seeds.",
            "Back to supervised learning: the neuron.",
        ), R_KMEANS),
        _slide("§6.3.1 Biological vs artificial neuron • synapse, BNN and ANN", BNN_ANN, note(
            "Point at each row: what biology does, what the ANN copies, what it leaves out.",
            "86 billion neurons on 20 watts versus a GPU cluster on megawatts.",
            "An aeroplane is inspired by birds but does not flap its wings.",
            "Which part of a biological neuron corresponds to the weight?",
            "The synapse — its strength.",
            "ANNs simulate the brain. They borrow three ideas (weighted inputs, threshold, learning by changing strengths) and nothing else.",
            "Now the artificial neuron itself, live.",
        ), R_BNN),
        _slide("Past paper 6 • Perceptron learns AND, full trace", PERCEPTRON_AND, note(
            "Let students do epoch 1 alone, then compare. Insist on writing z before ŷ, and updating the bias.",
            "PU 2023, 2024 and 2025 all ask this — it is the most frequent Chapter 6 calculation.",
            "A teacher who only corrects you when you are wrong, and only as much as the error.",
            "Which row of epoch 3 does not update, and why?",
            "(1,1): z = 0.0 and step(0) = 1 = t, so the error is 0.",
            "The perceptron rule updates on every example. Only on mistakes.",
            "Next: why the same rule fails on XOR.",
        ), R_PERCEPTRON),
        _slide("§6.4.1 Backpropagation by hand • one full step on a 2–2–1 network", BACKPROP_HAND, note(
            "Three panels, three board columns: forward, backward, update. Compute every δ with the old weights first.",
            "This is exactly what loss.backward() does in PyTorch, for millions of weights.",
            "Blame flowing backwards through a relay team: each runner's share depends on how much they influenced the result.",
            "Why does δ₂ have the opposite sign to δ₁?",
            "Because v₂ is negative: increasing h₂ lowers the output, which is already too low.",
            "Update weights as soon as you compute their gradient. No — all δ use the old weights.",
            "Next: what the loss function contributes to this computation.",
        ), R_BACKPROP),
        _slide("§6.4.2.1 Role of the loss function • the signal that drives learning", LOSS_ROLE, note(
            "Three roles: measure, guide, encode priorities. Then the table: same mistakes, two losses.",
            "Fraud detection weights a missed fraud 100× a false alarm — through the loss.",
            "The loss is the exam marking scheme: change the scheme and students learn different things.",
            "Why does MSE with a sigmoid learn slowly from a confident mistake?",
            "Its gradient contains σ′(z), which is almost 0 when the sigmoid saturates.",
            "Any loss that goes to zero when the prediction is right works equally well. The shape of the gradient decides how fast and what is learned.",
            "Next: stopping the network from memorising — regularisation.",
        ), R_LOSS),
        _slide("§6.4.3 Overfitting & regularization • L1, L2, dropout, batch normalization", REGULARISATION_FULL, note(
            "Start from the two curves (over- vs underfitting), then the table of fixes with their formulas.",
            "Every production model at scale uses weight decay and early stopping; most vision models use BatchNorm.",
            "A student who memorises past answers (overfitting) versus one who never studied (underfitting).",
            "Which method gives exactly-zero weights?",
            "L1 — its constant pull reaches zero.",
            "Dropout is used at test time too. No: all units are used at test time.",
            "Experiment 4 shows overfitting live.",
        ), R_REG),
        _slide("§6.5 Optimization • gradient descent (batch, SGD, mini-batch) & Adam", OPTIMISATION_FULL, note(
            "First the three GD variants by how much data each step sees, then Adam's five lines.",
            "PyTorch: torch.optim.SGD(..., momentum=0.9) vs torch.optim.Adam(..., lr=1e-3).",
            "Walking down a foggy hill: GD looks at the slope; momentum keeps your speed; Adam also adjusts stride per direction.",
            "What does v in Adam measure?",
            "The running mean of squared gradients — how large and noisy each weight's gradient is.",
            "Adam needs no learning rate. It still has η; it adapts the step per weight around it.",
            "Experiment 5 races the optimisers.",
        ), R_OPT),
        _slide("§6.6.1 Cross-validation & the confusion matrix • honest estimates", CROSS_VALIDATION, note(
            "Draw the five rounds; then the 2×2 matrix with its four names.",
            "Kaggle leaderboards punish models tuned on one split — the private test set is the next fold.",
            "Five different examiners marking the same student: the average is fairer than any one.",
            "Why stratify the folds?",
            "So each fold has the same share of rare positives; otherwise a fold may have none.",
            "Cross-validation replaces the test set. It is for model selection; keep a final test set.",
            "Now compute every metric from a matrix.",
        ), R_CV),
        _slide("Past paper 6 • Three-class confusion matrix (PU Fall 2025)", CM_3CLASS, note(
            "Total the rows and columns first, notice 570 ≠ 600, then fill the metrics table class by class.",
            "Same arithmetic as per-class reports in scikit-learn's classification_report.",
            "Each class takes a turn as 'positive'; the other two together are 'negative'.",
            "Where do most of class C's errors go?",
            "To B (35 of 45).",
            "Precision uses the row total. No — precision uses the predicted (column) total.",
            "Next: the evaluation bench experiment.",
        ), R_CM3),
        _slide("Beyond the syllabus • Adaline, RBF, Hopfield & elastic net (older papers)", OLDER_SYLLABUS, note(
            "Tell students these appear in pre-2025 papers; one paragraph each is enough.",
            "Hopfield networks are the ancestor of modern associative-memory views of transformers.",
            "Hopfield recall is like remembering a song from its first three notes.",
            "What is stored in a Hopfield network's weights?",
            "The patterns themselves, by the Hebbian outer-product rule.",
            "These are obsolete. The ideas (delta rule, local units, energy minimisation, combined penalties) are everywhere.",
            "Back to the exam practice set.",
        ), R_OLDER),
    ]


# ---------------------------------------------------------------------------
# Real depth readings for the worked examples (replacing the generic template)
# ---------------------------------------------------------------------------

WE_READINGS = {
    "Worked example 6.1": """
A neuron's output is computed in two steps: the **weighted sum** z = Σwᵢxᵢ + b, then the **activation** a = φ(z). Show both steps in the exam; the method marks are in z.

> Example: z = 0.8·1.0 − 0.4·0.5 + 0.1 = 0.7, σ(0.7) = 1/(1 + e^(−0.7)) = 1/1.497 = 0.668.

## Useful values of e^(−z)
e^(−0.5) = 0.607, e^(−0.7) = 0.497, e^(−1) = 0.368, e^(−2) = 0.135. With these you can compute any sigmoid in the exam without a table.

?? With the same inputs and weights, what bias makes the output exactly 0.5? || z must be 0: 0.6 + b = 0, so b = −0.6.
""",
    "Worked example 6.2": """
ReLU passes positive z unchanged and outputs 0 for negative z. A neuron whose z is negative for every input outputs 0 always and gets zero gradient — a **dead ReLU**.

## Why the bias matters more with ReLU
With sigmoid the bias only moves the output along a smooth curve; with ReLU it decides whether the neuron is active at all.

> Mistake: writing ReLU(−0.4) = −0.4. ReLU never outputs a negative number.

?? Name two ways to reduce dead ReLUs. || A smaller learning rate (big updates push biases very negative), and Leaky ReLU (a small slope such as 0.01z for z < 0); He initialisation also helps.
""",
    "Worked example 6.3": """
The AND trace converges because AND is linearly separable. The **full** trace to convergence is on the "Past paper 6 • Perceptron learns AND" slide; this slide is the compact version with a different start.

## The update rule
w ← w + η(t − ŷ)x and b ← b + η(t − ŷ). Only misclassified rows change anything.

?? After training, which inputs lie exactly on the decision line? || Those with z = 0. Using step(0) = 1 matters for them, so always state your step convention.
""",
    "Worked example 6.4": """
XOR's positive points (0,1) and (1,0) sit on one diagonal and its negative points on the other; no single straight line separates them. A **hidden layer** gives two lines (OR and NAND, or OR and AND), and the output combines them.

> Remember: XOR = (x₁ OR x₂) AND NOT (x₁ AND x₂). Two hidden neurons are enough.

?? Which is the smallest network that can compute XOR with step units? || 2 inputs → 2 hidden neurons → 1 output neuron.
""",
    "Worked example 6.5": """
One gradient step: compute the prediction, the error, the gradient, then move the weight **against** the gradient. With MSE and ŷ = wx, ∂L/∂w = (ŷ − y)x.

## Reading the table
The error shrinks by the factor (1 − ηx²) = 0.9 each step, so it decays geometrically. If η·x² > 2 the factor is below −1 and the weight oscillates with growing amplitude: divergence.

?? With x = 1, which learning rate reaches w = 1 in exactly one step? || η = 1: w = 0 − 1·(0 − 1)·1 = 1.
""",
    "Worked example 6.6": """
Cross-entropy is −log of the probability given to the correct class. It is small when that probability is near 1 and grows without bound as it approaches 0.

> Formula: binary cross-entropy L = −[y log ŷ + (1 − y) log(1 − ŷ)]; with sigmoid, ∂L/∂z = ŷ − y.

?? A model gives probability 0.5 to the correct class. What is the cross-entropy, and what would a model that always guesses 50 % score on average? || −ln 0.5 = 0.693 — the baseline any useful binary classifier must beat.
""",
    "Worked example 6.7": """
Read a binary confusion matrix in this order: TP, FN (actual positives), FP, TN (actual negatives). Then precision = TP/(TP + FP), recall = TP/(TP + FN), F1 = 2PR/(P + R), accuracy = (TP + TN)/total.

## Interpreting
Accuracy 92 % sounds good, but 6 of 24 buggy modules escaped (recall 75 %) and 10 of 28 alarms were false (precision 64 %). Which matters more depends on the cost of each error.

?? Compute the metrics of "always predict clean" on these 200 modules. || TP = 0, FP = 0, FN = 24, TN = 176: accuracy 88 %, recall 0, precision undefined (0/0), F1 0.
""",
    "Worked example 6.8": """
Momentum keeps a **velocity** v that accumulates past gradients: v ← βv + η∇L, w ← w − v. With a constant gradient the velocity approaches η·|∇L|/(1 − β) = 10× the plain step when β = 0.9.

## Reading the table
Plain GD moves 0.1 every step (0.5 after five steps). Momentum's steps grow 0.1, 0.19, 0.271, … so it has moved 1.31 after five steps — and will overshoot a target at w = 1.

?? With β = 0.9, what is the largest step size momentum reaches under a constant gradient of −1 and η = 0.1? || η/(1 − β) = 0.1/0.1 = 1.0 per step.
""",
    "Worked example 6.9": """
A fully connected layer from n inputs to m neurons has n·m weights and m biases. Sum over layers for the total.

> Formula: params = Σ (nᵢ·nᵢ₊₁ + nᵢ₊₁).

?? How many parameters does a 2–2–1 network have (the backpropagation slide)? || (2·2 + 2) + (2·1 + 1) = 6 + 3 = 9.
""",
    "Worked example 6.10": """
The sigmoid's derivative σ(z)(1 − σ(z)) is at most 0.25 (at z = 0). Backpropagation multiplies one such factor per layer, so ten sigmoid layers scale the gradient by at most 0.25¹⁰ ≈ 10⁻⁶: the **vanishing gradient**.

## Fixes
ReLU (derivative 1 for z > 0), He / Xavier initialisation, batch normalisation, residual (skip) connections, and LSTM gates for sequences.

?? What is the largest derivative of tanh, and does tanh solve the problem? || 1 at z = 0; it is better than sigmoid near zero but still saturates for large |z|, so deep tanh stacks still suffer.
""",
    "Worked example 6.11": """
**Inverted dropout**: during training each unit is kept with probability p and the kept activations are divided by p, so the expected activation is unchanged. At test time no unit is dropped and nothing is rescaled.

> Mistake: dropping units at test time, or forgetting the 1/p scaling in a hand-written implementation — the network's outputs then shift between training and deployment.

?? With p = 0.8, a kept unit's activation of 2.0 is passed on as what value during training? || 2.0/0.8 = 2.5.
""",
    "Worked example 6.12": """
Three loss-curve signatures cover most training failures: **flat** (learning rate too small, dead units, a bug in the data pipeline), **oscillating or NaN** (learning rate too large, exploding gradients), **training down, validation up** (overfitting).

## Answer structure
Symptom → mechanism → cure. "Validation loss rises after epoch 5 while training loss falls: the model memorises noise; add L2 or dropout, or stop at epoch 5."

?? Both curves fall but stay far apart from the start. What does that suggest? || Training and validation data come from different distributions (or leakage in the training set) — check the split before tuning the model.
""",
}


def improve_readings(slides):
    """Replace the generic worked-example readings with real study notes."""
    for s in slides:
        for prefix, text in WE_READINGS.items():
            if s["title"].startswith(prefix + " "):
                s["reading"] = text.strip()
    return slides


# ---------------------------------------------------------------------------
# Teaching order
# ---------------------------------------------------------------------------

# Each entry is a title prefix; organise() takes the first unused slide whose title starts with it.
ORDER = [
    "Artificial Neural Networks", "Opening story", "Chapter route",
    # 6.1–6.2
    "§6.1 What is machine learning", "§6.2 Types of machine learning", "§6.2.2 Unsupervised",
    "Experiment 1 ", "Drill 6.A", "Checkpoint 6.1–6.2",
    "§6.3 Neural Networks • Section",
    # 6.3
    "§6.3.1–6.3.2 From brain to neuron", "§6.3.1 Biological vs artificial", "Experiment 2 ",
    "Worked example 6.1 ", "Worked example 6.2 ", "Board exercise 6.1 ",
    "§6.3.2.2 Components", "Table 6.1 ", "Drill 6.B",
    "§6.3.3 Architectures", "Board exercise 6.4 ",
    "§6.3.4 Perceptrons", "Past paper 6 • Perceptron", "Worked example 6.3 ", "Board exercise 6.2 ",
    "Worked example 6.4 ", "Experiment 3 ", "Worked example 6.9 ", "Drill 6.C", "Checkpoint 6.3 ",
    "§6.4 Training • Section",
    # 6.4
    "§6.4.1–6.4.2 The training loop", "§6.4.1 Backpropagation by hand", "Board exercise 6.3 ",
    "Worked example 6.5 ", "Worked example 6.10 ",
    "§6.4.2.1 Role of the loss", "Worked example 6.6 ", "Table 6.2 ",
    "§6.4.3 Overfitting", "Worked example 6.11 ", "Experiment 4 ", "Drill 6.D",
    "§6.5 Optimization • Section",
    # 6.5
    "§6.5 Optimization • gradient", "Worked example 6.8 ", "Table 6.3 ", "Experiment 5 ",
    "Worked example 6.12 ", "Board exercise 6.6 ", "Drill 6.E", "Checkpoint 6.4–6.5",
    "§6.6 Evaluation • Section",
    # 6.6
    "§6.6 Model evaluation", "§6.6.1 Cross-validation", "Worked example 6.7 ",
    "Past paper 6 • Three-class", "Board exercise 6.5 ", "Experiment 6 ", "Checkpoint 6.6",
    "§6.7 SE Applications • Section",
    # 6.7
    "§6.7 Neural networks in software", "Applications 6.1 ", "Applications 6.3 ", "Drill 6.F",
    "Chapter sections complete",
    # Study kit
    "Chapter summary", "Formula sheet 6.1 ", "Formula sheet 6.2 ",
    "Glossary 6.1 ", "Glossary 6.2 ", "Glossary 6.3 ",
    "Common mistake 6.1 ", "Common mistake 6.2 ", "Common mistake 6.3 ", "Common mistake 6.4 ",
    "Myth 6.1 ", "Myth 6.2 ", "Myth 6.3 ", "Myth 6.4 ", "Myth 6.5 ", "Myth 6.6 ",
    "Timeline 6.1 ", "Timeline 6.2 ", "Beyond the syllabus",
    "Exam practice 6.1 ", "Exam practice 6.2 ", "Exam practice 6.3 ",
    "Exam practice 6.4 ", "Exam practice 6.5 ", "Exam practice 6.6 ",
    "Lab prep 6.1 ", "Lab prep 6.2 ", "Lab prep 6.3 ",
    "Interview drill 6.1 ", "Interview drill 6.2 ", "Applications 6.2 ",
    "Project 6.1 ", "Project 6.2 ",
    "Chapter 6 assessment", "Review questions",
]


def organise(slides, order=ORDER):
    """Return the slides in teaching order. Every slide must be placed exactly once."""
    pool = list(slides)
    out = []
    for prefix in order:
        for i, s in enumerate(pool):
            if s["title"].startswith(prefix):
                out.append(pool.pop(i))
                break
        else:
            raise ValueError(f"organise: no slide for {prefix!r}")
    if pool:
        raise ValueError("organise: slides not placed: " + "; ".join(s["title"] for s in pool))
    return out

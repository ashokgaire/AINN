"""Chapter 7 expansion deck: worked examples, practice drills, board exercises,
comparison tables, myth-busting, glossary, lab prep and exam practice.

Spliced into build_chapter7_slides() before the chapter summary, taking the
deck from 23 to 80+ slides. Every slide carries its own depth reading via the
"reading" key (apply_reading uses it as a fallback).
"""

from chapter2_deck import mcq, note, quiz, render_notes


def _n(say, example, analogy, ask, answer, myth, transition):
    return render_notes(note(say, example, analogy, ask, answer, myth, transition))


def _slide(title, body, notes, demo="", reading=""):
    d = {"title": title, "body": body, "notes": notes, "demo": demo}
    if reading:
        d["reading"] = reading
    return d


def _tbl(rows):
    """Render a list-of-rows (first row = header) as a styled table."""
    from html import escape
    head = rows[0]
    h = "".join(f"<th>{escape(str(c))}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{escape(str(c))}</td>" for c in row) + "</tr>" for row in rows[1:])
    return f'<div class="table-wrap"><table class="k4-roomy"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


# ---------------------------------------------------------------------------
# Worked examples (hand calculations the exam expects)
# ---------------------------------------------------------------------------

WE7_1 = """
<div class="k7-story"><strong>Setup.</strong> Input 32×32×3 (RGB). Conv layer: 64 filters of size 3×3, stride 1, padding "same" (p=1). Compute the output shape and the parameter count of this layer.</div>
<div class="c2-formula">Output side = ⌊(H + 2p − k)/s⌋ + 1 = ⌊(32 + 2·1 − 3)/1⌋ + 1 = ⌊31⌋ + 1 = 32. Output: 32×32×64.<br>Parameters per filter = C_in × k × k + 1 (bias) = 3×3×3 + 1 = 28. Total = 64 × 28 = 1,792.</div>
<div class="k5-grid-2">
  <div class="c2-callout tip"><strong>Compare with FC:</strong> one 1024-neuron layer on a flattened 32×32×3 = 3,072-vector needs 3,072×1024 + 1024 ≈ 3.1M parameters. The conv layer does the same spatial work with 1,792 — a 1,700× saving from weight sharing.</div>
  <div class="c2-callout warn"><strong>Misconception check:</strong> "more filters = more parameters per filter." No — parameters per filter depend only on C_in and k²; adding filters scales the count linearly, not quadratically.</div>
</div>
"""

WE7_2 = """
<div class="k7-story"><strong>Setup.</strong> Input 28×28×1 (MNIST-style). Pipeline: conv 5×5, 16 filters, stride 1, valid (p=0) → max pool 2×2 (s=2) → conv 3×3, 32 filters, stride 1, valid → max pool 2×2 → flatten → FC 128 → softmax 10. Trace every shape and count every parameter.</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Stage</th><th>Output shape</th><th>Parameters</th><th>Formula used</th></tr></thead>
<tbody>
<tr><td>Input</td><td>28×28×1</td><td>—</td><td>—</td></tr>
<tr><td>Conv 5×5, 16, s=1, p=0</td><td>24×24×16</td><td>16×(1×5×5+1) = 416</td><td>⌊(28−5)/1⌋+1 = 24</td></tr>
<tr><td>Max pool 2×2</td><td>12×12×16</td><td>0</td><td>each side halves</td></tr>
<tr><td>Conv 3×3, 32, s=1, p=0</td><td>10×10×32</td><td>32×(16×3×3+1) = 4,640</td><td>⌊(12−3)/1⌋+1 = 10</td></tr>
<tr><td>Max pool 2×2</td><td>5×5×32</td><td>0</td><td>⌊10/2⌋ = 5</td></tr>
<tr><td>Flatten</td><td>800</td><td>0</td><td>5×5×32 = 800</td></tr>
<tr><td>FC 128</td><td>128</td><td>800×128+128 = 102,528</td><td>in×out+out</td></tr>
<tr><td>Softmax 10</td><td>10</td><td>128×10+10 = 1,290</td><td>in×out+out</td></tr>
<tr><td><strong>Total</strong></td><td></td><td><strong>108,874</strong></td><td>94 % of it in the first FC layer</td></tr>
</tbody></table></div>
<div class="c2-callout tip"><strong>Exam habit:</strong> write the shape table row by row <em>before</em> touching the formula. The flatten stage is where most students lose marks — 5×5×32 = 800, not 128.</div>
"""

WE7_3 = """
<div class="k7-story"><strong>Setup.</strong> A 1-D convolution filters a 12-step NCIT server-load sequence x = [2,3,5,4,6,7,5,4,3,2,3,4] with kernel w = [1, 0, −1] (a discrete edge detector), stride 1, no padding. Compute the response and interpret it.</div>
<div class="c2-formula">y[t] = x[t]·w[0] + x[t+1]·w[1] + x[t+2]·w[2] = x[t] − x[t+2].<br>Responses: [2−5, 3−4, 5−6, 4−7, 6−5, 7−4, 5−3, 4−2, 3−3, 2−4] = [−3, −1, −1, −3, 1, 3, 2, 2, 0, −2].</div>
<div class="k5-grid-2">
  <div class="c2-callout"><strong>Interpretation:</strong> y[t] = x[t] − x[t+2] is negative where the load <em>rises</em> over the window (t = 0–3: −3, −1, −1, −3) and positive where it <em>falls</em> (t = 4–7). The kernel is a falling-edge detector; flip it to [−1, 0, 1] to detect rises. This is exactly what a 1-D conv layer learns on sequences — the same kernel maths as 2-D convolution, one axis instead of two.</div>
  <div class="c2-callout warn"><strong>Misconception check:</strong> "1-D convolution needs an RNN." No — convolution along the time axis works too; the difference is that convolution has a <em>fixed receptive field</em> while an RNN's is unbounded (in principle).</div>
</div>
"""

WE7_4 = """
<div class="k7-story"><strong>Setup.</strong> LSTM cell, input dimension 4, hidden size 8. Count the parameters of one LSTM layer, then compare with a plain RNN layer of the same hidden size.</div>
<div class="c2-formula">Plain RNN: W_hh (8×8) + W_xh (8×4) + biases (8) = 64 + 32 + 8 = 104.<br>LSTM: three gate weight sets + one candidate set, each with W_x (h_in=4) and W_h (8) parts, plus biases: 4 × [(8×4) + (8×8) + 8] = 4 × (32+64+8) = 4 × 104 = 416.</div>
<div class="k5-grid-2">
  <div class="c2-callout tip"><strong>Ratio:</strong> the LSTM has ~4× the parameters of the plain RNN for the same shapes. GRU sits in between (~3×): it merges the cell state into the hidden state and uses 2 gates instead of 3.</div>
  <div class="c2-callout warn"><strong>Misconception check:</strong> "more parameters = better memory." Gates are what fix vanishing gradients, not raw capacity — a well-gated small LSTM beats an ungated big RNN on long sequences.</div>
</div>
"""

WE7_5 = """
<div class="k7-story"><strong>Setup.</strong> Vanishing-gradient arithmetic. A plain tanh-RNN recurrence multiplies the gradient by W_hh at every step. If the spectral radius of W_hh is 0.5, how much of the gradient from step 1 survives at step 20? What if the radius is 2?</div>
<div class="c2-formula">Survival factor = ρ^T where ρ is the spectral radius and T the number of steps.<br>ρ = 0.5, T = 20: 0.5²⁰ = 1/2²⁰ ≈ 9.5×10⁻⁷ — effectively zero memory.<br>ρ = 2, T = 20: 2²⁰ ≈ 10⁶ — exploding gradients, NaN losses.<br>ρ = 1 (the LSTM's additive cell update with f≈1): 1²⁰ = 1 — the constant error carousel.</div>
<div class="k5-grid-2">
  <div class="c2-callout"><strong>Why gates fix it:</strong> cₜ = fₜ⊙cₜ₋₁ + iₜ⊙c̃ₜ is <em>additive</em> in the carried state. With fₜ ≈ 1 the gradient path multiplies by ≈1 at each step instead of ρ — memory survives arbitrarily long.</div>
  <div class="c2-callout warn"><strong>Misconception check:</strong> "ReLU removes vanishing gradients everywhere." ReLU's derivative is exactly 1 (no decay) on the positive side, but the recurrence matrix W_hh still controls long-range flow — gates are the real fix for sequences.</div>
</div>
"""

WE7_6 = """
<div class="k7-story"><strong>Setup.</strong> GRU update gate arithmetic. At step t the update gate zₜ = σ(W_z·[hₜ₋₁, xₜ] + b_z) = σ(0.8) ≈ 0.69, and the candidate h̃ₜ = tanh(...) has component 0.5, while hₜ₋₁'s component is −0.2. Compute hₜ's component and interpret z.</div>
<div class="c2-formula">hₜ = (1 − zₜ)⊙hₜ₋₁ + zₜ⊙h̃ₜ = (1 − 0.69)(−0.2) + 0.69(0.5) = 0.31×(−0.2) + 0.69×0.5 = −0.062 + 0.345 = 0.283.<br>z ≈ 0.69 means ~69% new information, ~31% retained memory — a balanced blend.</div>
<div class="k5-grid-2">
  <div class="c2-callout tip"><strong>Compare with the LSTM:</strong> the LSTM does the same blend with <em>two</em> paths (cell state cₜ and hidden hₜ) and three gates; the GRU does it with one path and two gates. Same idea — gated multiplicative interpolation.</div>
  <div class="c2-callout warn"><strong>Misconception check:</strong> "zₜ = 0.5 is the best value." No — z is learned per step and per component; the point is that the gate <em>decides</em> the blend, it is not a fixed constant.</div>
</div>
"""

WE7_7 = """
<div class="k7-story"><strong>Setup.</strong> Sequence-mapping selection for four NCIT tasks. For each, choose 1→1, many→1, many→many or seq2seq, and justify.</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Task</th><th>Mapping</th><th>Why</th></tr></thead>
<tbody>
<tr><td>Classify one log line as anomaly</td><td>1→1</td><td>One input, one label; no history needed.</td></tr>
<tr><td>Will server load spike this hour?</td><td>many→1</td><td>A window of history summarised into one decision.</td></tr>
<tr><td>Forecast load for every future hour</td><td>many→many</td><td>Each output step depends on the sequence so far.</td></tr>
<tr><td>Translate an English ticket into Nepali</td><td>seq2seq (encoder–decoder)</td><td>Variable-length input to variable-length output.</td></tr>
</tbody></table></div>
<div class="c2-callout tip"><strong>Exam rule of thumb:</strong> choose the mapping by the <em>output shape</em>, not the input. Then ask how much history the output needs — that is your window length.</div>
"""

WE7_8 = """
<div class="k7-story"><strong>Setup.</strong> Receptive-field growth. A CNN stacks conv 3×3 (stride 1) then pool 2×2 (s=2) then conv 3×3 then pool 2×2. How large is the input patch each final feature sees?</div>
<div class="c2-formula">Rule: RF ← RF + (k − 1)·J, then J ← J·s, where J is the distance in input pixels between neighbouring units (the "jump"). Start RF = 1, J = 1.<br>conv 3×3, s=1: RF = 1 + 2·1 = <strong>3</strong>, J = 1<br>pool 2×2, s=2: RF = 3 + 1·1 = <strong>4</strong>, J = 2<br>conv 3×3, s=1: RF = 4 + 2·2 = <strong>8</strong>, J = 2<br>pool 2×2, s=2: RF = 8 + 1·2 = <strong>10</strong>, J = 4<br>Each final feature sees a 10×10 patch of the input; each further 3×3 conv would add 2·4 = 8 pixels.</div>
<div class="k5-grid-2">
  <div class="c2-callout"><strong>Why depth helps:</strong> stacking layers grows the receptive field faster than stacking wide single layers — that is the "deep" in deep learning: a few layers see the whole object, one very wide layer sees only a patch.</div>
  <div class="c2-callout warn"><strong>Misconception check:</strong> "the FC layer sees the whole image." It sees the flattened map, whose receptive fields already cover (almost) everything — the FC layer adds no spatial view of its own.</div>
</div>
"""

WE7_9 = """
<div class="k7-story"><strong>Setup.</strong> The Final Assignment fine-tunes Qwen2.5-0.5B (hidden size 896, 24 blocks, ~494 M parameters) with LoRA, r = 16, on all seven linear layers of every block. LoRA replaces an update ΔW (out × in) by B·A with A (r × in) and B (out × r): r·(in + out) trainable numbers per layer.</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Layer (in → out)</th><th>LoRA params r·(in + out)</th><th>Full ΔW (in·out)</th></tr></thead>
<tbody>
<tr><td>q_proj, o_proj (896 → 896)</td><td>16·1,792 = 28,672 each</td><td>802,816 each</td></tr>
<tr><td>k_proj, v_proj (896 → 128)</td><td>16·1,024 = 16,384 each</td><td>114,688 each</td></tr>
<tr><td>gate_proj, up_proj (896 → 4,864), down_proj (4,864 → 896)</td><td>16·5,760 = 92,160 each</td><td>4,358,144 each</td></tr>
<tr><td><strong>One block</strong></td><td><strong>366,592</strong></td><td>14.8 M</td></tr>
<tr><td><strong>24 blocks</strong></td><td><strong>8,798,208 ≈ 8.8 M</strong></td><td>≈ 357 M</td></tr>
</tbody></table></div>
<div class="k5-grid-2">
  <div class="c2-callout tip"><strong>Budget:</strong> 8.8 M trainable of 502.8 M = <strong>1.75 %</strong>. Memory: 494 M frozen weights × 2 bytes + 8.8 M trainable × 16 bytes (weight, gradient, Adam m and v) ≈ 1.1 GB, against ≈ 7.9 GB for full fine-tuning — that is why it fits a student GPU.</div>
  <div class="c2-callout warn"><strong>Misconception check:</strong> "LoRA is just dropout." No — LoRA adds trainable low-rank factors next to frozen linear layers; dropout is a training-time regulariser with no new parameters.</div>
</div>
"""

WE7_10 = """
<div class="k7-story"><strong>Setup.</strong> One GAN step in numbers. The discriminator D outputs the probability that its input is real. On a real image D(x) = 0.9; on a generated image D(G(z)) = 0.2.</div>
<div class="c2-formula">D's loss (binary cross-entropy, real label 1, fake label 0):<br>L_D = −[ln D(x) + ln(1 − D(G(z)))] = −[ln 0.9 + ln 0.8] = 0.1054 + 0.2231 = <strong>0.329</strong><br>G's loss (non-saturating form): L_G = −ln D(G(z)) = −ln 0.2 = <strong>1.609</strong><br>If G improves until D(G(z)) = 0.5: L_G = −ln 0.5 = 0.693, and at equilibrium D(x) = D(G(z)) = 0.5 everywhere.</div>
<div class="k5-grid-2">
  <div class="c2-callout"><strong>Gradient directions:</strong> D's update raises D(x) and lowers D(G(z)); G's update (through D, whose weights are frozen for that step) raises D(G(z)). Each network's improvement is the other's harder problem — the minimax game min_G max_D V(D, G).</div>
  <div class="c2-callout warn"><strong>Misconception check:</strong> "GANs are supervised learning." No — G has no labels; its only signal is D's judgement, which changes every step (a moving target).</div>
</div>
"""

WE7_11 = """
<div class="k7-story"><strong>Setup.</strong> Dropout at inference. During training a 50%-dropout CNN layer has activations [2, 4, 0, 6, 2] (after ReLU). Apply the standard inverted-dropout scaling and compute the expected value the next layer sees at train vs test time.</div>
<div class="c2-formula">Train (keep prob p=0.5): each surviving activation is scaled by 1/p = 2 → [4, 8, 0, 12, 4]; expected value per unit = 0.5×(x/0.5) = x — unbiased.<br>Test: no dropout, activations used as-is. The scaling during training is what makes the two consistent.<br>Without the 1/p scaling the network's activations shrink by half at test time — a classic silent bug.</div>
<div class="k5-grid-2">
  <div class="c2-callout tip"><strong>Why it works:</strong> dropout forces redundant representations — no unit can rely on any single neighbour, so the network learns robust features (and the ensemble-of-subnetworks view).</div>
  <div class="c2-callout warn"><strong>Misconception check:</strong> "dropout at test time is fine, it is just more regularisation." No — test-time dropout injects noise into every prediction; frameworks disable it automatically at inference (model.eval() in PyTorch).</div>
</div>
"""

WE7_12 = """
<div class="k7-story"><strong>Setup.</strong> Diagnose three training curves from the Chapter 6 Worked example 6.12 table, now in Chapter 7 settings: (a) train loss falls, val loss rises after epoch 5; (b) both losses flat and high; (c) losses oscillate wildly then NaN.</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Curve</th><th>Diagnosis</th><th>Cures</th><th>Chapter link</th></tr></thead>
<tbody>
<tr><td>(a) train ↓, val ↑</td><td>Overfitting</td><td>Dropout, augmentation, early stop, smaller model, more data</td><td>§6.5.1, §7.1.3</td></tr>
<tr><td>(b) both flat & high</td><td>Underfitting / dead layers</td><td>More capacity, check ReLU dead units, lower LR less, normalise inputs</td><td>§6.4, §7.2.1</td></tr>
<tr><td>(c) oscillate → NaN</td><td>Exploding gradients (ρ(W_hh) &gt; 1)</td><td>Gradient clipping, lower LR, normalise, LSTM gates</td><td>§7.2.1–7.2.2</td></tr>
</tbody></table></div>
<div class="c2-callout tip"><strong>Exam habit:</strong> name the symptom, then the mechanism, then the cure — three marks, three sentences. The mechanism sentence is where students lose marks.</div>
"""

WE_TITLES = [
    ("Worked example 7.1 • Conv output shape & parameters", WE7_1),
    ("Worked example 7.2 • Full CNN pipeline shape table", WE7_2),
    ("Worked example 7.3 • 1-D convolution on a sequence", WE7_3),
    ("Worked example 7.4 • LSTM vs RNN parameter count", WE7_4),
    ("Worked example 7.5 • Vanishing gradients arithmetic", WE7_5),
    ("Worked example 7.6 • GRU update gate by hand", WE7_6),
    ("Worked example 7.7 • Sequence mapping selection", WE7_7),
    ("Worked example 7.8 • Receptive field growth", WE7_8),
    ("Worked example 7.9 • LoRA budget arithmetic", WE7_9),
    ("Worked example 7.10 • GAN minimax in numbers", WE7_10),
    ("Worked example 7.11 • Dropout scaling at inference", WE7_11),
    ("Worked example 7.12 • Diagnose three training curves", WE7_12),
]


# ---------------------------------------------------------------------------
# Practice drills (MCQ banks, five questions each)
# ---------------------------------------------------------------------------

DRILLS = [
    ("Drill 7.A • CNN components & shape maths (§7.1)",
     "Five questions on convolution, pooling, padding and parameter counts. Predict before clicking!",
     [
        mcq("An FC layer on a flattened 28×28 image has how many weights per neuron?", ["28", "784", "28×28×3", "1"], 1,
            "Each FC neuron connects to every input unit: 28×28 = 784 (§7.1.1)."),
        mcq("Input 64×64×3, conv 3×3, 32 filters, stride 2, padding 0. Output shape?", ["32×32×32", "31×31×32", "64×64×32", "30×30×32"], 1,
            "⌊(64 − 3)/2⌋ + 1 = ⌊61/2⌋ + 1 = 30 + 1 = 31 per side (§7.1.2)."),
        mcq("Which layer in a CNN typically holds the most trainable parameters?", ["First conv", "Middle conv", "Max pool", "Final FC head"], 3,
            "Pooling has zero parameters; FC layers connect every flattened unit to every neuron (§7.1.2)."),
        mcq("Padding p=1 with k=3, s=1 does what to the spatial shape?", ["Halves it", "Keeps it the same", "Grows it by 1 per side", "Removes it"], 1,
            "⌊(H + 2 − 3)/1⌋ + 1 = H — 'same' padding keeps the shape (§7.1.2)."),
        mcq("Why does weight sharing give CNNs translation invariance?", ["It resizes images", "One kernel detects a feature at every position", "It drops the FC layer", "It uses ReLU"], 1,
            "The same weights are applied everywhere, so a feature is found wherever it appears (§7.1.1)."),
     ]),
    ("Drill 7.B • RNN basics & BPTT (§7.2.1)",
     "Five questions on the recurrence, unrolling and gradient flow through time.",
     [
        mcq("In hₜ = φ(W_hh·hₜ₋₁ + W_xh·xₜ), which matrix is reused at every time step?", ["W_xh only", "W_hh only", "Both", "Neither"], 1,
            "The recurrence W_hh is applied at each step — weight sharing across time (§7.2.1)."),
        mcq("Backpropagation through time (BPTT) computes:", ["Gradients on the loss w.r.t. weights by chaining along the unrolled sequence", "Gradients only on the output layer", "Finite differences", "Forward passes only"], 0,
            "BPTT is the chain rule applied along the T-step unrolling (§7.2.1)."),
        mcq("If the spectral radius of W_hh is 0.5, the gradient from step 1 at step T decays as:", ["0.5×T", "0.5^T", "T^0.5", "constant"], 1,
            "Each step multiplies by W_hh, so the factor is ρ^T — exponential decay (§7.2.1)."),
        mcq("An unrolled RNN over T steps is mathematically equivalent to:", ["T independent MLPs", "A depth-T feedforward net with tied weights", "A CNN", "A single perceptron"], 1,
            "Same weights, T copies in the chain — depth comes from unrolling (§7.2.1)."),
        mcq("Exploding gradients are usually tamed by:", ["Gradient clipping", "More layers", "Bigger kernels", "Removing biases"], 0,
            "Clipping caps the update size; it is the standard fix alongside lower LR and normalisation (§7.2.1)."),
     ]),
    ("Drill 7.C • LSTM & GRU (§7.2.2–7.2.3)",
     "Five questions on gated memory cells.",
     [
        mcq("How many gates does an LSTM cell have?", ["1", "2", "3", "4"], 2,
            "Forget, input and output gates — three sigmoids plus the candidate (§7.2.2)."),
        mcq("The GRU's update gate zₜ blends:", ["old hidden and candidate new state", "cell state and output", "input and bias", "two layers"], 0,
            "hₜ = (1−zₜ)⊙hₜ₋₁ + zₜ⊙h̃ₜ — a gated interpolation (§7.2.3)."),
        mcq("Which carries two state tensors?", ["Plain RNN", "LSTM", "GRU", "All equally"], 1,
            "LSTM keeps cell state cₜ and hidden hₜ; GRU merges them into one (§7.2.2–7.2.3)."),
        mcq("The constant error carousel refers to:", ["ReLU preventing saturation", "The LSTM cell state preserving gradients via near-identity multiplicative paths", "Gradient clipping", "Batch normalisation"], 1,
            "With fₜ ≈ 1 the carried state (and its gradient) survives across steps (§7.2.2)."),
        mcq("GRU typically has how many parameters vs LSTM of the same size?", ["~25% fewer", "~2× more", "identical", "~10× fewer"], 0,
            "Two gates and one state instead of three gates and two states — roughly a quarter fewer (§7.2.3)."),
     ]),
]

DRILLS2 = [
    ("Drill 7.D • Time-series prediction (§7.2.4)",
     "Five questions on sequence mappings and forecasting design.",
     [
        mcq("Predicting the next hour of server load from a 7-day window is which mapping?", ["1→1", "many→1 or many→many", "one→many", "no mapping"], 1,
            "Many inputs (the window) to one or many outputs (the forecast horizon) (§7.2.4)."),
        mcq("Window length controls:", ["the learning rate", "how much history the model can condition on", "the number of layers", "the batch size"], 1,
            "The window is the model's memory horizon — 7 days captures weekly rhythm (§7.2.4)."),
        mcq("Seq2seq models are the ancestor of:", ["CNNs", "Transformers and modern LLMs", "Decision trees", "SVMs"], 1,
            "Encoder–decoder + attention → transformers → Qwen2.5, the Final Assignment model (§7.2.4, §7.3.1)."),
        mcq("Sequence labelling (e.g. NER on commit messages) uses which mapping?", ["many→many", "1→1 only", "many→none", "fixed-length only"], 0,
            "Every input step produces an output label — many→many (§7.2.4)."),
        mcq("Why do plain RNNs struggle with very long sequences?", ["Too few parameters", "Vanishing gradients erase long-range memory", "They cannot be trained", "They overfit instantly"], 1,
            "The multiplicative recurrence decays as ρ^T; gates (LSTM/GRU) fix it (§7.2.1–7.2.2)."),
     ]),
    ("Drill 7.E • Transfer learning & advanced topics (§7.3)",
     "Five questions on transfer strategies, GANs and RL+NN.",
     [
        mcq("Feature extraction means:", ["training everything", "freezing the backbone and training only the head", "deleting layers", "using CPU only"], 1,
            "The cheapest strategy — pretrained features + a small trained head (§7.3.1)."),
        mcq("Negative transfer happens when:", ["you use a pretrained model", "source and target domains differ too much or data is tiny", "you freeze layers", "you add dropout"], 1,
            "Transfer assumes domain similarity; mismatched domains hurt (§7.3.1)."),
        mcq("In a GAN, the generator's objective is to:", ["minimise its own classification loss", "maximise the discriminator's confidence on fakes (fool D)", "minimise MSE on pixels only", "maximise accuracy on real data"], 1,
            "Minimax game: G wants D to score fakes as real (§7.3.2)."),
        mcq("Mode collapse in GAN training means:", ["D always wins", "G produces only one type of sample", "training diverges to NaN", "the dataset shrinks"], 1,
            "G finds one fooling output and stops diversifying (§7.3.2)."),
        mcq("RLHF connects Chapter 7 to which earlier topic?", ["§6.2.3 reinforcement learning and the Chapter 2 agent loop", "§7.1 pooling", "§3.2 A* search", "§4.1 propositional logic"], 0,
            "RLHF is the agent–environment loop with a neural reward model (§7.3.3, §6.2.3)."),
     ]),
    ("Drill 7.F • Mixed Chapter 7 exam practice",
     "Five exam-style questions across all three syllabus sections.",
     [
        mcq("Compute: input 32×32×3, conv 5×5, 16 filters, stride 1, padding 2. Output shape and this layer's parameters?", ["32×32×16, 1,216", "28×28×16, 1,216", "32×32×3, 416", "30×30×16, 1,200"], 0,
            "Same padding keeps 32×32; params = 16×(3×5×5+1) = 16×76 = 1,216 (§7.1.2)."),
        mcq("Which pair correctly matches architecture to data shape?", ["CNN → sequences, RNN → grids", "CNN → grids, RNN → sequences", "Both → grids", "Neither"], 1,
            "Convolution exploits 2-D locality; recurrence exploits temporal order (§7.1, §7.2)."),
        mcq("The FC head of a CNN ends with softmax. Its loss is:", ["MSE", "cross-entropy", "Hinge only", "BCE on one class"], 1,
            "Multi-class classification → cross-entropy over the softmax distribution (§6.4.2, §7.1.2)."),
        mcq("Why does ResNet add skip connections?", ["to reduce parameters", "to let gradients bypass layers, fixing degradation in very deep nets", "to add non-linearity", "to speed up pooling"], 1,
            "Identity shortcuts keep gradient flow alive at 50+ layers (§7.1.3)."),
        mcq("The Final Assignment's NepaliGPT uses which §7.3.1 strategy?", ["train from scratch", "feature extraction only", "LoRA fine-tuning of pretrained Qwen2.5-0.5B", "no training at all"], 2,
            "Low-rank adaptors on a frozen base — the chapter's capstone recipe (§7.3.1)."),
     ]),
]


# ---------------------------------------------------------------------------
# Board exercises
# ---------------------------------------------------------------------------

BOARD = [
    ("Board exercise 7.1 • Draw the CNN pipeline",
     "On paper: draw a CNN that classifies a 28×28 grayscale image into 10 classes. Label every stage with its output shape and parameter count. Use: conv 3×3 (16 filters, same padding) → max pool 2×2 → conv 3×3 (32 filters, same padding) → max pool 2×2 → flatten → FC 64 → softmax 10.",
     "28×28×1 → conv: 28×28×16, params 16×(1×3×3+1)=160 → pool: 14×14×16, 0 → conv: 14×14×32, params 32×(16×3×3+1)=4,640 → pool: 7×7×32, 0 → flatten: 1,568 → FC 64: 1,568×64+64=100,416 → softmax: 64×10+10=650. Total ≈ 105,866 trainable weights.",
     "The diagram-to-shape-table drill is the highest-yield 3 minutes in the Chapter 7 exam. Examiners award marks for LABELLED shapes — an unlabelled sketch loses half the marks.",
     "Misconception check: is the flatten stage trainable? No — it is a reshape (zero parameters); all the learning is in the conv and FC layers."),
    ("Board exercise 7.2 • One LSTM step by hand",
     "On paper: an LSTM cell with hidden size 2. At step t, the forget gate outputs fₜ = [0.9, 0.1], the input gate iₜ = [0.2, 0.8], the candidate c̃ₜ = [0.5, −0.3], and the previous cell state cₜ₋₁ = [1.0, 0.0]. Compute cₜ, then hₜ = oₜ⊙tanh(cₜ) with oₜ = [1.0, 0.5].",
     "cₜ = fₜ⊙cₜ₋₁ + iₜ⊙c̃ₜ = [0.9×1.0 + 0.2×0.5, 0.1×0.0 + 0.8×(−0.3)] = [1.0, −0.24]. tanh(cₜ) = [0.762, −0.235]. hₜ = oₜ⊙tanh(cₜ) = [0.762, −0.118].",
     "Write the three gate equations before substituting numbers — the method marks are in the equations, not the arithmetic.",
     "Misconception check: does the forget gate multiply the hidden state? No — it multiplies the CELL state; the output gate then exposes a gated view of it as hₜ."),
    ("Board exercise 7.3 • The shape formula, three ways",
     "On paper: compute output shapes for (a) input 100×100, conv 7×7, stride 2, padding 0; (b) input 100×100, conv 7×7, stride 1, padding 3; (c) input 100×100, conv 3×3, stride 1, padding 1, then max pool 2×2 stride 2. State the formula first.",
     "O = ⌊(I + 2P − K)/S⌋ + 1. (a) ⌊(100−7)/2⌋+1 = ⌊93/2⌋+1 = 46+1 = 47. (b) ⌊(100+6−7)/1⌋+1 = 99+1 = 100 (same padding keeps the shape). (c) conv keeps 100×100, pool halves → 50×50.",
     "State the formula, substitute, then simplify — three lines, three marks. Padding 3 with k=7 is 'same' padding for stride 1: P = (K−1)/2.",
     "Misconception check: does stride 2 always halve the shape? Only when I is even and the formula lands there — always compute, never assume."),
    ("Board exercise 7.4 • Why gates beat tanh",
     "On paper: derive, in one page, why a plain tanh-RNN's memory decays geometrically while an LSTM's additive cell update resists vanishing gradients. Use the scalar case: hₜ = tanh(w·hₜ₋₁ + …) vs cₜ = f·cₜ₋₁ + i·c̃ₜ with f≈1.",
     "Plain RNN: the gradient path multiplies by w at each step → factor w^T → decays as ρ^T (geometric). LSTM: the cell update is additive in cₜ₋₁; with f≈1 the multiplicative factor is ≈1 per step, so 1^T = 1 — the gradient survives (constant error carousel).",
     "The one-page derivation is the model answer for the classic 8-mark 'vanishing gradients' question.",
     "Misconception check: is ReLU the fix for vanishing gradients in RNNs? No — ReLU helps in CNNs/MLPs; for sequences the fix is gating (LSTM/GRU)."),
    ("Board exercise 7.5 • Choose the architecture",
     "On paper: NCIT has four data streams — (1) photos of cracked whiteboards, (2) server-load time series, (3) ticket text for severity classification, (4) a grid heatmap of campus Wi-Fi usage. For each, choose an architecture family and justify in one sentence.",
     "(1) CNN — grid-shaped pixels, locality and translation invariance. (2) RNN/LSTM — temporal order, memory across steps. (3) Either: RNN/transformer for order-sensitive text, or CNN/MLP on embeddings for bag-of-words severity — justify by whether word order matters. (4) CNN — the heatmap is a 2-D grid; convolution reads it like an image.",
     "The exam question 'which architecture for which data' rewards a one-line justification naming the data SHAPE.",
     "Misconception check: is text always an RNN's job? No — modern systems use transformers; the point is that the architecture must match the data's structure."),
    ("Board exercise 7.6 • Transfer learning decision tree",
     "On paper: draw a decision tree for choosing a transfer strategy, given (a) target dataset size, (b) domain similarity to the source, (c) compute budget. Label the leaves: feature extraction, full fine-tune, LoRA/PEFT, or train from scratch.",
     "Small N + similar domain → freeze backbone, train head (feature extraction). Medium N + shifted domain → full fine-tune with low LR. LLM-scale model + small N → LoRA/PEFT (the Final Assignment case). Huge N + very different domain → from scratch (rare).",
     "The decision tree is the 6-mark transfer-learning question in diagram form; each branch needs its justification.",
     "Misconception check: does freezing the backbone always help? No — with a very different target domain and lots of data, unfreezing (fine-tuning) can beat a frozen head."),
]

# ---------------------------------------------------------------------------
# Myth-busting
# ---------------------------------------------------------------------------

MYTHS = [
    ("Myth 7.1 • 'A CNN is just an MLP with extra steps'",
     "'Conv layers are unnecessary complexity; a big enough MLP can do the same job.'",
     "An FC layer on a 1000×1000 image needs ~10⁶ weights per neuron; a 3×3 conv kernel needs 27, reused everywhere. Weight sharing is not a detail — it is the reason CNNs train at all on images (Worked example 7.1)."),
    ("Myth 7.2 • 'Pooling layers have parameters to learn'",
     "'Max pooling is a learned reduction like convolution.'",
     "Pooling is a fixed reduction (max/average) with ZERO trainable parameters (Worked example 7.2). Its job is downsampling and translation tolerance, not feature learning."),
    ("Myth 7.3 • 'RNNs remember everything if trained long enough'",
     "'The vanishing gradient problem is solved by more epochs.'",
     "Without gates, the multiplicative recurrence makes long-range memory decay as ρ^T regardless of training length (Worked example 7.5). Gates — not epochs — fix it."),
    ("Myth 7.4 • 'LSTM is always better than GRU'",
     "'GRU is an obsolete simpler model.'",
     "GRU often matches LSTM on short/medium sequences with ~25% fewer parameters (Worked example 7.4). The choice is a compute/accuracy trade-off, not a quality ranking."),
    ("Myth 7.5 • 'Transfer learning works for any target domain'",
     "'Pretrained models always beat training from scratch.'",
     "Negative transfer is real: a model pretrained on photos transfers poorly to genomic sequences; and with enough target data, from-scratch can win (Drill 7.E)."),
    ("Myth 7.6 • 'GANs are supervised learning with two networks'",
     "'The generator needs labelled data like any classifier.'",
     "G has no labels — its supervision is D's learned decision surface, which changes every step (Worked example 7.10). The game, not the labels, drives learning."),
]

# ---------------------------------------------------------------------------
# Comparison tables
# ---------------------------------------------------------------------------

TABLES = [
    ("Table 7.1 • CNN vs RNN vs MLP at a glance",
     [["Aspect", "MLP (§6)", "CNN (§7.1)", "RNN/LSTM (§7.2)"],
      ["Data shape", "flat feature vector", "grid (H×W×C)", "sequence (T steps)"],
      ["Weight sharing", "none — every connection unique", "one kernel across space", "one cell across time"],
      ["Memory", "none (fixed input size)", "receptive field grows with depth", "hidden state hₜ (gated in LSTM/GRU)"],
      ["Training", "backpropagation", "backpropagation", "BPTT (backprop through time)"],
      ["Failure mode", "overfitting on huge inputs", "ignores global structure without pooling", "vanishing gradients → short memory"],
      ["NCIT example", "BugNet ticket features", "cracked-screen photo", "server-load forecasting"]],
     "Read the 'data shape' row first — it determines the architecture family. The exam asks you to justify a choice by shape, not by popularity."),
    ("Table 7.2 • LSTM vs GRU (the canonical comparison)",
     [["Feature", "LSTM (1997)", "GRU (2014)"],
      ["State tensors", "2: cell cₜ + hidden hₜ", "1: hidden hₜ"],
      ["Gates", "3: forget fₜ, input iₜ, output oₜ", "2: update zₜ, reset rₜ"],
      ["Key equation", "cₜ = fₜ⊙cₜ₋₁ + iₜ⊙c̃ₜ", "hₜ = (1−zₜ)⊙hₜ₋₁ + zₜ⊙h̃ₜ"],
      ["Parameters (same size)", "4 weight sets per layer", "3 weight sets (~25% fewer)"],
      ["Memory style", "additive conveyor belt; forget gate can fully zero cₜ", "multiplicative blend in one step"],
      ["When to prefer", "long dependencies, explicit forget control", "smaller compute, similar accuracy on medium sequences"]],
     "The exam distinction in one sentence: LSTM has 3 gates and 2 states; GRU has 2 gates and 1 state (Drill 7.C Q1–Q2)."),
    ("Table 7.3 • Transfer strategies and when to use each",
     [["Strategy", "What is trained", "Data needed", "Compute", "Use when"],
      ["Feature extraction", "new head only (backbone frozen)", "hundreds", "low", "target resembles source"],
      ["Full fine-tuning", "all weights, low LR", "medium–large", "high", "large domain shift, decent data"],
      ["LoRA / PEFT", "small low-rank adaptors only", "small–medium", "low–medium", "LLMs: adapt billions with millions of trainable weights"],
      ["From scratch", "everything, random init", "huge", "very high", "domain radically different and data is massive (rare)"]],
     "The Final Assignment is row 3: Qwen2.5-0.5B frozen + LoRA adaptors — the cheapest path to a Nepali assistant (Worked example 7.9)."),
]


# ---------------------------------------------------------------------------
# Glossary
# ---------------------------------------------------------------------------

GLOSSARY = [
    ("Glossary 7.1 • A–F",
     [("Activation function", "φ(z) — the non-linearity applied to a neuron's weighted sum; ReLU and tanh in this chapter."),
      ("Backpropagation through time (BPTT)", "Backpropagation applied along the unrolled sequence of an RNN; the chain rule across T steps with tied weights."),
      ("Batch normalisation", "Per-layer standardisation of activations; stabilises training and speeds convergence."),
      ("Convolution layer", "A set of learned kernels (filters) slid across the input grid; weight sharing across space."),
      ("Cross-entropy loss", "The standard classification loss: −Σ yᵢ log ŷᵢ; measures the gap between true and predicted distributions."),
      ("Data augmentation", "Label-preserving transformations (flip, crop, rotate, noise) that enlarge a small dataset."),
      ("Dropout", "Training-time regularisation: randomly zero activations with probability p and scale survivors by 1/p (inverted dropout)."),
      ("Epoch", "One full pass over the training set."),
      ("Fully connected (FC) layer", "A layer where every unit connects to every input unit; the parameter-expensive tail of a CNN."),
      ("Filter / kernel", "A small weight matrix (e.g. 3×3) convolved across the input to detect a local feature."),
      ("Fine-tuning", "Continuing training of a pretrained model, usually with a lower learning rate, on target-domain data."),
      ("Flatten", "Reshaping a multi-dimensional feature map into a 1-D vector for the FC head; zero parameters.")]),
    ("Glossary 7.2 • G–R",
     [("GAN (Generative Adversarial Network)", "Two networks in a minimax game: a generator that makes fake samples and a discriminator that judges real vs fake."),
      ("Gate (LSTM/GRU)", "A sigmoid-controlled multiplicative path that decides how much information passes: forget, input, output (LSTM); update, reset (GRU)."),
      ("Global average pooling", "Replacing the flatten+FC head with a per-channel average; kills the FC parameter explosion."),
      ("Gradient clipping", "Capping gradient norms (by value or norm) to stop exploding updates in deep/recurrent nets."),
      ("Hidden state hₜ", "The RNN's memory at step t: hₜ = φ(W_hh·hₜ₋₁ + W_xh·xₜ + b)."),
      ("LoRA (Low-Rank Adaptation)", "PEFT method: freeze the base weights and train small low-rank matrices (A·B) inserted into each linear layer."),
      ("Max pooling", "Fixed reduction taking the maximum over each window; downsamples with zero parameters."),
      ("Mode collapse", "GAN failure where the generator produces only one type of sample, losing diversity."),
      ("Padding", "Adding border cells (usually zeros) to control the output shape; 'same' padding keeps the spatial size at stride 1."),
      ("Pooling", "Downsampling operation (max/average) that adds translation tolerance and cuts compute."),
      ("ReLU", "Rectified Linear Unit: max(0, z); the default activation because its derivative is exactly 1 on the positive side."),
      ("Recurrent Neural Network (RNN)", "A network with a cyclic hidden state that processes sequences by reusing the same weights at every step.")]),
    ("Glossary 7.3 • S–Z",
     [("Spectral radius", "The largest absolute eigenvalue of a matrix; ρ(W_hh) < 1 causes vanishing gradients, ρ > 1 causes exploding ones."),
      ("Stride", "The step size of the convolution window; stride 2 halves the spatial shape per layer."),
      ("Sequence mapping", "The input→output shape of a sequence task: 1→1, many→1, many→many, seq2seq."),
      ("Softmax", "The output activation turning logits into a probability distribution over classes."),
      ("Transfer learning", "Reusing a pretrained model's weights for a new target task; feature extraction, fine-tuning or LoRA."),
      ("Vanishing gradient", "Exponential decay (ρ^T) of gradient signal through repeated multiplicative recurrence; fixed by gating."),
      ("Weight sharing", "Applying the same weights at many positions (space, in CNNs) or time steps (in RNNs); the source of parameter efficiency."),
      ("Window length", "How much history a sequence model conditions on; the memory horizon of a forecasting task."),
      ("Zero padding", "Padding with zeros (vs 'same' padding computed from kernel size) to control output shape."),
      ("CNN", "Convolutional Neural Network — the architecture family for grid-shaped data (§7.1)."),
      ("LSTM", "Long Short-Term Memory — gated RNN cell with 3 gates and 2 states (§7.2.2)."),
      ("GRU", "Gated Recurrent Unit — 2 gates, 1 state, ~25% fewer parameters than LSTM (§7.2.3)."),
      ("BPTT", "Backpropagation Through Time — training an unrolled RNN (§7.2.1)."),
      ("PEFT", "Parameter-Efficient Fine-Tuning — the family LoRA belongs to (§7.3.1)."),
      ("RLHF", "Reinforcement Learning from Human Feedback — the chatbot training loop connecting §7.3.3 and §6.2.3.")]),
]

# ---------------------------------------------------------------------------
# Lab preparation
# ---------------------------------------------------------------------------

LABPREP = [
    ("Lab prep 7.1 • What you will build",
     "Two 75-minute labs. Lab 1 (CNN Digit Recognition): write convolution, ReLU and max pooling in numpy, then a CNN class and its training loop in PyTorch on scikit-learn's 8×8 handwritten digits. Lab 2 (RNN & LSTM Server Load Forecasting): rnn_step and rnn_forward, an lstm_step, make_windows, then an LSTM forecaster and its training in PyTorch.",
     "Each function is checked on several inputs; the check names the first error (for example 'you flipped the kernel') and animates what your code did.",
     "Bring the slides on convolution by hand (§7.1.2), the gate equations (§7.2.2–7.2.3) and windowing (§7.2.4) — the functions are those slides in code.",
     "Misconception: 'the model is broken when loss plateaus'. Plateaus are information: check the learning rate, the input scaling and the shapes."),
    ("Lab prep 7.2 • CNN lab checklist",
     "Lab 1 steps: conv2d without flipping the kernel (deep-learning convolution is cross-correlation) → ReLU → 2×2 max pool → a PyTorch CNN (conv → ReLU → pool → flatten → linear) → the training loop (zero_grad, forward, loss, backward, step) → test accuracy and a confusion matrix.",
     "Compute the shape table BEFORE writing the CNN class — the size passed to the first nn.Linear is the flatten length (WE 7.2).",
     "Call model.train() before training and model.eval() before testing; forgetting zero_grad accumulates gradients across batches.",
     "Misconception: 'more filters always help'. On 8×8 digits a small CNN already reaches high accuracy; more filters mostly add overfitting."),
    ("Lab prep 7.3 • Sequence lab checklist",
     "Lab 2 steps: one RNN step hₜ = tanh(W_xh xₜ + W_hh hₜ₋₁ + b) → the loop over time → one LSTM step with its four gates → make_windows(series, window) → an nn.LSTM forecaster → training with MSE → forecast plot against the truth.",
     "Scale the load series (fit the scaler on the training part only) and keep the time order — never shuffle across the train/test boundary.",
     "Record the window length and compare at least two: it is the model's memory horizon (§7.2.4).",
     "Misconception: 'a low training MSE means a good forecast'. Check the test period and compare with the naive forecast (tomorrow = today)."),
]

# ---------------------------------------------------------------------------
# Exam practice
# ---------------------------------------------------------------------------

EXAMPREP = [
    ("Exam practice 7.1 • Define and illustrate",
     "Q: Define a convolution layer and illustrate with a diagram. How does it achieve translation invariance? [8 marks]",
     "Definition: a layer of learned kernels (filters) slid across the input grid, computing Σ input×kernel at each position. Diagram: input grid → kernel window → feature map (label shapes!). Translation invariance: the SAME weights are applied at every position, so a feature is detected wherever it appears; pooling adds tolerance.",
     "Examiners award marks for LABELLED diagrams and for the weight-sharing sentence — 'convolution finds features' alone earns half marks."),
    ("Exam practice 7.2 • Compute the shape",
     "Q: An input of 64×64×3 passes through conv 3×3 (32 filters, stride 1, padding 1), then max pool 2×2 (stride 2), then conv 5×5 (64 filters, stride 1, valid). Give every output shape and the parameter count of each conv layer. [8 marks]",
     "Layer 1: ⌊(64+2−3)/1⌋+1 = 64 → 64×64×32; params 32×(3×3×3+1) = 896. Pool: 32×32. Layer 2: ⌊(32−5)/1⌋+1 = 28 → 28×28×64; params 64×(32×5×5+1) = 51,264. Total conv params ≈ 52,160.",
     "Show the formula substitution for each layer — method marks live in the ⌊(I+2P−K)/S⌋+1 lines, not the final numbers."),
    ("Exam practice 7.3 • Vanishing gradients",
     "Q: Why do plain RNNs suffer from vanishing gradients, and how do LSTM and GRU fix it? [8 marks]",
     "Plain RNN: the recurrence multiplies the gradient by W_hh each step → factor ρ(W_hh)^T → decays geometrically when ρ<1; long-range signal is lost. LSTM: the cell update cₜ = fₜ⊙cₜ₋₁ + iₜ⊙c̃ₜ is additive in the carried state; with fₜ≈1 the multiplicative factor is ≈1 per step (constant error carousel). GRU: the update gate zₜ blends old and new in one multiplicative step, controlling the horizon similarly.",
     "The 8-mark answer needs BOTH the mechanism (ρ^T decay) AND the fix (additive/gated paths) — one without the other loses half."),
    ("Exam practice 7.4 • LSTM vs GRU",
     "Q: Differentiate LSTM and GRU in terms of states, gates and parameters. [6 marks]",
     "LSTM: 2 state tensors (cell cₜ, hidden hₜ), 3 gates (forget, input, output), 4 weight sets per layer. GRU: 1 state (hidden), 2 gates (update, reset), 3 weight sets — ~25% fewer parameters. Both solve vanishing gradients via gated multiplicative paths; GRU is simpler/faster, LSTM offers explicit forget control.",
     "The table in Table 7.2 is the model answer; examiners want the gate COUNTS and the state count, not adjectives."),
    ("Exam practice 7.5 • Transfer learning",
     "Q: Explain transfer learning with a fine-tuning example. Why is LoRA cheap? [6 marks]",
     "Transfer learning: reuse a pretrained model's weights for a new target task. Example: Qwen2.5-0.5B pretrained on multilingual text → LoRA fine-tune on Nepali data for NepaliGPT (the Final Assignment). LoRA is cheap: it freezes the base weights and trains only small low-rank matrices A·B per linear layer (~0.1% of parameters, Worked example 7.9) — millions of trainable weights instead of billions.",
     "Name the example model and the strategy (LoRA/PEFT); 'it saves memory' alone is too vague for full marks."),
    ("Exam practice 7.6 • GANs and ethics",
     "Q: Describe the GAN training game and one ethical risk. [6 marks]",
     "Minimax game: the generator G tries to produce samples that fool the discriminator D; D tries to distinguish real from fake. G maximises log D(fake), D minimises its classification error; equilibrium = G's distribution matches real data (D outputs 0.5). Ethical risk: deepfakes/misinformation — synthetic media that is indistinguishable from real.",
     "The 6-mark answer needs the game structure AND one named risk with a consequence; 'GANs are bad' earns nothing."),
]

# ---------------------------------------------------------------------------
# Formula sheets
# ---------------------------------------------------------------------------

FORMULAS = [
    ("Formula sheet 7.1 • The six you must own",
     [("Conv output shape", "O = ⌊(I + 2P − K)/S⌋ + 1 per dimension"),
      ("Conv parameters", "C_out × (C_in × k × k + 1) per layer (bias included)"),
      ("FC parameters", "in × out + out"),
      ("RNN recurrence", "hₜ = φ(W_hh·hₜ₋₁ + W_xh·xₜ + b);  ŷₜ = W_hy·hₜ + b_y"),
      ("LSTM cell", "cₜ = fₜ⊙cₜ₋₁ + iₜ⊙c̃ₜ;  hₜ = oₜ⊙tanh(cₜ)"),
      ("GRU update", "hₜ = (1−zₜ)⊙hₜ₋₁ + zₜ⊙h̃ₜ")],
     "Memorise the left column names; derive the right column on demand. Every formula here appeared in a worked example (Worked examples 7.1–7.6)."),
    ("Formula sheet 7.2 • Training & transfer",
     [("Vanishing gradient factor", "ρ(W_hh)^T after T steps"),
      ("Dropout (inverted)", "train: a/p with keep prob p; test: a (no dropout)"),
      ("Softmax + cross-entropy", "ŷᵢ = e^zᵢ/Σe^zⱼ;  L = −Σ yᵢ log ŷᵢ"),
      ("GAN objective", "min_G max_D E[log D(x)] + E[log(1 − D(G(z)))]"),
      ("LoRA update", "W' = W + B·A (rank r ≪ min dims); base W frozen"),
      ("Receptive field recursion", "RFₗ = (RFₗ₋₁ − 1) × stride + k")],
     "The second sheet covers training dynamics and the advanced topics; the GAN objective and the RF recursion are the two most-asked 'show the formula' items."),
]

# ---------------------------------------------------------------------------
# History & applications
# ---------------------------------------------------------------------------

HISTORY = [
    ("Timeline 7.1 • From LeNet to the Final Assignment",
     [("1980s", "Backpropagation popularised (Rumelhart, Hinton, Williams 1986) — the training algorithm of Chapters 6–7."),
      ("1989–1998", "LeCun's convolutional networks read ZIP-code digits (1989); LeNet-5 (1998) fixes the conv → pool → FC pattern."),
      ("1997", "Hochreiter & Schmidhuber introduce LSTM — gated memory fixes vanishing gradients for sequences."),
      ("2012", "AlexNet wins ImageNet with GPU + ReLU + dropout — the deep learning boom begins."),
      ("2014", "Goodfellow invents GANs; Cho et al. introduce GRU — generative and gated-RNN era."),
      ("2015", "ResNet's skip connections make 50+ layer networks trainable — depth becomes a design tool."),
      ("2017", "'Attention Is All You Need' — transformers replace recurrence for many sequence tasks."),
      ("2020s", "Pretrained LLMs (GPT, Qwen, Llama) + PEFT/LoRA make fine-tuning a student-project-scale task — the Final Assignment sits here.")],
     "Each era solved the previous era's bottleneck: gradients (1986) → shape (1989) → memory (1997) → scale (2012) → depth (2015) → order (2017) → adaptation (2020s)."),
]

APPLICATIONS = [
    ("Applications 7.1 • Where Chapter 7 earns its keep",
     [("Cracked-screen triage", "CNN classifies/segments damage from a phone photo → auto-files a ticket with severity (§7.1.3)."),
      ("Server-load forecasting", "LSTM/GRU predicts the next hour from a 7-day window → auto-scaling (§7.2.4)."),
      ("Ticket text severity", "RNN/transformer over embeddings labels priority from ticket text (§7.2.4)."),
      ("Wi-Fi heatmap analysis", "CNN reads the campus usage grid like an image → congestion prediction (§7.1)."),
      ("NepaliGPT (Final Assignment)", "LoRA fine-tune of Qwen2.5-0.5B on Nepali data — transfer learning as a product (§7.3.1)."),
      ("Synthetic data augmentation", "GANs generate rare failure cases for training (§7.3.2)."),
      ("Chatbot improvement", "RLHF-style feedback loops tune the assistant in production (§7.3.3, §6.2.3).")],
     "Map one NCIT system you have used onto this table — that mapping is a first-class exam answer ('which architecture, which shape, which metric')."),
]

# ---------------------------------------------------------------------------
# Common mistakes
# ---------------------------------------------------------------------------

MISTAKES = [
    ("Common mistake 7.1 • 'Padding is always 1'",
     "'Same padding means p=1, always.'",
     "Padding depends on kernel and stride: for k=3, s=1 it is 1; for k=5, s=1 it is 2; for k=7, s=1 it is 3. Compute P = (K−1)/2 for 'same' at stride 1 (Board exercise 7.3, Drill 7.A)."),
    ("Common mistake 7.2 • Forgetting the flatten shape",
     "'The flattened length is obvious.'",
     "It is product of ALL remaining dimensions: 5×5×32 = 800, not 128 (Worked example 7.2). Write the flatten row in the shape table before the FC parameters."),
    ("Common mistake 7.3 • Confusing gates with activations",
     "'The gate IS the activation function.'",
     "Gates are sigmoids producing values in [0,1] that MULTIPLY information paths; the cell's candidate uses tanh/ReLU. Gates control flow; activations transform values (Worked example 7.6)."),
    ("Common mistake 7.4 • Assuming transfer always helps",
     "'Pretrained beats scratch, period.'",
     "Negative transfer is real when domains mismatch or data is tiny; and with massive target data, scratch can win (Drill 7.E, Table 7.3). Decide with the decision tree (Board 7.6)."),
]

# ---------------------------------------------------------------------------
# Interview drills
# ---------------------------------------------------------------------------

INTERVIEW = [
    ("Interview drill 7.1 • The 60-second answers",
     [("Why do CNNs beat MLPs on images?", "Weight sharing: one kernel detects a feature everywhere; an MLP needs unique weights per pixel. Fewer parameters, translation invariance, better generalisation from less data."),
      ("What is BPTT and why is it hard?", "Backprop through the unrolled RNN; gradients multiply by W_hh each step, so they vanish/explode with sequence length — gates and clipping fix it."),
      ("LSTM vs GRU — which would you ship?", "GRU for smaller/faster with similar accuracy on medium sequences; LSTM when explicit forget control or very long dependencies matter. Decide by budget and horizon."),
      ("What is negative transfer?", "Pretrained features hurt the target task when domains differ too much; detect by comparing frozen-head baseline vs fine-tune vs scratch."),
      ("How would you forecast NCIT server load?", "Window the series (7 days), normalise, choose mapping (many→1 or many→many), train LSTM baseline, compare with GRU/transformer, evaluate with MAPE on held-out weeks, watch for regime shifts (exam season)."),
      ("What is LoRA and why is it cheap?", "Freeze base weights, train low-rank A·B adaptors per linear layer (~0.1% of params); adaptation fits on one GPU because gradients only flow through the adaptors."),
      ("Explain a GAN to a product manager.", "A forger (generator) and a detective (discriminator) compete; the forger improves until the detective can no longer tell real from fake — that is how we synthesise realistic training data (and deepfakes, hence the ethics)."),
      ("When would you NOT use deep learning?", "Tiny labelled datasets, tabular data with strong features (gradient-boosted trees often win), or when interpretability/legal rules demand explicit logic (Chapter 5's DocByte).")],
     "Practise each answer in 60 seconds aloud. Interviewers score structure and trade-offs, not jargon density."),
]

# ---------------------------------------------------------------------------
# Project briefs
# ---------------------------------------------------------------------------

PROJECTS = [
    ("Project 7.1 • Mini capstone: cracked-screen triage",
     "Build a CNN that classifies photos of laptop screens as cracked/intact and segments the damage region. Use ≥300 photos (augment to ≥3,000), train conv→pool→FC, evaluate with precision/recall/F1 (Chapter 6 metrics) and a confusion matrix.",
     "Deliverables: shape table (Worked example 7.2), training curves, confusion matrix, and a 1-page 'why CNN not MLP' write-up — the same artefacts an ML team would present."),
    ("Project 7.2 • Mini capstone: load forecaster + NepaliGPT plan",
     "Forecast NCIT server load with an LSTM/GRU (7-day window, many→1), compare memory horizons, then write the LoRA fine-tuning plan for NepaliGPT: base model, rank r, frozen layers, eval metrics, and a negative-transfer check.",
     "Deliverables: forecast report (MAPE by horizon), gate-horizon experiment (Worked example 7.5), and the fine-tuning plan reviewed against Table 7.3 — the Final Assignment in miniature."),
]


# ---------------------------------------------------------------------------
# Builders
# ---------------------------------------------------------------------------

def build_ch7_worked_examples():
    """Twelve hand-computation slides, one per worked example (WE7_1–WE7_12)."""
    out = []
    for title, body in WE_TITLES:
        out.append(_slide(title, body, _n(
            f"{title} — walk the calculation line by line before revealing the final answer.",
            "Each worked example mirrors a calculation that appears in the exam.",
            "Hand computation is the exam's native language — practise it until it is automatic.",
            "Predict the next line before reading it.",
            "Check the table, then redo the calculation from scratch without looking.",
            "Memorising the final number without the method loses most of the marks.",
            "Carry this technique into the drills and board exercises.",
        )))
    return out


def build_ch7_drills():
    """Six five-question MCQ drill banks (Drills 7.A–7.F)."""
    out = []
    for title, intro, items in DRILLS + DRILLS2:
        out.append(_slide(title, quiz(intro, items), _n(
            f"{title} — fingers-vote first, then reveal each answer and its explanation.",
            "The drills mirror Pokhara University short-question style.",
            "Five questions per drill: quick recall, then application.",
            "Which question tripped you up?",
            "Re-read the explanation, then retry the drill from memory.",
            "Getting the answer is not enough — explain why the distractors are wrong.",
            "Move to the next drill bank.",
        ), demo="quiz"))
    return out


def build_ch7_board():
    """Six board-exercise slides."""
    out = []
    for title, prompt, answer, insight, myth in BOARD:
        body = (
            f'<div class="k7-story"><strong>Board task.</strong> {prompt}</div>'
            f'<div class="c2-callout tip"><strong>Model answer.</strong> {answer}</div>'
            f'<div class="c2-callout"><strong>Insight.</strong> {insight}</div>'
            f'<div class="c2-callout warn"><strong>Misconception check.</strong> {myth}</div>'
        )
        out.append(_slide(title, body, _n(
            f"{title} — let students attempt on paper first, then compare.",
            "Board exercises are the exam's draw/explain/calculate questions in miniature.",
            "Paper first, discussion second — the struggle is where learning happens.",
            "What would you add to the model answer for full marks?",
            "The model answer above; marks follow the labelled parts and reasoning.",
            "Copying the answer without reproducing it loses the method marks.",
            "Keep this exercise in mind for long-answer questions.",
        )))
    return out


def build_ch7_myths_tables():
    """Six myth-busting slides and three comparison-table slides."""
    out = []
    for title, claim, truth in MYTHS:
        body = (
            f'<div class="k7-story"><strong>{title}</strong></div>'
            f'<div class="c2-callout warn"><strong>The myth.</strong> {claim}</div>'
            f'<div class="c2-callout tip"><strong>The reality.</strong> {truth}</div>'
        )
        out.append(_slide(title, body, _n(
            f"{title} — ask the class to vote myth or reality first.",
            "Each myth is a real misconception students arrive with.",
            "Naming the myth makes it stick; the reality replaces it.",
            "Have you believed one of these before today?",
            "The reality above; be able to state why the myth is wrong.",
            "Myths persist because they are partly true — know the boundary.",
            "On to the comparison tables.",
        )))
    for title, rows, footnote in TABLES:
        body = _tbl(rows) + f'<p class="c2-small">{footnote}</p>'
        out.append(_slide(title, body, _n(
            f"{title} — read the table columns aloud, then cover it and recall.",
            "Comparison tables are the exam's compare-and-contrast format.",
            "Tables compress a whole section into one glance.",
            "Which row would you add from your own experience?",
            "The table above; the footnote is the exam-ready summary.",
            "Memorising rows without the reasoning column loses the marks.",
            "Use these tables as your revision index.",
        )))
    return out


def build_ch7_glossary_lab_exam():
    """Glossary, lab-prep, exam-practice, formula, history, applications, mistakes, interview and project slides."""
    out = []
    for title, rows in GLOSSARY:
        body = _tbl([["Term", "Definition"]] + [list(r) for r in rows])
        out.append(_slide(title, body, _n(
            f"{title} — the exam vocabulary list.",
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
            f"{title} — walk the lab steps before the session.",
            "Lab prep prevents the classic mark-losing bugs.",
            "Each step exists because a real pipeline needs it.",
            "Which step would you skip under time pressure? (None.)",
            "The steps above; the misconception column is the rubric.",
            "Skipping prep is the most expensive shortcut in the lab.",
            "Exam practice next.",
        )))
    for title, question, answer, insight in EXAMPREP:
        body = (
            f'<div class="k7-story"><strong>{question}</strong></div>'
            f'<div class="c2-callout tip"><strong>Model answer.</strong> {answer}</div>'
            f'<div class="c2-callout"><strong>Marking insight.</strong> {insight}</div>'
        )
        out.append(_slide(title, body, _n(
            f"{title} — attempt closed-book first, then compare.",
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
            f"{title} — cover the right column and test recall.",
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
            f"{title} — history explains current practice.",
            "Each era solved the previous era's bottleneck.",
            "Dates are low-mark but easy points.",
            "Which era would you expand into a long answer?",
            "The timeline above.",
            "History without the mechanism is trivia.",
            "Applications next.",
        )))
    for title, rows, footnote in APPLICATIONS:
        body = _tbl([["Application", "Detail"]] + [list(r) for r in rows]) + f'<p class="c2-small">{footnote}</p>'
        out.append(_slide(title, body, _n(
            f"{title} — map one NCIT system onto this table.",
            "Applications show the syllabus in industry.",
            "Each row is a portfolio line.",
            "Which application would you demo in an interview?",
            "The table above.",
            "Listing applications without the architecture choice is half an answer.",
            "Mistakes and interview drills close the chapter.",
        )))
    for title, claim, truth in MISTAKES:
        body = (
            f'<div class="k7-story"><strong>{title}</strong></div>'
            f'<div class="c2-callout warn"><strong>The mistake.</strong> {claim}</div>'
            f'<div class="c2-callout tip"><strong>The fix.</strong> {truth}</div>'
        )
        out.append(_slide(title, body, _n(
            f"{title} — the mistake and its fix.",
            "Each mistake is a real mark-losing pattern.",
            "Naming the mistake makes it stick.",
            "Have you made this mistake in a lab?",
            "The fix above.",
            "Knowing the mistake is not enough — avoid it in practice.",
            "Interview drills next.",
        )))
    for title, rows, footnote in INTERVIEW:
        body = _tbl([["Question", "Answer"]] + [list(r) for r in rows]) + f'<p class="c2-small">{footnote}</p>'
        out.append(_slide(title, body, _n(
            f"{title} — practise each answer in 60 seconds aloud.",
            "Interview questions reward structure, not length.",
            "Restate → data → baseline → evaluation → risks.",
            "Which question would you add?",
            "The drill above.",
            "Memorising answers without understanding fails follow-ups.",
            "Project briefs close the chapter.",
        )))
    for title, brief, deliverables in PROJECTS:
        body = (
            f'<div class="k7-story"><strong>{brief}</strong></div>'
            f'<div class="c2-callout tip"><strong>Deliverables.</strong> {deliverables}</div>'
        )
        out.append(_slide(title, body, _n(
            f"{title} — the mini capstone brief.",
            "Projects extend the labs into portfolio work.",
            "Deliverables mirror real ML project reports.",
            "Which project would you extend further?",
            "The brief above.",
            "Scope creep kills projects — deliver the brief first.",
            "End of Chapter 7 expansion.",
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
    "Applications": lambda t: f"**{t}**\n\nMap one NCIT system onto this table — that mapping is a first-class exam answer.\n\n?? Which application would you demo in an interview? || The one whose architecture choice you can defend.",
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


def build_chapter7_expansion():
    """All Chapter 7 expansion slides in teaching order, each with a depth reading."""
    return _attach_readings(
        build_ch7_worked_examples()
        + build_ch7_drills()
        + build_ch7_board()
        + build_ch7_myths_tables()
        + build_ch7_glossary_lab_exam()
    )

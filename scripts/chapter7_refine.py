"""Chapter 7 refinement: the syllabus slides that were missing, the past-paper answers, real depth
readings for the worked examples, and the teaching order of the whole deck.

Before this module, §7.2.4 (time-series prediction) had no slide, the same body was shown for
§7.3.1 and for §7.3.2–7.3.3, there was no checkpoint for §7.3 and no section break before the
wrap-up, and the 60 expansion slides came after the last section. build_chapter7_slides() passes
every slide through organise() from chapter6_refine with the ORDER below.
"""

from chapter2_deck import note, render_notes


def _slide(title, body, notes, reading, demo=""):
    return {"title": title, "body": body, "notes": render_notes(notes), "demo": demo, "reading": reading}


def _matrix(rows, hi=None):
    """A small number grid as a table; hi = set of (r, c) to highlight."""
    hi = hi or set()
    out = []
    for r, row in enumerate(rows):
        cells = "".join(
            f'<td style="text-align:center;min-width:30px{";background:#ffe7c2;font-weight:700" if (r, c) in hi else ""}">{v}</td>'
            for c, v in enumerate(row))
        out.append(f"<tr>{cells}</tr>")
    return '<table class="c2-table" style="width:auto;min-width:0;display:inline-table">' + "".join(out) + "</table>"


# ---------------------------------------------------------------------------
# §7.1 CNN structure (the past-paper long answer) and convolution by hand
# ---------------------------------------------------------------------------

def _node(label, shape):
    return f'<div class="architecture-node"><small>{label}</small><strong>{shape}</strong></div>'


_ARROW = '<span class="architecture-arrow">→</span>'

CNN_STRUCTURE = f"""
<div class="k5-story"><strong>Asked in PU Fall 2024 (5 marks) and Fall 2025 (7 marks):</strong> "Explain the structure of a CNN and the function of its key components: convolution, pooling and fully connected layers. Discuss applications in image processing and computer vision."</div>
<div class="architecture-flow">{_ARROW.join([
    _node("Input image", "32×32×3"), _node("Conv 3×3 ×16 + ReLU", "32×32×16"), _node("Max pool 2×2", "16×16×16"),
    _node("Conv 3×3 ×32 + ReLU", "16×16×32"), _node("Max pool 2×2", "8×8×32"), _node("Flatten", "2,048"),
    _node("FC + ReLU", "128"), _node("FC + softmax", "10 classes")])}</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Component</th><th>Function</th><th>Key facts for the answer</th></tr></thead>
<tbody>
<tr><td><strong>Convolution layer</strong></td><td>Slides k×k learned filters over the input; each filter produces one feature map (edges, textures, then parts)</td><td>Local connectivity + weight sharing → few parameters, translation equivariance. Output side ⌊(I + 2P − K)/S⌋ + 1</td></tr>
<tr><td><strong>Activation (ReLU)</strong></td><td>Adds non-linearity after each convolution</td><td>max(0, z); cheap, avoids vanishing gradients</td></tr>
<tr><td><strong>Pooling layer</strong></td><td>Downsamples each feature map (max or average over 2×2)</td><td>No parameters; reduces computation; tolerance to small shifts</td></tr>
<tr><td><strong>Fully connected layer</strong></td><td>Combines all extracted features to make the decision</td><td>The Chapter 6 MLP; softmax output + cross-entropy loss for classification</td></tr>
<tr><td>Also worth naming</td><td>Padding, stride, dropout, batch normalisation</td><td>Padding keeps the border; stride shrinks; dropout and BN regularise</td></tr>
</tbody></table></div>
<div class="c2-callout tip"><strong>Applications (name three with an example each):</strong> image classification (ImageNet, crack / no crack), object detection (YOLO in self-driving cars, traffic cameras), segmentation (U-Net for tumours in MRI), face recognition (phone unlock), OCR (Nepali number plates, cheques), medical imaging (diabetic retinopathy from retina photos), agriculture (leaf-disease detection from a phone photo).</div>
"""

CONV_HAND = f"""
<div class="k5-story"><strong>By hand:</strong> a 5×5 grey image with a vertical edge (dark left, bright right), a 3×3 vertical-edge filter, stride 1, no padding. Output side = (5 − 3)/1 + 1 = 3.</div>
<div class="c2-cols">
  <div class="k5-sim-panel"><h4>Input ⊛ filter → feature map</h4>
    <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap">
      {_matrix([[0,0,1,1,1]]*5, {(r, c) for r in range(3) for c in range(3)})}
      <b>⊛</b>
      {_matrix([[-1,0,1]]*3)}
      <b>=</b>
      {_matrix([[3,3,0]]*3, {(0, 0)})}
    </div>
    <div class="c2-formula">Top-left: (0·−1 + 0·0 + 1·1) × 3 rows = <strong>3</strong>. Third column: (1·−1 + 1·0 + 1·1) × 3 = 0.<br>The filter fires (3) exactly where dark meets bright and is silent (0) on the flat bright area.</div>
  </div>
  <div class="k5-sim-panel"><h4>ReLU, then 2×2 max pooling (stride 2)</h4>
    <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap">
      {_matrix([[1,3,2,1],[4,6,5,0],[3,1,1,2],[0,2,4,8]], {(1, 1), (1, 2), (2, 0), (3, 3)})}
      <b>→</b>
      {_matrix([[6,5],[3,8]])}
    </div>
    <div class="c2-formula">Each 2×2 window keeps its maximum: max(1,3,4,6) = 6, max(2,1,5,0) = 5, max(3,1,0,2) = 3, max(1,2,4,8) = 8.<br>Average pooling would give 3.5, 2, 1.5, 3.75. ReLU changes nothing here (no negatives).</div>
  </div>
</div>
<p class="c2-small">Deep-learning "convolution" slides the filter without flipping it (strictly, cross-correlation) — PyTorch's Conv2d and the Chapter 7 lab both do this. A filter of 9 weights served all 9 positions: that is weight sharing.</p>
"""

# ---------------------------------------------------------------------------
# §7.2 Gate equations and time series
# ---------------------------------------------------------------------------

GATES = """
<div class="k5-story"><strong>Asked in PU Fall 2024 (10 marks) and Fall 2025 (8 marks):</strong> "Describe the structure and functioning of an RNN. How do LSTM and GRU networks address the limitations of traditional RNNs?"</div>
<div class="c2-cols">
  <div class="k5-sim-panel"><h4>LSTM cell (3 gates, 2 states)</h4>
    <div class="c2-formula">fₜ = σ(W_f·[hₜ₋₁, xₜ] + b_f) &nbsp;<em>forget gate</em><br>iₜ = σ(W_i·[hₜ₋₁, xₜ] + b_i) &nbsp;<em>input gate</em><br>c̃ₜ = tanh(W_c·[hₜ₋₁, xₜ] + b_c) &nbsp;<em>candidate</em><br>cₜ = fₜ ⊙ cₜ₋₁ + iₜ ⊙ c̃ₜ &nbsp;<em>cell state</em><br>oₜ = σ(W_o·[hₜ₋₁, xₜ] + b_o) &nbsp;<em>output gate</em><br>hₜ = oₜ ⊙ tanh(cₜ) &nbsp;<em>hidden state</em></div>
  </div>
  <div class="k5-sim-panel"><h4>GRU cell (2 gates, 1 state)</h4>
    <div class="c2-formula">zₜ = σ(W_z·[hₜ₋₁, xₜ] + b_z) &nbsp;<em>update gate</em><br>rₜ = σ(W_r·[hₜ₋₁, xₜ] + b_r) &nbsp;<em>reset gate</em><br>h̃ₜ = tanh(W_h·[rₜ ⊙ hₜ₋₁, xₜ] + b_h) &nbsp;<em>candidate</em><br>hₜ = (1 − zₜ) ⊙ hₜ₋₁ + zₜ ⊙ h̃ₜ</div>
    <p class="c2-small">σ outputs 0–1, so each gate is a soft switch; ⊙ is element-wise multiplication.</p>
  </div>
</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Limitation of the plain RNN</th><th>How LSTM / GRU address it</th></tr></thead>
<tbody>
<tr><td>Vanishing gradients: BPTT multiplies by W_hh and tanh′ at every step, so early steps get ≈ 0 gradient</td><td>The cell state (LSTM) or the (1 − z)·hₜ₋₁ path (GRU) is <strong>additive</strong>; with f ≈ 1 (or z ≈ 0) the gradient passes almost unchanged — the constant error carousel</td></tr>
<tr><td>Short memory: information from 20+ steps back is lost</td><td>The forget / update gate learns <strong>when</strong> to keep information and for how long</td></tr>
<tr><td>Everything is overwritten at every step</td><td>The input gate (LSTM) / update gate (GRU) decides how much new information to write; the reset gate lets the GRU ignore the past when it is irrelevant</td></tr>
<tr><td>Exploding gradients</td><td>Not solved by gates alone: use gradient clipping</td></tr>
</tbody></table></div>
"""

TS_FULL = """
<p class="c2-lead"><strong>§7.2.4 Applications in time-series prediction:</strong> anything measured in order — server load, electricity demand, rainfall, exchange rates, sensor readings — is predicted from a window of its own past.</p>
<div class="c2-cols">
  <div class="k5-sim-panel"><h4>Windowing turns a series into training pairs</h4>
    <div class="c2-formula">Series: 3, 5, 4, 6, 7, 9, 8 · window = 3<br>(3, 5, 4) → 6<br>(5, 4, 6) → 7<br>(4, 6, 7) → 9<br>(6, 7, 9) → 8</div>
    <p class="c2-small">N values and window w give N − w pairs. The model sees w steps (many → 1); for a multi-step forecast it outputs several future values (many → many).</p>
  </div>
  <div class="k5-sim-panel"><h4>Forecasting pipeline</h4>
    <ol>
      <li>Split by <strong>time</strong>: train on the past, test on the most recent part. Never shuffle across that boundary.</li>
      <li>Scale with statistics of the training part only.</li>
      <li>Make windows; choose w from the rhythm of the data (24 h, 7 days).</li>
      <li>Train an LSTM/GRU with MSE loss.</li>
      <li>Evaluate with MAE / RMSE / MAPE against the naive forecast (next = last).</li>
    </ol>
  </div>
</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Mapping</th><th>Question</th><th>Example</th></tr></thead>
<tbody>
<tr><td>Many → 1</td><td>One value from a window</td><td>Next hour's server load from the last 24 hours</td></tr>
<tr><td>Many → many</td><td>A value for each future step</td><td>Load for each of the next 24 hours</td></tr>
<tr><td>Sequence labelling</td><td>A label for each step</td><td>Mark each minute of a log as normal / anomaly</td></tr>
<tr><td>Seq2seq</td><td>A new sequence of another length</td><td>Translate a ticket; summarise a week of alerts</td></tr>
</tbody></table></div>
<div class="c2-callout tip"><strong>Real uses:</strong> Nepal Electricity Authority load dispatch, rainfall and river-level forecasting for flood warnings, stock and exchange-rate prediction, predictive maintenance from vibration sensors, traffic flow, sales and inventory planning.</div>
"""

# ---------------------------------------------------------------------------
# §7.3 Advanced topics — one slide per subsection
# ---------------------------------------------------------------------------

TRANSFER = """
<p class="c2-lead"><strong>§7.3.1 Transfer learning and pretrained models.</strong> Asked in PU Fall 2025: "Differentiate between transfer learning and pretrained models."</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th></th><th>Pretrained model</th><th>Transfer learning</th></tr></thead>
<tbody>
<tr><td><strong>What it is</strong></td><td>A <em>model</em> (architecture + weights) already trained on a large source dataset</td><td>A <em>technique</em>: reuse knowledge from a source task to learn a target task with less data and compute</td></tr>
<tr><td><strong>Examples</strong></td><td>ResNet-50 (ImageNet), BERT, YOLO, Qwen2.5-0.5B</td><td>ResNet-50 → cracked-screen classifier; Qwen2.5 → NepaliGPT with LoRA</td></tr>
<tr><td><strong>Can be used alone?</strong></td><td>Yes — off-the-shelf for its original task (ImageNet labels, English text)</td><td>No — it needs a pretrained model to start from</td></tr>
<tr><td><strong>Output</strong></td><td>Predictions for the source task</td><td>A new model specialised for the target task</td></tr>
</tbody></table></div>
<div class="c2-cols">
  <div class="k5-sim-panel"><h4>How to transfer (steps)</h4>
    <ol>
      <li>Pick a model pretrained on a similar domain.</li>
      <li>Replace the output head with one for the new classes.</li>
      <li>Freeze the backbone and train the head (feature extraction).</li>
      <li>Optionally unfreeze the top layers and fine-tune with a small learning rate.</li>
      <li>Evaluate on held-out target data.</li>
    </ol>
  </div>
  <div class="k5-sim-panel"><h4>Strategies</h4>
    <ul>
      <li><strong>Feature extraction</strong>: head only; hundreds of examples; similar domain.</li>
      <li><strong>Fine-tuning</strong>: all or top layers, low learning rate; more data or larger domain shift.</li>
      <li><strong>LoRA / PEFT</strong>: small low-rank adaptors, base frozen; large language models on one GPU — the Final Assignment.</li>
    </ul>
  </div>
</div>
<div class="c2-callout"><strong>Why it works:</strong> early layers learn general features (edges, textures; in text, grammar) that transfer across tasks; only the later, task-specific layers must change. Benefits: less data, less compute, faster convergence, often higher accuracy. Risk: <em>negative transfer</em> when source and target are too different.</div>
"""

GANS = """
<p class="c2-lead"><strong>§7.3.2 Generative adversarial networks</strong> (Goodfellow, 2014): two networks trained against each other — a <strong>generator</strong> G that makes fake samples from random noise, and a <strong>discriminator</strong> D that tells real from fake.</p>
<div class="architecture-flow"><div class="architecture-node"><small>Noise</small><strong>z ~ N(0, I)</strong></div><span class="architecture-arrow">→</span><div class="architecture-node"><small>Generator G</small><strong>fake x̂ = G(z)</strong></div><span class="architecture-arrow">→</span><div class="architecture-node"><small>Discriminator D</small><strong>real or fake? (0–1)</strong></div><span class="architecture-arrow">←</span><div class="architecture-node"><small>Training data</small><strong>real x</strong></div></div>
<div class="c2-formula">min_G max_D V(D, G) = E_x[log D(x)] + E_z[log(1 − D(G(z)))]</div>
<div class="c2-cols">
  <div class="k5-sim-panel"><h4>Training loop</h4>
    <ol>
      <li>Take a batch of real images and generate a batch of fakes.</li>
      <li><strong>Update D</strong> to output 1 on real and 0 on fake (binary cross-entropy).</li>
      <li><strong>Update G</strong> (D frozen) so that D outputs 1 on its fakes: minimise −log D(G(z)).</li>
      <li>Repeat. At equilibrium G's samples match the data and D outputs 0.5.</li>
    </ol>
  </div>
  <div class="k5-sim-panel"><h4>Problems and variants</h4>
    <ul>
      <li><strong>Mode collapse</strong>: G produces only a few kinds of output.</li>
      <li><strong>Unstable training</strong>: if D wins too easily, G's gradient vanishes.</li>
      <li>Variants: DCGAN (convolutional), conditional GAN (generate a chosen class), CycleGAN (photo ↔ painting without pairs), StyleGAN (faces).</li>
    </ul>
  </div>
</div>
<div class="k5-grid-2">
  <div class="c2-callout tip"><strong>Applications:</strong> data augmentation for rare classes (defect images, medical scans), super-resolution, image-to-image translation, art and design, synthetic training data that protects privacy.</div>
  <div class="c2-callout warn"><strong>Ethics:</strong> deepfakes and misinformation, non-consensual images, fraud with synthetic identities. Responses: watermarking, detection models, consent and disclosure rules.</div>
</div>
"""

RL_NN = """
<p class="c2-lead"><strong>§7.3.3 Reinforcement learning and neural networks.</strong> The Chapter 2 agent loop (observe state → act → receive reward) with a neural network as the agent's memory of what actions are worth. A Q-table cannot hold every screen of a video game or every position of Go; a network <em>generalises</em> across states it has never seen.</p>
<div class="c2-cols">
  <div class="k5-sim-panel"><h4>Deep Q-Network (DQN, 2015)</h4>
    <div class="c2-formula">Network: state s → Q(s, a; θ) for every action a<br>Target: y = r + γ·maxₐ′ Q(s′, a′; θ⁻)<br>Loss: (y − Q(s, a; θ))²</div>
    <ul>
      <li><strong>Experience replay</strong>: store (s, a, r, s′) and train on random mini-batches.</li>
      <li><strong>Target network</strong> θ⁻: a slowly updated copy that keeps the target stable.</li>
      <li><strong>ε-greedy</strong> exploration, as in Chapter 2's Q-learning lab.</li>
    </ul>
  </div>
  <div class="k5-sim-panel"><h4>One update in numbers</h4>
    <div class="c2-formula">r = 1, γ = 0.9, maxₐ′ Q(s′, a′) = 2.0, Q(s, a) = 2.5<br>y = 1 + 0.9 × 2.0 = 2.8<br>TD error = 2.8 − 2.5 = 0.3, loss = 0.09<br>Backpropagation moves Q(s, a) up toward 2.8.</div>
    <h4 style="margin-top:12px">Policy-gradient and actor–critic</h4>
    <p class="c2-small">The network outputs action probabilities π(a | s) directly and raises the probability of actions that led to high return; a critic network estimates the value to reduce noise.</p>
  </div>
</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>System</th><th>Neural network role</th></tr></thead>
<tbody>
<tr><td>DQN on Atari (2015)</td><td>CNN reads raw screen pixels → Q-values for joystick actions</td></tr>
<tr><td>AlphaGo / AlphaZero (2016–17)</td><td>Policy and value networks guide Monte-Carlo tree search — Chapter 3 game search with learned evaluation</td></tr>
<tr><td>Robotics, data-centre cooling</td><td>Policy networks for continuous control; Google cut cooling energy by about 40 %</td></tr>
<tr><td>RLHF for chat models</td><td>A reward model learned from human preferences; the language model is the policy</td></tr>
</tbody></table></div>
"""

# ---------------------------------------------------------------------------
# Readings
# ---------------------------------------------------------------------------

READINGS = {
"Past paper 7 • CNN structure": """
A CNN is a stack of **feature extractors** (convolution + activation + pooling, repeated) followed by a **classifier** (flatten + fully connected layers + softmax).

## Writing the 7-mark answer
1. One-sentence definition: a neural network for grid data that uses convolution instead of full connections.
2. A labelled pipeline diagram with shapes (input → conv → pool → conv → pool → flatten → FC → softmax).
3. One paragraph per component: what it computes, why it helps, its parameters.
4. Three applications, each with a concrete example.

## Why the structure works
- Early layers detect edges; later layers combine them into textures, parts and objects (a feature hierarchy).
- Weight sharing makes the number of parameters independent of the image size.
- Pooling shrinks the maps so later layers see a larger part of the image.

?? In the pipeline on the slide, which layer has the most parameters? || The first FC layer: 2,048 × 128 + 128 = 262,272, far more than either convolution (448 and 4,640).
""",
"§7.1.2 Convolution & pooling by hand": """
A convolution places the filter on each position of the input, multiplies the overlapping numbers pairwise and adds them up; that sum is one cell of the feature map. Pooling then summarises each small window by its maximum (or average).

## Procedure for the exam
1. Compute the output size: ⌊(I + 2P − K)/S⌋ + 1.
2. Fill the output cell by cell, showing one full multiply-and-add.
3. Apply ReLU (negatives → 0) if asked.
4. Pool: split into non-overlapping windows and take the max of each.

> Example: a vertical-edge filter [−1 0 1] in each row gives a large output where intensity rises from left to right and 0 on flat regions.

?? What would the output be for an all-white (all 1) image with the same filter? || 0 everywhere: −1 + 0 + 1 = 0 in every row — no edge, no response.
""",
"§7.2.2–7.2.3 The gate equations": """
LSTM and GRU replace the plain RNN's single tanh update with **gates**: sigmoid outputs between 0 and 1 that multiply information paths, deciding what to forget, what to write and what to expose.

## LSTM in words
- **Forget gate** f: how much of the old cell state to keep.
- **Input gate** i and **candidate** c̃: what new information to write.
- **Cell state** c: the long-term memory, updated additively.
- **Output gate** o: how much of the memory to show as hₜ.

## GRU in words
- **Update gate** z: blend old state and candidate (it plays forget and input gate at once).
- **Reset gate** r: how much of the past to use when forming the candidate.

> Remember: LSTM — 3 gates, 2 states, 4 weight sets. GRU — 2 gates, 1 state, 3 weight sets (about 25 % fewer parameters).

?? In an LSTM, which gate values make the cell remember its content unchanged for many steps? || f ≈ 1 and i ≈ 0: cₜ = cₜ₋₁.
""",
"§7.2.4 Time-series prediction": """
Time-series prediction learns the future of a sequence from its own past. Recurrent networks fit naturally because they read the window step by step and carry a summary in their hidden state.

## The essentials
- **Windowing**: turn the series into (past w values → next value) pairs.
- **Time-ordered split**: test on the most recent period; shuffling leaks the future.
- **Scaling** with training statistics only.
- **Baselines**: the naive forecast (next = last) and a seasonal naive (next = same hour yesterday). A model must beat them to be useful.
- **Metrics**: MAE (average absolute error), RMSE (punishes large errors), MAPE (percentage).

> Example: hourly server load has a daily rhythm, so a window of at least 24 hours lets the model see one full cycle.

?? A series has 1,000 hourly values. With a window of 24 and a one-step target, how many training pairs are there before splitting? || 1,000 − 24 = 976.
""",
"§7.3.1 Transfer learning & pretrained models": """
A **pretrained model** is a trained network you can download; **transfer learning** is the practice of adapting such a network to a new task. One is the artefact, the other is what you do with it.

## Why it works
Lower layers of a network trained on a large, varied dataset learn general features. A new task with related inputs can reuse them and only learn its own top layers.

## Choosing a strategy
- Little data, similar domain → **feature extraction** (freeze everything but the head).
- More data or a different domain → **fine-tune** the top layers or all layers, with a learning rate about 10× smaller.
- Very large model, one GPU → **LoRA** (Final Assignment: 8.8 M trainable of 494 M).

> Mistake: fine-tuning all layers with the original large learning rate — it destroys the pretrained features in the first epochs (catastrophic forgetting).

?? You have 300 labelled photos of rice-leaf diseases. Which strategy and which pretrained model? || Feature extraction (then possibly fine-tuning the top block) from an ImageNet CNN such as ResNet-50 or EfficientNet — plant photos are close enough to ImageNet images.
""",
"§7.3.2 Generative adversarial networks": """
A GAN learns to **generate** realistic data by setting two networks against each other. The generator never sees real data directly; it learns only from the discriminator's feedback.

## The game
D maximises the probability of labelling real and fake correctly; G minimises it. The theoretical optimum is G reproducing the data distribution, where D can only guess (0.5).

## Practical points
- Train D and G in alternation; neither should get far ahead.
- Use the non-saturating generator loss −log D(G(z)) so G still gets gradients early on.
- Watch for mode collapse: check sample diversity, not just quality.

> Example: a factory has 10,000 photos of good parts and 50 of cracked ones. A conditional GAN generates more cracked-part images to balance the training set of a defect classifier.

?? Why is a GAN not supervised learning, although D is trained with labels real/fake? || The labels are generated automatically from where the sample came from; no human labels the data, and G's goal (generate realistic samples) has no target output.
""",
"§7.3.3 Reinforcement learning + neural networks": """
Deep reinforcement learning replaces the Q-table or the policy table of Chapter 2 with a neural network, so the agent can handle huge or continuous state spaces such as images.

## DQN in three ideas
1. A network predicts Q(s, a) for all actions from the state.
2. It is trained toward the Bellman target r + γ maxₐ′ Q(s′, a′).
3. Experience replay and a target network make this regression stable.

## Policy methods
Policy-gradient networks output action probabilities directly; actor–critic methods add a value network. They handle continuous actions (steering angles, motor torques).

> Example: AlphaGo combines all of Chapter 3 (game-tree search) and Chapter 7 (CNN policy and value networks) — a clean exam example of the topic.

?? Why does DQN sample past experiences at random instead of learning from them in order? || Consecutive experiences are strongly correlated; random mini-batches make them closer to independent, which stabilises gradient descent (and reuses each experience many times).
""",
"Checkpoint 7.3": """
Four questions on §7.3: transfer strategies, LoRA, the GAN game and RL with neural networks. Answer before revealing.

?? Which §7.3 topic connects back to Chapter 2's learning agent? || §7.3.3 — reinforcement learning with a neural network is the Chapter 2 agent loop with a learned value or policy function.
""",
}

WE_READINGS = {
"Worked example 7.1": """
For a convolution layer, the output side is ⌊(I + 2P − K)/S⌋ + 1 and the parameter count is C_out × (C_in × K × K + 1). The number of filters sets the output depth.

> Mistake: forgetting C_in. A 3×3 filter on an RGB image has 3×3×3 = 27 weights, not 9.

?? Same input, but 64 filters of 5×5 with padding 2. Output shape and parameters? || 32×32×64; 64 × (3×25 + 1) = 4,864.
""",
"Worked example 7.2": """
A shape table, row by row, is the safest way through a CNN question: each row is one layer with its output shape and parameters.

## The rows that cost marks
- **Flatten** multiplies all remaining dimensions: 5 × 5 × 32 = 800.
- The **first FC layer** takes that length as input: 800 × 128 + 128 = 102,528 — most of the network.

?? Replace the second pooling with global average pooling (one value per channel). What is the new flatten length and the FC-128 parameter count? || 32; 32 × 128 + 128 = 4,224 — a 24× saving.
""",
"Worked example 7.3": """
Convolution also works along time. A 1-D filter slides over the sequence; here y[t] = x[t] − x[t+2] compares each value with the one two steps later.

## Reading the output
Negative where the load rises, positive where it falls — it is a falling-edge detector. A trained 1-D CNN learns such filters automatically.

?? Which kernel gives a 3-step moving average? || [1/3, 1/3, 1/3].
""",
"Worked example 7.4": """
An LSTM layer has four weight sets (forget, input, output, candidate), each of size hidden × (input + hidden) plus a bias; a GRU has three; a plain RNN has one.

> Formula: LSTM params = 4·[h·(x + h) + h]. Here 4·[8·12 + 8] = 416.

?? Count a GRU layer with input 4 and hidden 8. || 3 · (8·12 + 8) = 312.
""",
"Worked example 7.5": """
Backpropagation through time multiplies by the recurrent weight (and the activation's derivative) once per step. Repeated multiplication by a number below 1 vanishes; above 1 it explodes.

> Example: 0.5²⁰ ≈ 9.5×10⁻⁷ and 2²⁰ ≈ 1.05×10⁶. Only a factor of about 1 — what the LSTM's additive cell path provides — preserves the signal.

?? Which remedy handles exploding but not vanishing gradients? || Gradient clipping.
""",
"Worked example 7.6": """
The GRU's update gate interpolates: hₜ = (1 − z)·hₜ₋₁ + z·h̃ₜ. z near 0 keeps the past; z near 1 replaces it with the candidate.

?? With z = 0.1, hₜ₋₁ = −0.2 and h̃ₜ = 0.5, what is hₜ? || 0.9·(−0.2) + 0.1·0.5 = −0.13 — mostly memory.
""",
"Worked example 7.7": """
Choose the sequence mapping from the **output**: one label for the whole sequence (many → 1), one per step (many → many, aligned), or a new sequence of different length (seq2seq, encoder–decoder).

?? Generating a caption for an image: which mapping? || One → many: a single input (the CNN's image features) produces a word sequence.
""",
"Worked example 7.8": """
The receptive field is the input patch that influences one unit. Track two numbers through the layers: the field size RF and the jump J (pixels between neighbouring units). Each layer adds (k − 1)·J to RF and multiplies J by its stride.

?? Add a third 3×3 convolution after the last pooling. What is the new receptive field? || 10 + 2·4 = 18 pixels.
""",
"Worked example 7.9": """
LoRA trains a low-rank update ΔW = B·A next to each frozen weight matrix. For a layer with in inputs and out outputs and rank r, it trains r·(in + out) numbers instead of in·out.

## The Final Assignment numbers
r = 16 on seven linear layers in 24 blocks of Qwen2.5-0.5B: 8,798,208 trainable parameters, 1.75 % of the model, about 1.1 GB of training memory.

?? How many trainable parameters would r = 8 give? || Half: 4,399,104 — LoRA's count is linear in r.
""",
"Worked example 7.10": """
Both GAN losses are binary cross-entropies. D is scored on real (target 1) and fake (target 0); G is scored on how strongly D believes its fakes are real.

?? D outputs 0.5 on everything. What are L_D and L_G? || L_D = −2 ln 0.5 = 1.386; L_G = −ln 0.5 = 0.693 — the equilibrium values.
""",
"Worked example 7.11": """
Inverted dropout scales the kept activations by 1/p during training so that their expected value equals the activation without dropout. At test time every unit is used, unscaled.

?? With keep probability 0.5, an activation 3 that is kept becomes what during training? || 6.
""",
"Worked example 7.12": """
Read training curves as symptom → mechanism → cure. Train down / validation up: overfitting. Both high and flat: underfitting or a dead network. Oscillation to NaN: learning rate too high or exploding gradients.

?? An LSTM's loss suddenly becomes NaN at epoch 7 after decreasing normally. First two fixes? || Gradient clipping and a lower learning rate (also check the inputs for NaN or unscaled outliers).
""",
}


def improve_readings(slides):
    """Attach real readings to the new slides and the worked examples."""
    table = {**READINGS, **WE_READINGS}
    for s in slides:
        for prefix, text in table.items():
            if s["title"].startswith(prefix + " "):
                s["reading"] = text.strip()
                break
    return slides


def refined_slides():
    return [
        _slide("Past paper 7 • CNN structure and its components", CNN_STRUCTURE, note(
            "Draw the pipeline on the board with shapes; then one sentence per component; then three applications.",
            "Phone face unlock, YOLO in traffic cameras, retina screening.",
            "A factory line: stations that detect edges, then shapes, then objects; the last station decides.",
            "Which layer has no parameters?",
            "Pooling (and flatten).",
            "Pooling learns which features to keep. It is a fixed max or average.",
            "Next: one convolution and one pooling by hand.",
        ), READINGS["Past paper 7 • CNN structure"]),
        _slide("§7.1.2 Convolution & pooling by hand • one filter, one pool", CONV_HAND, note(
            "Compute the top-left cell with the class, then let them fill the rest.",
            "Sobel filters in image editors do exactly this, with fixed weights; a CNN learns its own.",
            "A stencil laid on the image, scored by how well the picture matches it.",
            "Where does the vertical-edge filter output zero?",
            "On flat regions, where the left and right columns are equal.",
            "Pooling averages the whole image. It summarises small windows only.",
            "Back to shapes and parameter counts.",
        ), ""),
        _slide("§7.2.2–7.2.3 The gate equations • LSTM and GRU in full", GATES, note(
            "Write the six LSTM lines and the four GRU lines; underline the additive cell update.",
            "Google Translate (2016) and Siri's speech models were LSTMs before transformers.",
            "Gates are valves on pipes of information; the cell state is a conveyor belt.",
            "Which equation is the 'constant error carousel'?",
            "cₜ = fₜ ⊙ cₜ₋₁ + iₜ ⊙ c̃ₜ.",
            "LSTMs never forget. The forget gate exists precisely to forget.",
            "Next: the LSTM gates experiment.",
        ), ""),
        _slide("§7.2.4 Time-series prediction • windows, mappings, forecasting", TS_FULL, note(
            "Make the four windows on the board from the seven numbers, then the pipeline.",
            "Electricity load dispatch and flood forecasting in Nepal both use these models.",
            "Predicting tomorrow's weather from the last week's diary.",
            "Why must the split be by time?",
            "A random split lets the model see the future of its test days — leakage.",
            "A low training error proves a good forecast. Compare with the naive forecast on the test period.",
            "Checkpoint 7.2.",
        ), ""),
        _slide("§7.3.3 Reinforcement learning + neural networks • DQN to RLHF", RL_NN, note(
            "Recall Chapter 2's Q-table, then show why it cannot hold Atari screens; replace it by a network.",
            "AlphaGo beat Lee Sedol in 2016 with policy and value networks.",
            "A chess coach who, instead of memorising every position, develops a feel for positions.",
            "What is the target in DQN's regression?",
            "r + γ · maxₐ′ Q(s′, a′) from the target network.",
            "Deep RL needs no exploration. ε-greedy or noise is still essential.",
            "Checkpoint 7.3.",
        ), ""),
    ]


ORDER = [
    "Deep Learning", "Opening story", "Chapter route",
    # 7.1
    "§7.1.1 CNN components", "Past paper 7 • CNN structure", "Experiment 1 ",
    "§7.1.2 Convolution & pooling by hand", "§7.1.2 Convolution, pooling & FC", "Worked example 7.1 ",
    "Worked example 7.2 ", "Board exercise 7.3 ", "Board exercise 7.1 ", "Experiment 2 ",
    "Worked example 7.8 ", "§7.1.3 CNNs in computer vision", "Experiment 6 ", "Drill 7.A", "Checkpoint 7.1",
    "§7.2 Recurrent RNNs • Section",
    # 7.2
    "§7.2.1 RNN basics", "Experiment 3 ", "Worked example 7.5 ", "Board exercise 7.4 ", "Drill 7.B",
    "§7.2.2–7.2.3 LSTM & GRU", "§7.2.2–7.2.3 The gate equations", "Experiment 4 ", "Board exercise 7.2 ",
    "Worked example 7.6 ", "Worked example 7.4 ", "Table 7.2 ", "Drill 7.C",
    "§7.2.4 Time-series", "Worked example 7.7 ", "Worked example 7.3 ", "Drill 7.D", "Checkpoint 7.2",
    "§7.3 Advanced Topics • Section",
    # 7.3
    "§7.3.1 Transfer learning", "Experiment 5 ", "Table 7.3 ", "Worked example 7.9 ", "Board exercise 7.6 ",
    "§7.3.2 Generative adversarial", "Worked example 7.10 ", "§7.3.3 Reinforcement learning", "Drill 7.E",
    "Checkpoint 7.3",
    "Chapter sections complete",
    # Study kit
    "Chapter summary", "Formula sheet 7.1 ", "Formula sheet 7.2 ", "Table 7.1 ", "Board exercise 7.5 ",
    "Worked example 7.11 ", "Worked example 7.12 ",
    "Glossary 7.1 ", "Glossary 7.2 ", "Glossary 7.3 ",
    "Common mistake 7.1 ", "Common mistake 7.2 ", "Common mistake 7.3 ", "Common mistake 7.4 ",
    "Myth 7.1 ", "Myth 7.2 ", "Myth 7.3 ", "Myth 7.4 ", "Myth 7.5 ", "Myth 7.6 ",
    "Timeline 7.1 ", "Applications 7.1 ",
    "Exam practice 7.1 ", "Exam practice 7.2 ", "Exam practice 7.3 ",
    "Exam practice 7.4 ", "Exam practice 7.5 ", "Exam practice 7.6 ",
    "Lab prep 7.1 ", "Lab prep 7.2 ", "Lab prep 7.3 ",
    "Interview drill 7.1 ", "Project 7.1 ", "Project 7.2 ", "Drill 7.F",
    "Chapter 7 assessment", "Review questions",
]

"""Chapter 7 (Deep Learning) interactive deck: The Deep Dive — BugNet grows up.

Story continuation: the cracked-screen photo that no rule (DocByte) and no flat-feature MLP (BugNet)
could read forces NCIT into architectures matched to the data's *shape*: CNNs for grids (§7.1),
RNN/LSTM/GRU for sequences (§7.2), and transfer learning as the bridge to the Final Assignment
(fine-tuning Qwen2.5 into NepaliGPT, §7.3.1).

Covers 100% of the Pokhara University CMP 342 syllabus (8 lecture hours):
  7.1 Convolution Neural Network (CNNs)
      7.1.1 CNNs and their components
      7.1.2 Convolution, Pooling and fully connected layers
      7.1.3 Applications in image processing and computer vision
  7.2 Recurrent Neural Networks (RNNs)
      7.2.1 Basics of RNNs
      7.2.2 Long Short-Term Memory (LSTM)
      7.2.3 Gated Recurrent Units (GRU)
      7.2.4 Applications in time-series prediction
  7.3 Advanced Topics in Neural Network
      7.3.1 Transfer Learning and Pretrained Models
      7.3.2 Generative Adversarial Networks (GANs)
      7.3.3 Reinforcement Learning and Neural Network

Reuses chapter2_deck helpers (mcq, note, quiz, render_notes, sim), section_break, and
scripts/chapter2/js/{00_common,01_sprites,70_teaching}.js plus chapter5.css (k5-sim-panel).
"""

from pathlib import Path

from chapter2_deck import mcq, note, quiz, render_notes, sim
from section_break import section_break
from chapter7_expansion import build_chapter7_expansion
from chapter6_refine import organise
from chapter7_refine import ORDER as CH7_ORDER, GANS, TRANSFER, improve_readings, refined_slides

SCRIPTS = Path(__file__).resolve().parent
SHARED_JS = ["00_common.js", "01_sprites.js", "70_teaching.js"]


def chapter7_assets():
    """Return (css, js): shared Chapter 2 toolkit, Chapter 5 panels, then Chapter 7 files."""
    read = lambda p: p.read_text(encoding="utf-8")
    css = [SCRIPTS / "chapter2" / "chapter2.css", SCRIPTS / "chapter5" / "chapter5.css", SCRIPTS / "chapter7" / "chapter7.css"]
    js = [SCRIPTS / "chapter2" / "js" / name for name in SHARED_JS] + sorted((SCRIPTS / "chapter7" / "js").glob("*.js"))
    return "\n".join(map(read, css)), "\n".join(map(read, js))


SECTIONS = [
    ("7.1", "Convolutional CNNs"),
    ("7.2", "Recurrent RNNs"),
    ("7.3", "Advanced Topics"),
]


# ---------------------------------------------------------------------------
# Slide Bodies
# ---------------------------------------------------------------------------

COVER = """
<div class="c2-cover">
  <div>
    <p class="c2-lead">A student emails NCIT a <strong>photo of a cracked laptop screen</strong>. DocByte's rules cannot read it; BugNet's flat-feature MLP chokes on 50,000 raw pixels. Chapter 7 fixes this with architectures matched to the data's <em>shape</em>: <strong>CNNs see grids</strong>, <strong>RNN/LSTM remember sequences</strong>, and <strong>transfer learning</strong> turns pretrained models into the recipe for your Final Assignment.</p>
    <div class="c2-pills"><span class="c2-pill">8 lecture hours</span><span class="c2-pill">6 interactive experiments</span><span class="c2-pill">section checkpoints</span><span class="c2-pill">the course finale</span></div>
    <p class="c2-small">CMP 342 · Pokhara University · NCIT BE Software Engineering · Chapter 7 of 7</p>
  </div>
  <div class="c2-cover-map">
    <div><b>7.1</b> CNNs: components, conv/pool/FC, vision</div>
    <div><b>7.2</b> RNNs: basics, LSTM, GRU, time series</div>
    <div><b>7.3</b> Advanced: transfer learning, GANs, RL+NN</div>
    <div><b>→</b> Final Assignment: fine-tune Qwen2.5 → NepaliGPT</div>
  </div>
</div>
"""

STORY = """
<div class="k7-story">
  <p class="k5-kicker">Chapter 7 Continuous Story · The Deep Dive</p>
  <p class="c2-lead" style="margin:0"><strong>The incident:</strong> a student submits a photo of a cracked screen instead of a ticket. DocByte (Ch 5) has no rule for pixels. BugNet (Ch 6) flattens the image into features and loses all spatial structure. The fix is not a bigger MLP — it is an architecture that <em>respects the shape of the data</em>: local kernels that see (CNN), memory that persists (RNN/LSTM), and weights borrowed from models that already learned (transfer).</p>
</div>
<div class="k5-grid-3">
  <div class="k5-pill-card"><h4>What Chapter 6 left unsolved</h4><p>MLP = fixed-size feature vector. Images are grids (H×W×C); server load is a sequence. Flat layers ignore both shapes.</p></div>
  <div class="k5-pill-card amber"><h4>The deep fix</h4><p>CNN: shared kernels + pooling exploit grid locality. RNN/LSTM/GRU: hidden state exploits temporal order. Depth + scale = "deep" learning.</p></div>
  <div class="k5-pill-card blue"><h4>Where the course ends</h4><p>Transfer learning (§7.3.1) is exactly the Final Assignment recipe: take pretrained Qwen2.5-0.5B, LoRA fine-tune on Nepali data, evaluate honestly (§6.6).</p></div>
</div>
<div class="c2-callout tip"><strong>Ask the class:</strong> why is "architecture matched to data shape" worth more than "more parameters"? (Hint: weight sharing in a CNN vs a fully connected layer on the same image.)</div>
"""
ROUTE = """
<p class="c2-lead"><strong>Syllabus aim:</strong> design and implement Convolutional Neural Networks (CNNs) and Recurrent Neural Networks (RNNs) — then meet the advanced topics (§7.3) that cap the course.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Hour</th><th>Syllabus Section</th><th>Story Milestone</th><th>Hands-on Activity</th></tr></thead>
<tbody>
<tr><td>1–3</td><td><strong>7.1</strong> CNN (7.1.1–7.1.3)</td><td>BugNet learns to <em>see</em> the cracked screen</td><td>Exp 1: Conv filter lab · Exp 2: Pooling lab · Exp 3: CNN pipeline</td></tr>
<tr><td>4–6</td><td><strong>7.2</strong> RNN (7.2.1–7.2.4)</td><td>NCIT server-load forecasting with memory</td><td>Exp 4: RNN unroll · Exp 5: LSTM gates</td></tr>
<tr><td>7–8</td><td><strong>7.3</strong> Advanced (7.3.1–7.3.3)</td><td>Transfer learning powers the Final Assignment</td><td>Exp 6: Transfer lab + summary &amp; assessment</td></tr>
</tbody></table></div>
<div class="c2-callout"><strong>One sentence to remember:</strong> deep learning = the same weighted sums as Chapter 6, but with architectures whose <strong>inductive bias matches the data shape</strong> — grids get convolution, sequences get recurrence, and pretrained weights get transfer.</div>
"""

CNN_COMPONENTS = """
<p class="c2-lead"><strong>§7.1.1 CNNs and their components:</strong> a CNN replaces the flat MLP with layers that exploit <em>locality</em> and <em>translation invariance</em> — a crack in a screen photo is the same pattern anywhere in the frame.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Component</th><th>What it does</th><th>Why it beats a flat MLP on images</th></tr></thead>
<tbody>
<tr><td><strong>Convolution layer</strong></td><td>Small kernel (e.g. 3×3) slides over the grid; same weights reused at every position</td><td>Weight sharing → far fewer parameters; detects edges/textures regardless of location</td></tr>
<tr><td><strong>Pooling layer</strong></td><td>Max/average over windows shrinks the grid (2×2 → ÷4 area)</td><td>Translation tolerance + compute reduction before the expensive FC layers</td></tr>
<tr><td><strong>Flatten + FC head</strong></td><td>Tensor → vector → classifier (softmax)</td><td>The Chapter 6 MLP reappears as the tail of the CNN</td></tr>
</tbody></table></div>
<div class="k5-grid-2">
  <div class="c2-callout tip"><strong>Parameter count wow:</strong> a 1000×1000 RGB image fed to a 1000-neuron FC layer needs ~3×10⁹ weights in that layer alone. A single 3×3 conv kernel has 27 weights (27+1 with bias) — reused everywhere.</div>
  <div class="c2-callout warn"><strong>Depth hierarchy:</strong> early layers learn edges → middle layers learn textures/shapes → deep layers learn parts → final layers learn objects. Each layer's receptive field grows.</div>
</div>
"""

CONV_POOL = """
<p class="c2-lead"><strong>§7.1.2 Convolution, pooling and fully connected layers:</strong> the arithmetic of shape change — the exam favourite calculation.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Operation</th><th>Shape rule (stride s, kernel k, padding p)</th><th>Parameters</th></tr></thead>
<tbody>
<tr><td><strong>Conv 2-D</strong></td><td>output side = ⌊(H + 2p − k)/s⌋ + 1 per dimension; channels C_in × C_out kernels of k×k</td><td>C_out × (C_in × k × k + 1)</td></tr>
<tr><td><strong>Max pool 2×2, s=2</strong></td><td>each dimension halves; no parameters</td><td>0</td></tr>
<tr><td><strong>FC layer</strong></td><td>flattened length → neurons</td><td>in × out + out</td></tr>
</tbody></table></div>
<div class="c2-formula">Worked example: input 28×28×1 → conv 3×3, 16 filters, s=1, p=0 → 26×26×16 → maxpool 2×2 → 13×13×16 → flatten (2704) → FC 128 → softmax 10. Count the parameters of each stage!</div>
<div class="c2-callout"><strong>Exam drill:</strong> you will be asked to compute output shapes and parameter counts. Practice the conv formula until it is automatic; remember pooling adds <em>zero</em> parameters and FC layers add the most.</div>
"""
CNN_VISION = """
<p class="c2-lead"><strong>§7.1.3 Applications in image processing and computer vision:</strong> where CNNs earn their keep — and why the cracked-screen photo finally gets read.</p>
<div class="k5-grid-3">
  <div class="k5-pill-card"><h4>Classification</h4><p>Whole image → one label: is this screen cracked? MNIST digits, CIFAR objects, defect/no-defect inspection.</p></div>
  <div class="k5-pill-card amber"><h4>Detection &amp; segmentation</h4><p>Where is the crack? Bounding boxes (Faster R-CNN, YOLO) and per-pixel masks (U-Net) — used in medical imaging and autonomous vehicles.</p></div>
  <div class="k5-pill-card blue"><h4>Beyond RGB</h4><p>Any grid is an "image": spectrograms for audio, heatmaps for load, even code-coverage maps. Convolution is shape-agnostic.</p></div>
</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Classic backbone</th><th>Year</th><th>Trick that changed everything</th></tr></thead>
<tbody>
<tr><td>LeNet-5</td><td>1998</td><td>Conv → pool → FC pattern for MNIST digits</td></tr>
<tr><td>AlexNet</td><td>2012</td><td>ReLU + dropout + GPU on ImageNet — the deep learning boom starts</td></tr>
<tr><td>VGG / ResNet</td><td>2014 / 2015</td><td>Very deep stacks; ResNet's skip connections solve vanishing gradients at 50+ layers</td></tr>
<tr><td>EfficientNet / ViT-era</td><td>2019+</td><td>Scaling laws, attention hybrids — the backbone you will transfer from in the Final Assignment</td></tr>
</tbody></table></div>
<div class="c2-callout tip"><strong>NCIT use case:</strong> a phone photo of a laptop screen → CNN classifies crack/no-crack and segments the damage → auto-files a ticket with severity. This is §6.7.1 (testing & debugging) wearing Chapter 7's architecture.</div>
"""

RNN_BASICS = """
<p class="c2-lead"><strong>§7.2.1 Basics of RNNs:</strong> an MLP sees one fixed vector; an RNN sees a <em>sequence</em>. The hidden state hₜ is the network's memory: it mixes the current input xₜ with what it remembered from hₜ₋₁.</p>
<div class="c2-formula">hₜ = φ(W_hh·hₜ₋₁ + W_xh·xₜ + b) &nbsp;&nbsp; ŷₜ = W_hy·hₜ + b_y &nbsp;&nbsp; — the same weights W are reused at every time step (weight sharing across time, exactly like convolution across space)</div>
<div class="k5-grid-2">
  <div class="c2-callout"><strong>Unrolled = a very deep feedforward net:</strong> an RNN processing T steps is mathematically an MLP with T copies of the same weights. Training it is backpropagation <em>through time</em> (BPTT) — the chain rule applied along the sequence.</div>
  <div class="c2-callout warn"><strong>The vanishing gradient problem:</strong> if φ is tanh and W_hh shrinks gradients, information from step 1 is gone by step 50. The plain RNN has short memory — which is exactly why LSTM (§7.2.2) and GRU (§7.2.3) were invented.</div>
</div>
<div class="c2-callout tip"><strong>NCIT story hook:</strong> server-load forecasting is a sequence task. A flat MLP sees "today's numbers" independently; an RNN sees the <em>pattern of the week</em> — morning spikes, lunch dips, exam-season load.</div>
"""

LSTM_GRU = """
<p class="c2-lead"><strong>§7.2.2 LSTM and §7.2.3 GRU:</strong> gated memory cells that keep long-range information alive where a plain RNN forgets.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th></th><th>LSTM (Hochreiter &amp; Schmidhuber, 1997)</th><th>GRU (Cho et al., 2014)</th></tr></thead>
<tbody>
<tr><td>State carried</td><td>Cell state cₜ <em>and</em> hidden hₜ</td><td>Single hidden hₜ</td></tr>
<tr><td>Gates</td><td>3: forget fₜ, input iₜ, output oₜ (all sigmoid)</td><td>2: update zₜ, reset rₜ</td></tr>
<tr><td>Key equation</td><td>cₜ = fₜ⊙cₜ₋₁ + iₜ⊙c̃ₜ</td><td>hₜ = (1−zₜ)⊙hₜ₋₁ + zₜ⊙h̃ₜ</td></tr>
<tr><td>Memory style</td><td>Forget gate can fully zero cₜ; cell state is a "conveyor belt" with additive updates</td><td>Update gate blends old/new in one multiplicative step — simpler, faster, nearly equal accuracy</td></tr>
<tr><td>Parameters</td><td>More (4 weight matrices per layer)</td><td>Fewer (~25% less)</td></tr>
</tbody></table></div>
<div class="k5-grid-2">
  <div class="c2-callout tip"><strong>Why gates beat tanh:</strong> a sigmoid gate near 1 preserves the cell state multiplicatively across many steps — gradients flow (the "constant error carousel"). A plain tanh RNN's state decays geometrically.</div>
  <div class="c2-callout warn"><strong>Exam distinction:</strong> LSTM has 3 gates and 2 states; GRU has 2 gates and 1 state. Both solve vanishing gradients; neither "understands" — they learn <em>when to remember and when to forget</em> from data.</div>
</div>
"""
TS_SERIES = """
<p class="c2-lead"><strong>§7.2.4 Applications in time-series prediction:</strong> anything that arrives in order is an RNN's home turf.</p>
<div class="k5-grid-3">
  <div class="k5-pill-card"><h4>Forecasting</h4><p>Server load, electricity demand, stock prices, weather — predict the next step from a history window.</p></div>
  <div class="k5-pill-card amber"><h4>Sequence labelling</h4><p>POS tagging, name-entity recognition, duplicate-bug detection over commit streams.</p></div>
  <div class="k5-pill-card blue"><h4>Seq2seq &amp; attention</h4><p>Translation, summarisation, chat — the ancestor of the transformers behind every LLM you have used.</p></div>
</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Design choice</th><th>Question to ask</th><th>NCIT load-forecasting example</th></tr></thead>
<tbody>
<tr><td>1→1</td><td>One input, one output?</td><td>Classify a single log line as anomaly</td></tr>
<tr><td>Many→1</td><td>Summarise a sequence?</td><td>Will load spike in the next hour? (sentiment of the week)</td></tr>
<tr><td>Many→many</td><td>Label every step?</td><td>Forecast load for every future hour</td></tr>
<tr><td>Window length</td><td>How much history matters?</td><td>7 days captures weekly rhythm; 30 days captures exam season</td></tr>
</tbody></table></div>
<div class="c2-callout tip"><strong>Honest limits:</strong> RNN/LSTM handle medium-range dependencies; for very long sequences, transformers (attention) win — but the Final Assignment's Qwen2.5 is exactly such a model, pretrained and ready for transfer (§7.3.1).</div>
"""

ADVANCED = """
<p class="c2-lead"><strong>§7.3 Advanced topics:</strong> the three ideas that cap the course — and the one (§7.3.1) you will use in your Final Assignment.</p>
<div class="k5-grid-3">
  <div class="k5-pill-card"><h4>7.3.1 Transfer learning</h4><p>Freeze a pretrained backbone, retrain only the head (feature extraction) or fine-tune all weights (LoRA/full). NepaliGPT = Qwen2.5-0.5B + LoRA on Nepali data — <em>this is the Final Assignment recipe</em>.</p></div>
  <div class="k5-pill-card amber"><h4>7.3.2 GANs</h4><p>Generator vs discriminator in a minimax game: G tries to fool D, D tries to catch G. Equilibrium = generated data indistinguishable from real. Uses: augmentation, art, deepfakes (and the ethics that come with them).</p></div>
  <div class="k5-pill-card blue"><h4>7.3.3 RL + Neural Network</h4><p>The Chapter 2 agent loop with a neural policy/value function: DQN, policy gradients, RLHF. Your chatbot improving from user feedback (§6.2.3) is RLHF in miniature.</p></div>
</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Transfer strategy</th><th>What is trained</th><th>Data needed</th><th>When to use</th></tr></thead>
<tbody>
<tr><td><strong>Feature extraction</strong></td><td>Head only (backbone frozen)</td><td>Small (hundreds)</td><td>Target resembles source domain; compute tight</td></tr>
<tr><td><strong>Fine-tuning (full)</strong></td><td>All weights, low LR</td><td>Medium</td><td>Domain shift is large; data is decent</td></tr>
<tr><td><strong>LoRA / PEFT</strong></td><td>Small rank-adaptor matrices only</td><td>Small–medium</td><td>LLMs: adapts billions of parameters with millions, not billions, of trainable weights</td></tr>
</tbody></table></div>
<div class="c2-callout"><strong>Course finale:</strong> Chapters 2→7 were one story — agents perceived and acted, search found paths, knowledge was represented, rules explained, neurons learned, and now <em>deep, pretrained models adapt</em>. Your Final Assignment is the capstone: fine-tune Qwen2.5-0.5B into a Nepali assistant and evaluate it with Chapter 6's honest metrics.</div>
"""
SUMMARY = """
<div class="k5-summary-grid">
  <div class="k5-sum-box"><h4>7.1 CNNs see grids</h4><p>Conv layers: shared kernels exploit locality &amp; translation invariance. Pooling shrinks (0 parameters). Flatten → FC head = the Chapter 6 MLP. Shape rule: ⌊(H+2p−k)/s⌋+1.</p></div>
  <div class="k5-sum-box"><h4>7.1.3 Vision applications</h4><p>Classification (crack/no-crack), detection (YOLO), segmentation (U-Net). Backbones: LeNet → AlexNet → ResNet (skip connections). Any grid is an "image".</p></div>
  <div class="k5-sum-box"><h4>7.2.1 RNN basics</h4><p>hₜ = φ(W_hh·hₜ₋₁ + W_xh·xₜ): memory across time, weights shared per step. Unrolled = deep net; training = BPTT. Vanishing gradients → short memory.</p></div>
  <div class="k5-sum-box"><h4>7.2.2–7.2.3 LSTM &amp; GRU</h4><p>LSTM: 3 gates (forget/input/output), cell state conveyor belt. GRU: 2 gates (update/reset), 1 state, ~25% fewer parameters. Gates keep gradients alive.</p></div>
  <div class="k5-sum-box"><h4>7.2.4 Time series</h4><p>1→1, many→1, many→many; window length = memory horizon. Server-load forecasting, seq2seq → transformers → the LLMs of your Final Assignment.</p></div>
  <div class="k5-sum-box"><h4>7.3 Advanced</h4><p>Transfer learning (freeze backbone / fine-tune / LoRA — the NepaliGPT recipe), GANs (generator vs discriminator minimax), RL+NN (DQN, RLHF — Chapter 2's agent loop, neural).</p></div>
</div>
<div class="c2-callout"><strong>Course complete:</strong> you now hold the full stack — agents (Ch 2), search (Ch 3), knowledge (Ch 4), rules (Ch 5), neurons (Ch 6), deep architectures (Ch 7). The Final Assignment ties them together: fine-tune a pretrained LLM and evaluate it honestly.</div>
"""

REVIEW = """
<p class="c2-lead">Exam-style review — the questions Pokhara University asks most often on Chapter 7.</p>
<div class="k5-rule-list">
  <div class="k5-rule-row"><b>Q1</b><span>Draw and explain the architecture of a CNN for image classification (conv → pool → FC). [8 marks]</span></div>
  <div class="k5-rule-row"><b>Q2</b><span>Compute output shape and parameter count for a given conv layer. [6 marks]</span></div>
  <div class="k5-rule-row"><b>Q3</b><span>Why do RNNs suffer from vanishing gradients, and how do LSTM/GRU fix it? [8 marks]</span></div>
  <div class="k5-rule-row"><b>Q4</b><span>Differentiate LSTM and GRU (states, gates, parameters). [6 marks]</span></div>
  <div class="k5-rule-row"><b>Q5</b><span>Explain transfer learning with a fine-tuning example. Why is LoRA cheap? [6 marks]</span></div>
  <div class="k5-rule-row"><b>Q6</b><span>Describe the GAN training game and one ethical risk. [6 marks]</span></div>
  <div class="k5-rule-row"><b>Q7</b><span>How do CNNs achieve translation invariance and weight sharing? [6 marks]</span></div>
  <div class="k5-rule-row"><b>Q8</b><span>Give three time-series applications of RNNs and choose the right sequence mapping for each. [6 marks]</span></div>
</div>
<div class="c2-callout tip"><strong>Highest-yield classics:</strong> Q1 (CNN architecture diagram) and Q3 (vanishing gradients → gates) are the exam anchors. Q2's shape arithmetic appears in some papers — practise it until automatic.</div>
"""
CHECK_71 = [
    mcq("What makes a convolution layer dramatically smaller than an FC layer on the same image?", ["It uses fewer activations", "Weight sharing — one kernel is reused at every position", "It skips non-linearity", "It processes colour only"], 1,
        "A 3×3 kernel on a 1000×1000 image: 9 weights reused everywhere vs ~10⁶ for one FC neuron (§7.1.1)."),
    mcq("Input 28×28×1 → conv 3×3, 16 filters, stride 1, no padding. Output shape?", ["28×28×16", "26×26×16", "27×27×16", "13×13×16"], 1,
        "⌊(28 + 0 − 3)/1⌋ + 1 = 26 per side; 16 filters → 16 channels (§7.1.2)."),
    mcq("How many trainable parameters does a max-pooling layer have?", ["Same as its input size", "One per window", "Zero", "Half its input"], 2,
        "Pooling is a fixed reduction (max/average) — no weights to learn (§7.1.2)."),
    mcq("Why are CNNs translation-invariant for classification?", ["They resize every image", "A pattern detected at one position is detected at all positions by the shared kernel", "Padding removes edges", "The FC layer sorts them"], 1,
        "Weight sharing means the same feature detector fires anywhere; pooling adds tolerance (§7.1.1)."),
]

CHECK_72 = [
    mcq("In hₜ = φ(W_hh·hₜ₋₁ + W_xh·xₜ), what does W_hh represent?", ["Input-to-hidden weights", "Hidden-to-hidden recurrence — the memory path", "Output weights", "The bias"], 1,
        "W_hh carries the previous hidden state forward — its spectral size drives vanishing/exploding gradients (§7.2.1)."),
    mcq("Training an unrolled RNN over T steps is equivalent to:", ["T independent MLPs", "Backpropagation through time on a depth-T network with shared weights", "Forward chaining", "A genetic algorithm"], 1,
        "BPTT = the chain rule along the sequence (§7.2.1)."),
    mcq("How many gates does an LSTM cell have, and how many does a GRU?", ["LSTM 2, GRU 3", "LSTM 3 (forget, input, output), GRU 2 (update, reset)", "Both 3", "Both 2"], 1,
        "The classic exam distinction (§7.2.2–7.2.3)."),
    mcq("Why does the LSTM cell state resist vanishing gradients?", ["It uses ReLU", "The forget gate can preserve cₜ multiplicatively across steps (constant error carousel)", "It has no weights", "It normalises each batch"], 1,
        "Gates near 1 keep the state alive; gradients flow through the additive conveyor belt (§7.2.2)."),
]

CHECK_73 = [
    mcq("In transfer learning, 'feature extraction' means:", ["Retraining all weights", "Freezing the pretrained backbone and training only a new head", "Downloading features from the cloud", "Deleting the last layer"], 1,
        "Cheapest strategy — hundreds of samples suffice when domains resemble each other (§7.3.1)."),
    mcq("The Final Assignment fine-tunes Qwen2.5-0.5B with LoRA. LoRA is cheap because it:", ["Trains the full model", "Adds small low-rank adaptor matrices, freezing the base weights", "Uses CPU only", "Skips the loss function"], 1,
        "Millions of trainable weights instead of billions — the §7.3.1 recipe in practice."),
    mcq("A GAN's training dynamic is:", ["Two models cooperating on one loss", "A minimax game: generator fools, discriminator catches", "Gradient descent on data only", "Reinforcement from users"], 1,
        "Generator vs discriminator adversarial game; equilibrium = indistinguishable samples (§7.3.2)."),
    mcq("RLHF (reinforcement learning from human feedback) connects which two course topics?", ["§7.3.3 RL+NN and §6.2.3 reinforcement learning", "§7.1 CNNs and pooling", "§6.4.2 MSE loss", "§7.2.4 windowing"], 0,
        "The chatbot-improves-from-feedback task you triaged in Chapter 6 is RLHF — neural policy + reward (§7.3.3)."),
]
FINAL_CH7 = [
    mcq("Which architecture should read the cracked-screen photo, and why?", ["MLP — more neurons", "CNN — shared kernels exploit grid locality", "RNN — sequences of pixels", "DocByte — add more rules"], 1,
        "Grid-shaped data → convolution (§7.1). The story's central fix."),
    mcq("Conv output shape rule (stride s, kernel k, padding p) on side H is:", ["H/s", "⌊(H + 2p − k)/s⌋ + 1", "H − k", "(H + p)/s"], 1,
        "The standard formula — memorise it; it appears in exams (§7.1.2)."),
    mcq("An unrolled RNN over T steps is trained by:", ["Forward chaining", "Backpropagation through time (BPTT)", "Genetic search", "Forward-chaining rules"], 1,
        "BPTT = chain rule along the sequence with shared weights (§7.2.1)."),
    mcq("LSTM vs GRU — which statement is correct?", ["LSTM has 2 gates, GRU has 3", "LSTM has 3 gates and 2 states; GRU has 2 gates and 1 state", "Both have identical parameter counts", "GRU cannot model sequences"], 1,
        "The canonical distinction (§7.2.2–7.2.3)."),
    mcq("Server-load forecasting with a 7-day window is which sequence mapping?", ["1→1", "Many→1 or many→many depending on output", "One→many only", "No mapping needed"], 1,
        "Window in, forecast out — choose the mapping by the output shape (§7.2.4)."),
    mcq("Transfer learning fails most often when:", ["The target domain is very different and data is tiny", "You use a pretrained model", "You freeze the backbone", "You add a head"], 0,
        "Transfer needs domain similarity or enough data; otherwise negative transfer (§7.3.1)."),
    mcq("In a GAN, the loss the discriminator minimises is:", ["The generator's loss", "Its own binary classification loss (real vs fake)", "MSE on pixels only", "Cross-entropy of the generator"], 1,
        "Minimax game: D minimises its classification error, G minimises D's ability to catch it (§7.3.2)."),
    mcq("Which course-long chain ends with the Final Assignment?", ["Ch2 agents → Ch7 transfer learning of a pretrained LLM, evaluated with Ch6 metrics", "Ch3 search → Ch5 rules only", "Ch4 logic → Ch7 GANs", "Ch1 → Ch7 only"], 0,
        "The story arc: perceive (Ch2) → search (Ch3) → represent (Ch4) → explain (Ch5) → learn (Ch6) → deep architectures & transfer (Ch7) → capstone fine-tune."),
]
def build_chapter7_slides():
    s = []

    def add(title, body, notes, demo=""):
        s.append({"title": title, "body": body, "notes": render_notes(notes), "demo": demo})

    def add_break(done, **kw):
        s.append(section_break(SECTIONS, done, **kw))

    # Intro
    add("Deep Learning", COVER, note(
        "Welcome to Chapter 7 — the last technical chapter of CMP 342. In Chapter 6 BugNet learned weights from data, but it saw only flat feature vectors. Today the story forces architectures matched to the data's shape: CNNs for grids (the cracked-screen photo DocByte could never read), RNNs/LSTMs for sequences (server-load forecasting), and transfer learning — the recipe for the Final Assignment.",
        "Every phone that unlocks with a face scan, every feed you scroll, every machine translator — all run on the three architecture families of this chapter.",
        "Chapter 6 built the general machine (neurons, gradients, optimisers). Chapter 7 builds the specialised shapes: grids, sequences, and pretrained transfer.",
        "Name one NCIT data stream that is a grid, and one that is a sequence.",
        "Grid: photos of whiteboards, screenshots, QR codes. Sequence: server load over time, ticket arrival logs, chat transcripts.",
        "Deep learning means 'many layers always win'. No — depth helps when the data's shape demands it; a flat-feature MLP can beat a CNN on tabular data.",
        "Let's start with the grid-shaped data: §7.1 Convolutional Neural Networks.",
    ))

    add("Opening story • The cracked-screen photo", STORY, note(
        "Read the story beat aloud: DocByte answered every rule-shaped ticket, BugNet learned every flat-feature pattern — but the photo of a cracked screen with a hairline fracture defeats both. Pixels are a grid, not a vector: 786,432 numbers where 28×28 spatial neighbours matter. NCIT's answer: BugNet grows up into a CNN.",
        "The same escalation happens in every ML team: flat features stop working, and the data shape forces a new architecture.",
        "A photo is a matrix, not a list — convolution is how a network reads matrices.",
        "Which NCIT problem is 'shape-shaped' but currently solved with flat features?",
        "Screenshot classification, whiteboard photo OCR, seat-occupancy from camera grids.",
        "CNNs are only for photos. No — 1-D convolutions process sequences; 3-D convolutions process video and volume data.",
        "First stop: what exactly is inside a convolution layer? §7.1.1.",
    ))

    add("Chapter route • Eight lecture hours (7.1–7.3)", ROUTE, note(
        "Walk the route table: hours 1–3 cover CNNs (components, conv/pool/FC maths, vision applications); hours 4–6 cover RNNs (basics & BPTT, LSTM, GRU, time-series); hours 7–8 cover advanced topics (transfer learning → Final Assignment, GANs, RL+NN).",
        "Same project pipeline as Chapter 6 — understand shape → choose architecture → train → evaluate — now with three architecture families.",
        "Three acts: grids, sequences, transfer & generative.",
        "Which hour block do you expect in the Pokhara University exam?",
        "Usually the conv output-shape formula and LSTM vs GRU comparison — both have live experiments here.",
        "Chapter 7 is all new material. It is the same machinery as Chapter 6 (weighted sums, gradients, cross-entropy) with architectures matched to data shape.",
        "Section 7.1 first: CNN components and why weight sharing beats flattening.",
    ))
    # Section 7.1 CNNs
    add("§7.1.1 CNN components • The anatomy of seeing", CNN_COMPONENTS, note(
        "Walk the component table: convolution layer (learned kernels), pooling (downsampling), padding (control the shape), stride (movement size), FC head (classification). Emphasise weight sharing: one 3×3 kernel reused at every position is why a CNN has millions of times fewer parameters than an FC net on the same image.",
        "The receptive field grows layer by layer — early layers see edges, deep layers see 'crack' or 'face'.",
        "A kernel is a stencil that slides across the image; the same stencil finds the same feature anywhere.",
        "Why does a 3×3 kernel have only 9 weights but an FC connection on a 1000×1000 image has millions?",
        "Weight sharing — the kernel is applied at every position, so 9 weights serve ~10⁶ positions.",
        "Pooling layers have trainable weights to learn. No — max/average pooling is a fixed reduction; zero parameters.",
        "Let's compute real conv shapes live in the filter lab.",
    ))

    add("Experiment 1 • Convolution filter lab", sim("k7-conv-filter",
        "Paint an 8×8 grid, then slide five 3×3 kernels across it — edge detect, blur, sharpen, emboss, Sobel. Watch each output cell = Σ input×kernel."), note(
        "Start with Edge detect on the digit grid: the response lights up exactly at the vertical strokes. Switch to Box blur and the '5' smears. Sharpen exaggerates edges. Emboss shifts the relief. Ask students to predict which kernel would best separate two touching digits before testing.",
        "Every kernel is a feature detector — CNNs learn hundreds of these instead of hand-coding five.",
        "A kernel is a stencil; convolving slides it over the image and sums the products under it.",
        "What happens to the output size when stride becomes 2?",
        "It halves per side: ⌊(H − k)/s⌋ + 1 shrinks as s grows.",
        "Blur removes information forever. No — blur is invertible-ish for known kernels; the point is that CNNs learn better kernels from data.",
        "Now compress those feature maps with pooling — Experiment 2.",
        moves=["Have students paint their own shape before applying Edge detect.", "Ask: which kernel would a security camera use for motion? (Sobel-like.)"],
    ), demo="k7-conv-filter")

    add("Checkpoint 7.1 • CNN basics", quiz("Four quick questions on §7.1.1–7.1.2. Predict before clicking!", CHECK_71), note(
        "Fingers-vote first, then reveal. Q2 (output shape formula) is the classic PU short question — make students compute ⌊(28+2·1−3)/1⌋+1 = 28 by hand.",
        "Mirrors the style of Pokhara University conceptual questions.",
        "A quick pit stop after Act 1 of the BugNet story.",
        "Which answer surprised you?",
        "Often Q3 (pooling has zero parameters) or Q4 (translation invariance comes from weight sharing).",
        "Padding is always 1. No — padding is a design choice: same-padding keeps the shape, valid-padding shrinks it.",
        "Next: the full CNN pipeline from pixels to softmax, one stage at a time.",
    ), demo="quiz")

    add("§7.1.2 Convolution, pooling & FC • The shape maths", CONV_POOL, note(
        "Derive the output-shape formula together: O = ⌊(I + 2P − K)/S⌋ + 1. Work three examples on the board: 28×28 with 3×3 valid (26×26), same-padding (28×28), stride 2 (14×14). Then pooling: 2×2 max pool quarters the map with zero parameters. FC head: the parameter explosion point — a 7×7×64 flattened map feeding a 1024-unit layer is 3.2M weights in one layer alone.",
        "This is why real CNNs end with global average pooling: it kills the FC parameter explosion.",
        "The FC layer is where the 'deep' in deep learning gets expensive — depth before it is cheap because of weight sharing.",
        "Compute: input 32×32×3, conv 5×5 stride 1 padding 2, how many channels and what shape?",
        "32×32×(number of filters); with 16 filters → 32×32×16.",
        "Stride always halves the size. No — stride 2 halves, stride 1 with valid padding shrinks by K−1, same padding keeps it.",
        "See the whole pipeline stage by stage in Experiment 3.",
    ))

    add("Experiment 2 • Pooling lab", sim("k7-pooling-lab",
        "Compare max pool, average pool and stride-1 pooling on the same 4×5 feature map. Watch which activations survive."), note(
        "Max pooling keeps the '6' spike; average pooling smears it into 1.5 — show how that would weaken a crack detector. Stride 1 keeps more spatial detail at compute cost. Ask: which pooling would you use before a 'crack or no crack' decision?",
        "Max pooling is the default for a reason — it preserves the strongest evidence.",
        "Pooling is a sieve: max keeps the largest grain, average blends them.",
        "Why does average pooling blur away sharp spikes?",
        "It divides the window's energy across 4 cells — the spike's magnitude is diluted.",
        "Pooling is where the model learns to ignore noise. No — pooling has no learnable parameters; it is a fixed reduction.",
        "Now walk the entire CNN pipeline from input pixels to softmax probabilities.",
    ), demo="k7-pooling-lab")
    add("§7.1.3 CNNs in computer vision • From pixels to decisions", CNN_VISION, note(
        "Connect the maths to real vision systems: face unlock, medical imaging (tumour detection from scans), autonomous driving (lane detection), OCR of whiteboard photos. Emphasise the hierarchy: edges → textures → parts → objects, learned layer by layer. Mention modern successors briefly (ResNet skip connections, Vision Transformers) as extension reading only.",
        "The same conv stack that reads the cracked-screen photo reads X-rays and satellite imagery — the shape is the same, the weights differ.",
        "A CNN is a funnel: wide spatial input at the front, narrow class probabilities at the end.",
        "Why can one CNN architecture family serve photos, X-rays and spectrograms?",
        "All are grid-shaped data — convolution exploits locality regardless of what the grid contains.",
        "CNNs need thousands of images always. No — transfer learning (§7.3.1) and data augmentation work with hundreds.",
        "Grids are done. Sequences are next: §7.2 Recurrent Neural Networks.",
    ))

    add_break(0,
        can_now=["describe the components of a CNN (conv, pool, FC)", "compute conv output shapes with ⌊(I + 2P − K)/S⌋ + 1", "explain weight sharing and translation invariance", "name three computer-vision applications"],
        question="How does a network read data that arrives <em>over time</em> — server load, tickets, speech?",
        coming=["§7.2.1 RNN basics and backpropagation through time", "§7.2.2 LSTM cells and the constant error carousel", "§7.2.3 GRU (2 gates) and §7.2.4 time-series prediction"],
        link="A CNN reads a grid with shared kernels; an RNN reads a sequence with shared weights across time — the same idea of parameter reuse, now along the time axis.",
        check=("Which Chapter 6 concept reappears inside an RNN's recurrence?", "The weighted sum hₜ = φ(W_hh·hₜ₋₁ + W_xh·xₜ) is one neuron with a memory tap — backprop becomes BPTT."))

    add("§7.2.1 RNN basics • Memory along the time axis", RNN_BASICS, note(
        "Derive the recurrence hₜ = φ(W_hh·hₜ₋₁ + W_xh·xₜ) on the board: it is one neuron from Chapter 6 with an extra input — its own previous state. Unroll it over T steps and the shared weights make it a depth-T network: that equivalence is backpropagation through time (BPTT). Explain vanishing/exploding gradients: W_hh raised to the T-th power — spectral radius < 1 kills memory, > 1 explodes it.",
        "This is exactly why plain RNNs struggle with long sequences — the motivation for gates.",
        "An RNN is a chain of the same neuron; BPTT is the chain rule along that chain.",
        "What happens to h₁₀₀₀₀₀₀ if the spectral radius of W_hh is 0.5?",
        "The contribution of early inputs decays as 0.5^T → memory of the distant past vanishes.",
        "An RNN can remember anything if you train it long enough. No — without gates, the multiplicative recurrence makes long-range memory vanish exponentially.",
        "Gates fix the vanishing memory — next: the LSTM cell, §7.2.2.",
    ))

    add("Experiment 3 • RNN unroll", sim("k7-rnn-unroll",
        "Step through 12 NCIT server-load readings; watch the hidden state hₜ evolve and the running forecast ŷₜ = hₜ. Slide w_h negative to break the memory."), note(
        "With w_h = 0.8 the state carries the load spike forward several steps — forecast tracks the trend. With w_h = −0.3 the state oscillates and the forecast wobbles. With w_h ≈ 0 the 'RNN' forgets everything each step (memoryless). Ask students to predict the bar pattern before stepping.",
        "This is the vanishing-gradient problem made visible: small |w_h| → short memory.",
        "The hidden state is a leaky bucket — w_h controls the leak.",
        "What does w_h = 0 reduce the RNN to?",
        "A memoryless per-step classifier: hₜ = φ(xₜ), no recurrence at all.",
        "A negative weight means 'bad' weights. No — negative recurrence creates oscillation; magnitude controls memory horizon.",
        "Now give that bucket a gate: Experiment 4, the LSTM cell.",
        moves=["Set w_h = 0 first and confirm the forecast is memoryless.", "Then sweep w_h from −1 to 1 and watch the bars stabilise."],
    ), demo="k7-rnn-unroll")
    add("§7.2.2–7.2.3 LSTM & GRU • Gated memory", LSTM_GRU, note(
        "Walk the LSTM cell: forget gate fₜ = σ(W_f·[hₜ₋₁, xₜ] + b_f) decides what to drop; input gate iₜ decides what to write; cell state cₜ = fₜ⊙cₜ₋₁ + iₜ⊙x̃ₜ is the conveyor belt; output gate oₜ decides what to expose as hₜ. Emphasise the additive cell update — gradients flow through it without repeated multiplication, which is why LSTMs resist vanishing gradients. GRU merges cell+hidden and uses 2 gates (update, reset) — fewer parameters, similar performance.",
        "The classic exam question: LSTM has 3 gates and 2 states; GRU has 2 gates and 1 state.",
        "The cell state is a conveyor belt; the gates are levers above it.",
        "Why does the LSTM's additive cell update resist vanishing gradients?",
        "cₜ = fₜ⊙cₜ₋₁ + iₜ⊙x̃ₜ adds information instead of multiplying the whole state by a matrix — the gradient path stays near 1 when fₜ ≈ 1.",
        "GRU is just a simpler LSTM with worse performance. No — GRU often matches LSTM on short/medium sequences with fewer parameters.",
        "Sequences are read. Now predict them: §7.2.4 time-series forecasting.",
    ))

    add("Experiment 4 • LSTM gates", sim("k7-lstm-gates",
        "Run the 8-step event sequence and watch the cell state cₜ grow or decay. Slide the forget-gate bias b_f and see memory horizon change live."), note(
        "With b_f = +1 the forget gate stays near σ(1+x) ≈ 0.78 — the cell accumulates and remembers the whole sequence. With b_f = −1 it forgets fast and only recent inputs matter. This is the constant error carousel made tangible: the cell state is a near-identity path.",
        "The gate bias literally controls the memory horizon — a hyperparameter with a semantic meaning.",
        "fₜ near 1 means 'remember'; fₜ near 0 means 'wipe'. The bias sets the default.",
        "What does b_f = +2 do to the cell state over 8 steps?",
        "fₜ = σ(2+x) ≥ 0.88 — the state grows quickly and holds long-range information.",
        "The output gate is the most important gate. No — the forget gate controls the memory horizon; all three gates are needed.",
        "Now map these cells onto real forecasting tasks: §7.2.4.",
    ), demo="k7-lstm-gates")
    add("Checkpoint 7.2 • RNNs and sequences", quiz("Four quick questions on §7.2.1–7.2.4. Predict before clicking!", CHECK_72), note(
        "Fingers-vote first, then reveal. Q3 (LSTM 3 gates vs GRU 2) is the classic PU short question — make students say it in one sentence.",
        "Mirrors the style of Pokhara University conceptual questions.",
        "A quick pit stop after Act 2 of the BugNet story.",
        "Which answer surprised you?",
        "Often Q2 (BPTT = chain rule along time) or Q4 (the additive cell state resists vanishing gradients).",
        "GRU is obsolete because LSTM is better. No — GRU is widely used; fewer parameters, similar performance on many tasks.",
        "Section 7.2 complete — now the advanced topics that power the Final Assignment.",
    ), demo="quiz")

    add_break(1,
        can_now=["derive the RNN recurrence and explain BPTT", "describe vanishing/exploding gradients and why gates fix them", "compare LSTM (3 gates, 2 states) with GRU (2 gates, 1 state)", "choose a sequence mapping for a forecasting task"],
        question="How do we avoid training every architecture from scratch — and how do networks <em>generate</em> data?",
        coming=["§7.3.1 Transfer learning & pretrained models (the Final Assignment recipe)", "§7.3.2 Generative Adversarial Networks", "§7.3.3 Reinforcement learning + neural networks"],
        link="Transfer learning reuses the weights you already paid for; GANs and RL+NN create new behaviour from a trained network — the same machinery, aimed outward.",
        check=("Which Chapter 6 concept is the backbone of transfer learning?", "Fine-tuning starts from pretrained weights and uses the same forward/backward pass — only the learning rate and the frozen layers change."))
    add("§7.3.1 Transfer learning & pretrained models • the Final Assignment recipe", TRANSFER, note(
        "Explain the three strategies: feature extraction (freeze backbone, train head), fine-tuning (unfreeze top layers, small learning rate), and from-scratch training (only with huge data). Connect directly to the Final Assignment: NepaliGPT fine-tunes Qwen2.5-0.5B with LoRA — a low-rank adaptor that freezes the base weights. Explain negative transfer: when the source and target domains differ too much, transfer hurts.",
        "This is the capstone bridge: everything in Chapters 2–7 converges on the Final Assignment.",
        "Transfer learning is borrowing a brain — you only grow the new specialist neurons.",
        "Why is LoRA cheap compared to full fine-tuning?",
        "It trains small low-rank matrices (millions of params) while the base model (hundreds of millions) stays frozen.",
        "Pretrained models always beat training from scratch. No — with enough target-domain data, from-scratch can match or beat transfer; and mismatched domains cause negative transfer.",
        "GANs next: two networks playing a minimax game, §7.3.2.",
    ))

    add("Experiment 5 • Transfer learning lab", sim("k7-transfer-lab",
        "Drag the labelled-dataset slider from 10 to 5,000 and watch from-scratch training lose to transfer learning at small N — then catch up at large N."), note(
        "At N = 10 transfer learning is already near 50% accuracy while from-scratch is near 1%. At N = 5,000 they converge. Ask students to predict the crossover point before dragging. This is the empirical justification for the Final Assignment's LoRA fine-tuning of Qwen2.5-0.5B.",
        "The τ (tau) constants in the teaching model are the 'how many samples per class' intuition.",
        "Transfer learning is a head start on a marathon; from-scratch training builds the whole road.",
        "At what dataset size does transfer learning stop being necessary?",
        "Roughly when N per class exceeds the pretrained feature richness — often a few thousand samples for simple tasks.",
        "Transfer learning works for any target domain equally. No — domain similarity matters; a model pretrained on photos transfers poorly to genomic sequences.",
        "Now the generative side: GANs, §7.3.2.",
    ), demo="k7-transfer-lab")
    add("§7.3.2 Generative adversarial networks • forger vs detective", GANS, note(
        "GANs: generator vs discriminator minimax game — G tries to fool, D tries to catch; equilibrium = indistinguishable samples. Mention mode collapse as the classic failure. RL+NN: the neural policy from Chapter 2's learning agent, now with deep function approximation — DQN, policy gradients, and RLHF (reinforcement learning from human feedback) as the modern chatbot-training loop. Connect to §6.2.3 (RL paradigms) and the Chapter 2 agent-environment loop.",
        "RLHF is how chatbots like the one students use daily are tuned — the same loop as the Chapter 2 learning agent, with a neural reward model.",
        "A GAN is a forgery-vs-detective game; RL+NN is a pet trained with treats where the treat-giver is a network.",
        "What is mode collapse in GAN training?",
        "The generator finds one output that fools the discriminator and produces only that — diversity collapses.",
        "GANs and RL are the same algorithm. No — GANs are adversarial (minimax); RL maximises expected reward through an environment.",
        "Wrap-up: one-page cheat sheet and the mixed Chapter 7 assessment.",
    ))

    add("Experiment 6 • CNN pipeline walkthrough", sim("k7-cnn-pipeline",
        "Step an 8×8 digit image through conv → ReLU → pool → flatten → FC → softmax, one stage at a time. Watch shapes shrink and probabilities appear."), note(
        "Click Next stage six times. At each step ask: what happened to the shape? 8×8 → 6×6 (conv) → 6×6 (ReLU) → 3×3 (pool) → 9 (flatten) → class probabilities. This is the entire CNN in miniature — the same pipeline that reads the cracked-screen photo in the story.",
        "The flatten stage is the bridge between feature extraction and classification — the most misunderstood stage in exams.",
        "Each stage is a funnel: spatial detail in, class probability out.",
        "Why does ReLU come after every conv layer?",
        "Without it, stacking linear convolutions collapses into one linear map — the network loses its depth.",
        "The FC layer is optional. No — without a classifier head the CNN produces features, not class probabilities.",
        "Now the one-page cheat sheet and the final assessment.",
    ), demo="k7-cnn-pipeline")

    # Expansion block: worked examples, drills, board exercises, myths, tables,
    # glossary, lab prep, exam practice, history, applications, mistakes,
    # interview drills and project briefs (chapter7_expansion.py).
    s.extend(build_chapter7_expansion())
    s.extend(refined_slides())
    add("Checkpoint 7.3 • Transfer, GANs and RL", quiz("Four quick questions on §7.3.1–7.3.3. Predict before clicking!", CHECK_73), note(
        "Run the four questions as a class vote, then reveal.",
        "These are the 5-mark short questions of §7.3.",
        "One question per idea: transfer strategy, LoRA, the GAN game, RLHF.",
        "Which question split the class?",
        "Usually the LoRA one — return to Worked example 7.9.",
        "Transfer learning means downloading a model. It means adapting one to a new task.",
        "Let us close the sections and wrap up the chapter.",
    ), demo="quiz")
    add_break(2,
        can_now=["differentiate transfer learning from pretrained models and choose a strategy", "explain the GAN game and its risks", "describe how DQN puts a neural network inside the Chapter 2 agent loop"],
        question="Can you answer every Chapter 7 exam question — and how does it all lead to the Final Assignment?",
        coming=["Summary and formula sheets", "Glossary, myths and common mistakes", "Exam practice and lab preparation", "Chapter 7 assessment and course wrap-up"],
        link="The sections are complete; the study kit turns them into exam answers.",
        check=("Which three ideas make up Chapter 7?", "Convolution for grids, gated recurrence for sequences, and reuse/generation with pretrained, adversarial and reinforcement-learning networks."),
        next_title="Chapter wrap-up")

    add("Chapter summary • One-page cheat sheet (7.1–7.3)", SUMMARY, note(
        "Pause two minutes for students to read/screenshot the summary cards. Celebrate the story beat: BugNet has grown up — it sees grids, remembers sequences, and borrows pretrained brains. The whole CMP 342 arc is now complete.",
        "Handy revision snapshot the night before the Pokhara University exam.",
        "Eight lecture hours condensed into three memorable architecture families.",
        "In 10 seconds, name one thing you could NOT do before today's chapter.",
        "Compute a conv output shape, state the LSTM vs GRU gate count, or explain why transfer learning wins at small N.",
        "Neural networks replace every classic AI technique. No — they complement rules (DocByte), search (Chapter 3) and agents (Chapter 2).",
        "Let's close with the eight-question mixed Chapter 7 assessment.",
    ))

    add("Chapter 7 assessment • Mixed checkpoint", quiz("Eight questions across all three syllabus sections (7.1–7.3). Aim for 6+ / 8!", FINAL_CH7), note(
        "Give students 8–10 minutes alone or in pairs, then review the two trickiest on the board.",
        "Mirrors the style of Pokhara University short & conceptual exam questions.",
        "Final practice run before the labs and the exam.",
        "Which question needed the most thought?",
        "Often Q2 (conv shape formula), Q4 (LSTM vs GRU) or Q6 (transfer learning failure modes).",
        "Memorising definitions is enough. Be ready to compute a conv output shape and state the gate counts by hand!",
        "Finally, exam-style review questions and the course-long wrap-up.",
    ), demo="quiz")

    add("Review questions and course wrap-up", REVIEW, note(
        "Point students to the Chapter 7 Question Bank for full exam practice, and to the Final Assignment: NepaliGPT — where every concept of this chapter (transfer learning, LoRA, evaluation metrics from Chapter 6) becomes a graded deliverable.",
        "Connects directly to `question_bank.html` and the Final Assignment brief.",
        "The story ends where it began — with a problem. But now NCIT has the full toolkit: agents perceive, search plans, logic represents, rules explain, networks learn, and deep architectures specialise.",
        "Which of these eight exam questions would you practice writing first tonight?",
        "Q1 (CNN for the cracked screen) and Q2 (conv shape formula) are the highest-yield classics.",
        "Chapter 7 is the end of the technical chapters — the Final Assignment is where you become the engineer.",
        "Congratulations — you have completed CMP 342. Go build something!",
    ))

    return organise(improve_readings(s), CH7_ORDER)

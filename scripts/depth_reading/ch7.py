"""Depth reading for Chapter 7: Deep Learning (CNNs, RNNs/LSTMs, transfer learning)."""

READING = {
"Deep Learning": """
Chapter 7 is the last technical chapter of CMP 342 — **deep learning**: neural networks with architectures matched to the *shape* of the data.

## Why architecture matters
- Chapter 6 built the general machine: neurons, gradients, optimisers, evaluation.
- Chapter 7 builds three specialised shapes: **CNNs** for grids (images), **RNNs/LSTMs** for sequences (time, text), and **transfer learning** — the recipe for the Final Assignment.
- The same machinery runs underneath: weighted sums, activations, cross-entropy, gradient descent.

?? Name one NCIT data stream that is a grid, and one that is a sequence. || Grid: photos of whiteboards, screenshots, QR codes. Sequence: server load over time, ticket arrival logs, chat transcripts.
""",

"Opening story • The cracked-screen photo": """
The story beat that forces the whole chapter: DocByte answered every rule-shaped ticket and BugNet learned every flat-feature pattern — but the photo of a cracked screen with a hairline fracture defeats both. Pixels are a **grid**, not a vector: 786,432 numbers where 28×28 spatial neighbours matter.

## The escalation
1. Rules (DocByte) fail on perception.
2. Flat features (BugNet) fail on grids.
3. Shape-matched architectures (CNN) succeed — and the same logic extends to sequences (RNN) and pretrained transfer (§7.3).

?? Which NCIT problem is 'shape-shaped' but currently solved with flat features? || Screenshot classification, whiteboard photo OCR, seat-occupancy from camera grids.
""",

"Chapter route • Eight lecture hours (7.1–7.3)": """
The official Pokhara University syllabus for Chapter 7 (8 lecture hours), mapped to the story:

- **Hours 1–3:** 7.1 CNNs — components, convolution/pooling/FC shape maths, computer-vision applications.
- **Hours 4–6:** 7.2 RNNs — basics & BPTT, LSTM, GRU, time-series prediction.
- **Hours 7–8:** 7.3 Advanced topics — transfer learning & pretrained models (Final Assignment), GANs, RL+NN.

?? Which hour block do you expect in the Pokhara University exam? || Usually the conv output-shape formula and the LSTM vs GRU gate comparison — both have live experiments here.
""",

"§7.1.1 CNN components • The anatomy of seeing": """
A convolutional neural network is a funnel of specialised layers, each exploiting the grid shape of the data:

## Components
- **Convolution layer:** learned kernels (filters) slide across the input, producing feature maps. Weight sharing = one kernel reused at every position.
- **Pooling layer:** fixed reduction (max/average) downsamples feature maps — zero trainable parameters.
- **Padding & stride:** control the output shape — same-padding keeps size, stride 2 halves it.
- **FC head:** flattens the final feature map and classifies.

?? Why does a 3×3 kernel have only 9 weights but an FC connection on a 1000×1000 image has millions? || Weight sharing — the kernel is applied at every position, so 9 weights serve ~10⁶ positions.
""",

"Experiment 1 • Convolution filter lab": """
Paint an 8×8 grid and slide five 3×3 kernels across it. Each output cell = Σ input × kernel over the 3×3 window.

## What to observe
- **Edge detect** lights up exactly at the vertical strokes of the digit.
- **Box blur** smears the '5' — information is averaged away.
- **Sharpen / emboss / Sobel** exaggerate or re-light edges.
- A CNN learns hundreds of such kernels from data instead of hand-coding five.

?? What happens to the output size when stride becomes 2? || It halves per side: ⌊(H − k)/s⌋ + 1 shrinks as s grows.
""",

"Checkpoint 7.1 • CNN basics": """
Four quick questions on §7.1.1–7.1.2. Predict before revealing.

?? Compute by hand: input 28×28, conv 3×3, stride 1, no padding — output shape? || 26×26 — ⌊(28 − 3)/1⌋ + 1 = 26 per side.
""",

"§7.1.2 Convolution, pooling & FC • The shape maths": """
The shape formula every exam asks:

## The formula
- **Conv output:** O = ⌊(I + 2P − K)/S⌋ + 1 per side, where I = input, P = padding, K = kernel, S = stride.
- **Pooling:** 2×2 max pool quarters the map; zero parameters.
- **FC head:** the parameter explosion point — a 7×7×64 map feeding a 1024-unit layer is 3.2M weights in one layer alone. Modern CNNs end with global average pooling to kill this explosion.

?? Compute: input 32×32×3, conv 5×5, stride 1, padding 2 — output shape with 16 filters? || 32×32×16 — same-padding keeps the spatial size; 16 filters give 16 channels.
""",

"Experiment 2 • Pooling lab": """
Compare max pool, average pool and stride-1 pooling on the same 4×5 feature map.

## What to observe
- **Max pooling** keeps the '6' spike — the strongest evidence survives.
- **Average pooling** smears it into 1.5 — a crack detector weakens.
- **Stride 1** keeps more spatial detail at compute cost.

?? Why does average pooling blur away sharp spikes? || It divides the window's energy across 4 cells — the spike's magnitude is diluted.
""",

"§7.1.3 CNNs in computer vision • From pixels to decisions": """
From maths to machines: the same conv stack reads photos, X-rays, satellite imagery and spectrograms — the shape is the same, the weights differ.

## Applications & hierarchy
- Early layers learn edges → middle layers textures → deep layers parts → objects ('crack', 'face', 'tyre').
- Face unlock, medical imaging, autonomous driving, OCR of whiteboard photos.
- Modern successors (ResNet skip connections, Vision Transformers) are extension reading only.

?? Why can one CNN architecture family serve photos, X-rays and spectrograms? || All are grid-shaped data — convolution exploits locality regardless of what the grid contains.
""",
"§7.2.1 RNN basics • Memory along the time axis": """
The recurrent neural network reads a sequence by carrying a hidden state forward:

## The recurrence
- hₜ = φ(W_hh·hₜ₋₁ + W_xh·xₜ) — one neuron from Chapter 6 with an extra input: its own previous state.
- **Unrolling** over T steps with shared weights = a depth-T network → training is **backpropagation through time (BPTT)**.
- **Vanishing/exploding gradients:** W_hh raised to the T-th power — spectral radius < 1 kills long-range memory, > 1 explodes.

?? What happens to h₁₀₀₀₀₀₀ if the spectral radius of W_hh is 0.5? || The contribution of early inputs decays as 0.5^T → memory of the distant past vanishes exponentially.
""",

"Experiment 3 • RNN unroll": """
Step through 12 NCIT server-load readings; watch the hidden state hₜ and the running forecast ŷₜ = hₜ.

## What to observe
- w_h = 0.8: the state carries the load spike forward — forecast tracks the trend.
- w_h = −0.3: the state oscillates — forecast wobbles.
- w_h ≈ 0: memoryless — the 'RNN' forgets everything each step.

?? What does w_h = 0 reduce the RNN to? || A memoryless per-step classifier: hₜ = φ(xₜ), no recurrence at all.
""",

"§7.2.2–7.2.3 LSTM & GRU • Gated memory": """
Gates fix the vanishing-memory problem of plain RNNs:

## The LSTM cell (3 gates, 2 states)
- **Forget gate** fₜ = σ(W_f·[hₜ₋₁, xₜ] + b_f): what to drop from the cell state.
- **Input gate** iₜ: what new information to write.
- **Cell state** cₜ = fₜ⊙cₜ₋₁ + iₜ⊙x̃ₜ: the conveyor belt — *additive* update, so gradients flow without repeated multiplication.
- **Output gate** oₜ: what to expose as hₜ.

## GRU (2 gates, 1 state)
- Merges cell and hidden states; update + reset gates; fewer parameters, similar performance on many tasks.

?? Why does the LSTM's additive cell update resist vanishing gradients? || cₜ = fₜ⊙cₜ₋₁ + iₜ⊙x̃ₜ adds information instead of multiplying the whole state by a matrix — the gradient path stays near 1 when fₜ ≈ 1.
""",

"Experiment 4 • LSTM gates": """
Run the 8-step event sequence and watch the cell state cₜ grow or decay as you slide the forget-gate bias b_f.

## What to observe
- b_f = +1: fₜ ≈ 0.78 — the cell accumulates and remembers the whole sequence.
- b_f = −1: the cell wipes fast — only recent inputs matter.
- The gate bias literally controls the memory horizon.

?? What does b_f = +2 do to the cell state over 8 steps? || fₜ = σ(2+x) ≥ 0.88 — the state grows quickly and holds long-range information.
""",

"Checkpoint 7.2 • RNNs and sequences": """
Four quick questions on §7.2.1–7.2.4. Predict before revealing.

?? State the LSTM vs GRU gate difference in one sentence. || LSTM has 3 gates (forget, input, output) and 2 states (cell + hidden); GRU has 2 gates (update, reset) and 1 state.
""",
"§7.3.1 Transfer learning • The Final Assignment recipe": """
Transfer learning reuses weights you already paid for — the capstone bridge to the Final Assignment:

## Three strategies
- **Feature extraction:** freeze the pretrained backbone, train only a new head — cheapest, works with hundreds of samples.
- **Fine-tuning:** unfreeze the top layers with a small learning rate — adapts features to the target domain.
- **From scratch:** only with huge data; otherwise transfer wins.
- **LoRA (the Final Assignment):** low-rank adaptor matrices around frozen Qwen2.5 weights — millions of trainable params instead of hundreds of millions.
- **Negative transfer:** when source and target domains differ too much, transfer hurts.

?? Why is LoRA cheap compared to full fine-tuning? || It trains small low-rank matrices (millions of params) while the base model (hundreds of millions) stays frozen.
""",

"Experiment 5 • Transfer learning lab": """
Drag the labelled-dataset slider from 10 to 5,000 and watch from-scratch training lose to transfer learning at small N — then catch up at large N.

## What to observe
- N = 10: transfer is near 50% accuracy, from-scratch near 1%.
- N = 5,000: they converge — with enough data, scratch can match transfer.
- Predict the crossover point before dragging.

?? At what dataset size does transfer learning stop being necessary? || Roughly when N per class exceeds the pretrained feature richness — often a few thousand samples for simple tasks.
""",

"§7.3.2–7.3.3 GANs & RL+NN • Generating and improving": """
Two advanced topics that complete the course arc:

## GANs (§7.3.2)
- Generator vs discriminator: a **minimax game** — G tries to fool, D tries to catch.
- Equilibrium = indistinguishable samples; classic failure = **mode collapse**.

## RL + Neural networks (§7.3.3)
- The Chapter 2 learning agent, now with a deep function approximator as policy.
- DQN, policy gradients, and **RLHF** — reinforcement learning from human feedback, the loop that tunes modern chatbots (connects to §6.2.3).

?? What is mode collapse in GAN training? || The generator finds one output that fools the discriminator and produces only that — diversity collapses.
""",

"Experiment 6 • CNN pipeline walkthrough": """
Step an 8×8 digit image through the entire CNN pipeline, one stage at a time.

## The six stages
1. Input 8×8 → 2. Conv 3×3 (6×6) → 3. ReLU → 4. Max pool 2×2 (3×3) → 5. Flatten (9 values) → 6. FC → softmax (class probabilities).

?? Why does ReLU come after every conv layer? || Without it, stacking linear convolutions collapses into one linear map — the network loses its depth.
""",

"Chapter summary • One-page cheat sheet (7.1–7.3)": """
The one-page revision snapshot — three architecture families:

## Cheat-sheet highlights
1. **7.1 CNN:** weight sharing, O = ⌊(I + 2P − K)/S⌋ + 1, pooling has zero parameters, FC head explodes parameters.
2. **7.2 RNN:** recurrence hₜ, BPTT, vanishing gradients, LSTM 3 gates/2 states vs GRU 2 gates/1 state, sequence mappings.
3. **7.3 Advanced:** transfer learning (feature extraction → fine-tuning → LoRA), GAN minimax, RL+NN/RLHF.

?? In 10 seconds, name one thing you could not do before today's chapter. || Personal reflection — e.g. "compute a conv output shape" or "state the LSTM vs GRU gate counts".
""",

"Chapter 7 assessment • Mixed checkpoint": """
Eight mixed questions across all three syllabus sections (7.1–7.3). Aim for 6+ / 8.

?? Which two calculations should you be able to do by hand for the exam? || The conv output shape ⌊(I + 2P − K)/S⌋ + 1 and the LSTM vs GRU parameter/gate comparison.
""",

"Review questions and course wrap-up": """
These eight prompts mirror Pokhara University Chapter 7 long and short exam questions — and close the whole CMP 342 arc:

## The course-long chain
- Chapter 2: agents perceive and act.
- Chapter 3: search plans.
- Chapter 4: knowledge is represented.
- Chapter 5: rules explain (DocByte).
- Chapter 6: networks learn from data (BugNet).
- Chapter 7: deep architectures specialise — grids, sequences, transfer.
- **Final Assignment:** NepaliGPT — fine-tune Qwen2.5 with LoRA, evaluate with Chapter 6 metrics. The capstone where every concept converges.

?? Which chapter's concept is the backbone of the Final Assignment's transfer learning? || Chapter 6 — fine-tuning uses the same forward/backward pass, learning rate schedule and evaluation metrics (precision/recall/F1, cross-validation).
""",
}
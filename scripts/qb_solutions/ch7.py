"""Chapter 7 · Deep Learning — full solutions to the long questions."""

import math

from figures import diagram, matrices, plot
from past_papers_data import QUESTIONS

PP = {q["id"]: q["answer"] for q in QUESTIONS}

# ---------------------------------------------------------------- figures
CNN_PIPELINE = diagram(
    {
        "in": (60, 70, "Input image\n32×32×3", {"kind": "env", "w": 100}),
        "c1": (185, 70, "Conv + ReLU\n32 filters 3×3", {"kind": "mem", "w": 120}),
        "p1": (310, 70, "Max-pool\n2×2", {"kind": "goal", "w": 90}),
        "c2": (430, 70, "Conv + ReLU\n64 filters 3×3", {"kind": "mem", "w": 120}),
        "p2": (555, 70, "Max-pool\n2×2", {"kind": "goal", "w": 90}),
        "fl": (555, 170, "Flatten", {"kind": "plain", "shape": "box", "w": 90}),
        "fc": (420, 170, "Fully connected\n+ ReLU / dropout", {"kind": "agent", "w": 150}),
        "sm": (260, 170, "Softmax\nclass probabilities", {"kind": "out", "w": 150}),
        "lab1": (250, 225, "feature extraction (local, shared weights) → classification", {"shape": "text", "size": 11.5, "color": "#5e6f80"}),
    },
    [("in", "c1"), ("c1", "p1"), ("p1", "c2"), ("c2", "p2"), ("p2", "fl"), ("fl", "fc"), ("fc", "sm")],
    640, 245, "A typical CNN: convolution and pooling blocks learn features (edges → textures → parts), the dense "
              "layers classify.",
)

RNN_UNROLLED = diagram(
    {
        "x1": (110, 190, "xₜ₋₁", {"shape": "circle", "w": 46, "kind": "env"}), "x2": (290, 190, "xₜ", {"shape": "circle", "w": 46, "kind": "env"}),
        "x3": (470, 190, "xₜ₊₁", {"shape": "circle", "w": 46, "kind": "env"}),
        "h1": (110, 105, "hₜ₋₁", {"kind": "mem", "w": 80}), "h2": (290, 105, "hₜ", {"kind": "mem", "w": 80}),
        "h3": (470, 105, "hₜ₊₁", {"kind": "mem", "w": 80}),
        "y1": (110, 25, "yₜ₋₁", {"shape": "circle", "w": 46, "kind": "agent"}), "y2": (290, 25, "yₜ", {"shape": "circle", "w": 46, "kind": "agent"}),
        "y3": (470, 25, "yₜ₊₁", {"shape": "circle", "w": 46, "kind": "agent"}),
        "h0": (0, 105, "", {"shape": "text", "w": 10}), "h4": (580, 105, "…", {"shape": "text"}),
    },
    [("x1", "h1", "W_xh"), ("x2", "h2", "W_xh"), ("x3", "h3", "W_xh"), ("h1", "h2", "W_hh"), ("h2", "h3", "W_hh"),
     ("h3", "h4"), ("h0", "h1"), ("h1", "y1", "W_hy"), ("h2", "y2", "W_hy"), ("h3", "y3", "W_hy")],
    600, 215, "An RNN unrolled in time: the same weights at every step; hₜ = tanh(W_hh·hₜ₋₁ + W_xh·xₜ + b).",
)

LSTM_CELL = diagram(
    {
        "cin": (60, 40, "cₜ₋₁", {"kind": "goal", "w": 70}), "cout": (660, 40, "cₜ", {"kind": "goal", "w": 70}),
        "mul1": (200, 40, "×", {"shape": "circle", "w": 36, "kind": "mem"}), "add": (380, 40, "+", {"shape": "circle", "w": 36, "kind": "mem"}),
        "f": (200, 140, "forget gate fₜ\nσ", {"kind": "out", "w": 110}),
        "i": (320, 140, "input gate iₜ\nσ", {"kind": "out", "w": 110}),
        "g": (440, 140, "candidate c̃ₜ\ntanh", {"kind": "mem", "w": 110}),
        "o": (560, 140, "output gate oₜ\nσ", {"kind": "out", "w": 110}),
        "mul2": (380, 95, "×", {"shape": "circle", "w": 32, "kind": "mem"}),
        "hx": (320, 230, "[hₜ₋₁, xₜ]", {"kind": "env", "w": 110}),
        "hout": (640, 230, "hₜ = oₜ × tanh(cₜ)", {"kind": "agent", "w": 160}),
    },
    [("cin", "mul1"), ("mul1", "add"), ("add", "cout"), ("f", "mul1"), ("i", "mul2"), ("g", "mul2"), ("mul2", "add"),
     ("hx", "f"), ("hx", "i"), ("hx", "g"), ("hx", "o"), ("o", "hout"), ("cout", "hout", "tanh", {"dashed": True, "lx": 22})],
    730, 255, "LSTM cell: the cell state cₜ runs along the top and is changed only by element-wise gating — the "
              "'gradient highway' that defeats vanishing gradients.",
)

TRANSFER = diagram(
    {
        "img": (70, 70, "New images\n(small dataset)", {"kind": "env", "w": 130}),
        "bb": (300, 70, "Pretrained backbone\n(ResNet-50 on ImageNet)\nconv layers", {"kind": "mem", "w": 210, "h": 74}),
        "head": (560, 70, "New head\nFC → softmax\n(your classes)", {"kind": "agent", "w": 150, "h": 74}),
        "fe": (300, 165, "Feature extraction:\nbackbone FROZEN,\ntrain only the head", {"shape": "text", "size": 12, "color": "#3a5fb0"}),
        "ft": (560, 165, "Fine-tuning:\nunfreeze top blocks,\nsmall learning rate", {"shape": "text", "size": 12, "color": "#c0612b"}),
    },
    [("img", "bb"), ("bb", "head", "features")],
    660, 210, "Transfer learning reuses a pretrained model's features for a new task.",
)

WINDOWS = matrices(
    [("Window 1 → target", [[52, 55, 61, 58, "→", 64]]), ("Window 2 → target", [[55, 61, 58, 64, "→", 70]]),
     ("Window 3 → target", [[61, 58, 64, 70, "→", 67]])],
    "Sliding windows (k = 4) over server load: each window of past values is one input sequence, the next value "
    "is its label.", cell=30,
)

SPLIT_TIMELINE = diagram(
    {"tr": (160, 40, "Train  (Jan–Aug)", {"kind": "mem", "w": 300, "shape": "box"}),
     "va": (400, 40, "Validation (Sep–Oct)", {"kind": "goal", "w": 165, "shape": "box"}),
     "te": (565, 40, "Test (Nov–Dec)", {"kind": "out", "w": 150, "shape": "box"}),
     "t": (360, 95, "time →   (never shuffle across the boundaries; fit the scaler on the train part only)",
           {"shape": "text", "size": 12, "color": "#5e6f80"})},
    [], 640, 115, "Chronological split for time-series forecasting.",
)

_warm, _total = 5, 50
SCHEDULE = plot(
    560, 250, x=(0, 50), y=(0, 1.05), xlabel="Epoch", ylabel="Learning rate (× peak)",
    series=[("warm-up + cosine decay", [(e, e / _warm if e < _warm else 0.5 * (1 + math.cos(math.pi * (e - _warm) / (_total - _warm))))
                                        for e in range(0, 51)])],
    xticks=[0, 5, 10, 20, 30, 40, 50], yticks=[0, 0.5, 1],
    legend=False, caption="Linear warm-up for 5 epochs, then cosine decay to zero.",
)

TRANSFORMER = diagram(
    {
        "tok": (300, 330, "Token embeddings + positional encoding", {"kind": "env", "w": 320}),
        "mha": (300, 250, "Multi-head\nself-attention", {"kind": "mem", "w": 140}),
        "an1": (300, 170, "Add & LayerNorm", {"kind": "goal", "w": 140}),
        "ffn": (300, 100, "Feed-forward\n(per token)", {"kind": "mem", "w": 140}),
        "an2": (300, 30, "Add & LayerNorm", {"kind": "goal", "w": 140}),
        "out": (520, 30, "× N layers →\nnext-token / class", {"kind": "agent", "w": 160}),
        "att": (95, 250, "Attention(Q,K,V) =\nsoftmax(QKᵀ/√d)·V", {"kind": "goal", "w": 180}),
    },
    [("tok", "mha"), ("mha", "an1"), ("an1", "ffn"), ("ffn", "an2"), ("an2", "out"),
     ("tok", "an1", "residual", {"dashed": True, "bend": 210}), ("an1", "an2", "residual", {"dashed": True, "bend": 210}),
     ("att", "mha", "", {"dashed": True, "none": True})],
    660, 360, "One Transformer block (encoder style). Every token attends to every other token in parallel.",
)

GAN = diagram(
    {
        "z": (60, 90, "noise z", {"kind": "env", "w": 90}),
        "g": (210, 90, "Generator G", {"kind": "mem", "w": 130}),
        "fake": (370, 90, "fake sample", {"kind": "goal", "w": 110}),
        "real": (370, 170, "real data", {"kind": "env", "w": 110}),
        "d": (540, 130, "Discriminator D\nreal or fake?", {"kind": "out", "w": 150}),
    },
    [("z", "g"), ("g", "fake"), ("fake", "d"), ("real", "d"), ("d", "g", "gradient: fool D better", {"dashed": True, "bend": 75})],
    640, 215, "GAN: the generator and discriminator play a minimax game.",
)


# ---------------------------------------------------------------- computed answers
def _shapes():
    rows, total = [], 0
    h = w = 64; c = 3
    def conv(h, w, c, k, f, s, p):
        nh = (h - k + 2 * p) // s + 1
        return nh, nh, f, (k * k * c + 1) * f
    h1, w1, c1, p1 = conv(h, w, c, 3, 16, 1, 1); rows.append(("1. Conv2D 16 × 3×3, s 1, p 1", f"({h} − 3 + 2)/1 + 1 = {h1}", f"{h1}×{w1}×{c1}", f"(3·3·3 + 1) × 16 = {p1:,}")); total += p1
    h2 = h1 // 2; rows.append(("2. MaxPool 2×2, s 2", f"{h1}/2 = {h2}", f"{h2}×{h2}×{c1}", "0"))
    h3, w3, c3, p3 = conv(h2, h2, c1, 5, 32, 1, 0); rows.append(("3. Conv2D 32 × 5×5, s 1, p 0", f"({h2} − 5 + 0)/1 + 1 = {h3}", f"{h3}×{w3}×{c3}", f"(5·5·16 + 1) × 32 = {p3:,}")); total += p3
    h4 = h3 // 2; rows.append(("4. MaxPool 2×2, s 2", f"{h3}/2 = {h4}", f"{h4}×{h4}×{c3}", "0"))
    flat = h4 * h4 * c3; rows.append(("Flatten", f"{h4}·{h4}·{c3}", f"{flat:,}", "0"))
    p5 = (flat + 1) * 10; rows.append(("5. Dense 10", "—", "10", f"({flat:,} + 1) × 10 = {p5:,}")); total += p5
    table = "| Layer | Spatial size | Output shape | Trainable parameters |\n|---|---|---|---|\n" + \
            "\n".join(f"| {a} | {b} | {c} | {d} |" for a, b, c, d in rows)
    return table, total, flat, p5, p1, p3


SHAPE_TABLE, TOTAL_PARAMS, FLAT, P_FC, P_C1, P_C2 = _shapes()

IMG = [[6, 2, 4, 1], [3, 1, 0, 5], [2, 7, 3, 2], [4, 1, 6, 0]]
KER = [[1, 0], [0, -1]]
FMAP = [[sum(IMG[r + i][c + j] * KER[i][j] for i in range(2) for j in range(2)) for c in range(3)] for r in range(3)]
RELU = [[max(0, v) for v in row] for row in FMAP]
POOL = [[max(RELU[r + i][c + j] for i in range(2) for j in range(2)) for c in range(2)] for r in range(2)]
CONV_FIG = matrices(
    [("Input 4×4", IMG, {"hi": {(0, 0), (0, 1), (1, 0), (1, 1)}}), "∗", ("Kernel 2×2", KER), "=",
     ("Feature map 3×3", FMAP, {"hi": {(0, 0)}}), "→", ("ReLU", RELU), "→", ("Max-pool 2×2, s 1", POOL)],
    "Convolution (stride 1, no padding) → ReLU → 2×2 max pooling. Highlighted: the window that produces the first "
    "feature-map cell.", cell=30,
)


def _conv_rows() -> str:
    out = ["| Cell | Window (rows, cols) | Computation x₁₁·1 + x₁₂·0 + x₂₁·0 + x₂₂·(−1) | Value |", "|---|---|---|---|"]
    for r in range(3):
        for c in range(3):
            a, d = IMG[r][c], IMG[r + 1][c + 1]
            out.append(f"| ({r + 1},{c + 1}) | rows {r + 1}–{r + 2}, cols {c + 1}–{c + 2} | {a}·1 + {IMG[r][c + 1]}·0 + "
                       f"{IMG[r + 1][c]}·0 + {d}·(−1) | **{FMAP[r][c]}** |")
    return "\n".join(out)


def _grid(m) -> str:
    return "\n".join("| " + " | ".join(str(v) for v in row) + " |" for row in m)


LONG = {
    0: CNN_PIPELINE + "\n\n" + PP["c7-cnn"],
    1: RNN_UNROLLED + "\n\n" + LSTM_CELL + "\n\n" + PP["c7-rnn-lstm-gru"],
    2: f"""### Formula
For a convolution or pooling layer: **output size = ⌊(W − K + 2P) / S⌋ + 1**, where W = input size, K = kernel size, P = padding, S = stride.
Parameters of a Conv2D layer = **(K × K × C_in + 1) × F** (the +1 is each filter's bias, F = number of filters). Pooling and flatten layers have **no** parameters. A dense layer has (inputs + 1) × outputs.

### Layer-by-layer
{SHAPE_TABLE}

### Total
**Trainable parameters = {P_C1:,} + {P_C2:,} + {P_FC:,} = {TOTAL_PARAMS:,}**

### Observations
- Padding 1 with a 3×3 kernel ("same" padding) keeps 64×64; a 5×5 kernel without padding shrinks 32 → 28.
- Each pooling layer halves the width and height and keeps the number of channels.
- **{P_FC / TOTAL_PARAMS:.0%} of all parameters are in the final dense layer** ({FLAT:,} inputs × 10). Convolutions are cheap because their weights are shared across positions; this is why modern CNNs replace flatten + dense with global average pooling (which would cut that layer to (32 + 1) × 10 = 330 parameters).
- With softmax on the 10 outputs, the network gives a probability for each class.
""",
    3: """### 1. Overview
| Criterion | Feedforward (MLP) | Convolutional (CNN) | Recurrent (RNN / LSTM / GRU) |
|---|---|---|---|
| Input structure | Fixed-size vector (tabular features) | Grid with spatial structure (image, spectrogram) | Sequence of variable length (text, audio, time series) |
| Connectivity | Every neuron to every neuron of the next layer | Local receptive fields (k×k filters) | Recurrent loop: hₜ depends on hₜ₋₁ and xₜ |
| Parameter sharing | None | Same filter across all positions (space) | Same weights across all time steps (time) |
| Memory / state | None | None (only receptive field) | Hidden state carries information through time |
| Inductive bias | None in particular | Locality and translation invariance | Order and temporal dependence |
| Parallelism | High | High (all positions at once) | Low — steps are sequential |
| Strengths | Simple, fast, good for tabular data | Few parameters, learns feature hierarchy, robust to shifts | Handles variable-length sequences and context |
| Weaknesses | Ignores structure; huge for images | Fixed input size; limited global context | Vanishing/exploding gradients (plain RNN), slow training, long-range limits |
| Training | Backpropagation | Backpropagation | Backpropagation through time (BPTT) |
| Applications | Credit scoring, bug prediction, house prices | Image classification, object detection, medical imaging, face recognition | Language modelling, speech recognition, translation, server-load forecasting |

### 2. Parameter count illustration (input 28×28 grey image)
- **MLP** with 128 hidden units: 784 × 128 + 128 = **100,480** parameters in the first layer alone.
- **CNN** with 32 filters of 3×3: (9 + 1) × 32 = **320** parameters — independent of image size.
- **RNN** with 128 hidden units, input size 28 (one image row per step): 128 × (128 + 28) + 128 = **20,096** parameters, reused for every step.

### 3. Choosing
Use an **MLP** for fixed feature vectors, a **CNN** when nearby inputs are related in space, and an **RNN/LSTM** (or a Transformer) when order in time matters. They are often combined: CNN + LSTM for video, CNN encoder + RNN decoder for image captioning.
""",
    4: TRANSFER + "\n\n" + PP["c7-transfer"],
    5: WINDOWS + "\n\n" + SPLIT_TIMELINE + """

### 1. Problem
Predict the next value of server load (e.g. CPU % or requests per minute) from the last k observations, to scale servers before a spike.

### 2. Sequence windowing
Turn the series y₁, y₂, …, y_T into supervised examples:
input **X = (y_{t−k}, …, y_{t−1})**, target **y_t** (or the next h values for multi-step forecasting).
```
def make_windows(series, k):
    X, y = [], []
    for t in range(k, len(series)):
        X.append(series[t - k:t]); y.append(series[t])
    return np.array(X)[..., None], np.array(y)      # shape (N, k, 1) for an LSTM
```
Choose k to cover the main seasonality (e.g. 24 hourly steps for a daily cycle); add calendar features (hour, weekday) if useful.

### 3. Chronological split — preventing leakage
- Split by time: **train = oldest**, validation = next, test = most recent. **Never shuffle before splitting**: with random splits, future values leak into training, and the model appears far better than it is.
- Make windows **after** splitting so no window crosses a boundary.
- **Fit the scaler on the training part only** (MinMax / standardisation), then apply it to validation and test.
- For model selection use walk-forward (rolling-origin) validation instead of k-fold.

### 4. Model
```
model = nn.LSTM(input_size=1, hidden_size=64, num_layers=2, batch_first=True, dropout=0.2)
head  = nn.Linear(64, 1)          # use the last hidden state
```

### 5. Loss and optimiser
- **Loss:** MSE (penalises large errors — good when spikes matter) or MAE / Huber (robust to outliers).
- **Optimiser:** Adam, lr ≈ 1e-3, mini-batches of 32–64; gradient clipping (norm 1.0) to avoid exploding gradients; early stopping on validation loss; learning-rate decay on plateau.

### 6. Metrics (on the untouched test period, in original units after inverse scaling)
- **MAE** = mean |y − ŷ| (easy to explain: "average error of 3.2% CPU").
- **RMSE** = √mean (y − ŷ)² (punishes big misses).
- **MAPE** = mean |y − ŷ|/|y| × 100% (scale-free; avoid when y ≈ 0).
- Compare with **baselines**: naive "next = last value" and seasonal naive "next = same hour yesterday". An LSTM is only useful if it beats them.

### 7. Deployment notes
Retrain regularly (load patterns drift), monitor the live error, and use prediction intervals or quantile loss to scale with a safety margin.
""",
    6: SCHEDULE + """

| Technique | Problem it solves | How it works | Typical setting |
|---|---|---|---|
| **Batch normalisation** | Activations shift in scale during training (internal covariate shift); sensitive to learning rate | Normalise each feature over the mini-batch: x̂ = (x − μ_B)/√(σ²_B + ε), then y = γx̂ + β (learned); uses running averages at test time | After conv/linear layers, before or after ReLU; allows higher learning rates; mild regularisation |
| **Weight initialisation (Xavier / He)** | Signals and gradients vanish or explode through many layers if weights are too small or too large | Choose the variance so activations keep their scale: Xavier/Glorot Var(w) = 2/(n_in + n_out) for tanh/sigmoid; He Var(w) = 2/n_in for ReLU | He for ReLU networks; PyTorch defaults are close |
| **Learning-rate scheduling (warm-up + cosine)** | A large rate at the start destabilises (Adam statistics not yet reliable); a constant rate cannot settle into a minimum | Warm-up: increase linearly from ~0 to the peak over the first steps; then decay: η_t = η_min + ½(η_max − η_min)(1 + cos(πt/T)) | Warm-up 1–10% of steps; essential for Transformers |
| **Mixed precision (FP16/BF16)** | Training is slow and memory-hungry in FP32 | Compute in 16-bit, keep an FP32 master copy of weights; loss scaling prevents FP16 gradients underflowing to zero | 2–3× faster on tensor-core GPUs, half the memory; `torch.autocast` + `GradScaler` |
| **Early stopping** | Overfitting when training too long | Monitor validation loss; stop after *patience* epochs without improvement; restore the best checkpoint | Patience 5–10 epochs |

### How they fit together in a PyTorch training loop
```
model = Net(); model.apply(init_he)                         # He initialisation, BatchNorm inside Net
opt = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=0.01)
sched = get_cosine_schedule_with_warmup(opt, warmup_steps, total_steps)
scaler = torch.cuda.amp.GradScaler()
best, patience = float("inf"), 0
for epoch in range(max_epochs):
    model.train()
    for x, y in train_loader:
        with torch.autocast("cuda", dtype=torch.float16):  # mixed precision
            loss = loss_fn(model(x), y)
        opt.zero_grad(); scaler.scale(loss).backward()
        scaler.unscale_(opt); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        scaler.step(opt); scaler.update(); sched.step()    # LR schedule per step
    val = evaluate(model, val_loader)                      # model.eval(): BatchNorm uses running stats
    if val < best: best, patience = val, 0; torch.save(model.state_dict(), "best.pt")
    else:
        patience += 1
        if patience == 10: break                           # early stopping
```
Together these make deep networks **train stably** (initialisation, BatchNorm, warm-up), **faster** (mixed precision, higher learning rates) and **generalise better** (decay, early stopping).
""",
    7: CONV_FIG + f"""

### Given
Input image (4×4) and kernel (2×2), stride 1, no padding:
| | | | |
|---|---|---|---|
{_grid(IMG)}

Kernel K = [[1, 0], [0, −1]] — a diagonal edge detector (top-left minus bottom-right).

Output size = (4 − 2)/1 + 1 = **3 → a 3×3 feature map**.

### Step 1 — convolution (every dot product)
{_conv_rows()}

Feature map:
| | | |
|---|---|---|
{_grid(FMAP)}

### Step 2 — ReLU (replace negatives by 0)
| | | |
|---|---|---|
{_grid(RELU)}

### Step 3 — 2×2 max pooling (stride 1) → 2×2 output
| Window | Values | Max |
|---|---|---|
| top-left | {RELU[0][0]}, {RELU[0][1]}, {RELU[1][0]}, {RELU[1][1]} | **{POOL[0][0]}** |
| top-right | {RELU[0][1]}, {RELU[0][2]}, {RELU[1][1]}, {RELU[1][2]} | **{POOL[0][1]}** |
| bottom-left | {RELU[1][0]}, {RELU[1][1]}, {RELU[2][0]}, {RELU[2][1]} | **{POOL[1][0]}** |
| bottom-right | {RELU[1][1]}, {RELU[1][2]}, {RELU[2][1]}, {RELU[2][2]} | **{POOL[1][1]}** |

Pooled output:
| | |
|---|---|
{_grid(POOL)}

(With the more common stride 2, a 3×3 map gives a single 1×1 output — the top-left window's max, {POOL[0][0]}.)

### Interpretation
Positive responses mark places where a pixel is brighter than its lower-right neighbour (a diagonal edge); ReLU keeps only those responses, and max pooling keeps the strongest response in each region, making the feature robust to small shifts.
""",
    8: TRANSFORMER + """

### 1. Components
1. **Token embeddings:** each word piece is mapped to a d-dimensional vector (d = 512 in the original model).
2. **Positional encoding:** self-attention is order-blind, so position information is added — fixed sinusoids PE(pos, 2i) = sin(pos/10000^(2i/d)), PE(pos, 2i+1) = cos(…), or learned / rotary embeddings.
3. **Self-attention:** every token forms a query q, key k and value v (learned projections). Attention(Q, K, V) = softmax(QKᵀ/√d_k)·V — each token's new representation is a weighted mix of all tokens' values, weighted by query–key similarity. Example: in "The server crashed because **it** ran out of memory", "it" attends strongly to "server".
4. **Multi-head attention:** h heads (e.g. 8) attend in parallel in different subspaces (syntax, coreference, …); outputs are concatenated and projected.
5. **Position-wise feed-forward network:** two linear layers with ReLU/GELU applied to each token separately (d → 4d → d).
6. **Residual connections + layer normalisation:** x + Sublayer(x), then LayerNorm — keeps gradients flowing through dozens of layers.
7. **Stacking:** N identical blocks (6 in the original; 12–100+ in LLMs). Encoder–decoder for translation (decoder adds masked self-attention and cross-attention); decoder-only (GPT) for generation; encoder-only (BERT) for understanding.

### 2. Why Transformers replaced RNNs
| Issue | RNN / LSTM | Transformer |
|---|---|---|
| Parallelism | Sequential — step t waits for t−1; slow on GPUs | All tokens processed at once — fast training |
| Long-range dependencies | Information passes through many steps; gradients vanish | Any two tokens connect directly: path length O(1) |
| Context | Compressed into one hidden vector | Full access to all previous tokens (within the context window) |
| Scaling | Hard to scale to billions of parameters | Scales smoothly with data and compute (scaling laws) |
| Transfer | Limited | Large pretrained models (BERT, GPT) fine-tune to many tasks |

**Cost:** attention is O(n²) in sequence length, so very long contexts need efficient variants (sparse/flash attention).

### 3. Summary
The Transformer replaces recurrence with **attention**, giving parallel training and direct long-range connections; this enabled large pretrained language models (BERT, GPT, LLaMA, DeepSeek) that now dominate NLP and are spreading to vision (ViT), speech and code.
""",
    9: GAN + """

### 1. Discriminative vs generative
| | Discriminative models | Generative models |
|---|---|---|
| Learns | P(y \\| x) — the boundary between classes | P(x) or P(x, y) / P(x \\| y) — how the data itself is distributed |
| Can it create new data? | No | Yes — sample new x |
| Examples | Logistic regression, SVM, CNN classifier | Naive Bayes, autoencoders/VAEs, GANs, diffusion models, language models |
| Typical use | Classification, detection | Generation, anomaly detection, data augmentation, completion |
| Data needs | Often less | Often more (models the full distribution) |

### 2. Autoencoders (AE / VAE)
- **How:** encoder compresses x to a small code z, decoder reconstructs x̂; trained to minimise reconstruction error ‖x − x̂‖². A VAE makes z a probability distribution so new samples can be generated.
- **Application:** **anomaly detection** — train on normal server logs/transactions; inputs with a high reconstruction error are flagged as anomalies. Also denoising and compression.
- **Evaluation challenge:** reconstruction error does not say whether samples are *realistic*; choosing the anomaly threshold needs labelled anomalies, which are rare.

### 3. Generative Adversarial Networks (GANs)
- **How:** a generator G maps noise z to fake samples; a discriminator D tries to tell real from fake; they play the minimax game min_G max_D E[log D(x)] + E[log(1 − D(G(z)))] until fakes are indistinguishable.
- **Application:** synthetic training images (e.g. rare defects for factory inspection), image super-resolution, style transfer.
- **Evaluation challenge:** no single likelihood to report; metrics such as **FID** and Inception Score only partly match human judgement; **mode collapse** (G produces few kinds of samples) can hide behind good-looking examples; training is unstable.

### 4. Language models (LLMs)
- **How:** model P(x) as a product of next-token probabilities, P(x₁…xₙ) = Π P(xₜ \\| x₁…xₜ₋₁), with a Transformer trained on huge text corpora; generate by sampling token by token.
- **Application:** code assistants, chatbots, summarisation, drafting documentation, RAG question answering over company documents.
- **Evaluation challenge:** perplexity measures prediction, not truthfulness or usefulness; outputs can be fluent but **hallucinated**; benchmarks get contaminated by training data; open-ended answers need human or LLM-as-judge evaluation, which is costly and subjective.

### 5. Summary
Discriminative models answer "which class is this?"; generative models answer "what does data like this look like?" and can create it — powerful, but much harder to evaluate, so engineering use needs task-specific checks and human review.
""".replace("\\|", "¦"),
}

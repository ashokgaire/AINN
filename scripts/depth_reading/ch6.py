"""Depth reading for Chapter 6: Artificial Neural Networks (BugNet — NCIT learns from data)."""

READING = {
"Artificial Neural Networks": """
Chapter 6 replaces hand-written rules with **learning from data**. In Chapter 5 DocByte explained every answer with rules; in Chapter 6 the rules run out — cracked screens, speech and noisy bug patterns cannot be captured in IF–THEN sentences — so NCIT trains **BugNet**, a neural network, on 10 years of help-desk tickets.

## What a neural network is
- Layers of simple **neurons**; each computes a weighted sum, adds a bias, applies an **activation function**.
- Learning = adjusting weights to reduce a **loss** (error) via gradient descent and backpropagation.
- The same machinery powers spam filters, recommendation feeds and voice assistants.

?? Why did DocByte (Chapter 5) fail on the cracked-screen photo? || Pixels and visual patterns have no clean IF–THEN rules — the knowledge is implicit in examples, not statable by an expert.
""",

"Opening story • From rules to learning!": """
Bikram Dai's parting quote is the bridge from Chapter 5: explicit rules shine when experts can state them — and fail exactly where they cannot.

## The story arc of this chapter
1. **Triage** — sort NCIT jobs into supervised / unsupervised / reinforcement learning.
2. **The neuron** — one artificial neuron, its weights, bias and activation.
3. **Training** — forward propagation, loss, backpropagation, optimisers.
4. **Honest evaluation** — precision, recall, F1, cross-validation.
5. **Software engineering** — where neural networks fit the lifecycle (§6.7).

?? Which knowledge at NCIT lives only in people's heads? || Troubleshooting intuition, "this error sounds like that module", load-spike patterns — exactly what BugNet learns from the ticket archive.
""",

"Chapter route • Twelve lecture hours (6.1–6.7)": """
The official Pokhara University syllabus for Chapter 6 (12 lecture hours), mapped to the story:

- **Hours 1–2:** 6.1 What is ML, 6.2 types (supervised, unsupervised, reinforcement).
- **Hours 3–5:** 6.3 neural networks — biological inspiration, neuron structure, architectures, perceptrons & backpropagation.
- **Hours 6–8:** 6.4 training (forward/backward, loss functions, regularisation) and 6.5 optimisation (GD, Adam).
- **Hours 9–12:** 6.6 evaluation (cross-validation, confusion matrix, precision/recall/F1) and 6.7 NNs in software engineering.

?? Which syllabus section is the direct successor of Chapter 5's knowledge acquisition? || 6.2 — learning from data replaces interviewing experts for pattern-shaped problems.
""",

"§6.1 What is machine learning? • DocByte vs BugNet": """
Tom Mitchell's definition: *a program learns from experience E with respect to tasks T and performance measure P, if its performance at tasks in T, as measured by P, improves with experience E.*

## DocByte vs BugNet
- **DocByte (Ch 5):** knowledge is written by an expert as rules; audit trail via Why/How; best for rule-shaped problems.
- **BugNet (Ch 6):** knowledge is fitted from data as numerical weights; best for pattern-shaped problems (images, speech, noisy bug patterns).

?? Which NCIT jobs are rule-shaped and which are pattern-shaped? || Rules: licence checks, policy compliance. Patterns: bug prediction, log anomalies, image recognition.
""",

"Experiment 1 • ML Triage: supervised, unsupervised or RL?": """
Nine NCIT jobs, three learning paradigms. The signal question: **who provides the learning signal** — labels, structure, or reward?

## The three paradigms (§6.2)
- **Supervised (6.2.1):** labelled examples → learn a mapping (bug prediction from tickets).
- **Unsupervised (6.2.2):** no labels → find structure (clustering tickets, anomaly detection in network traffic).
- **Reinforcement (6.2.3):** reward signal → learn a policy (the chatbot improving from user feedback — the same loop as the Chapter 2 learning agent).

?? Is "predict next week's server load" supervised or unsupervised? || Supervised regression — historical load curves provide the labels.
""",

"Checkpoint 6.1–6.2 • ML and its paradigms": """
Four quick questions on §6.1–6.2. Predict before revealing each answer.

?? Which paradigm would you use to group 10,000 unlabelled help-desk tickets by hidden topic? || Unsupervised — clustering finds structure without labels.
""",
"§6.3.1–6.3.2 From brain to neuron • weights, bias, activation": """
The artificial neuron (McCulloch–Pitts 1943, Rosenblatt's perceptron 1958) is a tiny mathematical stand-in for a biological neuron:

## The neuron equation
- **Weighted sum:** z = Σ wᵢxᵢ + b — weights wᵢ scale inputs, bias b shifts the decision point.
- **Activation:** a = φ(z) — the non-linearity that lets layers compose into complex functions.
- biological analogy :: dendrites = inputs, synapse strength = weights, soma = weighted sum + bias, axon hillock = activation, axon = output.

?? Why can't a single artificial neuron learn XOR? || XOR is not linearly separable — one straight decision boundary cannot separate the four points; a hidden layer (MLP) is needed (§6.3.4).
""",

"Experiment 2 • Live neuron: move the weights, watch the boundary": """
One neuron = one linear decision boundary in input space. Drag the weight sliders and watch the boundary sweep; switch activation functions and watch the output curve change.

## What to try
1. Set weights to (1, 1) with bias 0 — the boundary is the diagonal; XOR-like data fails.
2. Switch step → sigmoid → ReLU and compare the output shape.
3. Notice the bias slides the boundary without rotating it.

?? What does the bias do to the decision boundary? || It shifts the boundary parallel to itself (translation), while the weights control its orientation.
""",

"§6.3.2.2 Components • weights, biases, activation functions": """
The full component list of a neuron layer, and why each matters:

## Components
- **Weights (w):** learnable importance of each input — the network's knowledge.
- **Bias (b):** learnable offset — lets the activation fire even when all inputs are zero.
- **Activation functions:** step (perceptron), sigmoid (smooth 0–1, vanishing gradients), tanh (zero-centred), ReLU (max(0,z) — fast, sparse, the modern default), softmax (multi-class output probabilities).

?? Why is ReLU preferred over sigmoid in deep networks? || It does not saturate for positive inputs, so gradients do not vanish with depth; it is also computationally cheap.
""",

"§6.3.3 Architectures • feedforward, convolution, recurrent": """
Three architecture families, matched to data shape:

## The three families
- **Feedforward (MLP):** every neuron connects to the next layer; flat vectors in, flat vectors out.
- **Convolutional (CNN, §7.1):** shared kernels slide over grids; best for images.
- **Recurrent (RNN, §7.2):** hidden state carries information along sequences; best for time series and text.

?? Which architecture family would read the cracked-screen photo? || Convolutional — the photo is a grid, and convolution exploits spatial locality with shared weights.
""",

"§6.3.4 Perceptrons • single layer, MLP, backpropagation": """
The historical arc: Rosenblatt's perceptron (1958) → Minsky & Papert's 1969 proof that a single-layer perceptron cannot learn XOR → the backpropagation fix (Rumelhart, Hinton & Williams 1986).

## Why XOR broke single-layer perceptrons
- XOR is not linearly separable: no single straight boundary separates (0,0),(1,1) from (0,1),(1,0).
- **The fix:** add a hidden layer — each hidden neuron draws one line; their combination carves out the XOR regions.
- **Backpropagation** = the chain rule applied layer by layer to compute ∂Loss/∂w for every weight.

?? What is backpropagation in one sentence? || The chain rule: compute the gradient of the loss with respect to every weight by propagating error signals backwards from output to input.
""",

"Experiment 3 • Backprop trainer: watch an MLP learn XOR": """
A live MLP trained on XOR with gradient descent. Watch the loss curve fall as the hidden neurons carve the input space.

## What to observe
- With 1 hidden neuron the loss plateaus — one line cannot separate XOR.
- With 2+ hidden neurons the loss falls towards zero.
- Raise the learning rate too high and the loss oscillates or diverges (preview of §6.5).

?? Why does adding hidden neurons fix what a single perceptron could not? || Each hidden neuron contributes one linear boundary; together they form a non-linear decision region around the XOR pattern.
""",

"Checkpoint 6.3 • Neurons and architectures": """
Four questions on §6.3. Predict before revealing.

?? Which activation function is the modern default for hidden layers, and why? || ReLU — it avoids saturation for positive inputs (no vanishing gradient) and is cheap to compute.
""",
"§6.4.1–6.4.2 The training loop • propagation & loss": """
The training loop in one breath: forward pass → loss → backward pass (gradients) → weight update → repeat.

## Loss functions (§6.4.2)
- **MSE (mean squared error):** ½(y − ŷ)² — regression; penalises large errors quadratically.
- **Cross-entropy:** −Σ y log(ŷ) — classification; measures the divergence between true and predicted probability distributions; pairs with softmax.

?? Which loss function pairs with a softmax output layer? || Cross-entropy — its gradient with softmax simplifies beautifully to (ŷ − y), which is why the two are used together.
""",

"Experiment 4 • Overfitting lab: memorising vs generalising": """
Fit a polynomial to noisy NCIT server-load data. Three knobs: model degree D, L2 penalty λ, and number of training points N.

## The bias–variance story
- **Underfitting:** D too low — the model cannot express the pattern (high train AND validation error).
- **Overfitting:** D too high with few points — the model memorises noise (low train error, high validation error).
- **Regularisation:** raise λ (L2) or add more data to pull validation error down.

?? What is the difference between overfitting and underfitting? || Overfitting: the model memorises training noise and fails on new data. Underfitting: the model is too simple to capture the real pattern.
""",

"Experiment 5 • Optimizer race: GD vs Momentum vs Adam": """
Three optimisers race down the same loss surface. Vanilla gradient descent oscillates in ravines; momentum smooths; Adam adapts the learning rate per direction.

## Optimiser trade-offs (§6.5)
- **GD:** simplest; slow in narrow valleys; sensitive to learning rate.
- **Momentum:** accumulates a velocity term; damps oscillation, accelerates consistent directions.
- **Adam:** per-parameter adaptive learning rates (first + second moment estimates); the practical default.

?? Why does momentum help in a narrow ravine? || It accumulates velocity in the consistent descent direction and averages out the oscillation across the ravine walls.
""",

"Checkpoint 6.4–6.5 • Training and optimisation": """
Four questions on §6.4–6.5. Predict before revealing.

?? What does dropout do during training, and why does it fight overfitting? || It randomly disables units each batch, forcing redundant representations and acting like an ensemble of thinned networks.
""",
"§6.6 Model evaluation • precision, recall, F1": """
Accuracy is a trap on imbalanced data. The evaluation toolkit (§6.6):

## The metrics
- **Confusion matrix:** TP, FP, FN, TN — the source of every metric.
- **Precision** = TP/(TP+FP): of the predicted positives, how many are right?
- **Recall** = TP/(TP+FN): of the actual positives, how many did we catch?
- **F1** = harmonic mean of precision and recall — the balanced single number.
- **Cross-validation (k-fold):** rotate the train/validation split to estimate generalisation honestly.

?? Why is 99% accuracy misleading when only 1% of transactions are fraudulent? || The model can predict "not fraudulent" always and score 99% — recall on the rare class is 0. Precision/recall expose this.
""",

"Experiment 6 • Evaluation bench: the imbalanced-data trap": """
An imbalanced bug-prediction dataset (12% positive). Move the decision threshold and watch precision, recall and F1 trade off live.

## What to observe
- High threshold → high precision, low recall (few false alarms, many missed bugs).
- Low threshold → high recall, low precision (catch every bug, drown in false alarms).
- F1 peaks somewhere in between — for this dataset, near threshold 0.5.

?? Which metric would you maximise if missing a real bug is catastrophic? || Recall — you accept false alarms to catch every true positive.
""",

"Checkpoint 6.6 • Evaluation": """
Four questions on §6.6. Predict before revealing.

?? Write the F1 formula from memory. || F1 = 2 · (precision × recall) / (precision + recall) — the harmonic mean of precision and recall.
""",

"§6.7 Neural networks in software engineering": """
Where neural nets fit the SE lifecycle (§6.7):

## Applications
- **Testing & debugging:** bug prediction from commit history, test-case prioritisation, anomaly detection in logs.
- **Code generation:** LLM-assisted programming (the Final Assignment's NepaliGPT is exactly this).
- **Maintenance:** clustering similar tickets, estimating effort, drift detection.

?? Which Chapter 5 component could a neural network NOT replace? || The explanation facility — explicit Why/How traces. Neural nets are opaque; hybrid neuro-symbolic systems (§5.6) combine both.
""",

"Chapter summary • One-page cheat sheet (6.1–6.7)": """
The one-page revision snapshot — six cards covering all seven syllabus sections:

## Cheat-sheet highlights
1. **6.1:** ML = improve performance measure P with experience E (Mitchell).
2. **6.2:** supervised (labels), unsupervised (structure), reinforcement (reward).
3. **6.3:** neuron = Σwᵢxᵢ + b → φ(·); architectures matched to data shape.
4. **6.4–6.5:** training loop, MSE/cross-entropy, regularisation, GD/momentum/Adam.
5. **6.6:** confusion matrix → precision/recall/F1, k-fold cross-validation.
6. **6.7:** NNs in testing, code generation and maintenance — complementing, not replacing, rules.

?? In 10 seconds, name one thing you could not do before today's chapter. || Personal reflection — e.g. "compute F1 from a confusion matrix" or "explain why XOR needs a hidden layer".
""",

"Chapter 6 assessment • Mixed checkpoint": """
Eight mixed questions across all seven syllabus sections (6.1–6.7). Aim for 6+ / 8 before moving to the labs and Chapter 7.

?? Which two diagrams should you be able to draw cleanly by hand for the exam? || A labelled artificial neuron (inputs, weights, bias, activation, output) and the forward/backward propagation loop of a small MLP.
""",

"Review questions and transition to Chapter 7": """
These eight prompts mirror Pokhara University Chapter 6 long and short exam questions. Pair them with the **Chapter 6 Question Bank** for full revision before starting **Chapter 7: Deep Learning**.

## The bridge to Chapter 7
Chapter 6 built the general machine (neurons, gradients, optimisers, evaluation). Chapter 7 builds architectures matched to data **shape**: CNNs for grids, RNNs/LSTMs for sequences, and transfer learning — the recipe for the Final Assignment.

?? Which Chapter 6 concept reappears inside an LSTM's gates? || The weighted sum with a multiplicative path — the gated cell state cₜ = fₜ⊙cₜ₋₁ + iₜ⊙x̃ₜ is gradient flow control, i.e. backpropagation through time.
""",
}
from parts import code, header, hints, md, question, stub, submission, task

NAME = "Lab_01_Neural_Networks_from_Scratch"
REF = "reference_neural.py"


def cells(solution):
    q = lambda label, text, answer: question(solution, label, text, answer)
    return [
        *header(1, "Neural networks from scratch: perceptron, backpropagation, Adam",
                "Before we use PyTorch, we build a neural network with nothing but numpy, so that nothing is hidden. "
                "First one neuron, the **perceptron**: it learns which pull requests are accepted. Then a network with a "
                "hidden layer that learns what one neuron cannot, with **backpropagation**. Then two ways to walk downhill: "
                "**gradient descent** and **Adam**.",
                [("0–5 min", "The data", "nothing: look"),
                 ("5–25 min", "**Part 1** Perceptron", "`predict`, `train_perceptron`"),
                 ("25–60 min", "**Part 2** Multilayer perceptron and backpropagation", "`forward`, `backward`, `train_mlp`"),
                 ("60–72 min", "**Part 3** Gradient descent and Adam", "`gd_step`, `adam_step`"),
                 ("72–75 min", "Finish", "your comparison")]),

        md("""---
## The data (0–5 min)

40 pull requests. `x[0]` is the test coverage, `x[1]` the size of the change, both scaled to −1 … 1. `y = 1` means accepted (orange), `0` rejected (blue). `X` is a numpy array with one row per pull request.

Reminders: `np.dot(w, x)` is w · x; `X @ W` multiplies matrices; `A.T` is the transpose; `np.tanh`, `sigmoid(z)` and `bce_loss(out, y)` are ready."""),
        code('''show_data("review")
X, y = review_data()
print(X[:3], y[:3])'''),

        # ---------------------------------------------------------------- Part 1
        md("""---
## Part 1: The perceptron (5–25 min)

One neuron: output 1 if **w · x + b > 0**, else 0. The line w · x + b = 0 separates the two classes.

**The steps** (perceptron learning rule)

1. Start with w = 0 and b = 0.
2. Take the examples one after the other.
3. error = target − prediction. It is +1, 0 or −1.
4. w = w + lr · error · x and b = b + lr · error. When the prediction was right, nothing changes.
5. After a whole epoch (all examples once) without a mistake, stop. Stop also after `epochs` epochs.

**Rule for your code**: `train_perceptron` returns the **history**: a list of pairs `(w, b)`, the start and one pair after every example (use `w.copy()`). The animation draws the line for every pair."""),
        task(solution, "# Part 1a: write predict. Then run this cell.\nimport numpy as np",
             stub("predict", "w, b, x", "1 if w · x + b > 0, else 0."),
             REF, ["predict"], "check_predict(predict)"),
        q("Q1 · predict.", "The perceptron will also be trained on the logic gates AND, OR and XOR (inputs 0 or 1). Which of them can it learn? Draw the four points of XOR and try to separate them with one line.",
          "AND and OR: a line can separate (1, 1) from the others, or (0, 0) from the others. XOR cannot be learned: (0, 1) and (1, 0) are class 1 and lie on one diagonal, (0, 0) and (1, 1) on the other, and no single line separates two diagonals."),
        task(solution, "# Part 1b: write train_perceptron. Then run this cell.\nimport numpy as np",
             stub("train_perceptron", "X, y, epochs=20, lr=0.1", "The perceptron learning rule. Return the history [(w, b), ...]."),
             REF, ["train_perceptron"], "check_perceptron(train_perceptron)"),
        hints("""Before the loops: `w, b = np.zeros(X.shape[1]), 0.0` and `history = [(w.copy(), b)]`. Then `for _ in range(epochs):` and inside `for x, target in zip(X, y):`.""",
              """Count the mistakes of an epoch in a variable that starts at 0. After the inner loop: `if mistakes == 0: break`."""),
        q("Q2 · explain.", "Play the animation. When does the line move, and when does it stay? How many epochs were needed? What happened with XOR?",
          "The line moves only after a mistake, towards the misclassified point; for a right prediction error = 0 and nothing changes. All 40 pull requests are separated after a few epochs (the check shows the number). With XOR the training never has an epoch without a mistake: it stops after 25 epochs with only 2 of the 4 points right."),

        # ---------------------------------------------------------------- Part 2
        md("""---
## Part 2: A multilayer perceptron with backpropagation (25–60 min)

Four clouds of points in the pattern of XOR. A network with a **hidden layer** of `hidden` neurons:

| Layer | Computation | Shape (n examples, 8 hidden) |
|---|---|---|
| input | X | n × 2 |
| hidden | Z1 = X @ W1 + b1, **A1 = tanh(Z1)** | n × 8 |
| output | Z2 = A1 @ W2 + b2, **A2 = sigmoid(Z2)** | n × 1 |
| loss | L = mean binary cross-entropy of A2 and y | a number |

**Backpropagation**: the chain rule, from the loss back to every weight.

1. dZ2 = (A2 − y) / n   (sigmoid and cross-entropy together give this simple form)
2. dW2 = A1ᵀ @ dZ2,  db2 = sum of dZ2 over the examples
3. dA1 = dZ2 @ W2ᵀ
4. dZ1 = dA1 · (1 − A1²)   (the derivative of tanh, element by element)
5. dW1 = Xᵀ @ dZ1,  db1 = sum of dZ1 over the examples

**Training** (gradient descent): `params = init_params(hidden)`. Every epoch: forward, append the loss, backward, then every parameter = parameter − lr · its gradient.

**Rules for your code**: `params` and the gradients are dicts with the keys `"W1"`, `"b1"`, `"W2"`, `"b2"`. `forward` returns `(A2, cache)` with A1 in the cache. `train_mlp` returns `(params, losses)` and calls `backward`."""),
        code('show_data("xor")'),
        task(solution, "# Part 2a: write forward. Then run this cell.\nimport numpy as np",
             stub("forward", "params, X", "The forward pass. Return (A2, cache) with cache = {'A1': ..., 'A2': ...}."),
             REF, ["forward"], "check_forward(forward)"),
        task(solution, "# Part 2b: write backward. Then run this cell.\nimport numpy as np",
             stub("backward", "params, X, y, cache", "The gradients of the loss, as a dict with the keys W1, b1, W2, b2."),
             REF, ["backward"], "check_backward(backward)"),
        hints("""Every gradient has the shape of its parameter: dW1 is 2 × hidden, db1 has hidden numbers. If a shape is wrong, look for a missing `.T`.""",
              """`n = X.shape[0]`. For the biases use `.sum(axis=0)`. `(1 - A1 ** 2)` multiplies element by element with `*`, not `@`."""),
        q("Q3 · explain.", "The check compares your gradient with a *numerical* gradient: it changes one weight by ±h and looks at the loss. Why do we not train with the numerical gradient, if it is so easy to write?",
          "It needs two forward passes for every single weight: with a million weights two million forward passes per step. Backpropagation gets all gradients with one forward and one backward pass. The numerical gradient is only used to test backpropagation, as here."),
        task(solution, "# Part 2c: write train_mlp. Then run this cell (it takes a few seconds).\nimport numpy as np",
             stub("train_mlp", "X, y, hidden=8, epochs=2000, lr=0.5, seed=0", "Gradient descent. Return (params, losses), one loss per epoch."),
             REF, ["train_mlp"], "check_train_mlp(train_mlp)"),
        hints("""`params = init_params(hidden, seed)` and `losses = []` before the loop.""",
              """In the loop: `out, cache = forward(params, X)`, `losses.append(bce_loss(out, y))`, `grads = backward(params, X, y, cache)`, then `for name in params: params[name] = params[name] - lr * grads[name]`."""),
        q("Q4 · explain.", "Play the animation. Describe how the boundary changes in the first 100 epochs and later. How does a hidden layer make a curved boundary possible?",
          "At the start the boundary is almost a straight line through the middle and the loss is about 0.7. Within the first hundred epochs it bends, then it encloses the two class-0 clouds and the loss falls below 0.1. Every hidden neuron draws its own line; tanh makes each a soft step, and the output neuron combines several steps into a region that is not a half-plane."),

        # ---------------------------------------------------------------- Part 3
        md("""---
## Part 3: Gradient descent and Adam (60–72 min)

A loss with only two weights, so that we can see the landscape: a long, narrow, tilted valley with the minimum at (0, 0).

**Gradient descent**: w = w − lr · gradient.

**Adam** keeps a running mean of the gradients (m) and of their squares (v). Each weight gets its own step size.

1. t = t + 1
2. m = β1 · m + (1 − β1) · g,  v = β2 · v + (1 − β2) · g²
3. m̂ = m / (1 − β1<sup>t</sup>),  v̂ = v / (1 − β2<sup>t</sup>)   (bias correction: m and v start at 0)
4. w = w − lr · m̂ / (√v̂ + ε)

**Rule for your code**: `state` is a dict `{"m": ..., "v": ..., "t": 0}`. `adam_step` changes it and returns the new w. Defaults: β1 = 0.9, β2 = 0.999, ε = 10<sup>−8</sup>."""),
        task(solution, "# Part 3: write gd_step and adam_step. Then run this cell.\nimport numpy as np",
             stub("gd_step", "w, grad, lr", "One step of gradient descent.") + "\n\n\n" +
             stub("adam_step", "w, grad, state, lr, beta1=0.9, beta2=0.999, eps=1e-8", "One step of Adam. Update state and return the new w."),
             REF, ["gd_step", "adam_step"], "check_gd_step(gd_step)\ncheck_adam_step(adam_step)"),
        hints("""`state["t"] += 1`, then `state["m"] = beta1 * state["m"] + (1 - beta1) * grad`.""",
              """`np.sqrt(v_hat)` works on the whole array. Every operation is element by element."""),
        q("Q5 · predict.", "Gradient descent with lr = 0.18 in a narrow valley that is 40 times steeper across than along: will it walk straight to the minimum?",
          "No: the gradient points mostly across the valley, not along it. With lr = 0.18 the step across is too long, so the path jumps from wall to wall (each jump a bit shorter), while along the flat floor it moves only slowly. A larger lr would make the zig-zag explode; a smaller one makes the walk along the floor even slower."),
        code("race_optimizers(gd_step, adam_step)"),
        q("Q6 · explain.", "Play the race and read the chart. Describe the two paths. Which one is lower after 10 steps, and at the end? What does Adam do differently, and when is that worth it?",
          "Gradient descent zig-zags across the valley in the first steps, then slides along the floor; after 10 steps its loss is about 0.6. Adam divides each step by √v̂, so its first steps have about the same size, lr, in each direction: it does not zig-zag across the walls but heads diagonally, overshoots the floor and circles around the minimum, because its lr is fixed (about 1.3 after 10 steps). At the end both are near 0.006. On a smooth bowl, gradient descent with a well-chosen lr is hard to beat; Adam is worth it on real networks, where every weight has gradients of a very different size and the gradients are noisy, so that one lr for all weights would not work."),

        # ---------------------------------------------------------------- Finish
        md("---\n## Finish (72–75 min)"),
        q("Q7 · conclude.", "In two sentences each: what can a single perceptron not do, and what did the hidden layer add? What does backpropagation compute, and what does the optimizer (gradient descent or Adam) do with it?",
          "A single perceptron can only draw one straight line, so it fails on XOR. The hidden layer combines several lines into a curved boundary. Backpropagation computes the gradient of the loss for every weight with the chain rule. The optimizer decides how far to move each weight along that gradient: gradient descent with one step size for all, Adam with an adapted step size for each weight."),
        submission([("Part 1: predict and the perceptron work (Done), Q1, Q2", 6),
                    ("Part 2: forward, backward, train_mlp work (Done), Q3, Q4", 11),
                    ("Part 3: gd_step and Adam work (Done), Q5, Q6", 5),
                    ("Q7: conclusion", 3)]),
    ]

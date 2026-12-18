import numpy as np


def predict(w, b, x):
    """1 if w · x + b > 0, else 0."""
    return 1 if np.dot(w, x) + b > 0 else 0


def train_perceptron(X, y, epochs=20, lr=0.1):
    """The perceptron learning rule. Return the list of (w, b): at the start and after every example."""
    w, b = np.zeros(X.shape[1]), 0.0                       # 1. start with zeros
    history = [(w.copy(), b)]
    for _ in range(epochs):
        mistakes = 0
        for x, target in zip(X, y):                        # 2. one example after the other
            error = target - predict(w, b, x)              # 3. +1, 0 or -1
            w = w + lr * error * x                         # 4. move the line
            b = b + lr * error
            mistakes += error != 0
            history.append((w.copy(), b))
        if mistakes == 0:                                  # 5. a whole epoch without a mistake
            break
    return history


def forward(params, X):
    """Forward pass of the network 2 -> hidden (tanh) -> 1 (sigmoid). Return the output and the cache."""
    Z1 = X @ params["W1"] + params["b1"]
    A1 = np.tanh(Z1)
    Z2 = A1 @ params["W2"] + params["b2"]
    A2 = sigmoid(Z2)
    return A2, {"A1": A1, "A2": A2}


def backward(params, X, y, cache):
    """Gradients of the mean binary cross-entropy for every parameter."""
    n = X.shape[0]
    A1, A2 = cache["A1"], cache["A2"]
    dZ2 = (A2 - y) / n                                     # sigmoid + cross-entropy
    dW2 = A1.T @ dZ2
    db2 = dZ2.sum(axis=0)
    dA1 = dZ2 @ params["W2"].T
    dZ1 = dA1 * (1 - A1 ** 2)                              # tanh'(z) = 1 - tanh(z)^2
    dW1 = X.T @ dZ1
    db1 = dZ1.sum(axis=0)
    return {"W1": dW1, "b1": db1, "W2": dW2, "b2": db2}


def train_mlp(X, y, hidden=8, epochs=2000, lr=0.5, seed=0):
    """Gradient descent on the whole data set. Return the parameters and the list of the loss of every epoch."""
    params = init_params(hidden, seed)
    losses = []
    for _ in range(epochs):
        out, cache = forward(params, X)
        losses.append(bce_loss(out, y))
        grads = backward(params, X, y, cache)
        for name in params:
            params[name] = params[name] - lr * grads[name]
    return params, losses


def gd_step(w, grad, lr):
    """One step of gradient descent."""
    return w - lr * grad


def adam_step(w, grad, state, lr, beta1=0.9, beta2=0.999, eps=1e-8):
    """One step of Adam. state is a dict with m, v and t; update it and return the new w."""
    state["t"] += 1
    state["m"] = beta1 * state["m"] + (1 - beta1) * grad          # mean of the gradients
    state["v"] = beta2 * state["v"] + (1 - beta2) * grad ** 2     # mean of their squares
    m_hat = state["m"] / (1 - beta1 ** state["t"])                # bias correction
    v_hat = state["v"] / (1 - beta2 ** state["t"])
    return w - lr * m_hat / (np.sqrt(v_hat) + eps)

import numpy as np
import torch
from torch import nn


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def rnn_step(x, h, Wx, Wh, b):
    """One step of a simple RNN: the new hidden state tanh(Wx x + Wh h + b)."""
    return np.tanh(Wx @ x + Wh @ h + b)


def rnn_forward(xs, h0, Wx, Wh, b):
    """Run the RNN over the whole sequence xs. Return the list of hidden states h1 ... hT."""
    h, states = h0, []
    for x in xs:
        h = rnn_step(x, h, Wx, Wh, b)    # the same weights at every step
        states.append(h)
    return states


def lstm_step(x, h, c, W, U, b):
    """One LSTM step. z = W x + U h + b is cut into four parts: forget, input, output, candidate. Return (h, c)."""
    z = W @ x + U @ h + b
    n = len(h)
    f = sigmoid(z[:n])                   # forget gate: how much of the old memory to keep
    i = sigmoid(z[n:2 * n])              # input gate: how much of the new candidate to write
    o = sigmoid(z[2 * n:3 * n])          # output gate: how much of the memory to show
    g = np.tanh(z[3 * n:])               # candidate: what could be written
    c = f * c + i * g                    # the cell state: a sum, not a squashing
    h = o * np.tanh(c)
    return h, c


def make_windows(series, width):
    """Inputs: every window of `width` values in a row. Target: the value right after the window."""
    X = np.array([series[s:s + width] for s in range(len(series) - width)])
    y = np.array(series[width:])
    return X, y


class Forecaster(nn.Module):
    def __init__(self, hidden=32):
        super().__init__()
        self.lstm = nn.LSTM(input_size=1, hidden_size=hidden, batch_first=True)
        self.head = nn.Linear(hidden, 1)

    def forward(self, x):                # x: (batch, width, 1)
        out, _ = self.lstm(x)            # out: (batch, width, hidden), one h per step
        return self.head(out[:, -1])     # the h of the last step -> one number


def train_model(model, loader, epochs=15, lr=0.01):
    """Adam and mean squared error. Return the mean loss of every epoch."""
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    loss_fn = nn.MSELoss()
    losses = []
    for _ in range(epochs):
        model.train()
        total, count = 0.0, 0
        for windows, targets in loader:
            optimizer.zero_grad()
            loss = loss_fn(model(windows), targets)
            loss.backward()
            optimizer.step()
            total += loss.item() * len(targets)
            count += len(targets)
        losses.append(total / count)
    return losses

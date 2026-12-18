from parts import code, header, hints, md, question, stub, submission, task

NAME = "Lab_02_RNN_LSTM_Server_Load_Forecasting"
REF = "reference_rnn.py"

CLASS_STUB = '''class Forecaster(nn.Module):
    """An nn.LSTM (input_size 1, hidden_size `hidden`, batch_first=True) and nn.Linear(hidden, 1).
    forward: run the LSTM over the window, take the hidden state of the LAST step, return one number per window."""

    def __init__(self, hidden=32):
        super().__init__()
        raise NotImplementedError

    def forward(self, x):
        raise NotImplementedError'''


def cells(solution):
    q = lambda label, text, answer: question(solution, label, text, answer)
    return [
        *header(2, "Recurrent networks: memory over time, and a load forecast",
                "An operations team must know tomorrow morning how busy the web server will be, so that it can start "
                "extra machines in time. The next hour depends on the hours before it: the network needs a **memory**. "
                "You write a simple **RNN** step and its loop over time, then an **LSTM** cell, and race the two: who still "
                "remembers a signal 40 steps later? Then you train an LSTM in PyTorch to forecast the load.",
                [("0–5 min", "The data", "nothing: look"),
                 ("5–25 min", "**Part 1** The simple RNN", "`rnn_step`, `rnn_forward`"),
                 ("25–45 min", "**Part 2** The LSTM cell", "`lstm_step`"),
                 ("45–72 min", "**Part 3** Forecasting with an LSTM in PyTorch", "`make_windows`, `Forecaster`, `train_model`"),
                 ("72–75 min", "Finish", "your note to the team")],
                colab_note="\n\nThis lab needs `torch`. Colab has it; on your own computer: `pip install torch`."),

        md("""---
## The data (0–5 min)

The CPU load of a web server in percent, one value per hour for 60 days (1440 hours). `server_load()` returns it as a numpy array. Look for the daily rhythm and the quiet weekends."""),
        code('''load = server_load()
print(load.shape, load[:6].round(1))
show_load()'''),

        # ---------------------------------------------------------------- Part 1
        md("""---
## Part 1: The simple RNN (5–25 min)

A recurrent network reads a sequence one step at a time and keeps a **hidden state** h, a short summary of everything it has read so far.

**The steps**

1. Start with h0 = 0.
2. At every step t: **h_t = tanh(Wx · x_t + Wh · h_{t−1} + b)**.
3. The **same** Wx, Wh and b are used at every step (weight sharing over time).
4. The output of the sequence is the list h1, h2, …, hT.

*Exam trace* (one unit): Wx = 1, Wh = 0.5, b = 0, inputs 1, 0. h1 = tanh(1) = 0.762; h2 = tanh(0.5 · 0.762) = tanh(0.381) = 0.364.

**Rules for your code**: x and h are numpy vectors, `Wx` and `Wh` matrices: use `@`. `rnn_forward(xs, h0, Wx, Wh, b)` calls **your** `rnn_step` and returns the list of the T hidden states (without h0)."""),
        task(solution, "# Part 1a: write rnn_step. Then run this cell.\nimport numpy as np",
             stub("rnn_step", "x, h, Wx, Wh, b", "One step of a simple RNN: the new hidden state tanh(Wx x + Wh h + b)."),
             REF, ["rnn_step"], "check_rnn_step(rnn_step)"),
        task(solution, "# Part 1b: write rnn_forward. Then run this cell.\nimport numpy as np",
             stub("rnn_forward", "xs, h0, Wx, Wh, b", "Run the RNN over the whole sequence xs. Return the list of hidden states h1 ... hT."),
             REF, ["rnn_forward"], "check_rnn_forward(rnn_forward)"),
        hints("""`rnn_step` is one line with `np.tanh`. In `rnn_forward`: `h, states = h0, []`, then `for x in xs:`.""",
              """Inside the loop: `h = rnn_step(x, h, Wx, Wh, b)` and `states.append(h)`. The new h replaces the old one: that is the memory."""),
        q("Q1 · explain.", "Play the animation. What happens in the hidden state right after the +1 at step 2, and how long can you still see it? Why does training an RNN on long sequences suffer from *vanishing gradients*?",
          "At step 2 the hidden units jump (some up, some down), and over the next steps the pattern fades towards the resting state, because every step multiplies by Wh and squashes with tanh; after a few steps the +1 can hardly be seen any more. The gradient for an early step is a product of one factor (Wh times the tanh derivative, which is at most 1) per step; with factors below 1 it shrinks exponentially, so the network cannot learn long-range dependencies."),

        # ---------------------------------------------------------------- Part 2
        md("""---
## Part 2: The LSTM cell (25–45 min)

The LSTM keeps a second state, the **cell state c**, a memory that is changed by adding, not by squashing again and again. Three **gates** (numbers between 0 and 1) decide what happens to it.

**The steps** (n hidden units; W, U and b hold the weights of all four parts on top of each other)

1. z = W · x + U · h + b (4n numbers). Cut it into four parts of n:
2. **forget** f = σ(z[0 : n]), **input** i = σ(z[n : 2n]), **output** o = σ(z[2n : 3n]), **candidate** g = tanh(z[3n : 4n]).
3. **c = f · c + i · g**: keep part of the old memory, write part of the new candidate.
4. **h = o · tanh(c)**: show part of the memory.
5. Return (h, c).

*Exam trace* (one unit): f = 1, i = 0, o = 1, old c = 0.8 → new c = 0.8, h = tanh(0.8) = 0.664. When the forget gate is 1 and the input gate is 0, the memory does not change at all.

**Rules for your code**: `·` above is element-wise (`*`). `sigmoid` is ready."""),
        task(solution, "# Part 2: write lstm_step. Then run this cell.\nimport numpy as np",
             stub("lstm_step", "x, h, c, W, U, b", "One LSTM step. z = W x + U h + b is cut into four parts: forget, input, output, candidate. Return (h, c)."),
             REF, ["lstm_step"], "check_lstm_step(lstm_step)"),
        hints("""`z = W @ x + U @ h + b` and `n = len(h)`. Then `f = sigmoid(z[:n])`, `i = sigmoid(z[n:2 * n])`, and so on.""",
              """The last three lines: `c = f * c + i * g`, `h = o * np.tanh(c)`, `return h, c`."""),
        q("Q2 · predict.", "The next cell gives both cells a single +1 at step 1, then 39 zeros. The RNN has Wh = 0.9; the LSTM has a forget gate of about 0.9997 and an input gate that opens only for the +1. What will each still remember at step 40?",
          "The RNN state is multiplied by about 0.9 each step (and squashed by tanh), so it decays roughly like 0.9^39 ≈ 0.02: almost nothing. The LSTM memory is multiplied by 0.9997 each step, so about 0.96 · 0.9997^39 ≈ 0.95 is still there."),
        code("memory_race(rnn_step, lstm_step)"),
        q("Q3 · compare.", "Play the race. Why can the LSTM keep the signal? A **GRU** is a lighter cousin of the LSTM: name what it leaves out, and give one reason to prefer it and one to prefer the LSTM.",
          "The memory c is updated by f · c + i · g: with f ≈ 1 and i ≈ 0 it is copied almost unchanged, with no tanh and no weight matrix in between; the gradient flows back the same way (the *constant error carousel*). A GRU has no separate cell state and only two gates (update and reset): it merges forget and input into one update gate. It has about 3/4 of the parameters, so it trains faster and needs less data; the LSTM with its separate memory and output gate is often slightly better on long or complex sequences."),

        # ---------------------------------------------------------------- Part 3
        md("""---
## Part 3: Forecasting with an LSTM in PyTorch (45–72 min)

**Windows**: to learn "the next hour from the last 48 hours", cut the series into examples.

1. For every start s = 0, 1, …, len(series) − width − 1: the input is `series[s : s+width]`, the target is `series[s+width]`, the value right after it.
2. There are len(series) − width examples.

*Exam trace*: series 5, 7, 9, 11, 13 with width 3 → [5, 7, 9] → 11 and [7, 9, 11] → 13.

**The network**: `nn.LSTM(input_size=1, hidden_size=hidden, batch_first=True)` reads a batch of shape (batch, 48, 1) and returns `out, (h, c)`; `out` has one hidden state per hour: (batch, 48, hidden). Take the **last** hour `out[:, -1]` and give it to `nn.Linear(hidden, 1)`.

**Training**: the four lines of Lab 1, with `nn.MSELoss()` (mean squared error) instead of cross-entropy.

**Rules for your code**: `make_windows(series, width)` returns two numpy arrays `X` (examples × width) and `y` (examples). The layers are called `lstm` and `head`. `train_model(model, loader, epochs=15, lr=0.01)` returns the list of mean losses, one per epoch."""),
        task(solution, "# Part 3a: write make_windows. Then run this cell.\nimport numpy as np",
             stub("make_windows", "series, width", "Inputs: every window of `width` values in a row. Target: the value right after the window."),
             REF, ["make_windows"], "check_windows(make_windows)"),
        task(solution, "# Part 3b: write the class Forecaster. Then run this cell.\nimport torch\nfrom torch import nn",
             CLASS_STUB, REF, ["Forecaster"], "check_forecaster(Forecaster)"),
        hints("""`make_windows`: `X = np.array([series[s:s + width] for s in range(len(series) - width)])` and `y = np.array(series[width:])`.""",
              """`forward`: `out, _ = self.lstm(x)` and `return self.head(out[:, -1])`."""),
        task(solution, "# Part 3c: write train_model. Then run this cell (it trains for about ten seconds).\nimport torch\nfrom torch import nn",
             stub("train_model", "model, loader, epochs=15, lr=0.01", "Adam and mean squared error. Return the mean loss of every epoch."),
             REF, ["train_model"], "check_forecast(Forecaster, make_windows, train_model)"),
        q("Q4 · explain.", "Play the animation. What does the forecast look like after epoch 0, 1 and 15? Compare your error with the two simple rules in the check. Why is *repeating the last hour* already a strong rule, and what does your LSTM do better?",
          "With random weights the forecast is a flat line; after the first epochs it follows the daily rhythm roughly, and after 15 epochs it follows the real curve closely, also the lower weekend days. It is off by about 4 % CPU on average, while repeating the last hour is off by about 6 % and repeating yesterday by about 7 %. The load changes slowly, so the last hour is already close; but it is always one hour late on the morning rise and evening fall, and it copies the noise. The LSTM has learned the shape of the day from 48 hours, so it predicts the rise before it happens and smooths out the noise."),

        # ---------------------------------------------------------------- Finish
        md("---\n## Finish (72–75 min)"),
        q("Q5 · conclude.", "Write three sentences to the operations team: how good is the forecast (with your numbers from the check), what it cannot know, and what you would add to make it better.",
          "The LSTM forecasts the next hour of CPU load with an average error of about 4 % CPU on 12 days it never saw, better than repeating the last hour (about 6 %) or yesterday (about 7 %). It only knows the past load, so it cannot foresee events that have never happened in the data, such as a product launch or an outage, and it predicts only one hour ahead. To improve it: add inputs such as the hour of the day, weekday or holiday and planned releases, forecast several hours at once, and retrain it regularly on new data."),
        submission([("Part 1: rnn_step and rnn_forward work (Done), Q1", 7),
                    ("Part 2: lstm_step works (Done), Q2, Q3", 7),
                    ("Part 3: windows, Forecaster and training work (Done), Q4", 8),
                    ("Q5: note to the team with your numbers", 3)]),
    ]

# Lecturer guide: the Chapter 7 labs

CMP 342 Artificial Intelligence and Neural Network · BE Software Engineering, NCIT

**For the lecturer and lab assistants. Do not give this file or this folder to students: it contains the answers.**

| | Lab 1 | Lab 2 |
|---|---|---|
| **Notebook** | [CNN: digit recognition](../../labs/07_Deep_Learning/Lab_01_CNN_Digit_Recognition.ipynb) | [RNN and LSTM: server load forecasting](../../labs/07_Deep_Learning/Lab_02_RNN_LSTM_Server_Load_Forecasting.ipynb) |
| **Full solution** | [open](Lab_01_CNN_Digit_Recognition_full_solution.ipynb) | [open](Lab_02_RNN_LSTM_Server_Load_Forecasting_full_solution.ipynb) |
| **Syllabus** | 7.2 convolution, pooling, CNN architecture | 7.3 RNN, vanishing gradients, LSTM (GRU in a question) |
| **Students write** | `conv2d`, `relu`, `max_pool` (numpy), `DigitCNN`, `train_model` (PyTorch) | `rnn_step`, `rnn_forward`, `lstm_step` (numpy), `make_windows`, `Forecaster`, `train_model` (PyTorch) |
| **Data** | scikit-learn's 1797 digits of 8 × 8 pixels (1400 train, 397 test) | 60 days of hourly CPU load of a web server (synthetic) |

Each lab is 75 minutes and 25 marks. Lab 1 needs `numpy`, `torch`, `scikit-learn`; Lab 2 `numpy`, `torch`. Colab has all three. Training runs on a laptop CPU; no GPU is needed.

## 1. The idea of the labs

First the operation by hand in numpy, so that nothing is hidden, then the same idea in PyTorch. The checks animate **the student's** run:

- `conv2d`: the kernel slides over the digit 7 and the student's output fills cell by cell; wrong cells are red;
- `max_pool`: each 2 × 2 block and the value the student kept;
- training: test accuracy after every epoch (the loader evaluates at the start of each epoch), the confusion matrix and the eight learned conv1 feature maps;
- `rnn_forward`: the hidden state column by column while a +1 and a −1 pass through;
- the memory race: the student's `rnn_step` and `lstm_step` get one +1, then 39 zeros;
- the forecaster: its prediction of the first five test days after every epoch.

## 2. Before the class

- [ ] Install `torch` on the lab computers **before** the class (a large download), or use Colab.
- [ ] Run both student notebooks once: only **TODO** boxes, no error.
- [ ] Revise: output size H − kh + 1; the four lines of a PyTorch training step.

## 3. Lab 1: CNN

| The check says | The student did |
|---|---|
| *You flipped the kernel … CNNs use the kernel as it is* | mathematical convolution |
| *… give an output of 3 × 3 … but yours is 5 × 5* | `np.zeros(image.shape)` |
| *That is the average; max pooling takes the largest value* | average pooling |
| *a leftover row is dropped* | ceil instead of floor for the output size |
| *The forward pass fails … flatten gives 16 · 2 · 2 = 64* | `nn.Linear(256, 10)` (forgot one pooling in the plan) |
| *x.flatten() also flattens the batch … Use x.flatten(1)* | `x.flatten()` |
| *In every batch: optimizer.zero_grad(), loss, loss.backward(), optimizer.step()* | no `zero_grad` (loss rises, 10 %) or no `step` (loss stays 2.30) |

Numbers: the network has 1,898 parameters (80 + 1,168 + 650). Loss 2.01 → 0.02; test accuracy 19 % before training, about **92 %** after 15 epochs. The training loss near 0 against 92 % on new digits is a good moment to recall overfitting from Chapter 6.

## 4. Lab 2: RNN and LSTM

| The check says | The student did |
|---|---|
| *You forgot the tanh* / *That is the sigmoid* | wrong activation |
| *The old state h is missing: Wh @ h is how the RNN remembers* | `tanh(Wx @ x + b)` |
| *The start state h0 is not part of the list* | appended h0 |
| *Every step started again from h0* | `rnn_step(x, h0, …)` in the loop |
| *The input gate is missing* / *The forget gate is missing* | `c = f*c + g` / `c = c + i*g` |
| *You forgot the tanh: h = o · tanh(c)* | `h = o * c` |
| *h and c are the wrong way round* | `return c, h` |
| *The last window 7, 8, 9 has no next value* | `range(len(series) − width + 1)` |
| *That is the last value inside the window* | target off by one |
| *Changing window 0 changed the forecast of window 1 … batch_first=True* | `nn.LSTM(1, hidden)` without `batch_first` |

Numbers: in the memory race the RNN state is 0.008 after 40 steps, the LSTM memory 0.945. The forecaster: 4,513 parameters; on the last 12 days it is off by about **4.0 %** CPU, against 5.8 % for "repeat the last hour" and 6.9 % for "repeat yesterday".

## 5. Marking

Lab 1: Part 1 (7), Part 2 (5), Part 3 (10), Q5 (3). Lab 2: Part 1 (7), Part 2 (7), Part 3 (8), Q5 (3). In a viva ask: *why is the output of conv2d smaller than the image?* or *which line of lstm_step lets the memory survive 40 steps?*

## 6. Changing the labs

Change `scripts/focused_labs/ch7/` (`lab1.py`, `lab2.py`, checks in `cnn.py` and `rnn.py`, shared helpers in `deep.py`, model code in `reference_*.py`) and run, from `scripts/`:

```bash
python focused_labs/build.py run ch7
```

The output must say *no errors* four times.

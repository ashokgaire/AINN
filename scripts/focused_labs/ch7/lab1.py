from parts import code, header, hints, md, question, stub, submission, task

NAME = "Lab_01_CNN_Digit_Recognition"
REF = "reference_cnn.py"

CLASS_STUB = '''class DigitCNN(nn.Module):
    """conv1 (1 -> 8, 3 x 3, padding 1), conv2 (8 -> 16, 3 x 3, padding 1), max pooling 2, fc (64 -> 10).
    forward: pool(relu(conv1)), pool(relu(conv2)), flatten, fc. Return the 10 scores."""

    def __init__(self):
        super().__init__()
        raise NotImplementedError

    def forward(self, x):
        raise NotImplementedError'''


def cells(solution):
    q = lambda label, text, answer: question(solution, label, text, answer)
    return [
        *header(1, "A convolutional network that reads handwritten digits",
                "A CNN does not look at the whole image at once. A small **kernel** slides over it and answers one "
                "question everywhere: *is there an edge here?* First you write that sliding window yourself with numpy, "
                "then **ReLU** and **max pooling**. Then you build the same idea in PyTorch, train it, and watch it learn "
                "to read 397 digits it has never seen.",
                [("0–5 min", "The data", "nothing: look"),
                 ("5–25 min", "**Part 1** Convolution", "`conv2d`"),
                 ("25–40 min", "**Part 2** ReLU and max pooling", "`relu`, `max_pool`"),
                 ("40–72 min", "**Part 3** A CNN in PyTorch, and training", "`DigitCNN`, `train_model`"),
                 ("72–75 min", "Finish", "your summary")],
                colab_note="\n\nThis lab needs `torch` and `scikit-learn`. Colab has both; on your own computer: `pip install torch scikit-learn`."),

        md("""---
## The data (0–5 min)

1797 handwritten digits, each 8 × 8 pixels with values from 0 (white) to 1 (black). `digits()` returns `images` (1797 × 8 × 8) and `labels` (0 … 9). The first 1400 are for training, the last 397 for testing."""),
        code('''images, labels = digits()
print(images.shape, labels[:10])
show_digit(7)'''),

        # ---------------------------------------------------------------- Part 1
        md("""---
## Part 1: Convolution (5–25 min)

A **kernel** is a small matrix of weights, for example 3 × 3. It slides over the image; at every position it multiplies the pixels under it with its weights and adds everything up. The result is one number of the **feature map**.

**The steps** (no padding, stride 1)

1. Kernel size kh × kw. The output has (H − kh + 1) rows and (W − kw + 1) columns.
2. For every output position (r, c): take the window `image[r : r+kh, c : c+kw]`.
3. Multiply the window with the kernel element by element and add up: that is `out[r, c]`.

*Exam trace*: image row `[1 2 3 / 4 5 6 / 7 8 9]`, kernel `[1 0 / 0 −1]` → out[0, 0] = 1·1 + 2·0 + 4·0 + 5·(−1) = −4.

Deep-learning libraries do **not** flip the kernel (strictly this is cross-correlation). Do not flip it either.

**Rule for your code**: `conv2d(image, kernel)` takes two 2-D numpy arrays and returns a 2-D numpy array. Write the two loops yourself; do not use a library convolution."""),
        task(solution, "# Part 1: write conv2d. Then run this cell.\nimport numpy as np",
             stub("conv2d", "image, kernel", "Slide the kernel over the image (no padding, stride 1). Each output = sum of image window * kernel."),
             REF, ["conv2d"], "check_conv2d(conv2d)"),
        hints("""`kh, kw = kernel.shape`, then `out = np.zeros((image.shape[0] - kh + 1, image.shape[1] - kw + 1))`.""",
              """Inside `for r in range(...)` and `for c in range(...)`: `out[r, c] = np.sum(image[r:r + kh, c:c + kw] * kernel)`."""),
        code("show_feature_maps(conv2d)"),
        q("Q1 · explain.", "Play the animation. Where does the vertical-edge kernel give large positive numbers, where large negative ones, and where 0? Then look at the four feature maps: which kernel sees the long stroke of the 7 best, and which one only makes the digit smoother?",
          "The kernel is +1 on its left column and −1 on its right column. It gives large positive numbers where the left of the window is darker than the right (the right edge of a stroke), large negative numbers where the right is darker (the left edge), and 0 on white paper or inside an even stroke. The diagonal kernel answers most strongly along the slanted stroke of the 7, the horizontal-edge kernel along the top bar; the blur kernel only averages, so it shows a smoother, smaller 7 and finds no edges."),

        # ---------------------------------------------------------------- Part 2
        md("""---
## Part 2: ReLU and max pooling (25–40 min)

**ReLU** keeps what the kernel found and drops the rest: ReLU(x) = max(0, x).

**Max pooling** makes the map smaller and less sensitive to small shifts:

1. Cut the map into blocks of size × size that do not overlap (stride = size).
2. Every block gives one number: its **largest** value.
3. The output has H // size rows and W // size columns; a leftover row or column is dropped.

*Exam trace*: `[[1 3 2 0] [4 2 1 1] [0 0 5 6] [1 2 7 8]]` with size 2 → `[[4 2] [2 8]]`.

**Rule for your code**: both functions take and return numpy arrays; `max_pool(fmap, size=2)`."""),
        task(solution, "# Part 2: write relu and max_pool. Then run this cell.\nimport numpy as np",
             stub("relu", "x", "max(0, x) for every element.") + "\n\n\n" +
             stub("max_pool", "fmap, size=2", "The largest value of every size x size block. Blocks do not overlap (stride = size)."),
             REF, ["relu", "max_pool"], "check_pooling(relu, max_pool)"),
        hints("""`relu` is one line: `np.maximum(0, x)`. For `max_pool`: `out = np.zeros((fmap.shape[0] // size, fmap.shape[1] // size))`.""",
              """`out[r, c] = fmap[r * size:(r + 1) * size, c * size:(c + 1) * size].max()`."""),
        q("Q2 · calculate.", "Without code: an 8 × 8 image goes through a 3 × 3 convolution with padding 1 (the output keeps the size), then 2 × 2 max pooling, then again conv with padding 1 and pooling. What is the size after each step? If the first convolution has 8 kernels and the second 16, how many numbers reach the last layer?",
          "8 × 8 → conv (padding 1) 8 × 8 → pool 4 × 4 → conv 4 × 4 → pool 2 × 2. With 16 kernels in the second convolution there are 16 maps of 2 × 2, so 16 · 2 · 2 = 64 numbers reach the last layer."),

        # ---------------------------------------------------------------- Part 3
        md("""---
## Part 3: A CNN in PyTorch, and training (40–72 min)

PyTorch has all of this ready, and it computes the gradients for you. The plan for the network:

| Layer | Output for one digit | Parameters |
|---|---|---|
| input | 1 × 8 × 8 | |
| `conv1 = nn.Conv2d(1, 8, kernel_size=3, padding=1)`, ReLU, pool | 8 × 4 × 4 | 8 · (9 + 1) = 80 |
| `conv2 = nn.Conv2d(8, 16, kernel_size=3, padding=1)`, ReLU, pool | 16 × 2 × 2 | 16 · (8 · 9 + 1) = 1168 |
| flatten | 64 | |
| `fc = nn.Linear(64, 10)` | 10 scores | 64 · 10 + 10 = 650 |

`pool = nn.MaxPool2d(2)` has no parameters, so you can use one for both. A batch has the shape (batch, 1, 8, 8); `x.flatten(1)` keeps the batch dimension.

**The training loop** (the four lines of every PyTorch training)

1. `optimizer = torch.optim.Adam(model.parameters(), lr=lr)` and `loss_fn = nn.CrossEntropyLoss()` (it applies softmax itself, so the network returns raw scores).
2. For every epoch, for every batch `images, labels` from the `loader`:
   1. `optimizer.zero_grad()`: forget the gradients of the last batch,
   2. `loss = loss_fn(model(images), labels)`: forward pass,
   3. `loss.backward()`: backpropagation,
   4. `optimizer.step()`: update the weights.
3. Note the mean loss of the epoch: add `loss.item() * len(labels)`, divide by the number of digits.

**Rule for your code**: the layers must be called `conv1`, `conv2`, `pool` and `fc`. `train_model(model, loader, epochs=15, lr=0.01)` returns the list of the mean losses, one per epoch."""),
        task(solution, "# Part 3a: write the class DigitCNN. Then run this cell.\nimport torch\nfrom torch import nn",
             CLASS_STUB, REF, ["DigitCNN"], "check_model(DigitCNN)"),
        hints("""In `__init__`, after `super().__init__()`: `self.conv1 = nn.Conv2d(1, 8, kernel_size=3, padding=1)`, and so on for `conv2`, `pool`, `fc`.""",
              """`forward`: `x = self.pool(torch.relu(self.conv1(x)))`, the same with `conv2`, then `x = x.flatten(1)` and `return self.fc(x)`."""),
        task(solution, "# Part 3b: write train_model. Then run this cell (it trains for about half a minute).\nimport torch\nfrom torch import nn",
             stub("train_model", "model, loader, epochs=15, lr=0.01", "Adam and cross-entropy. Return the mean loss of every epoch."),
             REF, ["train_model"], "check_training(DigitCNN, train_model)"),
        hints("""Before the epochs: `optimizer`, `loss_fn`, `losses = []`. In every epoch: `total, count = 0.0, 0`, and after the batches `losses.append(total / count)`.""",
              """Forgetting `optimizer.zero_grad()` adds up the gradients of all batches; the steps get bigger and bigger. Try it once and run the check."""),
        q("Q3 · explain.", "Play the chart. How good is the network after one epoch, and after 15? Read the confusion matrix: which digit is confused most often, and with which? Look at the eight feature maps of conv1: what do they look like?",
          "Before training it guesses (about 10%); after the first epoch it already reads most digits, and after 15 epochs it reads more than 90% of the 397 new digits (about 92%), while the training loss is almost 0. The confusion matrix is almost all diagonal; the few mistakes are between similar shapes (for example 8 with 1 or 9, 3 with 9 or 5; the exact pair is in the student's output). The conv1 maps look like the digit traced by different edge detectors: some light up on one side of the strokes, some on the strokes, some on the background, like the hand-made kernels of Part 1, but learned."),
        q("Q4 · compare.", "A fully connected network (64 inputs → 32 hidden → 10) would also work here. Why are CNNs used for real photos of 224 × 224 × 3 pixels? Give two reasons with numbers.",
          "Weight sharing: one 3 × 3 × 3 kernel has 27 weights, used at every position, while one fully connected neuron on a 224 × 224 × 3 photo needs 150,528 weights; a hidden layer of 1000 neurons would already have about 150 million. Locality and translation: an edge kernel finds an edge wherever it is, and pooling makes the answer barely change when the object moves a few pixels; a fully connected network must learn every position again."),

        # ---------------------------------------------------------------- Finish
        md("---\n## Finish (72–75 min)"),
        q("Q5 · conclude.", "In three sentences, explain to a classmate who missed the lecture what a convolution layer, a pooling layer and the last Linear layer each do in your DigitCNN. Use the sizes from your network.",
          "conv1 slides 8 learned 3 × 3 kernels over the 8 × 8 digit and gives 8 feature maps that show where each pattern (edge, corner) is; ReLU keeps only the positive answers. Max pooling halves every map (8 × 8 → 4 × 4, later 4 × 4 → 2 × 2) by keeping the strongest answer of each 2 × 2 block, so the network becomes smaller and less sensitive to small shifts. After the second conv and pooling, 16 maps of 2 × 2 = 64 numbers go into the Linear layer, which turns them into 10 scores, one per digit; the largest score is the answer."),
        submission([("Part 1: conv2d works (Done), Q1", 7),
                    ("Part 2: relu and max_pool work (Done), Q2", 5),
                    ("Part 3: DigitCNN and train_model work (Done), Q3, Q4", 10),
                    ("Q5: summary with your sizes", 3)]),
    ]

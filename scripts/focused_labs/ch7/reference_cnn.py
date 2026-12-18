import numpy as np
import torch
from torch import nn


def conv2d(image, kernel):
    """Slide the kernel over the image (no padding, stride 1). Each output = sum of image window * kernel."""
    kh, kw = kernel.shape
    out_h, out_w = image.shape[0] - kh + 1, image.shape[1] - kw + 1
    out = np.zeros((out_h, out_w))
    for r in range(out_h):
        for c in range(out_w):
            out[r, c] = np.sum(image[r:r + kh, c:c + kw] * kernel)
    return out


def relu(x):
    return np.maximum(0, x)


def max_pool(fmap, size=2):
    """The largest value of every size x size block. Blocks do not overlap (stride = size)."""
    out_h, out_w = fmap.shape[0] // size, fmap.shape[1] // size
    out = np.zeros((out_h, out_w))
    for r in range(out_h):
        for c in range(out_w):
            out[r, c] = fmap[r * size:(r + 1) * size, c * size:(c + 1) * size].max()
    return out


class DigitCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 8, kernel_size=3, padding=1)    # 1 x 8 x 8  -> 8 x 8 x 8
        self.conv2 = nn.Conv2d(8, 16, kernel_size=3, padding=1)   # 8 x 4 x 4  -> 16 x 4 x 4
        self.pool = nn.MaxPool2d(2)                               # halves height and width
        self.fc = nn.Linear(16 * 2 * 2, 10)                       # 64 numbers -> 10 classes

    def forward(self, x):
        x = self.pool(torch.relu(self.conv1(x)))                  # 8 x 4 x 4
        x = self.pool(torch.relu(self.conv2(x)))                  # 16 x 2 x 2
        x = x.flatten(1)                                          # 64
        return self.fc(x)                                         # 10 scores (logits)


def train_model(model, loader, epochs=15, lr=0.01):
    """Adam and cross-entropy. Return the mean loss of every epoch."""
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    loss_fn = nn.CrossEntropyLoss()
    losses = []
    for _ in range(epochs):
        model.train()
        total, count = 0.0, 0
        for images, labels in loader:
            optimizer.zero_grad()                 # 1. forget the old gradients
            loss = loss_fn(model(images), labels) # 2. forward and loss
            loss.backward()                       # 3. backpropagation
            optimizer.step()                      # 4. update the weights
            total += loss.item() * len(labels)
            count += len(labels)
        losses.append(total / count)
    return losses

"""Recompute every number quoted in the Chapter 6/7 refinement slides and the past-paper answers.

Run: python3 check_exam_numbers.py   (standard library only; exits non-zero on a mismatch)
"""

import heapq
import math
import sys

FAIL = []


def check(name, got, want, tol=5e-4):
    ok = abs(got - want) <= tol if isinstance(want, float) else got == want
    if not ok:
        FAIL.append(f"{name}: got {got!r}, expected {want!r}")


sig = lambda z: 1 / (1 + math.exp(-z))

# Perceptron on AND: w = (0.3, -0.1), b = -0.2, eta = 0.1, step(z) = 1 if z >= 0
w1, w2, b = 0.3, -0.1, -0.2
for epoch in range(1, 10):
    errors = 0
    for (x1, x2), t in [((0, 0), 0), ((0, 1), 0), ((1, 0), 0), ((1, 1), 1)]:
        z = round(w1 * x1 + w2 * x2 + b, 6)
        e = t - (1 if z >= 0 else 0)
        if e:
            errors += 1
            w1, w2, b = round(w1 + 0.1 * e * x1, 6), round(w2 + 0.1 * e * x2, 6), round(b + 0.1 * e, 6)
    if not errors:
        break
check("perceptron epochs", epoch, 4)
check("perceptron weights", (w1, w2, b), (0.2, 0.1, -0.3))

# Backprop 2-2-1
z1, z2 = 0.2 + 0.1, -0.3 + 0.1
h1, h2 = sig(z1), sig(z2)
y = sig(0.5 * h1 - 0.4 * h2 + 0.2)
do = (y - 1) * y * (1 - y)
d1, d2 = do * 0.5 * h1 * (1 - h1), do * -0.4 * h2 * (1 - h2)
check("bp h1", h1, 0.5744); check("bp h2", h2, 0.4502); check("bp y", y, 0.5762)
check("bp loss", 0.5 * (1 - y) ** 2, 0.0898); check("bp delta_o", do, -0.1035)
check("bp delta1", d1, -0.0126); check("bp delta2", d2, 0.0102)
v1, v2, c = 0.5 - 0.5 * do * h1, -0.4 - 0.5 * do * h2, 0.2 - 0.5 * do
check("bp v1", v1, 0.5297); check("bp v2", v2, -0.3767); check("bp c", c, 0.2517)
w11, w12, b1, b2 = 0.2 - 0.5 * d1, -0.3 - 0.5 * d2, 0.1 - 0.5 * d1, 0.1 - 0.5 * d2
check("bp w11", w11, 0.2063); check("bp w12", w12, -0.3051); check("bp b1", b1, 0.1063); check("bp b2", b2, 0.0949)
y2 = sig(v1 * sig(w11 + b1) + v2 * sig(w12 + b2) + c)
check("bp y after", y2, 0.5961); check("bp loss after", 0.5 * (1 - y2) ** 2, 0.0816)

# Loss-role table
for p, mse, dmse, ce in [(0.9, 0.005, -0.009, 0.105), (0.5, 0.125, -0.125, 0.693), (0.01, 0.490, -0.0098, 4.605)]:
    check(f"mse {p}", 0.5 * (1 - p) ** 2, mse, 1e-3)
    check(f"dmse {p}", (p - 1) * p * (1 - p), dmse, 1e-4)
    check(f"ce {p}", -math.log(p), ce, 1e-3)

# Three-class confusion matrix
M = [[150, 25, 15], [20, 130, 30], [10, 35, 155]]
n = sum(map(sum, M))
check("cm total", n, 570); check("cm accuracy", 435 / 570, 0.763)
want = {0: (0.833, 0.789, 0.811), 1: (0.684, 0.722, 0.703), 2: (0.775, 0.775, 0.775)}
for k in range(3):
    P = M[k][k] / sum(M[i][k] for i in range(3)); R = M[k][k] / sum(M[k]); F = 2 * P * R / (P + R)
    for name, got, exp in zip("PRF", (P, R, F), want[k]):
        check(f"cm class {k} {name}", got, exp)
check("cm B misses", M[1][0] + M[1][2], 50); check("cm wrongly B", M[0][1] + M[2][1], 60)

# k-means (T1..T6, start (1,1), (2,1))
pts = [(1, 1), (2, 1), (1, 3), (5, 4), (6, 5), (4, 6)]
cent = [(1, 1), (2, 1)]
history = []
for _ in range(5):
    groups = [[], []]
    for p in pts:
        groups[min((0, 1), key=lambda j: math.dist(p, cent[j]))].append(p)
    cent = [tuple(sum(c) / len(g) for c in zip(*g)) for g in groups]
    history.append(cent)
check("kmeans iter1", [tuple(round(v, 3) for v in c) for c in history[0]], [(1.0, 2.0), (4.25, 4.0)])
check("kmeans iter2", [tuple(round(v, 2) for v in c) for c in history[1]], [(1.33, 1.67), (5.0, 5.0)])
check("kmeans converged", history[1], history[2])

# Cross-validation mean / sd
f = [0.71, 0.68, 0.74, 0.66, 0.71]
mean = sum(f) / 5
check("cv mean", mean, 0.70, 1e-9); check("cv sd", math.sqrt(sum((x - mean) ** 2 for x in f) / 5), 0.03, 3e-3)

# GA x^2
pop = [13, 24, 8, 19]
fit = [x * x for x in pop]
check("ga sum", sum(fit), 1170)
kids = [int("01101"[:4] + "11000"[4:], 2), int("11000"[:4] + "01101"[4:], 2),
        int("11000"[:2] + "10011"[2:], 2), int("10011"[:2] + "11000"[2:], 2)]
check("ga children", kids, [12, 25, 27, 16]); check("ga new sum", sum(k * k for k in kids), 1754)

# Minimax / alpha-beta on the past-paper tree
tree = ("MAX", [("MIN", [("MAX", [5, 2]), ("MAX", [7, 2])]),
                ("MIN", [("MAX", [2, 1]), ("MAX", [8, 2]), ("MAX", [6, 3])]),
                ("MIN", [("MAX", [5, 1]), ("MAX", [4, 3])])])
seen = []


def ab(node, a, bt):
    if isinstance(node, int):
        seen.append(node); return node
    kind, kids_ = node
    v = -math.inf if kind == "MAX" else math.inf
    for child in kids_:
        cv = ab(child, a, bt)
        if kind == "MAX":
            v = max(v, cv); a = max(a, v)
        else:
            v = min(v, cv); bt = min(bt, v)
        if a >= bt:
            break
    return v


check("alphabeta root", ab(tree, -math.inf, math.inf), 5)
check("alphabeta leaves", seen, [5, 2, 7, 2, 1, 5, 1])

# Bayes (Janakpur) and the alarm network
pb, ps_b, ps_nb = 1 / 29, 7 / 19, 1 / 19
check("bayes posterior", ps_b * pb / (ps_b * pb + ps_nb * (1 - pb)), 0.2, 1e-12)
check("alarm joint", 0.90 * 0.70 * 0.001 * 0.999 * 0.998, 0.000628, 1e-6)

# A* vs greedy on the small graph
G = {"S": {"A": 1, "B": 4}, "A": {"B": 2, "G": 12}, "B": {"G": 5}, "G": {}}
H = {"S": 7, "A": 6, "B": 4, "G": 0}


def search(greedy):
    pq, done = [(H["S"], 0, "S", "S")], set()
    while pq:
        _, g, n, path = heapq.heappop(pq)
        if n == "G":
            return path, g
        if n in done:
            continue
        done.add(n)
        for m, cost in G[n].items():
            heapq.heappush(pq, (H[m] if greedy else g + cost + H[m], g + cost, m, path + m))


check("astar", search(False), ("SABG", 8)); check("greedy", search(True), ("SBG", 9))

# Chapter 7: shapes, LoRA, GAN, receptive field
check("we7.2 total", 16 * (25 + 1) + 32 * (16 * 9 + 1) + 800 * 128 + 128 + 128 * 10 + 10, 108874)
check("cnn structure fc", 8 * 8 * 32 * 128 + 128, 262272)
lora = 16 * (2 * (896 + 896) + 2 * (896 + 128) + 3 * (896 + 4864))
check("lora per block", lora, 366592); check("lora total", 24 * lora, 8798208)
check("gan LD", -(math.log(0.9) + math.log(0.8)), 0.329); check("gan LG", -math.log(0.2), 1.609)
rf, jump = 1, 1
for k, s in [(3, 1), (2, 2), (3, 1), (2, 2)]:
    rf, jump = rf + (k - 1) * jump, jump * s
check("receptive field", rf, 10)
check("dqn target", 1 + 0.9 * 2.0, 2.8, 1e-12)
check("we7.1 reading", 64 * (3 * 25 + 1), 4864)

if FAIL:
    print("\n".join(FAIL)); sys.exit(1)
print("All exam numbers check out.")

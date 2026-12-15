"""One scalar check per procedure. Run from the repository root.
The reference path uses arithmetic, combinatorics and linear algebra.
Only evaluate() imports the system under test. See VALIDATION.md.
"""

from math import (
    sqrt,
    exp,
    log,
    comb,
    cos,
    sin,
    pi,
    tau,
    radians,
    atan2,
    hypot,
    acos,
    fsum,
    atan,
    lgamma,
    erfc,
    gamma,
)
from statistics import NormalDist, mean, variance, median
from itertools import combinations, accumulate
from collections import Counter
from pathlib import Path
import csv
import inspect
import numpy as np

pages = [
    21,
    23,
    25,
    26,
    27,
    28,
    29,
    31,
    33,
    35,
    37,
    39,
    40,
    42,
    44,
    45,
    46,
    48,
    50,
    51,
    54,
    55,
    57,
    59,
    60,
    61,
    63,
    65,
    67,
    69,
    71,
    73,
    74,
    75,
    76,
    78,
    79,
    81,
    83,
    85,
    86,
    88,
    89,
    91,
    93,
    94,
    95,
    96,
    97,
    98,
    99,
    101,
    102,
    104,
    106,
    107,
    108,
    109,
    110,
    112,
    114,
    116,
    118,
    120,
    121,
    122,
    123,
    124,
    126,
    128,
    129,
    130,
    131,
    133,
    135,
    137,
    139,
    142,
    145,
    148,
    151,
    153,
    155,
    156,
    158,
    160,
    161,
    164,
    165,
    166,
    168,
    169,
    171,
    172,
    174,
    176,
    177,
    178,
    180,
    182,
]
cases = []


def add(
    i, printed, ref, args, scope="input", note="", field="statistic", different=False
):
    assert i == len(cases) + 1
    cases.append((i, str(printed), float(ref), args, scope, note, field, different))


R = "moments"
A = "adapted"


def sample(n, m, v=1):
    h = sqrt(v * (n - 1) / 2)
    return [m - h, m + h] + [m] * (n - 2)


def paired(n, r):
    a = np.array(sample(n, 0))
    return a, a * r + np.roll(a, 2) * sqrt(1 - r * r)


def fisher_z(r):
    return log((1 + r) / (1 - r)) / 2


def pearson(t, correct=0):
    n = sum(map(sum, t))
    total = 0
    for row in t:
        for cell, col in zip(row, zip(*t)):
            e = sum(col) * sum(row) / n
            total += max(abs(cell - e) - correct, 0) ** 2 / e
    return total


def ranks(x):
    return [1 + sum(y < t for y in x) + (sum(y == t for y in x) - 1) / 2 for t in x]


def signed(x):
    d = [t for t in x if t]
    return min(
        sum(r for r, t in zip(ranks(list(map(abs, d))), d) if s * t > 0)
        for s in [-1, 1]
    )


def u(x, y):
    return sum(int(a > b) + 0.5 * int(a == b) for a in x for b in y)


def rs(x, y):
    return u(x, y) + len(x) * (len(x) + 1) / 2


add(1, "1.8", 0.6 * 3, (sample(9, 4.6), 1, 4), R)
add(2, "-0.833", -0.5 * 12 / (5 * 1.4405), (sample(9, 1.2), sample(16, 1.7), 1.4405), R)
add(
    3,
    "2.98",
    0.04 / sqrt(0.024**2 / 13 + 0.033**2 / 8),
    (sample(13, 80.02), sample(8, 79.98), 0.024, 0.033),
    R,
)
add(
    4,
    "-2.1",
    -10 / 5,
    (40, 100, 0.5),
    note="Null variance 25. The sample variance convention alone does not explain the printed value.",
)
p = 70 / 2120
add(
    5,
    "-6.93",
    (3 / 952 - 67 / 1168) / sqrt(p * (1 - p) * 2120 / (952 * 1168)),
    (3, 952, 67, 1168),
    A,
    "Nearest integer counts implied by reported rates. Pooled variance.",
)
add(
    6,
    "2.40",
    (952 * 30 - 1168 * 22) / sqrt(952 * 900 + 1168 * 484),
    (952, 1168, 22, 30),
    note="Full precision rates.",
)
add(7, "-2.7", -0.9 * 3, (sample(9, 3.1), 4), R)
add(
    8,
    ".798",
    3.08 * sqrt(12 / (112.25 + 66.64)),
    (sample(12, 31.75, 112.25), sample(12, 28.67, 66.64)),
    R,
)
add(
    9,
    "5.72",
    925.6 / sqrt(6328.67 / 4 + 221661.3 / 9),
    (sample(4, 3166, 6328.67), sample(9, 2240.4, 221661.3)),
    R,
)
add(10, "-.11", -sqrt(10) / 29, (sample(10, -0.1, 2.9**2), [0] * 10), R)
xx, yy, xy = 12 * 49068 - 766**2, 12 * 246100 - 1700**2, 12 * 109380 - 766 * 1700
add(
    11,
    "6.86",
    xy * sqrt(10 / (xx * yy - xy**2)),
    paired(12, xy / sqrt(xx * yy)),
    R,
    "Correlation from uncentred sums. Scale-free slope t.",
)
add(12, "1.35", 1.28 / sqrt(1 - 0.32**2), paired(18, 0.32), R)
add(13, "1.94", log(7 / 3) * sqrt(21) / 2, (0.75, 24, 0.5))
add(14, ".8985", (fisher_z(0.5) - fisher_z(0.3)) * sqrt(800 / 57), (0.5, 28, 0.3, 35))
add(15, "32.0", 24 * 12 / 9, (sample(25, 70, 12), 9), R)
add(
    16,
    "4.14",
    0.36 / 0.087,
    (sample(6, 0, 0.36), sample(4, 0, 0.087)),
    R,
    "Larger variance first.",
)
x, y = paired(6, 0.811)
add(
    17,
    ".796",
    3.14 / sqrt(5.14**2 - 4 * 0.811**2 * 4.14),
    (x * sqrt(4.14), y),
    R,
    "Ratio and correlation as printed.",
)
S = np.array([[19, -6, 1], [-6, 30, -7], [1, -7, 18]])
d = np.array([2.5, 2, 1])
L = np.linalg.cholesky(S / 2).T
add(
    18,
    "3.60",
    4.8 * d @ np.linalg.solve(S, d),
    (np.vstack([L, -L]) + d, np.zeros((4, 3))),
    R,
    "Pooled scatter and mean difference. F scale.",
)
add(
    19,
    "2.515",
    1.32 + 2 * 0.972 - 0.749,
    ([6, 6, 7], [[7, 8, 6], [4.5, 6, 5]], [1.32, 0.972, 0.749]),
    field="statistic.0",
    note="Absolute distance to group A.",
)
x = np.repeat(np.arange(-4, 7), [1, 9, 4, 47, 26, 3, 86, 5, 3, 1, 5])
assert [sum(x**i) for i in range(5)] == [190, 151, 805, 1837, 10753]
n = len(x)
m2, m3, m4 = [sum((v - 151 / 190) ** i for v in x) / n for i in [2, 3, 4]]
g1 = sqrt(n * (n - 1)) / (n - 2) * m3 / m2**1.5
g2 = (n - 1) * ((n + 1) * m4 / m2**2 - 3 * (n - 1)) / ((n - 2) * (n - 3))
add(
    20,
    ".449",
    n * (4 * g1 * g1 + g2 * g2) / 24,
    (x,),
    R,
    "Example A. Integer solution to four power sums.",
)
add(21, ".882", 149 / 169, ([326, 177, 176, 157], True))
add(
    22,
    "37",
    44.17 * 9 / (2 * 5.36),
    ([sample(4, m, 5.36 / 9) for m in sample(3, 0, 44.17 / 8)],),
    R,
    "Between and total sums of squares.",
)
add(23, "1.23", 6 / sqrt((24 * 105 - 36) / 104), ([[30, 15], [9, 51]],))
add(24, "32", 288 / 9, (sample(25, 71, 12), 9), R)
add(25, "3.25", 13 / 4, (13, 3))
means = [1505, 1528, 1564, 1498, 1600, 1470]
add(
    26,
    "2.01",
    6 * 27.5**2 / variance(means),
    ([sample(5, m, 2451) for m in means], 1500),
    R,
    "Part b. Uses six printed means.",
)
ms = 0.10115 / 9
add(
    27,
    ".646",
    0.055**2 * 2 / ms,
    ([sample(4, m, ms) for m in [2.070, 2.015, 2.595]], [1, -1, 0]),
    A,
    "First contrast. Balanced API uses 4 per group in place of 6,4,2. Original F = .055^2/(MS*(1/6+1/4)).",
)
add(
    28,
    "35.8",
    562.6 - 526.8,
    (
        [
            sample(5, m, v)
            for m, v in zip(
                [534, 536.4, 562.6, 549.4, 526.8], [406, 574.8, 636.8, 159.3, 943.2]
            )
        ],
    ),
    R,
    "Largest mean difference.",
    "statistic.2.4",
)
add(
    29,
    "1.47",
    25 / 17,
    ([sample(8, m, w * w / 14) for m, w in zip([4.75, 4.625, 7.75], [7, 6, 4])],),
    R,
    "Ranges and means.",
)
ss = [261, 586, 292.6, 320.4, 556.4]
add(
    30,
    "2.72",
    10.5 * sqrt(225 / sum(ss)),
    ([sample(10, m, v / 9) for m, v in zip([14.5, 25, 15.7, 18.1, 21.9], ss)],),
    R,
    "First control contrast. Residual df 45 versus printed divisor 27.",
    "statistic.0",
)
v = [6.33, 1.33, 4.33, 4.33]
df = [2, 2, 2, 3]
vp = sum(a * b for a, b in zip(v, df)) / 9
add(
    31,
    "1.131",
    sum(b * log(vp / a) for a, b in zip(v, df)) / (1 + (11 / 6 - 1 / 9) / 9),
    ([sample(b + 1, 0, a) for a, b in zip(v, df)],),
    R,
    "Corrected Bartlett statistic versus raw M.",
    different=True,
)
add(32, "2.59", 36.27 / 14, ([sample(30, 0, v) for v in [16.72, 36.27, 14, 15.91]],), R)
a = sqrt((3 * 6328.67 - 171**2 / 2) / 2)
add(
    33,
    "2.15",
    171 / sqrt(6328.67),
    ([-85.5, -a, a, 85.5],),
    R,
    "First sample. Range and variance.",
)
add(34, ".302", 51 / 169, ([sample(10, 0, v) for v in [26, 51, 40, 24, 28]],), R)
counts = [5, 14, 24, 57, 111, 197, 278, 378, 418, 461, 433, 413, 358, 219]
cdf = [
    0.004,
    0.009,
    0.055,
    0.125,
    0.231,
    0.365,
    0.510,
    0.648,
    0.765,
    0.854,
    0.915,
    0.954,
    0.976,
    0.989,
]
add(
    35,
    ".332",
    max(
        max(f - (c - h) / 3366, c / 3366 - f)
        for c, h, f in zip(accumulate(counts), counts, cdf)
    ),
    (np.repeat(np.arange(14), counts), lambda t: np.asarray(cdf)[t.astype(int)]),
    A,
    "Two empirical step limits versus right limits only. Discrete grid, continuous KS probability inapplicable.",
    different=True,
)
x = [0.6, 1.2, 1.6, 1.7, 1.7, 2.1, 2.8, 2.9, 3, 3.2]
y = [2.1, 2.3, 3, 3.1, 3.2, 3.2, 3.5, 3.8, 4.6, 7.2]
add(
    36,
    ".053",
    max(abs(sum(a <= t for a in x) - sum(b <= t for b in y)) for t in x + y) / 10,
    (x, y),
    note="Empirical counts at common thresholds versus cumulative shares of values.",
    different=True,
)
add(37, "5.0", 100 / 20, ([25, 17, 15, 23, 24, 16], [20] * 6))
add(
    38,
    "13.6",
    sum(t * t for t in [5, 12, 18, 19]) / 13.5 - 54,
    ([5, 12, 18, 19],),
    note="Mean 54/4=13.5. Printed mean 11.",
)
weights = [comb(16, a) * comb(8, 11 - a) for a in range(3, 12)]
add(
    39,
    ".156",
    sum(w for w in weights if w <= weights[6]) / sum(weights),
    ([[9, 2], [7, 6]],),
    note=f"Two-sided Fisher p. Right tail {sum(weights[6:]) / sum(weights):.7f}.",
    field="p",
    different=True,
)
for i, t, k in [
    (40, [[15, 85], [4, 77]], "4.79"),
    (41, [[14, 22], [18, 16], [8, 2]], "5.495"),
]:
    add(
        i,
        k,
        pearson(t, 0.5 if i == 40 else 0),
        (t,),
        different=i == 40,
        note="Yates versus n-1 multiplier." if i == 40 else "",
    )
t = (
    [[1, 1, 1, 0]] * 3
    + [[1, 1, 0, 1]] * 2
    + [[1, 0, 1, 1]]
    + [[1, 1, 0, 0]] * 3
    + [[1, 0, 1, 0]] * 2
    + [[1, 0, 0, 0]]
)
add(
    42,
    "12.51",
    3 * (4 * 253 - 29**2) / (4 * 29 - 75),
    (t,),
    R,
    "Column sums and second moment of row totals.",
)
for i, t, k in [
    (43, [[50, 47, 56], [5, 14, 8]], "4.84"),
    (44, [[32, 14, 6], [12, 22, 9]], "10.67"),
]:
    add(i, k, pearson(t), (t,))
x = [28, 18, 24, 30, 40, 36, 15, 42, 23, 48]
add(
    45,
    "4",
    sum(t > 28 for t in x),
    (x, 28),
    note="Positive count versus smaller count. Units of .01.",
    different=True,
)
add(
    46,
    "3",
    sum(
        a > b
        for a, b in zip(
            [19, 22, 18, 17, 120, 14, 9, 13, 26, 66],
            [21, 27, 15, 18, 40, 8, 14, 28, 30, 68],
        )
    ),
    ([19, 22, 18, 17, 120, 14, 9, 13, 26, 66], [21, 27, 15, 18, 40, 8, 14, 28, 30, 68]),
    note="Units of .01.",
)
add(
    47,
    "17",
    signed([a - 28 for a in x]),
    (x, 28),
    note="Integer hundredths preserve ties.",
)
d = [-4, -68, 0, -4, -1, -21, -2, -2, -24, 3, -3, -1, 2, -3]
add(48, "11", signed(d), (d, [0] * 14), R, "Scaled paired differences.")
x = [11.21, 11.79, 12.66, 13.20, 13.37]
y = [10.19, 10.34, 11.40, 11.46, 12.10]
add(49, "21", u(x, y), (x, y), note="First group U. Complement 4.")
add(
    50,
    ".53",
    pearson([[9, 6], [6, 9]]),
    ([1] * 9 + [-1] * 6, [1] * 6 + [-1] * 9),
    R,
    "Uncorrected versus continuity corrected.",
    different=True,
)
a, b = [20, 30, 25, 40, 30], [25, 35, 30, 45, 32]
add(
    51,
    ".2041",
    pearson([a, b]),
    ([[1] * h + [-1] * l + [0] * 5 for h, l in zip(a, b)],),
    A,
    "Added 25 median ties to realize the table. Ties then omitted.",
)
x = [50.5, 37.5, 49.8, 56, 42, 56, 50, 54, 48]
y = [57, 52, 51, 44.2, 55, 62, 59, 45.2, 53.5, 44.4]
add(52, "77", rs(x, y), (x, y))

labels = "xyyyyyxxyxxxxxxyxyyy"
x, y = ([i for i, c in enumerate(labels) if c == l] for l in "xy")
order = [1, 4, 5, 8, 9, 12, 13, 16, 17, 20, 19, 18, 15, 14, 11, 10, 7, 6, 3, 2]
add(
    53,
    "134",
    sum(order[i] for i in x),
    (x, y),
    A,
    "Rx. Distinct positions break ties in printed order.",
)
g = [
    [1.7, 1.9, 6.1, 12.5, 16.5, 25.1, 30.5, 42.1, 82.5],
    [13.6, 19.8, 25.2, 46.2, 46.2, 61.1],
    [13.4, 20.9, 25.1, 29.7, 46.9],
]
r = ranks(sum(g, []))
add(
    54,
    "2.15",
    19
    * sum(
        len(v) * (mean(r[sum(map(len, g[:j])) : sum(map(len, g[: j + 1]))]) - 10.5) ** 2
        for j, v in enumerate(g)
    )
    / sum((a - 10.5) ** 2 for a in r),
    (g,),
    note="Tie correction versus uncorrected H.",
    different=True,
)
g = [[70, 52, 51, 67], [12, 18, 35, 36], [10, 43, 28, 26], [29, 31, 41, 44]]
s = [sum(1 + sum(v < t for v in sum(g, [])) for t in row) for row in g]
add(55, "37", max(s) - min(s), (g,))
add(56, "58", max(s), (g,))
x = [1.5, 1.5, 3, 4, 6, 7, 8, 11, 13, 14.5]
y = [5, 9, 10, 12, 14.5, 16, 17, 18, 19, 20]
add(
    57,
    "69.5",
    abs(u(y, x) - 50),
    ([x, y],),
    A,
    "First pair only. Centred U versus control rank sum.",
    different=True,
)
x = list(range(1, 12))
y = [4, 3, 2, 1, 6, 5, 8, 7, 9, 10, 11]
add(
    58,
    "-2.82",
    1 - 6 * sum((a - b) ** 2 for a, b in zip(x, y)) / (11 * 120),
    (x, y),
    R,
    "Rank differences with squared sum 24. Rho versus signed Z.",
    different=True,
)
x = [7.1, 8.3, 10.7, 9.4, 12.6, 11.1, 10.3, 13.1, 9.6, 12.4]
y = [62, 66, 74, 74, 82, 76, 72, 79, 68, 74]
scores = [(x[i] - x[j]) * (y[i] - y[j]) for i, j in combinations(range(10), 2)]
add(
    59,
    "33",
    sum((a > 0) - (a < 0) for a in scores) / sqrt(45 * sum(a != 0 for a in scores)),
    (x, y),
    note="Tau-b versus unnormalised S.",
    different=True,
)


def stop(ratios, alpha, beta):
    for j, t in enumerate(accumulate(ratios, lambda a, b: a * b), 1):
        if t <= beta / (1 - alpha) or t >= (1 - beta) / alpha:
            break
    return j


x = [8.34, 8.29, 8.30, 8.31, 8.30, 8.32, 8.30]
add(
    60,
    "7",
    stop(
        [NormalDist(8.33, 0.02).pdf(t) / NormalDist(8.30, 0.02).pdf(t) for t in x],
        0.05,
        0.05,
    ),
    (x, 8.30, 8.33, 0.02, 0.05, 0.05),
    note="Stopping index.",
    field="n",
)
# For 61, infer the ten-step lower boundary from a single zero-deviation increment.
add(
    61,
    "8.37",
    12 * log((0.25 / 0.85) * (6 / 4) ** 5),
    ([2], 2, sqrt(6), 2, 0.15, 0.25),
    A,
    "Lower sum-of-squares boundary at step 10. Natural logs.",
    "lower_limit",
)
x = list(map(int, "0001010010001101101"))
add(
    62,
    "21",
    stop([2 if t else 8 / 9 for t in x], 0.01, 0.05),
    (x, 0.1, 0.2, 0.01, 0.05),
    note="Only 19 outcomes printed. n is the observed prefix length if no boundary is crossed.",
    field="n",
)
# Adjacent differences have eigenvalues 2-2*cos(k*pi/n) in the DCT basis.
q = 31.7348 / 26.4006
w = (q - 2 + 2 * cos(pi / 25)) / (2 * cos(pi / 25) - 2 * cos(12 * pi / 25))
x = [
    sqrt(2 * 26.4006 / 25)
    * (sqrt(1 - w) * cos(pi * (j + 0.5) / 25) + sqrt(w) * cos(12 * pi * (j + 0.5) / 25))
    for j in range(25)
]
add(
    63,
    "1.20",
    1 - q / 2,
    (x,),
    R,
    "Constructed from both sums of squares. Output 1-D/2 versus D.",
    different=True,
)
x = [
    69.76,
    67.88,
    68.28,
    68.48,
    70.15,
    71.25,
    69.94,
    71.82,
    71.27,
    68.79,
    68.89,
    69.70,
    69.86,
    68.35,
    67.61,
    67.64,
    68.06,
    68.72,
    69.37,
    68.18,
    69.35,
    69.72,
    70.46,
    70.94,
    69.26,
    70.20,
]
add(
    64,
    ".585",
    sum((a - mean(x)) * (b - mean(x)) for a, b in zip(x, x[1:]))
    * 26
    / (25**2 * variance(x)),
    (x,),
    note="Open lag pairs with n/(n-1) scaling as in method. Example gives a different product sum.",
    different=False,
)
x = [68, 34, 62, 73, 57, 32, 58, 34, 59, 56, 49, 17, 30, 39, 42, 41, 46, 50, 45]
add(
    65,
    "9",
    sum(b > max(a, c) or b < min(a, c) for a, b, c in zip(x, x[1:], x[2:])),
    (x,),
    note="Hundredths. Includes the peak at position 18.",
)
probe = "probe"
x = [(7 * i) % 20 for i in range(20)]
add(
    66,
    "16",
    sum(a < b for a, b in zip(x, x[1:])),
    (x,),
    probe,
    "S1 count only. Independent artificial ordering.",
    different=True,
)


def changes(x):
    return len(x) - sum(a == b for a, b in zip(x, x[1:]))


x = [(9 * i) % 20 for i in range(20)]
add(
    67,
    "7",
    changes([a < b for a, b in zip(x, x[1:])]),
    (x,),
    probe,
    "List A count only. Independent artificial ordering.",
    different=True,
)
x = [26.3, 28.6, 25.4, 29.2, 27.6, 25.6, 26.4, 27.7, 28.2, 29.0]
y = [28.5, 30, 28.8, 25.3, 28.4, 26.5, 27.2, 29.3, 26.2, 27.5]
add(68, "11", changes([v in x for v in sorted(x + y)]), (x, y))
x = [
    69.76,
    67.88,
    68.28,
    68.48,
    70.15,
    71.25,
    69.94,
    71.82,
    71.27,
    69.70,
    68.89,
    69.24,
    69.86,
    68.35,
    67.61,
    67.64,
    68.06,
    68.72,
    69.37,
    68.18,
    69.35,
    69.72,
    70.46,
    70.94,
    69.26,
    70.20,
]
add(69, "11", changes([a > median(x) for a in x]), (x,), note="Sample B.")
x = [1 if c == "+" else -1 for c in "+++-++++---+--"]
add(
    70,
    "29",
    sum(i for i, a in enumerate(x, 1) if a > 0),
    (x,),
    note="Positive positions versus reflected negative sum.",
    different=True,
)
x = [
    98,
    101,
    110,
    105,
    99,
    106,
    104,
    109,
    100,
    102,
    119,
    123,
    118,
    116,
    122,
    130,
    115,
    124,
    127,
    114,
]
add(71, ".771", 1 - sum((i - r) ** 2 for i, r in enumerate(ranks(x), 1)) / 1330, (x,))
g = [list(map(int, t)) for t in "153246 136245 234156 143265 253146 136245".split()]
s = list(map(sum, zip(*g)))
add(72, "25", max(s) - min(s), (g,))


def W(g):
    r = list(map(ranks, g))
    m = (len(r[0]) + 1) / 2
    return (
        sum((mean(v) - m) ** 2 for v in zip(*r))
        * len(r)
        / sum((a - m) ** 2 for row in r for a in row)
    )


g = [
    list(map(int, t))
    for t in "3311 4222 1322 3311 3331 3313 3131 2222 3313 2222 3131 4222 2222 3331 4231".split()
]
add(
    73,
    "12.51",
    45 * W(g),
    (g,),
    note="Within-row re-ranking, including row 3. Tie sizes determined from rows.",
)
g = [
    list(range(1, 11)),
    [7, 10, 4, 1, 6, 8, 9, 5, 2, 3],
    [9, 6, 10, 3, 5, 4, 7, 8, 2, 1],
]
add(74, ".60", W(g), (g,), note="Kendall W versus F.", different=True)
h = [6, 4, 5, 6, 4, 4, 6, 8, 3, 4]
add(
    75,
    "4.0",
    sum(a * a for a in h) / 5 - 50,
    (np.repeat([(i + 0.5) / 10 for i in range(10)], h), lambda a: a, 10),
    R,
    "Unit CDF bin centres repeated by frequency.",
)
t = [[8, 13, 16, 10, 3], [4, 9, 14, 16, 7]]
add(76, "5.18", pearson(t), (t,))

# Orthogonal projections via least squares for nonadditivity.
g = np.array([[14, 2, 1, 2], [2, 0, 2, 2], [2, 1, 5, 0]])
y = g.flatten()
a = np.array(
    [[1, i == 0, i == 1, j == 0, j == 1, j == 2] for i in range(3) for j in range(4)],
    float,
)


def rss(a, y):
    return np.linalg.lstsq(a, y, rcond=None)[1][0]


fit = a @ np.linalg.lstsq(a, y, rcond=None)[0]
add(
    77,
    ".2236",
    5 * (rss(a, y) / rss(np.column_stack((a, fit**2)), y) - 1),
    (g,),
    note="Fit squared added to the additive model. Uses means and residual df 5.",
)
g = np.array(
    [
        [[95, 85, 74, 74], [60, 90, 80, 70], [86, 77, 75, 70]],
        [[90, 80, 92, 82], [89, 90, 91, 86], [83, 70, 75, 72]],
        [[70, 80, 85, 85], [68, 73, 78, 93], [74, 86, 91, 89]],
    ]
)


def within(g):
    return sum(sum((t - mean(row)) ** 2 for t in row) for mat in g for row in mat)


def between(g):
    return sum(sum(mat.flat) ** 2 / mat.size for mat in g) - sum(g.flat) ** 2 / g.size


add(
    78,
    "1.25",
    between(g) * 27 / (2 * within(g)),
    (g,),
    note="Factor A. Raw observations.",
    field="A.statistic",
)
g = np.array(
    [[172 / 2, 308 / 3, 276 / 3], [71 / 3, 34 / 2, 36 / 2], [126 / 2, 196 / 3, 82 / 2]]
)
s = sum((a - mean(g.flat)) ** 2 for a in g.flat)
r = 3 * sum((mean(row) - mean(g.flat)) ** 2 for row in g)
c = 3 * sum((mean(col) - mean(g.flat)) ** 2 for col in g.T)
add(
    79,
    "109.58",
    2 * r / (s - r - c),
    (g,),
    A,
    "Equal weight additive analysis of cell means versus unbalanced adjusted A.",
    field="A.statistic",
    different=True,
)
t = [227, 210, 193, 269, 244, 241, 240, 230, 227, 220, 223, 211]
g = np.array([sample(6, v / 6, 1047.84 / 60) for v in t]).reshape(4, 3, 6)
school = sum(v * v for v in [630, 754, 697, 654]) / 18
add(
    80,
    "6.47",
    (school - 2735**2 / 72) * 8 / (3 * (sum(v * v for v in t) / 6 - school)),
    (g,),
    R,
    "School F from teacher totals.",
    "A.statistic",
)
add(
    81,
    "24",
    3 * 4**2 / 2,
    ([1] * 3 + [2] * 3, [1, 2, 3, 7, 5, 6]),
    note="Predictor coded by level.",
)
x = np.repeat([150, 200, 250, 300], 3)
y = np.array([77.4, 76.7, 78.2, 84.1, 84.5, 83.7, 88.9, 89.2, 89.7, 94.8, 94.7, 95.9])
pe = sum(sum((v - mean(row)) ** 2 for v in row) for row in y.reshape(4, 3))
add(
    82,
    "105.80",
    4 * (rss(np.column_stack([x, np.ones(12)]), y) / pe - 1),
    (x, y),
    note="Lack of fit versus slope test. Different null hypotheses.",
    different=True,
)
x = [int(c == "A") for c in "AABABABBABAB"]
t = [[5, 1], [1, 4]]
add(
    83,
    "2.20",
    sqrt(pearson(t)),
    (x, [1 - v for v in x]),
    note="Marginal proportions computed on 11 lag pairs versus full sequence.",
    different=True,
)
add(
    84,
    "1.493",
    log(76 * 200 * 43 * 63 / (79 * 100 * 80 * 39))
    / sqrt(sum(1 / v for v in [76, 79, 100, 200, 80, 43, 63, 39])),
    ([[76, 79], [100, 200]], [[80, 43], [63, 39]]),
)
x, y = paired(16, 0)
add(
    85,
    "334.35",
    96.74439 / 0.28935,
    (
        np.column_stack([x, y]),
        (x + y) * sqrt(96.74439 / 15) + np.roll(x, 4) * sqrt(0.28935 * 13 / 15),
    ),
    R,
    "Orthogonal predictors and residual scaled to the reported mean squares.",
)
g = [sample(2, m, 4.45) for m in sample(3, 0, 5.69 / 2)]
add(86, "1.279", 5.69 / 4.45, (g,), R, "Level 1.", "level_1.statistic")
g = np.array(
    [
        [[7.8, 8.7], [11.1, 12], [11.7, 10]],
        [[8, 9.2], [11.3, 10.6], [9.8, 11.9]],
        [[4, 6.9], [9.8, 10.1], [11.7, 12.6]],
        [[10.3, 9.4], [11.4, 10.5], [7.9, 8.1]],
        [[9.3, 10.6], [13, 11.7], [8.3, 7.9]],
        [[9.5, 9.8], [12.2, 12.3], [8.6, 10.5]],
    ]
).transpose(1, 0, 2)
ab = (
    sum(v * v for v in g.flat)
    - sum(g.flat) ** 2 / 36
    - within(g)
    - between(g)
    - between(g.transpose(1, 0, 2))
)
add(
    87,
    "3.78",
    between(g) * 5 / ab,
    (g,),
    note="Columns as A. Interaction denominator.",
    field="A.statistic",
)
add(
    88,
    "-4.2809",
    -12 * log(0.9),
    ([-0.2, -0.3, -0.4, 0.4, 0.3, 0.5],),
    note="Range .9 from the sample versus .7. Opposite log sign.",
    different=True,
)
# Exact CDF for four chi-square degrees of freedom, solved by bisection.
lo, hi = 0, 1
for _ in range(60):
    t = (lo + hi) / 2
    if 1 - exp(-t) * (1 + t) < 0.05:
        lo = t
    else:
        hi = t
add(
    89,
    ".36",
    t,
    ([0.1, 0.2], 1),
    A,
    "Critical sum at 5 percent by inversion of the application probability.",
    "critical_sum",
)
add(
    90,
    "",
    stop([2] * 6, 0.15, 0.25),
    ([1] * 6, 0.04, 0.08, 0.15, 0.25),
    probe,
    "Plan only. Stopping time for successive successes.",
    "n",
    True,
)
add(
    91,
    "",
    stop([NormalDist().cdf(0.4) / NormalDist().cdf(0.2)] * 20, 0.25, 0.35),
    ([1] * 20, 0.2, 0.4, 0.25, 0.35),
    probe,
    "Limits only. Sign likelihood for positive observations.",
    "n",
    True,
)
x = [(-1) ** i * (1 + i // 2) for i in range(20)]
add(
    92,
    ".4765",
    2
    - (x[0] ** 2 + x[-1] ** 2 + 2 * sum(a * b for a, b in zip(x, x[1:])))
    / sum(v * v for v in x),
    (x,),
    probe,
    "Series truncated in print. Synthetic zero-mean residuals.",
    different=True,
)
x = [66.3, 68.3, 68.5, 70.1, 70.4, 71.1, 71.2, 72.1, 72.7, 73.6, 74.1, 74.8]
y = [69.2, 70, 70.9, 72.1, 72.1, 72.8, 73.3, 74.2, 74.6, 74.7, 75.5, 75.8]
add(
    93,
    "5",
    sorted(x + y).index(min(y)) + sorted(x + y, reverse=True).index(max(x)),
    (x, y),
)
h = [7, 18, 40, 31, 4]
p = [comb(4, i) / 16 for i in range(5)]
add(94, "4.47", sum(a * a / b for a, b in zip(h, p)) / 100 - 100, (h, p))


def rad(x):
    return list(map(radians, x))


x = rad([250, 275, 285, 285, 290, 290, 295, 300, 305, 310, 315, 320, 330, 330, 5])
theta = radians(265)
add(
    95,
    "3.885",
    sqrt(2 / 15) * (sum(map(cos, x)) * cos(theta) + sum(map(sin, x)) * sin(theta)),
    (x, theta),
    note="Direct projection without rounding mean direction.",
)
x = [20, 135, 145, 165, 170, 200, 300, 325, 335, 350, 350, 350, 355]
v = [t / 360 for t in x]
add(
    96,
    ".1361",
    sum(t * t - (2 * i + 1) * t / 13 for i, t in enumerate(v))
    + 13 * (1 / 3 - (mean(v) - 0.5) ** 2),
    (rad(x),),
)
# One order consistent with the rounded sums. Differences are in units of 1/40.
ix = [0, 1, 2, 3, 4, 5, 8, 16]
d = list(accumulate(5 if i in ix else -4 for i in range(18)))
assert sum(d) == 261 and sum(a * a for a in d) == 5475
add(
    97,
    ".261",
    80 / 324 * (5475 / 1600 - (261 / 40) ** 2 / 18),
    (rad(ix), rad(sorted(set(range(18)) - set(ix)))),
    R,
    "Compatible ordering. Uses all 18 steps.",
)


def symmetric(c, s):
    a = atan2(s, c)
    b = acos(hypot(c, s) / 10)
    return [a + b, a - b] * 5


r = hypot(9.833, 1.558) + hypot(9.849, 0.342)
# Obtain I1/I0 by quadrature of the von Mises density.
grid = [cos(j * tau / 512) for j in range(512)]
lo, hi = 0, 200
for _ in range(60):
    k = (lo + hi) / 2
    if sum((a - r / 20) * exp(k * (a - 1)) for a in grid) < 0:
        lo = k
    else:
        hi = k
add(
    98,
    "8.432",
    (1 - 3 / (8 * k)) * 18 * (r - hypot(19.682, 1.216)) / (20 - r),
    (symmetric(9.833, -1.558), symmetric(9.849, 0.342)),
    R,
    "From C and S. Continuous correction versus g=1 and rounded lengths.",
    different=True,
)
x = [1, 2, 3, 4, 8, 9]


def length2(x):
    return len(x) + 2 * fsum(cos(a - b) for a, b in combinations(x, 2))


add(
    99,
    "3.618",
    2 * length2(rad([36 * t for t in x])) * (1 / 6 + 1 / 4),
    ([rad(x), rad([5, 6, 7, 10])],),
    R,
    "Pooled ranks. Chi-square scale versus squared length B.",
    different=True,
)
g = [
    [
        82,
        71,
        85,
        89,
        78,
        77,
        74,
        71,
        68,
        83,
        72,
        73,
        81,
        65,
        62,
        90,
        92,
        80,
        77,
        93,
        75,
        80,
        69,
        74,
        77,
        75,
        71,
        82,
        84,
        79,
        78,
        81,
        89,
        79,
        82,
        81,
        85,
        76,
        71,
        80,
        94,
        68,
        72,
        70,
        59,
        80,
        86,
        98,
        82,
        73,
    ],
    [
        75,
        74,
        71,
        63,
        83,
        74,
        82,
        78,
        87,
        87,
        82,
        71,
        60,
        66,
        63,
        85,
        81,
        78,
        80,
        89,
        82,
        82,
        92,
        80,
        81,
        74,
        90,
        78,
        73,
        72,
        80,
        59,
        64,
        78,
        73,
        70,
        79,
        79,
        77,
        81,
        72,
        76,
        69,
        73,
        75,
        84,
        81,
        51,
        76,
        88,
    ],
    [
        70,
        76,
        79,
        86,
        77,
        86,
        77,
        90,
        88,
        82,
        84,
        70,
        87,
        61,
        71,
        89,
        72,
        90,
        74,
        88,
        82,
        68,
        83,
        75,
        90,
        79,
        89,
        78,
        74,
        73,
        71,
        80,
        83,
        89,
        68,
        81,
        47,
        88,
        69,
        76,
        71,
        67,
        76,
        90,
        84,
        70,
        80,
        77,
        93,
        89,
    ],
    [
        78,
        90,
        72,
        91,
        73,
        79,
        82,
        87,
        78,
        83,
        74,
        82,
        85,
        75,
        67,
        72,
        78,
        88,
        89,
        71,
        73,
        77,
        90,
        82,
        80,
        81,
        89,
        87,
        78,
        73,
        78,
        86,
        73,
        84,
        68,
        75,
        70,
        89,
        54,
        80,
        90,
        88,
        81,
        82,
        88,
        82,
        75,
        79,
        83,
        82,
    ],
    [
        88,
        69,
        64,
        78,
        71,
        68,
        54,
        80,
        73,
        72,
        65,
        73,
        93,
        84,
        80,
        49,
        78,
        82,
        95,
        69,
        87,
        83,
        52,
        79,
        85,
        67,
        82,
        84,
        87,
        83,
        88,
        79,
        83,
        77,
        78,
        89,
        75,
        72,
        88,
        78,
        62,
        86,
        89,
        74,
        71,
        73,
        84,
        56,
        77,
        71,
    ],
]
g = list(map(rad, g))
s = sum(length2(row) / 50 for row in g)
add(
    100,
    "1.628",
    1.01959 * 245 * (s - length2(sum(g, [])) / 250) / (4 * (250 - s)),
    (g, 1.01959),
    note="Printed beta supplied explicitly. Raw degree values converted to radians.",
)


def f_tail(v, a, b):
    """Integrate the beta density after x=sin(theta)^2, avoiding endpoint poles."""
    points, weights = np.polynomial.legendre.leggauss(96)
    end = atan(sqrt(b / (a * v))) if v else pi / 2
    return (
        end
        * exp(lgamma((a + b) / 2) - lgamma(a / 2) - lgamma(b / 2))
        * fsum(
            w * sin(t) ** (b - 1) * cos(t) ** (a - 1)
            for w, t in zip(weights, (points + 1) * end / 2)
        )
    )


def chi_tail(v, d):
    z = v / 2
    a = 0.5 if d % 2 else 1.0
    q = erfc(sqrt(z)) if d % 2 else exp(-z)
    while a < d / 2:
        q += exp(-z) * z**a / gamma(a + 1)
        a += 1
    return q


def probability(i, v):
    if i in (1, 2, 3, 4, 5, 6, 13, 14, 23, 83, 84, 95):
        return erfc(abs(v) / sqrt(2)) / (2 if i == 95 else 1)
    if i in (45, 46):
        n = 9 if i == 45 else 10
        return min(
            1, 2 * sum(comb(n, k) for k in range(min(int(v), n - int(v)) + 1)) / 2**n
        )
    if i in (47, 48):
        differences = (
            [-10, -4, 2, 12, 8, -13, 14, -5, 20]
            if i == 47
            else [-4, -68, -4, -1, -21, -2, -2, -24, 3, -3, -1, 2, -3]
        )
        r = ranks(list(map(abs, differences)))
        return sum(
            min(z, sum(r) - z) <= v
            for k in range(len(r) + 1)
            for z in map(sum, combinations(r, k))
        ) / 2 ** len(r)
    if i == 49:
        return (
            2 * sum(sum(c) - 15 <= 25 - v for c in combinations(range(1, 11), 5)) / 252
        )
    if i == 88:
        return 0.9**5
    if i in (17, 58, 71):
        n = {17: 6, 58: 11, 71: 20}[i]
        return f_tail((n - 2) * v * v / (1 - v * v), 1, n - 2)
    a, b = 6328.67 / 4, 221661.3 / 9
    td = {7: 8, 8: 22, 9: (a + b) ** 2 / (a * a / 3 + b * b / 8), 10: 9, 11: 10, 12: 16}
    if i in td:
        return f_tail(v * v, 1, td[i])
    df = {
        15: 24,
        20: 2,
        24: 24,
        31: 3,
        37: 5,
        38: 3,
        40: 1,
        41: 2,
        42: 3,
        43: 2,
        44: 2,
        50: 1,
        51: 4,
        54: 2,
        73: 3,
        74: 9,
        75: 9,
        76: 4,
        94: 4,
        99: 2,
    }
    if i in df:
        q = chi_tail(v * 27 if i == 74 else v, df[i])
        return 2 * min(q, 1 - q) if i == 15 else q
    fd = {
        16: (5, 3),
        18: (3, 6),
        22: (2, 9),
        25: (8, 26),
        26: (1, 5),
        27: (1, 9),
        77: (1, 5),
        78: (2, 27),
        79: (2, 4),
        80: (3, 8),
        81: (1, 4),
        82: (2, 8),
        85: (2, 13),
        86: (2, 3),
        87: (2, 10),
        98: (1, 18),
        100: (4, 245),
    }
    if i in fd:
        q = f_tail(v, *fd[i])
        if i == 16:
            return 2 * min(q, 1 - q)
        if i == 25:
            return min(1, 2 * q)
        return q
    return None


def evaluate():
    import catalogue

    assert len(cases) == 100
    rows = []
    for i, printed, ref, args, scope, note, field, different in cases:
        fn = catalogue.TESTS[i]
        kw = (
            {"reps": 999, "seed": 0}
            if "reps" in inspect.signature(fn).parameters
            else {}
        )
        pr = probability(i, ref)
        exact48 = None
        if i == 48:
            exact48 = pr
            # Check both the conditional distribution and the approximation
            # selected by the installed SciPy version for 14 pairs with a zero.
            r = ranks([abs(a) for a in args[0] if a])
            pr = erfc(abs(sum(r) / 2 - ref) / sqrt(sum(a * a for a in r) / 2))
            decimal = catalogue.run(
                48,
                [
                    1.38,
                    9.69,
                    0.39,
                    1.42,
                    0.54,
                    5.94,
                    0.59,
                    2.67,
                    2.44,
                    0.56,
                    0.69,
                    0.71,
                    0.95,
                    0.50,
                ],
                [
                    1.42,
                    10.37,
                    0.39,
                    1.46,
                    0.55,
                    6.15,
                    0.61,
                    2.69,
                    2.68,
                    0.53,
                    0.72,
                    0.72,
                    0.93,
                    0.53,
                ],
            )
            note += f" Normal approximation with ties. Original binary64 pairs give T={decimal['statistic']:g}, p={decimal['p']:.10g}. Exact conditional p in extra column."
        if i == 100:
            note += (
                f" Resultant {sqrt(length2(sum(g, []))):.6f} versus printed 238.550."
            )

        out = catalogue.run(i, *args, **kw)
        if field == "lower_limit":
            obs = 12 * (log(0.25 / 0.85) - 10 * out["statistic"])
        elif field == "critical_sum":
            l, h = 0, 1
            for _ in range(60):
                obs = (l + h) / 2
                if catalogue.run(i, [obs / 2] * 2, 1)["p"] < 0.05:
                    l = obs
                else:
                    h = obs
        else:
            obs = out
            for key in field.split("."):
                obs = obs[int(key) if key.isdigit() else key]
        obs = float(obs)
        err = abs(ref - obs) / max(1, abs(ref))
        tol = 0.5 * 10 ** (-len(printed.partition(".")[2])) if printed else None
        status = (
            "no replay"
            if scope == probe or i == 62
            else "other scale/model"
            if different
            else "adaptation"
            if scope == A
            else "within"
            if abs(obs - float(printed)) <= tol + 1e-12
            else "outside"
        )
        po = (
            float(
                out[field.split(".")[0]]["p"]
                if field.endswith(".statistic")
                else out["p"]
            )
            if pr is not None
            else None
        )
        pe = abs(pr - po) if pr is not None else None
        rows.append(
            dict(
                id=i,
                start_page=pages[i - 1],
                method=fn.__name__,
                source=scope,
                field=field,
                printed=printed,
                reference=ref,
                observed=obs,
                scaled_error=err,
                p_reference=pr,
                p_observed=po,
                p_error=pe,
                conditional_p48=exact48,
                check="PASS" if err <= 1e-9 and (pe is None or pe <= 1e-10) else "FAIL",
                book=status,
                decision=out.get("decision", ""),
                notes=note,
            )
        )
    return rows


if __name__ == "__main__":
    rows = evaluate()
    with Path("Kanji_validation.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for k in ["source", "book", "check"]:
        print(k, Counter(r[k] for r in rows))
    print("Maximum scaled error", max(r["scaled_error"] for r in rows))
    ps = [r["p_error"] for r in rows if r["p_error"] is not None]
    print("Additional probabilities", len(ps), max(ps))
    for r in rows:
        if r["check"] == "FAIL":
            print(r)
    if any(r["check"] != "PASS" for r in rows):
        raise SystemExit("Reference discrepancy. Inspect Kanji_validation.csv.")

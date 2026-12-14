# CelularTestStatistic 1.0.0

A mobile web application for 100 numbered statistical procedures, with editable grids, spreadsheet paste, four numeric formats and downloadable analysis records. The Python computations run in a dedicated browser worker. No application server receives observations. Internet access is required to load the application and Pyodide dependencies. No offline guarantee or native app installation is provided.

[Open the application](https://paamjr1967.github.io/CelularTestStatistic/) · [Quick user manual](Manual.md) · [Software license](Licence.txt) · [Method notes](#method-notes)

## Local launch

From the extracted project directory, run the following command with Python 3.12.

```sh
python -m http.server 8000 --bind 127.0.0.1
```

Open http://127.0.0.1:8000/ in the same computer's browser. Opening index.html directly from the file system cannot load the worker. To serve phones, deploy the project files together on an HTTPS static host that serves JavaScript as JavaScript. The published code has no credentials or server-side data store. Never place private files in a public web directory.

## Reproduce the experiments

The core is derived from [EstatPython 0.1.0](https://github.com/paamjr1967/EstatPython/tree/v0.1.0) under the MIT license. The numbering follows G. K. Kanji, *100 Statistical Tests*, third edition, SAGE, 2006. Several entries share a kernel or use a different calibration from the printed tables.

Native checks use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. Create a virtual environment, activate it and run the commands below from this directory.

```sh
python -m pip install -r requirements.txt
python -m unittest
python verify.py
```

The 113 automated checks include example execution and selected numerical identities. The separate verification script compares 19,274 Fisher tables with factorial rational arithmetic, measures rounding discrepancies and checks two-sided probabilities by sign enumeration. The high-level smoke tests do not establish statistical calibration.

The optional browser experiment needs Node.js, Playwright and Chrome. It starts a temporary loopback server and downloads the numerical runtime from jsDelivr. The original run used Playwright 1.62.1, Chrome 158 and WebKit 26.5 on Windows. Use the same version if available. Other versions may change outputs.

```sh
npm install --no-save playwright@1.62.1
npx playwright install webkit
node browser_check.cjs
node browser_check.cjs --webkit
python verify.py runs/browser.json runs/webkit.json
```

The browser uses Pyodide 0.29.3 with NumPy 2.2.5 and SciPy 1.14.1. Browser tests use synthetic inputs, 199 replicates for simulated tests and a fixed seed. The UI starts at 999 replicates. The underlying Python functions default to 9,999. The screen checks use mobile viewport emulation, not physical device certification.

## Source map

- `index.html`, `style.css`, `app.js` and `icon.svg` provide the mobile interface.
- `worker.js` loads Python. `mobile.py` validates inputs, dispatches calls and formats numbers.
- `catalogue.py` contains the indexed procedures. `estatpython.py` contains the standalone core.
- `build_menu.py` regenerates `menu.js` from Python signatures and synthetic examples. Run it after editing a menu definition.
- `test_*.py`, `verify.py` and `browser_check.cjs` contain the automated checks.

## Method notes

The application is experimental. Validate assumptions and numerical behavior independently before research use. The editor targets small data sets. A large matrix or many simulations can exhaust a mobile browser's memory. The Fisher entry limits total counts to 10,000. The scalar and table inputs use finite binary64 values. Group matrices entered in the browser must be rectangular. Some desktop functions also accept unequal group lengths.

- x and y are vectors unless a matrix is indicated. sigma denotes standard
  deviation, var0 variance. g contains groups as rows. Use equal sizes unless
  the underlying SciPy function accepts unequal groups. A control is first.
  cells are frequency tables. Paired 2 by 2 order is both positive, A only, B only, neither.
- 9 uses Welch. 17 uses the equivalent correlation of sums and differences.
  18 uses rows of cases, columns of variables. 19 compares a sample mean
  vector with rows of centres by absolute projected distance (zero-based label).
  20 uses the joint asymptotic cumulant statistic. 21 tests a prespecified end.
  23 is the normal approximation, separate from exact ep.mcnemar.
  24 uses the upper variance tail. 25 assumes equal exposure. 26 returns
  two F tests for balanced groups. 27 tests one planned contrast.
- For functions with reps and seed, the implementation replaces critical-value
  tables with simulated null samples (21, 29, 32–34, 96) or permutations
  (55–57, 63–69, 72, 93, 97). The default uses 9,999 replicates with
  seed 0, plus-one tail counts and doubled smaller tails for 33 and 63–69.
  55, 57 and 72 use global maxima. 57 centres U against the shared control.
  Different conventions can change probabilities. 35 defaults to a specified
  standard normal distribution. 42 uses subjects by binary conditions.
  50–51 exclude median ties. 53 and 68 require distinct observations.
- 60–62 and 90 use Wald boundaries. 91 uses a sign-only SPRT for a normal
  mean/SD ratio via the positive-sign probability. It loses magnitude information.
  70 uses nonzero signed values. 72–74 use blocks or judges by treatments.
  75 bins a fully specified continuous CDF on [0,1]. 77 and 79 use one
  observation per cell. 78 and 87 expect A by B by replicate, with B random
  for 87 and both effects compared with interaction. 80 and 86 use balanced
  nested random factors, last axis replicates. 82 requires repeated x levels.
  83 estimates margins on aligned binary sequences. 84 requires positive cells.
  85 accepts a predictor matrix without an intercept. 88 uses the exact
  conditional uniform range law given the maximum absolute deviation.
  89 uses a rate parameter. 92 reports only the diagnostic statistic.
  93 tests whether x tends lower than y. 94 uses expected probabilities.
- 95–100 take radians. 96 tests circular uniformity. 97 and 99 require distinct
  pooled directions. 98 follows the book's concentration correction. 100 uses
  the high-concentration one-way squared resultant form with beta=1 by default
  (uncorrected); supply a justified finite-concentration multiplier if needed.
  These approximations require particular care with small or dispersed samples.

## Function index

No. | Python call
--- | ---
1 | `normal_mean(x, sigma, mu=0)`
2 | `normal_equal(x, y, sigma)`
3 | `normal_unequal(x, y, sigma_x, sigma_y)`
4 | `proportion(k, n, p0)`
5 | `proportions(k, n, h, m)`
6 | `poisson_rates(k, h, t=1, u=1)`
7 | `student(x, mu=0)`
8 | `pooled(x, y)`
9 | `welch(x, y)`
10 | `paired_t(x, y)`
11 | `slope(x, y)`
12 | `correlation(x, y)`
13 | `fisher_z(r, n, rho=0)`
14 | `correlations(r, n, s, m)`
15 | `variance(x, var0)`
16 | `variance_ratio(x, y)`
17 | `paired_variances(x, y)`
18 | `hotelling(x, y)`
19 | `discriminant(sample, centres, weights)`
20 | `cumulants(x)`
21 | `dixon(x, upper=False, reps=9999, seed=0)`
22 | `anova(g)`
23 | `paired_proportions(cells)`
24 | `variance_upper(x, var0)`
25 | `poisson_counts(k, h)`
26 | `overall_mean(g, mu=0)`
27 | `contrast(g, weights)`
28 | `tukey(g)`
29 | `link_wallace(g, reps=9999, seed=0)`
30 | `dunnett(g, seed=0)`
31 | `bartlett(g)`
32 | `hartley(g, reps=9999, seed=0)`
33 | `range_sd(x, reps=9999, seed=0)`
34 | `cochran_c(g, reps=9999, seed=0)`
35 | `ks_one(x, cdf='norm')`
36 | `ks_two(x, y)`
37 | `goodness(counts, expected, ddof=0)`
38 | `uniform_counts(counts)`
39 | `fisher_exact(cells)`
40 | `yates(cells)`
41 | `k_by_two(cells)`
42 | `cochran_q(x)`
43 | `two_by_k(cells)`
44 | `independence(cells)`
45 | `one_sign(x, median=0)`
46 | `paired_sign(x, y)`
47 | `signed_rank(x, centre=0)`
48 | `paired_signed_rank(x, y)`
49 | `inversion(x, y)`
50 | `median_two(x, y)`
51 | `median_k(g)`
52 | `rank_sum(x, y)`
53 | `siegel_tukey(x, y)`
54 | `kruskal(g)`
55 | `rank_range(g, reps=9999, seed=0)`
56 | `rank_max(g, reps=9999, seed=0)`
57 | `steel(g, reps=9999, seed=0)`
58 | `spearman(x, y)`
59 | `kendall(x, y)`
60 | `sequential_mean(x, mu0, mu1, sigma, alpha=0.05, beta=0.1)`
61 | `sequential_sd(x, s0, s1, mu=0, alpha=0.05, beta=0.1)`
62 | `sequential_binary(x, p0, p1, alpha=0.05, beta=0.1)`
63 | `adjacency(x, reps=9999, seed=0)`
64 | `serial(x, reps=9999, seed=0)`
65 | `turning_points(x, reps=9999, seed=0)`
66 | `increase_count(x, reps=9999, seed=0)`
67 | `difference_runs(x, reps=9999, seed=0)`
68 | `pooled_runs(x, y, reps=9999, seed=0)`
69 | `median_runs(x, reps=9999, seed=0)`
70 | `sign_positions(x)`
71 | `trend(x)`
72 | `wilcoxon_wilcox(blocks, reps=9999, seed=0)`
73 | `friedman(blocks)`
74 | `concordance(blocks)`
75 | `cdf_bins(x, cdf=scipy.stats.norm.cdf, bins=5)`
76 | `multinomial(cells)`
77 | `nonadditivity(x)`
78 | `two_way(x)`
79 | `additive(x)`
80 | `nested(x)`
81 | `regression(x, y)`
82 | `lack_of_fit(x, y)`
83 | `event_lag(a, b, lag=1)`
84 | `compare_logits(first, second)`
85 | `multiple_regression(predictors, y)`
86 | `random_nested(x)`
87 | `mixed_two_way(x)`
88 | `uniform_centre(x, centre=0)`
89 | `exponential_rate(x, rate0, greater=True)`
90 | `bernoulli_sprt(x, p0, p1, alpha=0.05, beta=0.1)`
91 | `normal_ratio_sprt(x, r0, r1, alpha=0.05, beta=0.1)`
92 | `durbin_watson(residuals)`
93 | `duckworth(x, y, reps=9999, seed=0)`
94 | `model_fit(counts, probabilities, estimated=0)`
95 | `v_test(angles, direction=0)`
96 | `watson_one(angles, reps=9999, seed=0)`
97 | `watson_two(x, y, reps=9999, seed=0)`
98 | `watson_williams(x, y)`
99 | `mardia_watson_wheeler(g)`
100 | `harrison_kanji_gadsden(g, beta=1.0)`




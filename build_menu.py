"""Rebuild the browser menu and its synthetic examples from signatures."""

from pathlib import Path
from test_catalogue import examples
from mobile import plain, cat, inspect, json, np

names = """One mean · known SD
Two means · common known SD
Two means · unequal known SDs
One proportion
Two proportions
Poisson rates
One-sample t-test
Pooled two-sample t-test
Welch’s t-test
Paired t-test
Regression slope
Pearson correlation
Fisher transform · one correlation
Two independent correlations
Population variance
Variance ratio
Paired variances
Hotelling’s T²
Linear discriminant rule
Fisher cumulants
Dixon outlier test
One-way ANOVA
Paired proportions · normal approximation
Variance · upper tail
Two Poisson counts
Overall group mean
Planned contrast
Tukey HSD
Link–Wallace
Dunnett versus control
Bartlett’s test
Hartley’s maximum F
Range to SD ratio
Cochran’s C
One-sample Kolmogorov–Smirnov
Two-sample Kolmogorov–Smirnov
Pearson goodness of fit
Equal expected counts
Fisher’s exact test
Yates-corrected chi-square
K × 2 homogeneity
Cochran’s Q
2 × K homogeneity
Contingency table independence
One-sample sign test
Paired sign test
Wilcoxon signed ranks
Paired signed ranks
Mann–Whitney U
Two-sample median
K-sample median
Wilcoxon rank sum
Siegel–Tukey dispersion
Kruskal–Wallis
Range of rank sums
Maximum rank sum
Steel versus control
Spearman correlation
Kendall’s tau
Sequential mean
Sequential standard deviation
Sequential binary outcomes
Adjacency
Serial correlation
Turning points
Signs of successive differences
Runs of successive differences
Two-sample runs
Runs about the median
Sign positions
Monotonic trend
Wilcoxon–Wilcox
Friedman’s test
Kendall’s concordance
Binned continuous distribution
Multinomial homogeneity
Tukey nonadditivity
Two-way fixed effects
Two-way additive model
Nested classification
Simple regression
Regression lack of fit
Lagged binary events
Difference in log odds ratios
Multiple regression
Nested random effects
Two-way mixed effects
Uniform distribution centre
Exponential rate
Bernoulli likelihood ratio
Normal ratio · sign SPRT
Durbin–Watson diagnostic
Duckworth’s test
Discrete model fit
Directional V-test
Watson uniformity
Two-sample Watson
Watson–Williams
Mardia–Watson–Wheeler
Harrison–Kanji–Gadsden""".splitlines()
labels = dict(
    x="Sample X",
    y="Sample Y",
    g="Groups · one per row",
    mu="Null mean",
    sigma="Known SD",
    sigma_x="SD of X",
    sigma_y="SD of Y",
    k="Successes A",
    n="Sample size A",
    m="Sample size B",
    h="Successes B",
    p0="Null probability",
    p1="Alternative probability",
    t="Exposure A",
    u="Exposure B",
    r="Correlation A",
    s="Correlation B",
    rho="Null correlation",
    var0="Null variance",
    sample="Sample mean vector",
    centres="Group centres",
    weights="Weights",
    upper="Suspected outlier",
    reps="Replicates",
    seed="Random seed",
    cells="Observed counts",
    cdf="Reference distribution",
    counts="Observed counts",
    expected="Expected counts",
    ddof="Fitted parameters",
    median="Null median",
    centre="Null centre",
    mu0="Null mean",
    mu1="Alternative mean",
    alpha="Type I error",
    beta="Type II error",
    s0="Null SD",
    s1="Alternative SD",
    blocks="Blocks × treatments",
    bins="Number of bins",
    a="First sequence",
    b="Second sequence",
    lag="Lag",
    first="First table",
    second="Second table",
    predictors="Predictor matrix",
    rate0="Null rate",
    greater="Alternative rate",
    r0="Null ratio",
    r1="Alternative ratio",
    residuals="Ordered residuals",
    probabilities="Model probabilities",
    estimated="Fitted parameters",
    angles="Angles in radians",
    direction="Direction in radians",
)
notes = {
    18: "Each row represents one case. Match variable columns across samples.",
    19: "Use two centre rows. The closest projection gives a zero-based group index.",
    21: "Choose one end before testing. Use 4–25 distinct observations.",
    23: "Rows and columns describe paired outcomes. Enter both, A only, B only, neither in row order.",
    27: "Use one weight per group. Weights must sum to zero.",
    30: "Place the control group in the first row.",
    39: "Use independent groups. Each row contains successes and failures.",
    40: "Each row represents one independent group.",
    42: "Enter binary outcomes. Each row represents a subject.",
    57: "The first row is the control. The probability is for the global maximum.",
    61: "The population mean is assumed known.",
    70: "Enter positive and negative values without zeros.",
    72: "One row per subject. Columns represent treatments.",
    74: "Each judge scores the same items in matched columns.",
    82: "Use at least three X levels with repeated observations.",
    85: "Use one row per case. Omit the intercept column.",
    91: "Uses signs only. Supply continuous nonzero observations.",
    92: "Returns the diagnostic statistic only.",
    93: "The directional alternative places X below Y.",
    94: "Model probabilities must sum to one.",
    100: "High concentration required. The default multiplier is uncorrected.",
}


def build():
    items = []
    for i, args in sorted(examples().items()):
        params = inspect.signature(cat.TESTS[i]).parameters
        fields = []
        for j, (key, p) in enumerate(params.items()):
            val = plain(args[j] if j < len(args) else p.default)
            if key == "cdf":
                val = "norm"
            if key == "reps":
                val = 999
            if isinstance(val, list):
                val = np.round(val, 8).tolist() if key != "probabilities" else val
            if i == 7:
                val = [1, 2, 4, 7] if key == "x" else 3
            if i == 39:
                val = [[4, 0], [0, 4]]
            label = labels[key]
            if i in (6, 25):
                label = {"k": "Count A", "h": "Count B"}.get(key, label)
            if i == 100 and key == "beta":
                label = "Correction multiplier"
            if i == 61 and key == "mu":
                label = "Known mean"
            if i in (78, 80, 86, 87):
                label = "Replicates by factor levels"
            if i >= 95 and key in ("x", "y", "g"):
                label += " (radians)"
            if i == 85 and key == "y":
                label = "Response vector"
            if i in (77, 79):
                label = "Rows × columns"
            fields.append(
                dict(
                    key=key,
                    label=label,
                    dim=np.ndim(val),
                    example=val,
                    default=None if j < len(args) else val,
                )
            )
        note = notes.get(i, "")
        if i in (78, 80, 86, 87):
            note = "Each sheet is one A level. Rows are B levels and columns are replicates. Keep sheets the same size."
        if "reps" in params:
            note += " Simulation uses a fixed seed. Increase replicates for finer resolution."
        items.append(
            dict(
                id=i,
                name=names[i - 1],
                family=next(
                    j
                    for j, n in enumerate([21, 34, 44, 59, 71, 76, 87, 94, 100])
                    if i <= n
                ),
                note=note.strip(),
                fields=fields,
            )
        )
    return items


if __name__ == "__main__":
    Path("menu.js").write_text(
        "const menu=" + json.dumps(build(), ensure_ascii=False) + ";\n", encoding="utf8"
    )

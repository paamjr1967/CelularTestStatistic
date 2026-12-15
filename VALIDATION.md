# Numerical verification against Kanji

The [100-row audit](Kanji_validation.csv) accompanies the [executable comparison](kanji_validation.py) for CelularTestStatistic 1.0.0. The source is G. K. Kanji, *100 Statistical Tests*, third edition, SAGE, 2006. Each start_page identifies the opening printed page of the numbered test. The numerical example can continue on subsequent pages.

## Reproduction

Use Python 3.12 with the pinned requirements from the project root.

    python -m pip install -r requirements.txt
    python kanji_validation.py

The command replaces Kanji_validation.csv. The reference environment uses NumPy 2.3.5 and SciPy 1.16.3. The script exits with an error if a selected application field differs from its independent arithmetic check beyond tolerance. A disagreement with the printed book remains visible in the report. The script requires no copy of the book at run time.

## What the two comparisons measure

The reference path computes a scalar for each entry before invoking the native Python catalogue. It uses mathematical identities, enumeration, numerical integration, or a separate implementation of the formula. It calls no SciPy statistical test. It shares Python, NumPy and the interpretation of each method with the implementation. This is a computational check by the same project, without external certification. It does not test the mobile input parser or establish validity of an inferential model.

* All 100 primary checks meet |observed − reference| / max(1, |reference|) ≤ 1e−9. The maximum is 2.084e−13 or less. The selected scalar can be a component, stopping index, boundary, or probability. Fisher's two-sided probability is the primary field for entry 39.
* For 64 other entries a probability check also meets an absolute tolerance of 1e−10. The maximum absolute difference is below 9.59e−14. These checks use Gaussian tails, chi-square recurrence, quadrature of a transformed beta integral and finite enumeration. An empty probability field indicates no additional probability check. The audit does not assess Monte Carlo calibration. Simulated entries use 999 draws and seed zero in the application.
* The separate book comparison uses half a unit of the last printed place plus 1e−12 for numerical noise. The comparison applies only to the same numerical target with sufficient data. The 68 eligible comparisons include 54 within tolerance and 14 outside it. Of the 54, 27 use supplied inputs and 27 reconstruct summary information. This descriptive count cannot estimate an accuracy rate for new data.

| Book column | Count | Interpretation |
|---|---:|---|
| within | 54 | Same target within printed precision |
| outside | 14 | Same target outside printed precision |
| other scale/model | 20 | Different quantity, correction, normalization, or model |
| adaptation | 6 | Input or boundary adapted for a separate calculation |
| no replay | 6 | Incomplete sequence, plan alone or missing measurements |

The source column records how the input was obtained, independently of the book classification. Input (50) uses given observations, ranks, counts or parameters, sometimes in different units. Moments (36) reconstructs sufficient information such as a scatter matrix, differences, rank structure or cell totals. Adapted (9) changes an input contract or derives a boundary. Probe (5) uses an artificial sequence. Entry 62 supplies 19 outcomes for a reported stopping time of 21, so only the available prefix is tested. Entries 66 and 67 give counts without orderings. Entries 90 and 91 specify plans without paths. Entry 92 omits most of the series. These six rows provide no confirmation of the published endpoint.

## Findings that affect interpretation

* For 38, the four counts total 54. Equal allocation gives an expectation of 13.5 per cell and a statistic of 9.25926. The worked example reports a mean of 11 and a statistic of 13.6.
* For 39, summing the right tail gives 0.155741, consistent with the printed 0.156. Probability ordering across both tails gives 0.210796.
* For 48, integer hundredths preserve the printed ties and yield T = 11. The original decimal pairs yield T = 10 after binary64 subtraction. When the measurement grid is known, use integer units in both columns before subtraction. Display precision cannot restore a broken tie. At T = 11, the normal approximation gives 0.01558684 and exact enumeration of 8,192 nonzero sign assignments gives 0.013671875. The CSV records both. The approximation check reflects the pinned implementation, not an exact test.
* For 77, adding the squared fitted value to an additive least-squares model gives F = 7.89885, p = 0.03753. The reported F = 0.2236 gives the opposite decision at 5%. The printed effect calculations use marginal totals where the fitted model uses means.
* For 82, lack of fit and nonzero slope answer separate questions. For 100, the printed correction 1.01959 is supplied explicitly. Direct conversion of the 250 reported degrees gives a resultant of 247.078616 versus 238.550 in the example. The source of this disagreement remains unresolved.

The CSV notes state the convention and any reconstruction for individual comparisons. One case per procedure cannot validate every tail, alternative, parameter boundary, input representation or probability. No adjustment was made to the production kernels to obtain agreement with the book.


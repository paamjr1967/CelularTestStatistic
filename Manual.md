# CelularTestStatistic · Quick user manual

## 1. Open the application

[Open the hosted application](https://paamjr1967.github.io/CelularTestStatistic/) in Chrome on Android or Safari on iPhone, or follow the [local launch instructions](README.md#local-launch). Keep the tab open and wait for **Python ready**. The browser downloads Python, NumPy and SciPy. The first start needs an internet connection and can take a while.

Search by test number or name, or select a family. Tap the star beside a test to save it in this browser. **Saved** shows only starred tests. **Load example** replaces the current form with synthetic data. **Clear inputs** restores an empty form and its default parameters. Returning to **All tests** retains the current entries in this tab. A reload clears them.

## 2. Enter observations

Tap a cell and type a number. Use a point or a comma for decimals. Do not use thousands separators. **±** changes the sign. After **E**, it changes the exponent sign. For −0.0025, enter `2.5`, tap **±**, **E**, **±**, then enter `3`. **Next** moves to the following numeric field.

Use **+ Row**, **− Row**, **+ Col** and **− Col** to resize a grid. Removal acts on the last row or column. A two-by-two table has fixed dimensions. In replicated models, each sheet represents a level of factor A, each row a level of B and each column a replicate. Keep all sheets the same size. Scroll inside wide tables to reach further columns.

## 3. Paste a spreadsheet

1. Select the numeric cells without headers in the source spreadsheet and press **Ctrl+C** or choose **Copy**.
2. Tap **Paste** below the destination grid. Tap and hold inside the text box and choose **Paste**, or press **Ctrl+V**. Use **Command+C** and **Command+V** on a Mac.
3. Use the default separator for tabs, spaces or semicolons. Choose **Comma** for simple comma-separated data with decimal points. Quoted CSV fields are unsupported.
4. Check the block and tap **Replace data**. An empty field or an uneven row requires correction. For a vector, a pasted block is read one row at a time.

Pasting a block directly into a grid starts at the selected cell. A paste at the first cell of an empty grid replaces the grid. **Copy** exports the current sheet as tab-separated text.

## 4. Try Fisher’s exact test

Open **39**. Paste the following independent-group counts. Each row contains successes and failures.

```text
5   1
5   13
```

Select **Fixed**, set **Places** to **2** and tap **Calculate**. The observed upper-left count is 5. The exact two-sided probability is approximately 0.05008321198. The displayed value is 0.05. At a prespecified threshold of 0.05, the original probability exceeds the threshold. Use the unrounded result for comparisons.

For a second example, select **07**, load its example and calculate. The sample is 1, 2, 4, 7. The hypothesised mean is 3. The result is a one-sample t statistic with three degrees of freedom.

## 5. Format or save results

| Mode | Example for 0.0123456 with three places |
| --- | --- |
| Standard | 0.0123456 |
| Fixed | 0.012 |
| Scientific | 1.235e-02 |
| Engineering | 12.346e-03 |

Select 0–12 decimal places in the last three modes. Engineering exponents are multiples of three. Changing the display reuses the stored result. **Copy results** copies the visible summary. **Save analysis** downloads a JSON file containing the inputs, original results and display settings. Store exported files carefully if the observations are sensitive.

## 6. Check assumptions and errors

Choose the procedure before inspecting the result. Check independence, matching, sample size and distributional assumptions. Use radians for angular data. A sequential procedure can return a decision to continue. A diagnostic can have no p-value. A blank or undefined probability is not zero.

For a calculation error, check empty cells, constant samples, group dimensions and parameter bounds. For a slow simulation, tap **Cancel calculation** to restart Python. Keep the seed and replicate count in the analysis record. The [method notes](README.md#method-notes) describe limitations of individual procedures.


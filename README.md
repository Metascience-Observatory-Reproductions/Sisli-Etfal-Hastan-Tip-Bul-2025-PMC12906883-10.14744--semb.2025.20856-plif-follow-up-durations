# Reproducing data in "A Novel Anatomical Closure Technique For PLIF: Improved Hemostasis, Reduced Drain Duration, and Enhanced Functional Outcomes" with a random number generator

## Summary

- All 44 values of Table 1's "Follow-up Duration (months)" column equal
  `np.clip(np.round(np.random.normal(27.3, 4.5, 44)), 24, 34)` after `np.random.seed(42)`:
  32 by rounding alone, 11 held at 24 months and 1 held at 34.
- The rest of Table 1 follows without further draws. The 44 surgery months are 44 evenly
  spaced dates from 2022-03-01 to 2023-10-01, and each last follow-up date is the surgery month
  plus the generated duration. In all, 132 of 132 date and duration cells are reproduced.
- The paper presents Table 1 as the individual follow-up of the 44 patients in a retrospective
  clinical study. It does not mention simulated or example values.
- Ten patients' last follow-up dates fall after the month the manuscript was received
  (8 July 2025), and four fall in 2026.
- The Results text gives a different follow-up summary for the same table, "35.3±6.70 months
  (range: 24–46 months)", while the 44 values in Table 1 have mean 27.16, SD 3.11 and range 24–34.

## Paper

Sever C, Kilinc BE, Bilgin E, Kilic M, Sivritas M, Kanar M. "A Novel Anatomical Closure
Technique For PLIF: Improved Hemostasis, Reduced Drain Duration, and Enhanced Functional
Outcomes." *The Medical Bulletin of Sisli Etfal Hospital* 2025; 59(4): 461–468.
[doi:10.14744/SEMB.2025.20856](https://doi.org/10.14744/SEMB.2025.20856) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC12906883).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table

Table 1 is captioned "Individual Follow-Up Durations of Patients in Both Study Groups". It has
one row per patient (P01–P44) with Group, Surgery Date, Last Follow-up Date and Follow-up
Duration (months). `follow_up_durations.csv` is the table transcribed from the article XML;
the PDF prints the same values.

What the paper says about the patients and the follow-up:

- Methods: "This retrospective study was approved by Health Science University Koşuyolu High
  Specialty Education and Research Hospital Ethics Committee with the decision numbered
  2025/05/1078 on April 8, 2025." and "Between March 2022 and January 2024, a total of 44
  patients diagnosed with degenerative lumbar spinal stenosis underwent PLIF and total
  laminectomy."
- Inclusion Criteria, item 3: "Completion of a minimum two-year follow-up period."
- Results, Demographic Data: "The mean follow-up period for both groups was 35.3±6.70 months
  (range: 24–46 months) ( Table 1 )." and "There were no significant differences between the
  groups in terms of demographic variables (p-values: age: 0.088, follow-up duration: 0.857,
  surgery duration: 0.430)."

The article has no data availability statement and no supplementary files. The words
"simulated", "seed", "hypothetical", "illustrative" and "example" do not occur in it; each use of
"random" concerns the non-randomised group allocation or future randomised trials.

## Finding

```python
import numpy as np
import pandas as pd

np.random.seed(42)
months = np.clip(np.round(np.random.normal(27.3, 4.5, 44)), 24, 34).astype(int)
surgery = pd.date_range("2022-03-01", "2023-10-01", periods=44)
last = [d.to_period("M") + m for d, m in zip(surgery, months)]
group = [1] * 19 + [2] * 25
```

- **Follow-up Duration: 44 of 44.** The durations are NumPy's first 44 normal draws after
  `np.random.seed(42)`, scaled to mean 27.3 and SD 4.5 and rounded to whole months. Eleven draws
  round below 24 and are printed as 24; one (P32, 35.6) rounds above 34 and is printed as 34.
  Without the bounds, 32 of 44 match. The minimum of 24 equals the paper's two-year inclusion
  criterion.
- **Surgery Date: 44 of 44.** The months equal `pd.date_range("2022-03-01", "2023-10-01",
  periods=44)` printed as `YYYY-MM`, that is, one surgery every 13.5 days. No draws are used.
  Among start dates in March 2022 and end dates from October 2023 to January 2024, this is the
  only pair that reproduces all 44 months.
- **Last Follow-up Date: 44 of 44.** Each equals the surgery month plus the duration, so this
  column is derived from the other two. It uses the printed (rounded and bounded) durations.
- **Group.** P01–P19 are Group 1 and P20–P44 Group 2, so every Group 1 surgery precedes every
  Group 2 surgery.
- The paper does not say that any of these values were simulated.

Run `python replay.py` (NumPy only; the dates are computed with `np.linspace` instead of pandas).
It writes `compare.csv` and prints:

    Follow-up Duration (months): 44 of 44 cells reproduced (32 by rounding, 11 held at 24, 1 held at 34)
    Surgery Date: 44 of 44 cells reproduced
    Last Follow-up Date: 44 of 44 cells reproduced
    Group: 44 of 44 cells reproduced
    Patient ID: 44 of 44 cells reproduced

    132 of 132 Table 1 cells reproduced (follow-up durations, surgery dates, last follow-up dates).

## Published vs generated values

Selected rows; "held" marks a value printed at the 24 or 34 bound. `compare.csv` has all 44 rows
with the generator's exact output.

<table>
<tr><th rowspan="2">Patient ID</th><th rowspan="2">Group</th><th colspan="2">Surgery Date</th><th colspan="2">Last Follow-up Date</th><th colspan="3">Follow-up Duration (months)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated, as printed</th><th>generated, exact</th></tr>
<tr><td>P01</td><td>1</td><td>2022-03</td><td>2022-03</td><td>2024-09</td><td>2024-09</td><td>30</td><td>30</td><td>29.535</td></tr>
<tr><td>P02</td><td>1</td><td>2022-03</td><td>2022-03</td><td>2024-06</td><td>2024-06</td><td>27</td><td>27</td><td>26.678</td></tr>
<tr><td>P03</td><td>1</td><td>2022-03</td><td>2022-03</td><td>2024-09</td><td>2024-09</td><td>30</td><td>30</td><td>30.215</td></tr>
<tr><td>P04</td><td>1</td><td>2022-04</td><td>2022-04</td><td>2025-02</td><td>2025-02</td><td>34</td><td>34</td><td>34.154</td></tr>
<tr><td>P14</td><td>1</td><td>2022-08</td><td>2022-08</td><td>2024-08</td><td>2024-08</td><td>24</td><td>24 (held)</td><td>18.690</td></tr>
<tr><td>P19</td><td>1</td><td>2022-10</td><td>2022-10</td><td>2024-10</td><td>2024-10</td><td>24</td><td>24 (held)</td><td>23.214</td></tr>
<tr><td>P20</td><td>2</td><td>2022-11</td><td>2022-11</td><td>2024-11</td><td>2024-11</td><td>24</td><td>24 (held)</td><td>20.945</td></tr>
<tr><td>P32</td><td>2</td><td>2023-04</td><td>2023-04</td><td>2026-02</td><td>2026-02</td><td>34</td><td>34 (held)</td><td>35.635</td></tr>
<tr><td>P41</td><td>2</td><td>2023-08</td><td>2023-08</td><td>2026-03</td><td>2026-03</td><td>31</td><td>31</td><td>30.623</td></tr>
<tr><td>P44</td><td>2</td><td>2023-10</td><td>2023-10</td><td>2025-12</td><td>2025-12</td><td>26</td><td>26</td><td>25.945</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **The table's own arithmetic holds.** Last Follow-up Date minus Surgery Date equals Follow-up
   Duration in 44 of 44 rows.
2. **The Results text does not describe Table 1.** The text cites Table 1 for a follow-up of
   35.3 ± 6.70 months, range 24–46. Table 1's 44 values give mean 27.16, SD 3.11, median 26,
   range 24–34. Group 1 averages 27.42 ± 3.31 and Group 2 26.96 ± 3.01. A t-test between the
   groups gives p = 0.632 (Mann–Whitney p = 0.666), against the reported 0.857.
3. **Values pile up at the bounds.** 11 of 44 durations are exactly 24 months and 4 are exactly
   34; none lies outside 24–34. In the generated stream, 11 values round below 24 and 1 rounds
   above 34, which accounts for every value held at a bound.
4. **Follow-up dates later than the article's history.** The XML history gives received
   8 July 2025, accepted 11 August 2025 and PMC release 13 October 2025. Last follow-up dates fall
   in a later month than receipt for 10 of 44 patients, than acceptance for 9, and than the PMC
   release for 7. Four are in 2026: P32 (2026-02), P35 (2026-01), P41 (2026-03) and P42 (2026-01).
5. **Surgery period.** The Methods give "Between March 2022 and January 2024"; Table 1's surgery
   dates run from 2022-03 to 2023-10.
6. **The recipe's parameters.** On a 0.01 grid, every mean from 27.24 to 27.46 and SD from 4.17
   to 4.73 (556 pairs) reproduces all 44 values; none has a whole or half-integer mean. The
   recipe uses the screen's roundest fit, 27.3 and 4.5. The unbounded draws have mean 26.46 and
   SD 4.14.
7. **Other statistics in the text** (recomputed from the printed summaries, not from data).
   - These agree with the paper: age p = 0.089 (paper 0.088), surgery duration p = 0.428 (0.430),
     gender p = 0.761, transfusion 8/19 vs 6/25 p = 0.202, complications 2/19 vs 1/25
     p = 0.395, and reoperation 1/19 vs 0/25 p = 0.246.
   - These do not: the Day 3 haemoglobin drop, 2.60 ± 0.70 vs 1.98 ± 0.70, gives p = 0.006
     (Table 3: 0.033). Estimated blood loss, 393.95 ± 42.966 vs 386.60 ± 26.799, gives p = 0.490
     (Abstract: 0.044). Preoperative haemoglobin gives p = 0.410 (text: 0.202).
   - The text gives 26 female and 18 male patients, but the group counts add up to 22 and 22.
     Group 1's complication rate of 10.5% is 2 of 19 patients, while three events are listed.
8. **Table 2 is internally consistent.** SE equals SD/√N within rounding in 32 of 32 rows, and
   all 20 means of integer-scored measures are possible for their N (GRIM).

## Not explained

- **Where 35.3 ± 6.70 (range 24–46) comes from.** No subset of Table 1 has a value above 34, and
  the text's summary does not match the table it cites.
- **The follow-up p-value of 0.857.** Neither a t-test nor a Mann–Whitney test on Table 1 gives it.
- **Why the dates run past the publication history.** A last follow-up date after acceptance or
  publication cannot have been recorded before the paper was written; how these dates entered the
  table is not established here.

## Open checks

- **Table 2 and the text's other summaries.** They are group means, SDs and p-values; the
  per-patient values behind them are not published, so they cannot be screened against a
  generator. Some do not agree with their own reported p-values (observation 7).
- **Software.** The Statistical Analysis section names Jamovi (v2.6). This repository does not
  test whether Jamovi, or R, can produce NumPy's legacy stream; the reproduction uses NumPy.
- **Earlier version.** A web search for the title found no preprint, thesis or conference
  version.
- **Article versions.** Whether Table 1 was added in a revision (the XML lists a PMC change on
  17 February 2026) was not checked.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-08).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the
  values entered the paper.

## Technical notes

- The stream is NumPy's legacy `RandomState` (Mersenne Twister, `init_genrand(42)`), normal
  draws by the polar method, positions 0–43 with no draws skipped. `np.random.normal(27.3, 4.5,
  44)` is bit-identical to `27.3 + 4.5 * standard_normal(44)`.
- `np.round` rounds halves to even. The closest generated value to a half is 0.019 away
  (`checks.py`), so the rounding rule does not matter here. Bounding before or after rounding
  gives the same 44 values; `replay.py` rounds first.
- The screen's fit claimed 32 values and set aside the 12 printed at a bound, so the kit below
  reports 32 of 32. `replay.py` here adds the 24/34 bounds and reproduces all 44.
- `replay.py` builds the surgery dates with `np.linspace` over nanosecond timestamps. This
  differs from `pd.date_range` by under a microsecond and gives the same months.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table 1, column 'Follow-up Duration (months)' | `np.random.seed(42)`, then `np.random.normal(27.3, 4.5, 44)` | — | 0–43 | 32 of 32 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `follow_up_durations.csv` | Table 1, transcribed from the article XML (44 patients, 5 columns) |
| `replay.py` | regenerates Table 1 with NumPy and compares every cell; writes `compare.csv`; exits non-zero on any mismatch |
| `checks.py` | consistency checks that need no generator, plus the parameter and surgery-date searches |
| `compare.csv` | per patient: published, generated (the generator's exact output) and diff (published − generated) |
| `requirements.txt` | `numpy`, `scipy` |
| `sources/` | the article XML and PDF for local reference; not committed (see `.gitignore`) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Financial Disclosure). "The authors declared that this study has received no financial support or any funding."

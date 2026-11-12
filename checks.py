"""Consistency checks for Sever et al. 2025 that need no knowledge of the generator, plus two
bounded searches (the recipe's parameter range and the surgery-date spacing).

Numbers quoted from the paper are typed in below with the section they come from.
"""

import csv
import math
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "follow_up_durations.csv", encoding="utf-8")))
mon = lambda s: int(s[:4]) * 12 + int(s[5:7]) - 1
dur = np.array([int(r["Follow-up Duration (months)"]) for r in rows])
grp = np.array([int(r["Group"]) for r in rows])
surg = [r["Surgery Date"] for r in rows]
last = [r["Last Follow-up Date"] for r in rows]
g1, g2 = dur[grp == 1], dur[grp == 2]

print("1. Table 1 arithmetic")
k = sum(mon(l) - mon(s) == d for s, l, d in zip(surg, last, dur))
print(f"   Last Follow-up Date - Surgery Date = Follow-up Duration in {k} of {len(rows)} rows")
print(f"   Group 1 = rows {np.where(grp == 1)[0].min() + 1}-{np.where(grp == 1)[0].max() + 1} (n={len(g1)}), "
      f"Group 2 = rows {np.where(grp == 2)[0].min() + 1}-{np.where(grp == 2)[0].max() + 1} (n={len(g2)})")
s1 = [s for s, g in zip(surg, grp) if g == 1]
s2 = [s for s, g in zip(surg, grp) if g == 2]
print(f"   Group 1 surgery dates {min(s1)} to {max(s1)}; Group 2 surgery dates {min(s2)} to {max(s2)}")

print("\n2. Table 1 against the Results text")
print(f"   Table 1, all 44: mean {dur.mean():.2f} +- {dur.std(ddof=1):.2f} (SD), median {np.median(dur):.0f}, "
      f"range {dur.min()}-{dur.max()}")
print("   Results text:    mean 35.3 +- 6.70, range 24-46 (\"The mean follow-up period for both groups ...\")")
print(f"   Group 1 mean {g1.mean():.2f} +- {g1.std(ddof=1):.2f}; Group 2 mean {g2.mean():.2f} +- {g2.std(ddof=1):.2f}")
t = stats.ttest_ind(g1, g2)
u = stats.mannwhitneyu(g1, g2)
print(f"   group comparison: Student t p = {t.pvalue:.3f}, Mann-Whitney U p = {u.pvalue:.3f}; text reports 0.857")

print("\n3. Values at the bounds")
print(f"   {(dur == 24).sum()} of 44 durations are exactly 24 months (the minimum); "
      f"{(dur == 34).sum()} are exactly 34 (the maximum); none is below 24 or above 34")
print("   Inclusion criterion 3: \"Completion of a minimum two-year follow-up period.\"")

print("\n4. Range of the recipe's parameters (clip(round(a + b*z), 24, 34), z = seed-42 normals)")
z = np.random.RandomState(42).standard_normal(44)
A = np.round(np.arange(26.0, 29.0, 0.01), 2)
B = np.round(np.arange(3.0, 6.0, 0.01), 2)
ok = [(a, b) for a in A for b in B if (np.clip(np.round(a + b * z), 24, 34) == dur).all()]
ok = np.array(ok)
print(f"   {len(ok)} (a, b) pairs on a 0.01 grid reproduce all 44: a {ok[:, 0].min():.2f}-{ok[:, 0].max():.2f}, "
      f"b {ok[:, 1].min():.2f}-{ok[:, 1].max():.2f}")
one_dec = [(a, b) for a, b in ok if abs(a * 10 - round(a * 10)) < 1e-9 and abs(b * 10 - round(b * 10)) < 1e-9]
half = sum(abs(a * 2 - round(a * 2)) < 1e-9 for a, _ in ok)
print(f"   pairs with a whole or half-integer mean a: {half}; (27.3, 4.5) is the screen's roundest fit")
print(f"   pairs with one decimal: {len(one_dec)}, e.g. {[(float(a), float(b)) for a, b in one_dec[:6]]}")
print(f"   without the clip, round(27.3 + 4.5*z) equals {(np.round(27.3 + 4.5 * z) == dur).sum()} of 44")
raw = 27.3 + 4.5 * z
print(f"   bound after rounding: {(np.clip(np.round(raw), 24, 34) == dur).sum()} of 44; "
      f"bound before rounding: {(np.round(np.clip(raw, 24, 34)) == dur).sum()} of 44")
print(f"   closest generated value to a half: {np.abs(raw - np.floor(raw) - 0.5).min():.3f} away")
print(f"   generated values that round below 24: {(np.round(raw) < 24).sum()}, above 34: {(np.round(raw) > 34).sum()}")
print(f"   unclipped generated values: mean {raw.mean():.2f} +- {raw.std(ddof=1):.2f}, "
      f"range {raw.min():.2f}-{raw.max():.2f}")

print("\n5. Surgery dates: evenly spaced dates, start 2022-03-01..2022-03-31, end 2023-10-01..2024-01-31")
hits = []
D = np.datetime64
for s in range(31):
    for e in range(123):
        st = (D("2022-03-01") + s).astype("datetime64[ns]").astype(np.int64)
        en = (D("2023-10-01") + e).astype("datetime64[ns]").astype(np.int64)
        d = np.linspace(st, en, 44).astype(np.int64).astype("datetime64[ns]").astype("datetime64[M]")
        if [str(x) for x in d] == surg:
            hits.append((str(D("2022-03-01") + s), str(D("2023-10-01") + e)))
print(f"   {len(hits)} (start, end) pair(s) reproduce all 44 surgery months: {hits}")
span = int((D("2023-10-01") - D("2022-03-01")).astype(int))
print(f"   spacing for 2022-03-01..2023-10-01: {span} days / 43 = {span / 43:.2f} days")
print("   Methods: \"Between March 2022 and January 2024, a total of 44 patients ...\"; "
      f"Table 1 spans {surg[0]} to {surg[-1]}")

print("\n6. Last follow-up dates against the article's history (XML <history>, <pub-history>)")
for label, ym in [("received 8 Jul 2025", "2025-07"), ("accepted 11 Aug 2025", "2025-08"),
                  ("PMC release 13 Oct 2025", "2025-10"), ("PMC last change 17 Feb 2026", "2026-02")]:
    later = [r["Patient ID"] for r in rows if mon(r["Last Follow-up Date"]) > mon(ym)]
    print(f"   last follow-up in a month after {label}: {len(later)} of 44 patients")
print(f"   2026 dates: {[(r['Patient ID'], r['Last Follow-up Date']) for r in rows if r['Last Follow-up Date'] >= '2026']}")
print("   Methods: ethics approval \"on April 8, 2025\" for a \"retrospective study\"")

print("\n7. Other statistics in the text, recomputed from the printed summaries")
def tt(m1, s1, n1, m2, s2, n2):
    return stats.ttest_ind_from_stats(m1, s1, n1, m2, s2, n2).pvalue
def chi(t):
    return stats.chi2_contingency(t, correction=False)[1]
checks = [
    ("age 53.4+-6.84 vs 56.7+-5.74, t-test", tt(53.4, 6.84, 19, 56.7, 5.74, 25), "0.088"),
    ("surgery duration 177.7+-15.52 vs 173.0+-21.70, t-test", tt(177.7, 15.52, 19, 173.0, 21.70, 25), "0.430"),
    ("gender 10M/9F vs 12M/13F, chi-square", chi([[10, 9], [12, 13]]), "0.761"),
    ("transfusion 8/19 (42.1%) vs 6/25 (24.0%), chi-square", chi([[8, 11], [6, 19]]), "0.202"),
    ("complications 2/19 (10.5%) vs 1/25 (4.0%), chi-square", chi([[2, 17], [1, 24]]), "0.395"),
    ("reoperation 1/19 (5.3%) vs 0/25, chi-square", chi([[1, 18], [0, 25]]), "0.246"),
    ("Hb drop 2.60+-0.70 vs 1.98+-0.70 (Table 3), t-test", tt(2.60, .70, 19, 1.98, .70, 25), "0.033 (Table 3)"),
    ("estimated blood loss 393.95+-42.966 vs 386.60+-26.799 (Table 2), t-test",
     tt(393.95, 42.966, 19, 386.60, 26.799, 25), "0.044 (Abstract)"),
    ("preop Hgb 12.84+-1.234 vs 13.17+-1.354 (Table 2), t-test", tt(12.84, 1.234, 19, 13.17, 1.354, 25),
     "0.202 (\"Preoperative blood levels\")"),
]
for what, p, rep in checks:
    print(f"   {what}: p = {p:.3f}; paper {rep}")
print("   sex counts: text 26 female / 18 male overall; groups 9+13 = 22 female, 10+12 = 22 male")
print("   complications: Group 1 \"10.5% (2 hematomas, 1 infection)\" = 2/19 patients with 3 events listed; "
      "overall \"6.8% (3 patients)\" = 3/44")

print("\n8. Table 2: SE = SD / sqrt(N), and integer-scale means (GRIM)")
T2 = [  # variable, N, mean, SD, SE, integer scale?
    ("BMI", 19, 25.68, 2.286, .5246, 1), ("BMI", 25, 26.96, 2.354, .4707, 1),
    ("Estimated Blood Loss", 19, 393.95, 42.966, 9.8570, 0), ("Estimated Blood Loss", 25, 386.60, 26.799, 5.3597, 0),
    ("Length of Stay", 19, 4.84, .765, .1754, 1), ("Length of Stay", 25, 3.96, .676, .1352, 1),
    ("Preop Hgb", 19, 12.84, 1.234, .2832, 0), ("Preop Hgb", 25, 13.17, 1.354, .2708, 0),
    ("Postop Hgb 1st day", 19, 10.45, 1.243, .2852, 0), ("Postop Hgb 1st day", 25, 10.75, 1.375, .2749, 0),
    ("Postop Hgb 3rd day", 19, 10.24, .788, .1808, 0), ("Postop Hgb 3rd day", 25, 11.19, .727, .1454, 0),
    ("Drain (cc)", 19, 317.11, 27.250, 6.2515, 0), ("Drain (cc)", 25, 157.60, 25.582, 5.1163, 0),
    ("Drain index", 19, 102.47, 8.078, 1.8531, 0), ("Drain index", 25, 55.25, 9.509, 1.9019, 0),
    ("LBP VAS baseline", 19, 6.53, .964, .2212, 1), ("LBP VAS baseline", 25, 6.16, .943, .1887, 1),
    ("LBP VAS 1st week", 19, 3.32, 1.003, .2301, 1), ("LBP VAS 1st week", 25, 2.08, .572, .1143, 1),
    ("LBP VAS 1st month", 19, 1.74, .653, .1499, 1), ("LBP VAS 1st month", 25, 1.16, .374, .0748, 1),
    ("LBP VAS 3rd month", 19, 1.16, .375, .0859, 1), ("LBP VAS 3rd month", 25, 1.08, .277, .0554, 1),
    ("ODI baseline", 19, 63.16, 9.748, 2.2364, 1), ("ODI baseline", 25, 64.20, 6.069, 1.2138, 1),
    ("ODI 1st week", 19, 36.58, 8.002, 1.8358, 1), ("ODI 1st week", 25, 32.60, 4.359, .8718, 1),
    ("ODI 1st month", 19, 26.84, 4.153, .9529, 1), ("ODI 1st month", 25, 25.00, 3.536, .7071, 1),
    ("ODI 3rd month", 19, 22.63, 2.565, .5884, 1), ("ODI 3rd month", 25, 21.20, 2.179, .4359, 1),
]
se_ok = sum(abs(sd / math.sqrt(n) - se) <= 0.0005 / math.sqrt(n) + 0.00005 for _, n, _, sd, se, _ in T2)
grim = [(v, n, m) for v, n, m, _, _, i in T2 if i and abs(round(m * n) / n - m) > 0.005 + 1e-9]
print(f"   SE = SD/sqrt(N) within the rounding of the printed SD and SE in {se_ok} of {len(T2)} rows")
print(f"   integer-scale means consistent with N (GRIM): {sum(1 for x in T2 if x[5]) - len(grim)} of "
      f"{sum(1 for x in T2 if x[5])}; inconsistent: {grim}")
print("   Table 2 prints group summaries only; the per-patient values behind it are not published.")

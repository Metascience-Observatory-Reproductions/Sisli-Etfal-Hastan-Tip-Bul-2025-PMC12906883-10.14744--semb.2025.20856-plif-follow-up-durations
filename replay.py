"""Regenerate Table 1 of Sever et al. 2025 (Med Bull Sisli Etfal Hosp 59(4):461-468) and compare it
cell by cell with the published table (follow_up_durations.csv).

Recipe (NumPy only):
    np.random.seed(42)
    months  = np.clip(np.round(np.random.normal(27.3, 4.5, 44)), 24, 34)
    surgery = 44 evenly spaced dates from 2022-03-01 to 2023-10-01, printed as YYYY-MM
              (this is pandas' pd.date_range("2022-03-01", "2023-10-01", periods=44))
    last    = surgery month + months
    group   = 1 for the first 19 patients, 2 for the other 25

Writes compare.csv and exits non-zero unless every cell is reproduced.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N, N1 = 44, 19
LOW, HIGH = 24, 34

# ---- the generator ---------------------------------------------------------------------------
np.random.seed(42)
raw = np.random.normal(27.3, 4.5, N)          # stream positions 0-43 (legacy polar normal)
months = np.clip(np.round(raw), LOW, HIGH)    # whole months, held at 24 and 34

# ---- the dates (no random draws) -------------------------------------------------------------
start = np.datetime64("2022-03-01", "ns").astype(np.int64)
end = np.datetime64("2023-10-01", "ns").astype(np.int64)
surgery = np.linspace(start, end, N).astype(np.int64).astype("datetime64[ns]").astype("datetime64[M]")
last = surgery + months.astype(int).astype("timedelta64[M]")
fmt = lambda m: str(m)                        # datetime64[M] prints as YYYY-MM

# ---- compare --------------------------------------------------------------------------------
pub = list(csv.DictReader(open(HERE / "follow_up_durations.csv", encoding="utf-8")))
assert len(pub) == N
out = []
ok = {"Follow-up Duration (months)": 0, "Surgery Date": 0, "Last Follow-up Date": 0, "Group": 0, "Patient ID": 0}
n_round = n_low = n_high = 0
for i, r in enumerate(pub):
    pid = f"P{i + 1:02d}"
    grp = "1" if i < N1 else "2"
    p_m = float(r["Follow-up Duration (months)"])
    g_m = float(raw[i])
    d = p_m - g_m
    ok["Patient ID"] += r["Patient ID"] == pid
    ok["Group"] += r["Group"] == grp
    ok["Surgery Date"] += r["Surgery Date"] == fmt(surgery[i])
    ok["Last Follow-up Date"] += r["Last Follow-up Date"] == fmt(last[i])
    if p_m == months[i]:
        ok["Follow-up Duration (months)"] += 1
        if round(g_m) < LOW:
            n_low += 1
        elif round(g_m) > HIGH:
            n_high += 1
        else:
            n_round += 1
    out.append({
        "row": i + 1,
        "patient_id": r["Patient ID"],
        "group_published": r["Group"], "group_generated": grp, "group_diff": "",
        "surgery_date_published": r["Surgery Date"], "surgery_date_generated": fmt(surgery[i]), "surgery_date_diff": "",
        "last_follow_up_published": r["Last Follow-up Date"], "last_follow_up_generated": fmt(last[i]),
        "last_follow_up_diff": "",
        "follow_up_months_published": r["Follow-up Duration (months)"], "follow_up_months_generated": repr(g_m),
        "follow_up_months_diff": "0" if d == 0 else f"{d:.2e}",
    })

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for k, v in ok.items():
    extra = ""
    if k.startswith("Follow-up"):
        extra = f" ({n_round} by rounding, {n_low} held at {LOW}, {n_high} held at {HIGH})"
    print(f"{k}: {v} of {N} cells reproduced{extra}")
main = ok["Follow-up Duration (months)"] + ok["Surgery Date"] + ok["Last Follow-up Date"]
print(f"\n{main} of {3 * N} Table 1 cells reproduced (follow-up durations, surgery dates, last follow-up dates).")
sys.exit(0 if all(v == N for v in ok.values()) else 1)

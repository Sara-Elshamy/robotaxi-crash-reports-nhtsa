"""What kinds of crashes does Zoox report to NHTSA, and how do they differ from Waymo's?

Data: NHTSA Standing General Order 2021-01, ADS incident reports (public CSV,
static.nhtsa.gov, downloaded 2026-12-01). Covers reports submitted 2025-2026.
Caveat: these are counts of reported crashes, NOT rates. No public mileage is
available here, so nothing below says which fleet is safer per mile.
Author: Sara Elshamy
"""
import sys, re
import numpy as np, pandas as pd
import matplotlib.pyplot as plt

path = sys.argv[1] if len(sys.argv) > 1 else "SGO-2021-01_Incident_Reports_ADS.csv"
df = pd.read_csv(path, low_memory=False, encoding="latin-1")
# keep the latest version of each report
df = df.sort_values("Report Version").groupby("Report ID", as_index=False).last()

def wilson(k, n, z=1.96):
    if n == 0: return (np.nan, np.nan, np.nan)
    p = k / n; d = 1 + z**2 / n
    c = (p + z**2 / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / d
    return p, c - h, c + h

df["struck_from_rear"] = (df["SV Contact Area - Rear"].astype(str).str.upper().eq("Y")) & (
    df["SV Contact Area - Front"].astype(str).str.upper().ne("Y"))
df["sv_stopped"] = df["SV Pre-Crash Movement"].isin(["Stopped", "Parked"])
df["injury"] = df["Highest Injury Severity Alleged"].astype(str).str.contains("Minor|Moderate|Serious|Fatal", case=False)
narr = df["Narrative"].fillna("").str.lower()
df["mentions_braking"] = narr.str.contains(r"\bbrak", regex=True)

rows = []
for ent in ["Zoox, Inc.", "Waymo LLC"]:
    s = df[df["Reporting Entity"] == ent]; n = len(s)
    for col, lab in [("struck_from_rear", "AV struck in the rear"), ("sv_stopped", "AV stopped/parked at impact"),
                     ("injury", "Any injury alleged"), ("mentions_braking", "Narrative mentions braking")]:
        p, lo, hi = wilson(int(s[col].sum()), n)
        rows.append({"operator": ent.split(",")[0].split(" LLC")[0], "measure": lab, "n_reports": n,
                     "count": int(s[col].sum()), "share": p, "ci_low": lo, "ci_high": hi})
res = pd.DataFrame(rows)
print(res.to_string(index=False, float_format=lambda v: f"{v:.2f}"))

z = df[df["Reporting Entity"] == "Zoox, Inc."].copy()
z["month"] = pd.to_datetime(z["Incident Date"], format="%b-%Y", errors="coerce")
monthly = z.groupby("month").size()
print("\nZoox reports by incident month:\n", monthly.to_string())
print("\nZoox reports by city:\n", z["City"].value_counts().to_string())
moving_rear = z[z["struck_from_rear"] & ~z["sv_stopped"]]
print(f"\nZoox: struck in rear while MOVING (not stopped): {len(moving_rear)} of {len(z)}")

fig, ax = plt.subplots(figsize=(8, 3.8))
meas = res["measure"].unique(); x = np.arange(len(meas)); w = 0.38
for i, (op, col) in enumerate([("Zoox", "#2a6f97"), ("Waymo", "#adb5bd")]):
    r = res[res.operator == op].set_index("measure").loc[meas]
    ax.bar(x + (i - 0.5) * w, r["share"], w, color=col, label=f"{op} (n={int(r['n_reports'].iloc[0])})",
           yerr=[r["share"] - r["ci_low"], r["ci_high"] - r["share"]], capsize=3)
ax.set_xticks(x); ax.set_xticklabels(meas, fontsize=8); ax.set_ylim(0, 1)
ax.set_ylabel("Share of reported crashes"); ax.legend(frameon=False)
ax.set_title("Crash types in NHTSA SGO reports, 2025-2026 (95% Wilson CIs)")
fig.tight_layout(); fig.savefig("zoox_vs_waymo_crash_types.png", dpi=160)
res.to_csv("zoox_vs_waymo_crash_types.csv", index=False)

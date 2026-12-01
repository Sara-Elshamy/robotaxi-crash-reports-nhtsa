# What robotaxi crash reports say: Zoox vs Waymo (NHTSA SGO, 2025-2026)
**Data:** NHTSA Standing General Order 2021-01, ADS incident reports (public CSV, downloaded 2026-12-01).
I kept only the latest version of each report: 93 Zoox reports and 1,441 Waymo reports, with incidents from June 2025 to October 2026.

**Caveat:** these are counts of reported crashes, not crash rates. No mileage is published with them, so none of this says which fleet is safer per mile.

## What I found
1. **Zoox's reports are growing as the fleet scales.** There were 2–6 a month in 2025, rising to 12 in March 2026 and 15 in September 2026. The reports are split evenly between San Francisco (37) and Las Vegas (36), with Miami (6) and Austin (5) newly appearing.
2. **Braking shows up far more often in Zoox's narratives.**
   - 39% of Zoox reports mention braking (95% Wilson CI 29–49%), against 4% of Waymo's (3–5%).
   - In 34 of the 40 braking mentions, it is the Zoox vehicle itself braking just before contact.
   - This is consistent with press reports that Zoox robotaxis were rear-ended after braking hard for debris.
   - Neither company redacts its narratives, so the gap is real in the text. It could still partly reflect how each company writes its reports.
3. **Being struck from behind is common, and not clearly worse for Zoox.**
   - 29% of Zoox reports (CI 21–39%) involve being hit in the rear, against 23% for Waymo (21–25%).
   - The confidence intervals overlap, so this alone is not a significant difference.
4. **Injuries are rare and similar.** 12% of Zoox reports allege an injury (CI 7–20%), against 10% for Waymo (9–12%). Nearly all are minor.

## Why it matters
Zoox's safety case uses estimated miles per Collision, Injury and Fatality (CIF) event, combining simulation with real driving.

With only about 90 real-world events across several cities, any per-city or per-crash-type rate will have wide uncertainty. That is exactly what Bayesian (Poisson–Gamma) intervals and simulation-informed priors are for.

The question I would ask next is this: does "brake hard for debris" lower expected CIF overall, even if it raises rear-end exposure? Answering it means a trade-off model, not a single rate.

Files: `zoox_sgo_analysis.py` (reproducible), `zoox_vs_waymo_crash_types.png`, `zoox_vs_waymo_crash_types.csv`.

## Reproduce
```
python zoox_sgo_analysis.py SGO-2021-01_Incident_Reports_ADS.csv
```
Requires Python 3 with pandas, numpy, matplotlib.

## Data
NHTSA Standing General Order 2021-01, ADS incident reports (public CSV from static.nhtsa.gov, downloaded 2026-12-01).

---
*Independent analysis of public data by Sara Elshamy (M.S. Data Science, University of Rochester). Not affiliated with or endorsed by any company named here.*

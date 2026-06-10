# War's sleep-mediated mortality, from open digital traces — code & data

Reproduction materials for *"Beyond the bombs: war's uncounted, sleep-mediated mortality,
measured from open digital traces."* Everything runs on Python 3 standard library plus
`numpy`, `scipy`, `matplotlib`; no paid data or API keys.

## What's here
```
code/    analysis & figure scripts
data/    derived results (JSON) + the air-raid-alert dataset (alerts_en.csv)
figures/ the 8 manuscript figures (300 dpi PNG)
```
The ~47 MB of cached hourly Wikipedia pageviews are **not** shipped — they are regenerated
automatically from the public Wikimedia Pageviews REST API the first time you run the
scripts (cached under `figures/_cache/`).

## Pipeline (run in this order)
| step | script | produces |
|---|---|---|
| Instrument — diurnal reshape / DiD / dose-response / quake | `run.py`, `doseresp.py`, `quake_hourly.py` | Results §1–5 numbers |
| Figures 1–4 (exposure) | `make_figures.py` | `figures/fig1–4.png` |
| Event-study DiD (21-edition panel, permutation, spec-curve) | `didtest.py` | `did_results.json`, Fig 8 via `make_fig_did.py` |
| Full-war night-share trajectory | `trajectory.py` | `traj_nightshare.json` |
| Season-control vs 2018–19 baseline | `deseason.py` | `traj_anomaly.json` |
| Placebo controls (Poland/Czechia/Germany/France) | `deseason_controls.py` | `traj_controls.json`; Fig 7 via `make_fig_anomaly.py` |
| Burden Monte-Carlo (transparent cf, joint grid, step-down tail) | `burden2.py` | Results §6–9 numbers; Figs 5–6 via `make_figures_burden.py` |
| Cross-national negative test | `covid_xc.py` | the COVID-fertility null (Methods §M7) |

Reproduce all figures: `python3 make_figures.py && python3 make_figures_burden.py &&
python3 make_fig_anomaly.py && python3 make_fig_did.py`. (First run fetches data; later
runs use the cache.)

## Data sources (all public)
- **Wikimedia Pageviews REST API** (hourly, per language edition): `wikimedia.org/api/rest_v1`.
- **Ukrainian air-raid-alert dataset** (`data/alerts_en.csv`): Vadimkin, *Ukrainian air-raid
  sirens dataset*, GitHub (volunteer data, 2022–present).
- **Published summary statistics / risk functions** are cited in the manuscript (Dashti
  2019; Timmers 2019; Wu/Zhang/Liu 2024; GeroScience 2025; Jawad 2019; etc.).

## Notes
- `burden2.py` supersedes the earlier `burden.py` (not included).
- Paths inside some scripts are absolute (`/Users/.../Documents/nature/...`); adjust the
  `OUT`/`CACHE` constants at the top of each script to your local path before running.
- Fixed RNG seed (`20260610`) makes the Monte-Carlo results reproducible.

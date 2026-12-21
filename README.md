# Drone Mission Intelligence

Flight telemetry analytics + mission risk/compliance for small drones:
battery drain, altitude/VLOS compliance, wind impact, battery health and
pre-flight risk scoring — built by a licensed RPC drone pilot who also
does data analytics.

## Honest data note (read first)

I do not own a drone and I have no personal flight logs. The telemetry in
this repo is **synthetic sample data** from a documented, physics-based,
seeded generator (`src/generate_data.py`, seed 42): 30 sample missions,
22,106 telemetry rows at 1 Hz. It is labelled synthetic everywhere it
appears and must never be quoted as real flights. The point of the
project is the pipeline: cleaning, SQL, EDA, risk scoring, battery
health, Excel and a Power BI model — all written so real DJI / RPTO
training logs converted to the same schema drop in unchanged.

## What it does

| Module | File | Output |
|---|---|---|
| Synthetic telemetry generator (physics: LiPo OCV + sag, wind, GPS, signal) | `src/generate_data.py` | `data/missions.csv`, `data/telemetry.csv`, `data/batteries.csv` |
| Ingestion, cleaning, data-quality checks, anomaly flags | `src/check_data.py`, `src/cleaning.py` | `data/telemetry_clean.csv`, `data/mission_summary.csv`, `docs/data-quality-report.md` |
| SQLite database | `src/build_db.py`, `sql/schema.sql` | `drone.db` |
| 12 SQL analysis questions | `sql/queries.sql`, `src/run_queries.py` | `docs/sql-results.md` |
| Pandas EDA + 5 charts | `src/eda.py` | `data/derived/*.csv`, `docs/assets/*.png`, `docs/eda-insights.md` |
| Pre-flight risk score (0-100) + compliance checks | `src/risk.py` | `data/derived/risk_assessment.csv` |
| Battery health (drain, sag, C-rate, health flag) | `src/battery.py` | `data/derived/battery_health.csv` |
| Excel workbook for Power BI import | `src/build_excel.py` | `drone_analytics.xlsx` |
| Power BI model + DAX + build guide | `dashboard/` | assembly pending (laptop sitting) |
| Tests | `tests/test_drone.py` | 11 tests, all passing |

## Sample-data findings (synthetic, pipeline proof)

- Average battery drain 3.45 %/min; wind vs drain correlation r = 0.73 —
  the windiest sample mission drained at 4.49 %/min.
- Compliance engine caught the injected cases: 1 mission above the
  120 m ceiling, 1 beyond the 500 m geofence, 2 landing below the 30%
  battery reserve; 5 compliance FAILs in total across 30 missions.
- Oldest pack (BAT-03, 205 cycles) flags RETIRE_SOON: 83.6% health,
  1.44 V average voltage sag vs 0.64 V for the newest pack.

Compliance thresholds (120 m AGL, VLOS, 30% reserve) are general
operating limits used as engineering checks, not legal advice — verify
current DGCA / Digital Sky rules before any real flight.

## Run it

```bash
pip install -r requirements.txt
python3 src/generate_data.py   # synthetic sample telemetry (seed 42)
python3 src/check_data.py      # cleaning + DQ report + mission summary
python3 src/build_db.py        # SQLite drone.db
python3 src/run_queries.py     # 12 SQL questions -> docs/sql-results.md
python3 src/eda.py             # derived CSVs, charts, insights
python3 src/build_excel.py     # drone_analytics.xlsx
python3 -m pytest tests/ -q    # 11 tests
```

## Architecture

```
generate_data.py ──> data/*.csv ──> check_data.py (cleaning.py)
                                        │
                    ┌───────────────────┼────────────────────┐
                build_db.py          eda.py              risk.py / battery.py
                drone.db          charts + derived      risk + health tables
                    │                   └──────────┬───────────┘
              run_queries.py                build_excel.py
              docs/sql-results.md        drone_analytics.xlsx ──> Power BI (dashboard/)
```

## Status

- [x] Generator, cleaning, SQLite, 12 SQL queries, EDA + charts
- [x] Risk scoring, compliance, battery health, Excel workbook
- [x] Tests (11 passing), insights, resume bullets, viva prep
- [ ] Power BI dashboard assembly — model/DAX/guide ready in `dashboard/`,
      assembly pending on laptop; no dashboard claimed until built
- [ ] Real-log mode: convert an RPTO/DJI log to the schema and re-run

# Data Quality Report

Source: **synthetic sample telemetry** from `src/generate_data.py` (seed 42). Not real flight logs — see README honesty note.

| Check | Result |
|---|---|
| Rows in | 22,106 |
| Missing values | 0 |
| Duplicates dropped (mission+second) | 0 |
| Values clipped to physical range | none |
| Battery monotone corrections | 0 |
| Rows out | 22,106 |
| Missions | 30 |
| Rows with >=1 anomaly flag | 1,211 |

## Anomaly seconds by type

| Anomaly | Seconds |
|---|---|
| voltage_sag | 668 |
| altitude_above_120m | 361 |
| battery_below_30pct | 274 |
| wind_high | 91 |
| gps_low | 61 |
| beyond_geofence_500m | 40 |

Cleaning rules live in `src/cleaning.py`: schema check, drop missing, de-duplicate, sort by mission/time, clip to physical ranges (counted, never silent), battery monotone non-increasing, per-row anomaly flags.

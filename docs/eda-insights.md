# EDA Insights

All numbers below are computed by `src/eda.py` from the **synthetic sample dataset** (seed 42). They describe the sample data and the pipeline behaviour — not real flights.

- Dataset: **30 missions**, **22,106 telemetry rows** (1 Hz), 368 total flight minutes, 122.5 km flown in-sample.
- Average drain **3.45 %/min**; fastest drain M003 at 4.49 %/min (waypoint_corridor, avg wind 8.74 m/s).
- Most efficient mission M024 (mapping_lawnmower): 136 m per 1% battery.
- Wind vs drain correlation **r = 0.73**; wind vs efficiency r = -0.17 — stronger wind, faster drain, fewer metres per percent.
- Distance vs RC signal correlation r = -0.97 (signal weakens with distance, as expected).
- Missions above 120 m: 1; beyond 500 m: 1; landed below 30% reserve: 2.
- Risk bands: {'LOW': 16, 'MODERATE': 13, 'HIGH': 1}; compliance FAILs total 5 across all missions.
- Battery health flags: BAT-01 GOOD (96.6% health, avg sag 0.639 V), BAT-02 WATCH (90.6% health, avg sag 1.076 V), BAT-03 RETIRE_SOON (83.6% health, avg sag 1.435 V), BAT-04 GOOD (94.6% health, avg sag 0.797 V).

Charts: `docs/assets/battery_curve.png`, `altitude_profile.png`, `flight_path.png`, `wind_vs_drain.png`, `mission_efficiency.png`.

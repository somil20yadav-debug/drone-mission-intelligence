# SQL Results

Actual outputs from `sql/queries.sql` run on `drone.db` by `src/run_queries.py`. Data is **synthetic sample telemetry** (seed 42) — see README honesty note.

## Q1. Har mission ka battery drain rate (% per minute) — sabse tez drain kahan?

| mission_id | mission_type | duration_min | battery_used_pct | drain_pct_per_min |
|---|---|---|---|---|
| M003 | waypoint_corridor | 7.78 | 35.0 | 4.49 |
| M007 | orbit_inspection | 13.22 | 52.9 | 4.0 |
| M014 | mapping_lawnmower | 16.37 | 64.3 | 3.93 |
| M026 | survey_grid | 18.63 | 72.0 | 3.86 |
| M018 | waypoint_corridor | 7.47 | 28.8 | 3.85 |
| M006 | survey_grid | 13.05 | 49.8 | 3.81 |
| M011 | survey_grid | 10.95 | 41.4 | 3.78 |
| M019 | mapping_lawnmower | 9.67 | 36.5 | 3.78 |
| M023 | waypoint_corridor | 5.97 | 21.7 | 3.64 |
| M027 | orbit_inspection | 14.22 | 51.1 | 3.6 |

## Q2. Kaunsi missions 120 m AGL ceiling ke paas ya upar gayi?

| mission_id | mission_type | max_altitude_m | metres_vs_120m_limit | verdict |
|---|---|---|---|---|
| M018 | waypoint_corridor | 126.0 | 6.0 | ABOVE LIMIT |
| M008 | waypoint_corridor | 103.2 | -16.8 | OK |
| M003 | waypoint_corridor | 103.1 | -16.9 | OK |
| M016 | survey_grid | 102.4 | -17.6 | OK |
| M013 | waypoint_corridor | 100.6 | -19.4 | OK |
| M029 | mapping_lawnmower | 97.2 | -22.8 | OK |
| M007 | orbit_inspection | 94.9 | -25.1 | OK |
| M006 | survey_grid | 90.2 | -29.8 | OK |
| M009 | mapping_lawnmower | 86.3 | -33.7 | OK |
| M011 | survey_grid | 83.9 | -36.1 | OK |

## Q3. VLOS distance: home se sabse door kaun gaya (500 m project threshold)?

| mission_id | mission_type | max_distance_home_m | verdict |
|---|---|---|---|
| M014 | mapping_lawnmower | 531.0 | BEYOND 500m |
| M017 | orbit_inspection | 433.8 | OK |
| M026 | survey_grid | 431.2 | OK |
| M001 | survey_grid | 424.6 | OK |
| M003 | waypoint_corridor | 416.6 | OK |
| M024 | mapping_lawnmower | 402.1 | OK |
| M023 | waypoint_corridor | 394.3 | OK |
| M006 | survey_grid | 394.0 | OK |
| M021 | survey_grid | 390.4 | OK |
| M018 | waypoint_corridor | 390.2 | OK |

## Q4. Mission efficiency: 1% battery mein kitne metre ude?

| mission_id | mission_type | distance_flown_m | battery_used_pct | efficiency_m_per_battery_pct |
|---|---|---|---|---|
| M024 | mapping_lawnmower | 5924.8 | 43.5 | 136.2 |
| M001 | survey_grid | 5655.5 | 42.4 | 133.4 |
| M013 | waypoint_corridor | 2149.5 | 16.3 | 131.9 |
| M012 | orbit_inspection | 3689.2 | 28.1 | 131.3 |
| M028 | waypoint_corridor | 1995.2 | 15.6 | 128.1 |
| M021 | survey_grid | 5197.7 | 42.2 | 123.1 |
| M014 | mapping_lawnmower | 7818.9 | 64.3 | 121.5 |
| M019 | mapping_lawnmower | 4426.2 | 36.5 | 121.3 |
| M011 | survey_grid | 4935.1 | 41.4 | 119.3 |
| M023 | waypoint_corridor | 2527.4 | 21.7 | 116.4 |

## Q5. Wind vs battery drain: hawa badhne par drain kitna badhta hai?

| wind_band | missions | avg_drain_pct_per_min | avg_efficiency_m_per_pct |
|---|---|---|---|
| calm <3 m/s | 14 | 3.26 | 101.3 |
| light 3-5 m/s | 9 | 3.37 | 92.5 |
| moderate 5-7 m/s | 5 | 3.82 | 98.7 |
| strong 7+ m/s | 2 | 4.17 | 77.8 |

## Q6. Anomaly seconds by type (telemetry level)

| anomaly_flags | seconds |
|---|---|
| voltage_sag | 384 |
| altitude_above_120m | 361 |
| battery_below_30pct;voltage_sag | 274 |
| wind_high | 91 |
| gps_low | 61 |
| beyond_geofence_500m | 30 |
| beyond_geofence_500m;voltage_sag | 10 |

## Q7. Battery pack comparison: purani pack kitni tez drain hoti hai?

| battery_id | cycles_at_start | usable_capacity_mah | missions | avg_drain_pct_per_min | avg_min_voltage_v | avg_current_a |
|---|---|---|---|---|---|---|
| BAT-01 | 42 | 7731 | 8 | 3.05 | 15.08 | 14.18 |
| BAT-04 | 67 | 7571 | 7 | 3.38 | 15.03 | 15.37 |
| BAT-02 | 118 | 7245 | 8 | 3.6 | 14.05 | 15.65 |
| BAT-03 | 205 | 6688 | 7 | 3.79 | 14.07 | 15.24 |

## Q8. Landing battery reserve: kaun 30% reserve ke neeche land hua?

| mission_id | mission_type | battery_end_pct | verdict |
|---|---|---|---|
| M022 | orbit_inspection | 15.7 | CRITICAL |
| M026 | survey_grid | 26.7 | LOW |
| M014 | mapping_lawnmower | 32.0 | RESERVE OK |
| M017 | orbit_inspection | 38.0 | RESERVE OK |
| M009 | mapping_lawnmower | 41.5 | RESERVE OK |
| M004 | mapping_lawnmower | 44.7 | RESERVE OK |
| M027 | orbit_inspection | 45.2 | RESERVE OK |
| M007 | orbit_inspection | 46.8 | RESERVE OK |
| M006 | survey_grid | 47.8 | RESERVE OK |
| M002 | orbit_inspection | 48.6 | RESERVE OK |

## Q9. Flight mode breakdown: samay kahan gaya (cruise/hover/RTH...)?

| flight_mode | seconds | pct_of_time | avg_current_a | avg_speed_ms |
|---|---|---|---|---|
| cruise | 15636 | 70.7 | 15.46 | 6.76 |
| hover | 3868 | 17.5 | 13.67 | 2.69 |
| rth | 967 | 4.4 | 14.84 | 6.52 |
| landing | 887 | 4.0 | 12.66 | 0.12 |
| takeoff | 748 | 3.4 | 17.36 | 0.0 |

## Q10. Mission type comparison: kaunsa kaam sabse zyada battery khata hai?

| mission_type | missions | avg_duration_min | avg_distance_m | avg_drain_pct_per_min | avg_efficiency_m_per_pct |
|---|---|---|---|---|---|
| waypoint_corridor | 6 | 6.4 | 2377.0 | 3.65 | 105.6 |
| survey_grid | 6 | 13.6 | 5212.0 | 3.57 | 110.2 |
| orbit_inspection | 6 | 15.6 | 5728.0 | 3.48 | 107.2 |
| mapping_lawnmower | 6 | 14.1 | 5363.0 | 3.43 | 112.0 |
| hover_test | 6 | 11.6 | 1734.0 | 3.1 | 48.3 |

## Q11. GPS aur signal ki sabse kamzor missions

| mission_id | mission_type | min_gps_satellites | min_signal_dbm | max_distance_home_m |
|---|---|---|---|---|
| M007 | orbit_inspection | 5 | -69.4 | 341.9 |
| M014 | mapping_lawnmower | 11 | -80.5 | 531.0 |
| M002 | orbit_inspection | 11 | -70.1 | 349.0 |
| M011 | survey_grid | 11 | -69.4 | 370.8 |
| M030 | hover_test | 11 | -50.9 | 5.6 |
| M020 | hover_test | 11 | -50.4 | 5.4 |
| M017 | orbit_inspection | 12 | -75.5 | 433.8 |
| M001 | survey_grid | 12 | -72.3 | 424.6 |
| M006 | survey_grid | 12 | -72.3 | 394.0 |
| M027 | orbit_inspection | 12 | -72.2 | 378.7 |

## Q12. Overall fleet summary (ek nazar mein poora dataset)

| missions | total_flight_minutes | total_distance_km | avg_drain_pct_per_min | total_anomaly_seconds | telemetry_rows |
|---|---|---|---|---|---|
| 30 | 368.4 | 122.49 | 3.45 | 1211 | 22106 |

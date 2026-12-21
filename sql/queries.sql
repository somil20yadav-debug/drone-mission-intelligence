-- Drone Mission Intelligence — SQL analysis questions.
-- Data is SYNTHETIC sample telemetry (seed 42); queries are written so they
-- run unchanged on real logs in the same schema.
-- Results: docs/sql-results.md (src/run_queries.py se bane hain)

-- Q1. Har mission ka battery drain rate (% per minute) — sabse tez drain kahan?
SELECT mission_id, mission_type, duration_min, battery_used_pct,
       drain_pct_per_min
FROM mission_summary
ORDER BY drain_pct_per_min DESC
LIMIT 10;

-- Q2. Kaunsi missions 120 m AGL ceiling ke paas ya upar gayi?
SELECT mission_id, mission_type, max_altitude_m,
       ROUND(max_altitude_m - 120, 1) AS metres_vs_120m_limit,
       CASE WHEN max_altitude_m > 120 THEN 'ABOVE LIMIT'
            WHEN max_altitude_m > 110 THEN 'NEAR LIMIT'
            ELSE 'OK' END AS verdict
FROM mission_summary
ORDER BY max_altitude_m DESC
LIMIT 10;

-- Q3. VLOS distance: home se sabse door kaun gaya (500 m project threshold)?
SELECT mission_id, mission_type, max_distance_home_m,
       CASE WHEN max_distance_home_m > 500 THEN 'BEYOND 500m'
            WHEN max_distance_home_m > 450 THEN 'NEAR 500m'
            ELSE 'OK' END AS verdict
FROM mission_summary
ORDER BY max_distance_home_m DESC
LIMIT 10;

-- Q4. Mission efficiency: 1% battery mein kitne metre ude?
SELECT mission_id, mission_type, distance_flown_m, battery_used_pct,
       efficiency_m_per_battery_pct
FROM mission_summary
ORDER BY efficiency_m_per_battery_pct DESC
LIMIT 10;

-- Q5. Wind vs battery drain: hawa badhne par drain kitna badhta hai?
SELECT CASE WHEN avg_wind_ms < 3 THEN 'calm <3 m/s'
            WHEN avg_wind_ms < 5 THEN 'light 3-5 m/s'
            WHEN avg_wind_ms < 7 THEN 'moderate 5-7 m/s'
            ELSE 'strong 7+ m/s' END AS wind_band,
       COUNT(*) AS missions,
       ROUND(AVG(drain_pct_per_min), 2) AS avg_drain_pct_per_min,
       ROUND(AVG(efficiency_m_per_battery_pct), 1) AS avg_efficiency_m_per_pct
FROM mission_summary
GROUP BY wind_band
ORDER BY avg_drain_pct_per_min;

-- Q6. Anomaly seconds by type (telemetry level)
SELECT anomaly_flags, COUNT(*) AS seconds
FROM telemetry
WHERE anomaly_flags != ''
GROUP BY anomaly_flags
ORDER BY seconds DESC
LIMIT 12;

-- Q7. Battery pack comparison: purani pack kitni tez drain hoti hai?
SELECT s.battery_id, b.cycles_at_start, b.usable_capacity_mah,
       COUNT(*) AS missions,
       ROUND(AVG(s.drain_pct_per_min), 2) AS avg_drain_pct_per_min,
       ROUND(AVG(s.min_voltage_v), 2) AS avg_min_voltage_v,
       ROUND(AVG(s.avg_current_a), 2) AS avg_current_a
FROM mission_summary s
JOIN batteries b ON b.battery_id = s.battery_id
GROUP BY s.battery_id
ORDER BY b.cycles_at_start;

-- Q8. Landing battery reserve: kaun 30% reserve ke neeche land hua?
SELECT mission_id, mission_type, battery_end_pct,
       CASE WHEN battery_end_pct >= 30 THEN 'RESERVE OK'
            WHEN battery_end_pct >= 20 THEN 'LOW'
            ELSE 'CRITICAL' END AS verdict
FROM mission_summary
ORDER BY battery_end_pct ASC
LIMIT 10;

-- Q9. Flight mode breakdown: samay kahan gaya (cruise/hover/RTH...)?
SELECT flight_mode, COUNT(*) AS seconds,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM telemetry), 1) AS pct_of_time,
       ROUND(AVG(current_a), 2) AS avg_current_a,
       ROUND(AVG(speed_ms), 2) AS avg_speed_ms
FROM telemetry
GROUP BY flight_mode
ORDER BY seconds DESC;

-- Q10. Mission type comparison: kaunsa kaam sabse zyada battery khata hai?
SELECT mission_type, COUNT(*) AS missions,
       ROUND(AVG(duration_min), 1) AS avg_duration_min,
       ROUND(AVG(distance_flown_m)) AS avg_distance_m,
       ROUND(AVG(drain_pct_per_min), 2) AS avg_drain_pct_per_min,
       ROUND(AVG(efficiency_m_per_battery_pct), 1) AS avg_efficiency_m_per_pct
FROM mission_summary
GROUP BY mission_type
ORDER BY avg_drain_pct_per_min DESC;

-- Q11. GPS aur signal ki sabse kamzor missions
SELECT mission_id, mission_type, min_gps_satellites, min_signal_dbm,
       max_distance_home_m
FROM mission_summary
ORDER BY min_gps_satellites ASC, min_signal_dbm ASC
LIMIT 10;

-- Q12. Overall fleet summary (ek nazar mein poora dataset)
SELECT COUNT(*) AS missions,
       ROUND(SUM(duration_min), 1) AS total_flight_minutes,
       ROUND(SUM(distance_flown_m) / 1000, 2) AS total_distance_km,
       ROUND(AVG(drain_pct_per_min), 2) AS avg_drain_pct_per_min,
       SUM(anomaly_seconds) AS total_anomaly_seconds,
       (SELECT COUNT(*) FROM telemetry) AS telemetry_rows
FROM mission_summary;

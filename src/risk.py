"""Pre-flight mission risk scoring + compliance checks.

Limits used here are widely published general operating limits for small
drones in India (DGCA Drone Rules context): 120 m / 400 ft AGL ceiling,
visual line of sight, and keeping a battery reserve for return-to-home.
They are engineering check thresholds for this project, NOT legal advice;
always verify current DGCA / Digital Sky rules before a real flight.
"""

ALT_LIMIT_M = 120.0
VLOS_WARN_M = 500.0          # project VLOS warning radius (pilot judgement)
BATTERY_RESERVE_PCT = 30.0   # land / RTH reserve
WIND_LIMIT_MS = 10.0         # typical small-quad wind tolerance
GPS_MIN_SATS = 9


def preflight_risk_score(wind_ms, battery_health_pct, gps_satellites,
                         planned_distance_m, planned_altitude_m):
    """Score 0 (safest) to 100 (do not fly). Returns (score, band, factors).

    Each factor contributes points only when it moves toward its limit,
    so a calm, close, low flight on a healthy pack scores near zero.
    """
    factors = {}

    # Wind: 0 pts at <=3 m/s, full 30 pts at/above the 10 m/s limit.
    factors["wind"] = round(30 * max(0.0, min(1.0, (wind_ms - 3) / 7)), 1)
    # Battery health: full 25 pts at 70% health, 0 at >=95%.
    factors["battery_health"] = round(
        25 * max(0.0, min(1.0, (95 - battery_health_pct) / 25)), 1)
    # GPS: full 20 pts at <=6 sats, 0 at >=14.
    factors["gps"] = round(20 * max(0.0, min(1.0, (14 - gps_satellites) / 8)), 1)
    # Planned distance vs VLOS warning radius: 15 pts.
    factors["distance"] = round(
        15 * max(0.0, min(1.0, planned_distance_m / VLOS_WARN_M)), 1)
    # Planned altitude vs 120 m ceiling: 10 pts.
    factors["altitude"] = round(
        10 * max(0.0, min(1.0, planned_altitude_m / ALT_LIMIT_M)), 1)

    score = round(min(100.0, sum(factors.values())), 1)
    band = ("LOW" if score < 25 else "MODERATE" if score < 50
            else "HIGH" if score < 75 else "NO-GO")
    return score, band, factors


def compliance_checks(max_altitude_m, max_distance_home_m, battery_end_pct,
                      min_gps_satellites, max_wind_ms):
    """Post-flight compliance verdicts for one mission summary row.
    Returns list of dicts: check, limit, observed, status PASS/WARN/FAIL."""
    def verdict(ok, warn):
        return "PASS" if ok else "WARN" if warn else "FAIL"

    return [
        {"check": "Altitude ceiling 120 m AGL", "limit": ALT_LIMIT_M,
         "observed": max_altitude_m,
         "status": verdict(max_altitude_m <= ALT_LIMIT_M,
                           max_altitude_m <= ALT_LIMIT_M * 1.05)},
        {"check": "VLOS radius 500 m (project threshold)",
         "limit": VLOS_WARN_M, "observed": max_distance_home_m,
         "status": verdict(max_distance_home_m <= VLOS_WARN_M * 0.9,
                           max_distance_home_m <= VLOS_WARN_M)},
        {"check": "Battery reserve 30% at landing",
         "limit": BATTERY_RESERVE_PCT, "observed": battery_end_pct,
         "status": verdict(battery_end_pct >= BATTERY_RESERVE_PCT,
                           battery_end_pct >= 20)},
        {"check": "GPS satellites >= 9", "limit": GPS_MIN_SATS,
         "observed": min_gps_satellites,
         "status": verdict(min_gps_satellites >= GPS_MIN_SATS,
                           min_gps_satellites >= 7)},
        {"check": "Wind <= 10 m/s", "limit": WIND_LIMIT_MS,
         "observed": max_wind_ms,
         "status": verdict(max_wind_ms <= WIND_LIMIT_MS,
                           max_wind_ms <= 12)},
    ]


def assess_missions(summary, batteries):
    """Risk + compliance table for every mission (for Excel / Power BI)."""
    import pandas as pd
    health = {r.battery_id: 100 * r.usable_capacity_mah
              / r.nameplate_capacity_mah for r in batteries.itertuples()}
    rows = []
    for r in summary.itertuples():
        score, band, factors = preflight_risk_score(
            wind_ms=r.base_wind_ms,
            battery_health_pct=health.get(r.battery_id, 90),
            gps_satellites=15,  # nominal pre-flight lock assumption
            planned_distance_m=r.planned_radius_m,
            planned_altitude_m=r.planned_altitude_m)
        checks = compliance_checks(r.max_altitude_m, r.max_distance_home_m,
                                   r.battery_end_pct, r.min_gps_satellites,
                                   r.max_wind_ms)
        rows.append({
            "mission_id": r.mission_id, "mission_type": r.mission_type,
            "battery_id": r.battery_id, "risk_score": score, "risk_band": band,
            **{f"risk_{k}": v for k, v in factors.items()},
            "compliance_pass": sum(c["status"] == "PASS" for c in checks),
            "compliance_warn": sum(c["status"] == "WARN" for c in checks),
            "compliance_fail": sum(c["status"] == "FAIL" for c in checks),
            "failed_checks": "; ".join(c["check"] for c in checks
                                       if c["status"] == "FAIL"),
        })
    return pd.DataFrame(rows)

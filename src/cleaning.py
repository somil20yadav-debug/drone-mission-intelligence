"""Ingestion + cleaning for flight telemetry.

The same functions accept a real DJI/RPTO log converted to the project
schema (see docs/data-dictionary in README): clean_telemetry() drops
exact duplicates, sorts each mission by time, clips physically impossible
values into range while counting them, and flags anomalies per row.
"""
import numpy as np
import pandas as pd

TELEMETRY_COLUMNS = [
    "mission_id", "timestamp", "elapsed_s", "latitude", "longitude",
    "altitude_agl_m", "speed_ms", "heading_deg", "distance_from_home_m",
    "battery_pct", "voltage_v", "current_a", "wind_ms", "gps_satellites",
    "signal_dbm", "flight_mode",
]

# Physical plausibility ranges for a small quadcopter log.
RANGES = {
    "altitude_agl_m": (0, 500), "speed_ms": (0, 30),
    "heading_deg": (0, 360), "battery_pct": (0, 100),
    "voltage_v": (10, 17.5), "current_a": (0, 80),
    "wind_ms": (0, 25), "gps_satellites": (0, 32),
    "signal_dbm": (-120, -20), "distance_from_home_m": (0, 5000),
}

ALT_LIMIT_M = 120.0
GEOFENCE_RADIUS_M = 500.0
GPS_MIN_SATS = 9
WIND_WARN_MS = 10.0
LOW_BATTERY_PCT = 30.0


def flag_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """Add per-row anomaly flags (semicolon-joined, empty = clean row)."""
    df = df.copy()
    flags = [[] for _ in range(len(df))]
    checks = [
        ("altitude_above_120m", df["altitude_agl_m"] > ALT_LIMIT_M),
        ("beyond_geofence_500m", df["distance_from_home_m"] > GEOFENCE_RADIUS_M),
        ("gps_low", df["gps_satellites"] < GPS_MIN_SATS),
        ("wind_high", df["wind_ms"] > WIND_WARN_MS),
        ("battery_below_30pct", df["battery_pct"] < LOW_BATTERY_PCT),
        ("voltage_sag", df["voltage_v"] < 14.0),
    ]
    for name, mask in checks:
        for i in np.flatnonzero(mask.to_numpy()):
            flags[i].append(name)
    df["anomaly_flags"] = [";".join(f) for f in flags]
    return df


def clean_telemetry(df: pd.DataFrame):
    """Return (clean_df, report_dict). Never silently invents data:
    out-of-range values are clipped and counted in the report."""
    report = {"rows_in": len(df)}
    df = df.copy()
    missing_cols = [c for c in TELEMETRY_COLUMNS if c not in df.columns]
    if missing_cols:
        raise ValueError(f"telemetry missing columns: {missing_cols}")
    report["missing_values"] = int(df[TELEMETRY_COLUMNS].isna().sum().sum())
    df = df.dropna(subset=TELEMETRY_COLUMNS)
    report["rows_after_dropna"] = len(df)

    before = len(df)
    df = df.drop_duplicates(subset=["mission_id", "elapsed_s"])
    report["duplicates_dropped"] = before - len(df)

    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values(["mission_id", "elapsed_s"]).reset_index(drop=True)

    clipped = {}
    for col, (lo, hi) in RANGES.items():
        n = int(((df[col] < lo) | (df[col] > hi)).sum())
        if n:
            clipped[col] = n
            df[col] = df[col].clip(lo, hi)
    report["values_clipped"] = clipped

    # Battery must not rise mid-flight (sensor glitch); enforce monotone
    # non-increasing per mission and count corrections.
    fixed = 0
    for _, grp in df.groupby("mission_id"):
        mono = grp["battery_pct"].cummin()
        fixed += int((mono != grp["battery_pct"]).sum())
        df.loc[grp.index, "battery_pct"] = mono
    report["battery_monotone_corrections"] = fixed

    df = flag_anomalies(df)
    report["rows_out"] = len(df)
    report["missions"] = int(df["mission_id"].nunique())
    report["anomaly_rows"] = int((df["anomaly_flags"] != "").sum())
    return df, report


def mission_summary(telemetry: pd.DataFrame, missions: pd.DataFrame) -> pd.DataFrame:
    """One row per mission: duration, distance, battery, extremes, flags."""
    rows = []
    for mid, grp in telemetry.groupby("mission_id"):
        grp = grp.sort_values("elapsed_s")
        duration_s = int(grp["elapsed_s"].max() - grp["elapsed_s"].min() + 1)
        distance_m = float(grp["speed_ms"].sum())  # 1 Hz: sum of m/s = metres
        batt_used = float(grp["battery_pct"].iloc[0] - grp["battery_pct"].iloc[-1])
        rows.append({
            "mission_id": mid,
            "duration_s": duration_s,
            "duration_min": round(duration_s / 60, 2),
            "distance_flown_m": round(distance_m, 1),
            "max_altitude_m": round(float(grp["altitude_agl_m"].max()), 1),
            "max_distance_home_m": round(float(grp["distance_from_home_m"].max()), 1),
            "battery_start_pct": round(float(grp["battery_pct"].iloc[0]), 1),
            "battery_end_pct": round(float(grp["battery_pct"].iloc[-1]), 1),
            "battery_used_pct": round(batt_used, 1),
            "drain_pct_per_min": round(batt_used / (duration_s / 60), 2)
                if duration_s else 0.0,
            "efficiency_m_per_battery_pct": round(distance_m / batt_used, 1)
                if batt_used > 0 else 0.0,
            "avg_wind_ms": round(float(grp["wind_ms"].mean()), 2),
            "max_wind_ms": round(float(grp["wind_ms"].max()), 2),
            "avg_current_a": round(float(grp["current_a"].mean()), 2),
            "min_voltage_v": round(float(grp["voltage_v"].min()), 2),
            "min_gps_satellites": int(grp["gps_satellites"].min()),
            "min_signal_dbm": round(float(grp["signal_dbm"].min()), 1),
            "anomaly_seconds": int((grp["anomaly_flags"] != "").sum()),
        })
    summary = pd.DataFrame(rows).merge(missions, on="mission_id", how="left")
    return summary.sort_values("mission_id").reset_index(drop=True)

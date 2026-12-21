"""Seeded synthetic flight-telemetry generator.

HONESTY NOTE: Somil does not own a drone and has no personal flight logs.
Every row produced here is SYNTHETIC sample data from this documented,
physics-based generator (fixed seed, fully reproducible). It exists so the
analytics pipeline can be built and tested today, and later run unchanged
on real DJI / RPTO training logs converted to the same schema.
Synthetic numbers must never be presented as real flights.

Physics model (small 4S quadcopter, e.g. survey/inspection class):
- Battery: 4S LiPo, 8000 mAh nameplate. Usable capacity shrinks with pack
  cycle count. State of charge integrates current draw over time.
- Current: hover baseline + cruise-speed term + climb term + wind term.
- Voltage: open-circuit voltage curve vs SoC, minus I * R_internal sag.
  R_internal grows with pack age and at low SoC, so voltage sags under load.
- Wind: per-mission base wind + slow random walk + injected gust events.
- GPS satellites / RC signal: degrade with distance; injected GPS-drop
  events simulate multipath / obstruction.
- Flight path: waypoint patterns (survey grid, orbit, corridor, hover)
  flown at 1 Hz with climb, cruise, return-to-home and landing phases.

Run: python3 src/generate_data.py
"""
import math
import pathlib
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

SEED = 42
HOME_LAT, HOME_LON = 23.2599, 77.4126  # sample training field (Bhopal area)
PACK_CAPACITY_MAH = 8000
HOVER_CURRENT_A = 10.5
ALT_LIMIT_M = 120.0        # DGCA-style general ceiling used for checks
GEOFENCE_RADIUS_M = 500.0  # project geofence / VLOS warning radius

# battery_id, cycles already flown, internal resistance (ohm, whole pack)
BATTERIES = [
    ("BAT-01", 42, 0.045),
    ("BAT-02", 118, 0.068),
    ("BAT-03", 205, 0.095),
    ("BAT-04", 67, 0.052),
]

MISSION_TYPES = ["survey_grid", "orbit_inspection", "waypoint_corridor",
                 "mapping_lawnmower", "hover_test"]


def ocv_voltage(soc_pct: float) -> float:
    """4S LiPo open-circuit voltage vs state of charge (approx. curve)."""
    soc = max(0.0, min(100.0, soc_pct)) / 100.0
    # 13.2 V empty (3.30/cell) -> 16.8 V full (4.20/cell), flat mid-range
    return 13.2 + 3.6 * (soc ** 0.65)


def usable_capacity_mah(cycles: int) -> float:
    """Capacity fade: ~0.08% per cycle, floor at 78% of nameplate."""
    return PACK_CAPACITY_MAH * max(0.78, 1.0 - 0.0008 * cycles)


def _waypoints(rng, mission_type, radius_m):
    """Waypoint offsets (east_m, north_m) from home for each pattern."""
    if mission_type == "survey_grid":
        pts = []
        r = radius_m * 0.7
        for i, north in enumerate(np.linspace(-r, r, 7)):
            east = r if i % 2 == 0 else -r
            pts += [(-east, north), (east, north)]
        return pts
    if mission_type == "mapping_lawnmower":
        pts = []
        r = radius_m * 0.7
        for i, east in enumerate(np.linspace(-r, r, 8)):
            north = r if i % 2 == 0 else -r
            pts += [(east, -north), (east, north)]
        return pts
    if mission_type == "orbit_inspection":
        return [(radius_m * math.cos(a), radius_m * math.sin(a))
                for a in np.linspace(0, 4 * math.pi, 33)[:-1]]  # two orbits
    if mission_type == "waypoint_corridor":
        length = min(radius_m, 480.0)  # stay inside VLOS radius, fly 3 passes
        pts = []
        for _ in range(3):
            pts += [(length * t, 60 * math.sin(t * 3))
                    for t in np.linspace(0, 1, 7)]
            pts += [(length * t, -60 * math.sin(t * 3))
                    for t in np.linspace(1, 0, 7)]
        return pts
    return [(0.0, 0.0)]  # hover_test stays over home


def _simulate_mission(rng, mission_id, start_time):
    mission_type = MISSION_TYPES[(mission_id - 1) % len(MISSION_TYPES)]
    battery_id, cycles, r_internal = BATTERIES[(mission_id - 1) % len(BATTERIES)]
    # Deterministic anomaly schedule so every anomaly type is exercised.
    anomaly = {3: "wind_gust", 7: "gps_drop", 11: "battery_sag",
               14: "geofence_approach", 18: "altitude_exceedance",
               22: "low_battery_landing", 26: "wind_gust"}.get(mission_id)

    cruise_alt = float(rng.uniform(45, 105))
    if anomaly == "altitude_exceedance":
        cruise_alt = float(rng.uniform(123, 129))  # above 120 m check limit
    radius = float(rng.uniform(240, 460))
    if anomaly == "geofence_approach":
        radius = float(rng.uniform(505, 565))      # pushes past 500 m fence
    cruise_speed = float(rng.uniform(5, 8.5))
    base_wind = float(rng.uniform(1.5, 6.5))
    if anomaly == "wind_gust":
        base_wind = float(rng.uniform(7, 9))
    start_soc = float(rng.uniform(96, 100))
    capacity = usable_capacity_mah(cycles)

    waypoints = _waypoints(rng, mission_type, radius)
    if anomaly == "low_battery_landing":
        waypoints = waypoints * 3  # pilot keeps flying, lands low
    # Build the 1 Hz path: climb -> waypoints -> RTH -> land.
    path = []  # (east, north, alt, mode)
    climb_s = max(8, int(cruise_alt / 3))
    for t in range(climb_s):
        path.append((0.0, 0.0, cruise_alt * (t + 1) / climb_s, "takeoff"))
    east = north = 0.0
    for wx, wy in waypoints:
        dist = math.hypot(wx - east, wy - north)
        steps = max(1, int(dist / cruise_speed))
        for s in range(1, steps + 1):
            path.append((east + (wx - east) * s / steps,
                         north + (wy - north) * s / steps,
                         cruise_alt + float(rng.normal(0, 0.6)), "cruise"))
        east, north = wx, wy
        if mission_type == "hover_test":
            for _ in range(int(rng.uniform(540, 780))):
                path.append((float(rng.normal(0, 1.5)),
                             float(rng.normal(0, 1.5)),
                             cruise_alt + float(rng.normal(0, 0.8)), "hover"))
    dist_home = math.hypot(east, north)
    steps = max(1, int(dist_home / cruise_speed))
    for s in range(1, steps + 1):
        path.append((east * (1 - s / steps), north * (1 - s / steps),
                     cruise_alt, "rth"))
    land_s = max(8, int(cruise_alt / 2.5))
    for t in range(land_s):
        path.append((0.0, 0.0, cruise_alt * (1 - (t + 1) / land_s), "landing"))

    rows, soc, wind = [], start_soc, base_wind
    gust_window = (len(path) // 3, len(path) // 3 + 45)
    gps_window = (len(path) // 2, len(path) // 2 + 60)
    prev_e, prev_n, prev_alt = 0.0, 0.0, 0.0
    for t, (e, n, alt, mode) in enumerate(path):
        speed = math.hypot(e - prev_e, n - prev_n)
        climb_rate = alt - prev_alt
        heading = (math.degrees(math.atan2(e - prev_e, n - prev_n)) + 360) % 360 \
            if speed > 0.1 else (rows[-1]["heading_deg"] if rows else 0.0)
        wind = max(0.3, wind + float(rng.normal(0, 0.15))
                   + 0.02 * (base_wind - wind))
        gust = anomaly == "wind_gust" and gust_window[0] <= t <= gust_window[1]
        wind_now = wind + (float(rng.uniform(4, 7)) if gust else 0.0)

        current = (HOVER_CURRENT_A + 0.35 * speed
                   + 1.6 * max(0.0, climb_rate)
                   + 0.55 * wind_now
                   + float(rng.normal(0, 0.4)))
        if anomaly == "battery_sag" and mode == "cruise" and t % 90 < 12:
            current += float(rng.uniform(5, 8))  # aggressive climb bursts
        current = max(2.0, current)
        soc -= current * 1000 / 3600 / capacity * 100  # A -> mAh per second
        r_now = r_internal * (1.6 if soc < 25 else 1.0)
        voltage = ocv_voltage(soc) - current * r_now

        dist_home_now = math.hypot(e, n)
        sats = int(np.clip(rng.normal(16.5, 1.2), 11, 20))
        if anomaly == "gps_drop" and gps_window[0] <= t <= gps_window[1]:
            sats = int(rng.integers(5, 9))
        signal = -45 - 0.055 * dist_home_now + float(rng.normal(0, 2))

        rows.append({
            "mission_id": f"M{mission_id:03d}",
            "timestamp": (start_time + timedelta(seconds=t)).isoformat(),
            "elapsed_s": t,
            "latitude": round(HOME_LAT + n / 111_320, 7),
            "longitude": round(HOME_LON + e / (111_320 * math.cos(
                math.radians(HOME_LAT))), 7),
            "altitude_agl_m": round(max(0.0, alt), 2),
            "speed_ms": round(speed, 2),
            "heading_deg": round(heading, 1),
            "distance_from_home_m": round(dist_home_now, 1),
            "battery_pct": round(max(0.0, soc), 2),
            "voltage_v": round(voltage, 3),
            "current_a": round(current, 2),
            "wind_ms": round(wind_now, 2),
            "gps_satellites": sats,
            "signal_dbm": round(signal, 1),
            "flight_mode": mode,
        })
        prev_e, prev_n, prev_alt = e, n, alt
        if anomaly == "low_battery_landing" and soc < 18 and mode == "cruise":
            break  # pilot cuts the mission short and lands late/low
    if anomaly == "low_battery_landing" and rows[-1]["flight_mode"] != "landing":
        last = dict(rows[-1])
        for i in range(1, 16):
            r = dict(last)
            r["elapsed_s"] = last["elapsed_s"] + i
            r["timestamp"] = (start_time + timedelta(
                seconds=r["elapsed_s"])).isoformat()
            r["altitude_agl_m"] = round(last["altitude_agl_m"] * (1 - i / 15), 2)
            r["flight_mode"] = "landing"
            r["battery_pct"] = round(max(0.0, last["battery_pct"] - 0.15 * i), 2)
            rows.append(r)

    telemetry = pd.DataFrame(rows)
    mission = {
        "mission_id": f"M{mission_id:03d}",
        "mission_type": mission_type,
        "battery_id": battery_id,
        "start_time": start_time.isoformat(),
        "planned_altitude_m": round(cruise_alt, 1),
        "planned_radius_m": round(radius, 1),
        "base_wind_ms": round(base_wind, 2),
        "data_source": "synthetic_generator_seed42",
    }
    return mission, telemetry


def generate(n_missions: int = 30, seed: int = SEED):
    """Return (missions, telemetry, batteries) DataFrames. Deterministic."""
    rng = np.random.default_rng(seed)
    missions, frames = [], []
    day = datetime(2026, 11, 2, 7, 0, 0)
    for i in range(1, n_missions + 1):
        start = day + timedelta(days=(i - 1) // 3,
                                hours=((i - 1) % 3) * 3,
                                minutes=int(rng.integers(0, 40)))
        mission, telemetry = _simulate_mission(rng, i, start)
        missions.append(mission)
        frames.append(telemetry)
    batteries = pd.DataFrame(
        [{"battery_id": b, "cycles_at_start": c,
          "internal_resistance_ohm": r,
          "nameplate_capacity_mah": PACK_CAPACITY_MAH,
          "usable_capacity_mah": round(usable_capacity_mah(c)),
          "cells": 4, "chemistry": "LiPo"} for b, c, r in BATTERIES])
    return pd.DataFrame(missions), pd.concat(frames, ignore_index=True), batteries


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    missions, telemetry, batteries = generate()
    missions.to_csv(DATA / "missions.csv", index=False)
    telemetry.to_csv(DATA / "telemetry.csv", index=False)
    batteries.to_csv(DATA / "batteries.csv", index=False)
    print(f"SYNTHETIC sample data (seed {SEED}): {len(missions)} missions, "
          f"{len(telemetry):,} telemetry rows at 1 Hz, "
          f"{len(batteries)} battery packs")
    print("Written: data/missions.csv, data/telemetry.csv, data/batteries.csv")


if __name__ == "__main__":
    main()

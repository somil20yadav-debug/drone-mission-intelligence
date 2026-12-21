"""LiPo battery health analysis from telemetry.

Concepts (interview-defensible, standard LiPo practice):
- Discharge rate: % per minute and average C-rate (current / capacity).
- Voltage sag: loaded voltage vs open-circuit voltage at the same SoC;
  sag grows with current and internal resistance (ageing pack symptom).
- Health flag from usable-capacity fade + sag behaviour.
- Cycle estimate: equivalent full cycles = total charge throughput /
  nameplate capacity.
"""
import pandas as pd

from generate_data import ocv_voltage  # noqa: E402  (src on sys.path in scripts)


def discharge_rate_pct_per_min(batt_start, batt_end, duration_s):
    if duration_s <= 0:
        return 0.0
    return (batt_start - batt_end) / (duration_s / 60)


def c_rate(current_a, capacity_mah):
    """1C = current that drains the pack in one hour."""
    return current_a / (capacity_mah / 1000)


def voltage_sag_v(soc_pct, loaded_voltage_v):
    """How far the loaded voltage sits below open-circuit voltage."""
    return round(ocv_voltage(soc_pct) - loaded_voltage_v, 3)


def health_flag(health_pct, avg_sag_v):
    if health_pct >= 90 and avg_sag_v < 0.9:
        return "GOOD"
    if health_pct >= 82 and avg_sag_v < 1.3:
        return "WATCH"
    return "RETIRE_SOON"


def analyse_batteries(telemetry, batteries, summary):
    """Per-pack health table across all missions flown on that pack."""
    rows = []
    for b in batteries.itertuples():
        mids = summary.loc[summary["battery_id"] == b.battery_id, "mission_id"]
        tel = telemetry[telemetry["mission_id"].isin(mids)]
        health_pct = 100 * b.usable_capacity_mah / b.nameplate_capacity_mah
        sag = (tel.apply(lambda r: voltage_sag_v(r.battery_pct, r.voltage_v),
                         axis=1) if len(tel) else pd.Series(dtype=float))
        # Charge throughput: sum of A * 1s -> Ah; / nameplate Ah = equiv cycles
        throughput_ah = float(tel["current_a"].sum()) / 3600 if len(tel) else 0.0
        equiv_cycles = throughput_ah / (b.nameplate_capacity_mah / 1000)
        rows.append({
            "battery_id": b.battery_id,
            "cycles_at_start": b.cycles_at_start,
            "usable_capacity_mah": b.usable_capacity_mah,
            "health_pct": round(health_pct, 1),
            "missions_flown": int(len(mids)),
            "telemetry_seconds": int(len(tel)),
            "avg_current_a": round(float(tel["current_a"].mean()), 2) if len(tel) else 0,
            "avg_c_rate": round(c_rate(float(tel["current_a"].mean()),
                                       b.nameplate_capacity_mah), 2) if len(tel) else 0,
            "avg_sag_v": round(float(sag.mean()), 3) if len(sag) else 0,
            "max_sag_v": round(float(sag.max()), 3) if len(sag) else 0,
            "min_voltage_v": round(float(tel["voltage_v"].min()), 2) if len(tel) else 0,
            "equivalent_full_cycles_in_dataset": round(equiv_cycles, 2),
            "health_flag": health_flag(health_pct,
                                       float(sag.mean()) if len(sag) else 0),
        })
    return pd.DataFrame(rows)

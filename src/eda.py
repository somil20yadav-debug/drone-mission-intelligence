"""Module: Pandas EDA + charts.

Reads cleaned telemetry, writes derived CSVs (data/derived/), charts
(docs/assets/*.png) and docs/eda-insights.md with numbers computed from
the actual run. Data is synthetic sample telemetry — see README.

Run: python3 src/eda.py
"""
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from battery import analyse_batteries
from risk import assess_missions

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "docs" / "assets"
DERIVED = ROOT / "data" / "derived"
NAVY, TEAL, AMBER, RED = "#12355B", "#0E9594", "#F2A541", "#D64545"
plt.rcParams.update({"figure.dpi": 130, "axes.titlesize": 11,
                     "axes.labelsize": 9, "font.size": 9})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(ASSETS / name)
    plt.close(fig)
    print(f"chart: docs/assets/{name}")


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    DERIVED.mkdir(parents=True, exist_ok=True)
    tel = pd.read_csv(ROOT / "data" / "telemetry_clean.csv")
    summary = pd.read_csv(ROOT / "data" / "mission_summary.csv")
    batteries = pd.read_csv(ROOT / "data" / "batteries.csv")

    # ---- derived tables -------------------------------------------------
    risk = assess_missions(summary, batteries)
    risk.to_csv(DERIVED / "risk_assessment.csv", index=False)
    batt = analyse_batteries(tel, batteries, summary)
    batt.to_csv(DERIVED / "battery_health.csv", index=False)
    per_min = (tel.assign(minute=tel["elapsed_s"] // 60)
               .groupby(["mission_id", "minute"], as_index=False)
               .agg(avg_altitude_m=("altitude_agl_m", "mean"),
                    avg_speed_ms=("speed_ms", "mean"),
                    battery_pct=("battery_pct", "last"),
                    avg_current_a=("current_a", "mean"),
                    avg_wind_ms=("wind_ms", "mean"),
                    min_gps=("gps_satellites", "min")))
    per_min.to_csv(DERIVED / "telemetry_per_minute.csv", index=False)

    # ---- correlations (real numbers for insights doc) -------------------
    corr_wind_drain = summary["avg_wind_ms"].corr(summary["drain_pct_per_min"])
    corr_wind_eff = summary["avg_wind_ms"].corr(
        summary["efficiency_m_per_battery_pct"])
    corr_dist_signal = tel["distance_from_home_m"].corr(tel["signal_dbm"])

    # ---- charts ----------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7, 3.6))
    for mid in ["M001", "M011", "M022"]:
        g = tel[tel["mission_id"] == mid]
        ax.plot(g["elapsed_s"] / 60, g["battery_pct"], label=mid, linewidth=1.6)
    ax.axhline(30, color=RED, linestyle="--", linewidth=1, label="30% reserve")
    ax.set_xlabel("Flight time (min)"); ax.set_ylabel("Battery %")
    ax.set_title("Battery discharge curve (sample missions, synthetic data)")
    ax.legend(); ax.grid(alpha=.3)
    save(fig, "battery_curve.png")

    fig, ax = plt.subplots(figsize=(7, 3.6))
    for mid in ["M002", "M018"]:
        g = tel[tel["mission_id"] == mid]
        ax.plot(g["elapsed_s"] / 60, g["altitude_agl_m"], label=mid, linewidth=1.6)
    ax.axhline(120, color=RED, linestyle="--", linewidth=1, label="120 m limit")
    ax.set_xlabel("Flight time (min)"); ax.set_ylabel("Altitude AGL (m)")
    ax.set_title("Altitude profile vs 120 m ceiling (M018 = exceedance case)")
    ax.legend(); ax.grid(alpha=.3)
    save(fig, "altitude_profile.png")

    fig, ax = plt.subplots(figsize=(5.4, 5.2))
    for mid, colour in [("M001", NAVY), ("M003", TEAL), ("M014", AMBER)]:
        g = tel[tel["mission_id"] == mid]
        ax.plot((g["longitude"] - g["longitude"].iloc[0]) * 96400,
                (g["latitude"] - g["latitude"].iloc[0]) * 111320,
                label=mid, linewidth=1.1, color=colour)
    fence = plt.Circle((0, 0), 500, fill=False, color=RED, linestyle="--",
                       linewidth=1, label="500 m geofence")
    ax.add_patch(fence)
    ax.scatter([0], [0], marker="H", color=NAVY, label="Home")
    ax.set_xlabel("East of home (m)"); ax.set_ylabel("North of home (m)")
    ax.set_title("Flight paths (top view)"); ax.axis("equal")
    ax.legend(fontsize=8); ax.grid(alpha=.3)
    save(fig, "flight_path.png")

    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    sc = ax.scatter(summary["avg_wind_ms"], summary["drain_pct_per_min"],
                    c=summary["battery_used_pct"], cmap="viridis", s=55,
                    edgecolor="white")
    x = summary["avg_wind_ms"]
    ax.plot(x, np.polyval(np.polyfit(x, summary["drain_pct_per_min"], 1), x),
            color=RED, linewidth=1.2, label="trend")
    ax.set_xlabel("Average wind (m/s)"); ax.set_ylabel("Drain (%/min)")
    ax.set_title(f"Wind vs battery drain (r = {corr_wind_drain:.2f})")
    fig.colorbar(sc, label="Battery used %"); ax.legend(); ax.grid(alpha=.3)
    save(fig, "wind_vs_drain.png")

    fig, ax = plt.subplots(figsize=(7, 3.6))
    s = summary.sort_values("efficiency_m_per_battery_pct")
    ax.barh(s["mission_id"], s["efficiency_m_per_battery_pct"], color=TEAL)
    ax.set_xlabel("Metres flown per 1% battery")
    ax.set_title("Mission efficiency ranking")
    save(fig, "mission_efficiency.png")

    # ---- insights doc (numbers from this run only) ----------------------
    worst = summary.loc[summary["drain_pct_per_min"].idxmax()]
    best_eff = summary.loc[summary["efficiency_m_per_battery_pct"].idxmax()]
    lines = [
        "# EDA Insights", "",
        "All numbers below are computed by `src/eda.py` from the "
        "**synthetic sample dataset** (seed 42). They describe the sample "
        "data and the pipeline behaviour — not real flights.", "",
        f"- Dataset: **{len(summary)} missions**, **{len(tel):,} telemetry "
        f"rows** (1 Hz), {summary['duration_min'].sum():.0f} total flight "
        f"minutes, {summary['distance_flown_m'].sum()/1000:.1f} km flown "
        "in-sample.",
        f"- Average drain **{summary['drain_pct_per_min'].mean():.2f} %/min**; "
        f"fastest drain {worst['mission_id']} at "
        f"{worst['drain_pct_per_min']:.2f} %/min "
        f"({worst['mission_type']}, avg wind {worst['avg_wind_ms']} m/s).",
        f"- Most efficient mission {best_eff['mission_id']} "
        f"({best_eff['mission_type']}): "
        f"{best_eff['efficiency_m_per_battery_pct']:.0f} m per 1% battery.",
        f"- Wind vs drain correlation **r = {corr_wind_drain:.2f}**; "
        f"wind vs efficiency r = {corr_wind_eff:.2f} — stronger wind, "
        "faster drain, fewer metres per percent.",
        f"- Distance vs RC signal correlation r = {corr_dist_signal:.2f} "
        "(signal weakens with distance, as expected).",
        f"- Missions above 120 m: "
        f"{int((summary['max_altitude_m'] > 120).sum())}; beyond 500 m: "
        f"{int((summary['max_distance_home_m'] > 500).sum())}; landed below "
        f"30% reserve: {int((summary['battery_end_pct'] < 30).sum())}.",
        f"- Risk bands: {risk['risk_band'].value_counts().to_dict()}; "
        f"compliance FAILs total {int(risk['compliance_fail'].sum())} "
        "across all missions.",
        "- Battery health flags: "
        + ", ".join(f"{r.battery_id} {r.health_flag} "
                    f"({r.health_pct}% health, avg sag {r.avg_sag_v} V)"
                    for r in batt.itertuples()) + ".",
        "",
        "Charts: `docs/assets/battery_curve.png`, `altitude_profile.png`, "
        "`flight_path.png`, `wind_vs_drain.png`, `mission_efficiency.png`.",
    ]
    (ROOT / "docs" / "eda-insights.md").write_text("\n".join(lines) + "\n", "utf-8")
    print(f"wind-drain r={corr_wind_drain:.2f}, risk bands "
          f"{risk['risk_band'].value_counts().to_dict()}")
    print("Written: data/derived/*.csv, docs/eda-insights.md")


if __name__ == "__main__":
    main()

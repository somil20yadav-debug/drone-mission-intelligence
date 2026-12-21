"""Ingestion + cleaning + data-quality report.

Run: python3 src/check_data.py
Writes data/telemetry_clean.csv, data/mission_summary.csv and
docs/data-quality-report.md with the actual check results.
"""
import pathlib

import pandas as pd

from cleaning import clean_telemetry, mission_summary

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main():
    missions = pd.read_csv(ROOT / "data" / "missions.csv")
    telemetry = pd.read_csv(ROOT / "data" / "telemetry.csv")
    clean, report = clean_telemetry(telemetry)
    summary = mission_summary(clean, missions)

    clean_out = clean.copy()
    clean_out["timestamp"] = clean_out["timestamp"].astype(str)
    clean_out.to_csv(ROOT / "data" / "telemetry_clean.csv", index=False)
    summary.to_csv(ROOT / "data" / "mission_summary.csv", index=False)

    anomaly_counts = (clean.loc[clean["anomaly_flags"] != "", "anomaly_flags"]
                      .str.split(";").explode().value_counts())
    lines = [
        "# Data Quality Report",
        "",
        "Source: **synthetic sample telemetry** from `src/generate_data.py` "
        "(seed 42). Not real flight logs — see README honesty note.",
        "",
        "| Check | Result |",
        "|---|---|",
        f"| Rows in | {report['rows_in']:,} |",
        f"| Missing values | {report['missing_values']} |",
        f"| Duplicates dropped (mission+second) | {report['duplicates_dropped']} |",
        f"| Values clipped to physical range | {report['values_clipped'] or 'none'} |",
        f"| Battery monotone corrections | {report['battery_monotone_corrections']} |",
        f"| Rows out | {report['rows_out']:,} |",
        f"| Missions | {report['missions']} |",
        f"| Rows with >=1 anomaly flag | {report['anomaly_rows']:,} |",
        "",
        "## Anomaly seconds by type",
        "",
        "| Anomaly | Seconds |",
        "|---|---|",
    ]
    lines += [f"| {name} | {count:,} |" for name, count in anomaly_counts.items()]
    lines += ["", "Cleaning rules live in `src/cleaning.py`: schema check, "
              "drop missing, de-duplicate, sort by mission/time, clip to "
              "physical ranges (counted, never silent), battery monotone "
              "non-increasing, per-row anomaly flags."]
    (ROOT / "docs" / "data-quality-report.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8")

    print(f"Rows {report['rows_in']:,} -> {report['rows_out']:,}, "
          f"{report['missions']} missions, "
          f"{report['anomaly_rows']:,} anomaly-flagged seconds")
    print(anomaly_counts.to_string())
    print("Written: data/telemetry_clean.csv, data/mission_summary.csv, "
          "docs/data-quality-report.md")


if __name__ == "__main__":
    main()

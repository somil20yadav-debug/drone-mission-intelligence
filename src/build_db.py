"""Build drone.db (SQLite) from cleaned CSVs. Run: python3 src/build_db.py"""
import pathlib
import sqlite3

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main():
    db_path = ROOT / "drone.db"
    con = sqlite3.connect(db_path)
    con.executescript((ROOT / "sql" / "schema.sql").read_text(encoding="utf-8"))
    tables = {"batteries": "data/batteries.csv",
              "missions": "data/missions.csv",
              "telemetry": "data/telemetry_clean.csv",
              "mission_summary": "data/mission_summary.csv"}
    for table, csv in tables.items():
        df = pd.read_csv(ROOT / csv)
        df.to_sql(table, con, if_exists="append", index=False)
        print(f"{table}: {len(df):,} rows")
    con.commit()
    con.close()
    print(f"Built {db_path.name}")


if __name__ == "__main__":
    main()

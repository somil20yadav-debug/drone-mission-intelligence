"""Run sql/queries.sql against drone.db, write docs/sql-results.md.
Run: python3 src/run_queries.py"""
import pathlib
import re
import sqlite3

ROOT = pathlib.Path(__file__).resolve().parent.parent


def parse_queries(sql_text):
    """Split on '-- Qn.' headers; return [(question, sql), ...]."""
    parts = re.split(r"^-- (Q\d+\..*)$", sql_text, flags=re.M)
    queries = []
    for i in range(1, len(parts), 2):
        body = "\n".join(l for l in parts[i + 1].splitlines()
                         if not l.strip().startswith("--")).strip()
        if body:
            queries.append((parts[i].strip(), body))
    return queries


def main():
    con = sqlite3.connect(ROOT / "drone.db")
    queries = parse_queries((ROOT / "sql" / "queries.sql").read_text("utf-8"))
    lines = ["# SQL Results", "",
             "Actual outputs from `sql/queries.sql` run on `drone.db` "
             "by `src/run_queries.py`. Data is **synthetic sample "
             "telemetry** (seed 42) — see README honesty note.", ""]
    for question, sql in queries:
        cur = con.execute(sql)
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        lines += [f"## {question}", "",
                  "| " + " | ".join(cols) + " |",
                  "|" + "---|" * len(cols)]
        lines += ["| " + " | ".join(str(v) for v in row) + " |" for row in rows]
        lines.append("")
        print(f"{question} -> {len(rows)} rows")
    (ROOT / "docs" / "sql-results.md").write_text("\n".join(lines), "utf-8")
    con.close()
    print(f"{len(queries)} queries written to docs/sql-results.md")


if __name__ == "__main__":
    main()

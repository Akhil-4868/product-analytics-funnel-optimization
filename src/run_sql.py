"""Run a .sql file and print each result:  python src/run_sql.py sql/02_funnel.sql"""
import sqlite3
import sys
from pathlib import Path

import pandas as pd

DB = next((Path(__file__).resolve().parent.parent / "data").rglob("*.db"), None)


def run(path, db=DB):
    sql = "\n".join(l for l in Path(path).read_text().splitlines() if not l.strip().startswith("--"))
    with sqlite3.connect(db) as con:
        return [pd.read_sql(q, con) for q in sql.split(";") if q.strip()]


if __name__ == "__main__":
    if DB is None:
        sys.exit("Database not found. Build it first (see README).")
    for table in run(sys.argv[1]):
        print(table.to_string(index=False), "\n")

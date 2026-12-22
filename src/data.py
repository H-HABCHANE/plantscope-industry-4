"""Shared fixture validation and data loading."""

import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT = {"Code", "Mois", "Usine", "Pays", "Produit", "Campagne"}
NAMES = ["Sites", "Calendrier", "Production"]


def load():
    tables = {}
    for name in NAMES:
        with (ROOT / "data" / f"{name}.csv").open(encoding="utf-8") as f:
            tables[name] = [
                {k: v if k in TEXT else int(v) for k, v in row.items()} for row in csv.DictReader(f)
            ]
    return tables


def db_for(tables):
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    for name, rows in tables.items():
        fields = list(rows[0])
        columns = ",".join(k + (" TEXT" if k in TEXT else " INTEGER") + " NOT NULL" for k in fields)
        key = {"Sites": ", PRIMARY KEY(Code)", "Calendrier": ", PRIMARY KEY(Mois)"}.get(name, "")
        conn.execute(f"CREATE TABLE {name} ({columns}{key})")
        conn.executemany(
            f"INSERT INTO {name} VALUES (" + ",".join(["?"] * len(fields)) + ")",
            [tuple(r.values()) for r in rows],
        )
    conn.executescript((ROOT / "sql/controle.sql").read_text(encoding="utf-8"))
    return conn


def checked():
    t = load()
    with db_for(t) as c:
        errors = c.execute("SELECT * FROM Rejets").fetchall()
        if errors:
            raise ValueError([tuple(r) for r in errors])
        rows = c.execute("SELECT * FROM Indicateurs ORDER BY Campagne, Usine").fetchall()
        with (ROOT / "data" / "ReferenceSQL.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(rows[0].keys())
            w.writerows(rows)
    return t


if __name__ == "__main__":
    checked()

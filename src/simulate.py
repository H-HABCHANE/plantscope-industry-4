"""Generate a fixed teaching case, not an industry benchmark."""

import csv
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[1]
SITES = [
    ("FR01", "Belrive", "France", "Rouleaux", 2, 53000),
    ("FR02", "Valmont", "France", "Panneaux", 3, 74000),
    ("DE01", "Lindenfeld", "Allemagne", "Panneaux", 2, 62000),
    ("ES01", "Solmesa", "Espagne", "Rouleaux", 2, 56000),
    ("IT01", "Valpiana", "Italie", "Panneaux", 2, 48000),
    ("PL01", "Brzegowo", "Pologne", "Rouleaux", 3, 80000),
    ("UK01", "Westmere", "Royaume-Uni", "Rouleaux", 2, 57000),
    ("BE01", "Rivendal", "Belgique", "Panneaux", 1, 32000),
]


def export(table, headers, rows):
    with (ROOT / "data" / (table + ".csv")).open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(headers.split())
        writer.writerows(rows)


def simulate():
    rng = Random(4027)
    periods = []
    production = []
    for j in range(24):
        year, month = divmod(11 + j, 12)
        key = f"{2024 + year}-{month + 1:02d}"
        periods.append((key, "2024-25" if j < 12 else "2025-26"))
        for i, (code, _, _, product, lines, capacity) in enumerate(SITES):
            incident = code == "FR02" and j >= 19
            qty = round(capacity / 12 * rng.uniform(0.68, 0.95))
            target = 1350 if product == "Panneaux" else 1170
            kwh = round(qty * target * ((1.17 if incident else 0.965) + rng.uniform(-0.043, 0.043)))
            feed = round(qty * rng.uniform(1.02, 1.08))
            recycled = round(
                feed * (0.36 + i * 0.038 + (j // 12) * 0.025 + rng.uniform(-0.035, 0.035))
            )
            plan = lines * 28
            performed = plan - rng.randint(0, 4)
            compliant = performed - rng.randint(0, 4) - (10 if incident else 0)
            expected = lines * rng.randrange(26, 64) * 100
            validated = round(expected * rng.uniform(0.65, 1.08))
            production.append(
                (
                    code,
                    key,
                    qty,
                    kwh,
                    qty * target,
                    feed,
                    recycled,
                    plan,
                    performed,
                    compliant,
                    expected,
                    validated,
                )
            )
    export("Sites", "Code Usine Pays Produit Lignes Capacite", SITES)
    export("Calendrier", "Mois Campagne", periods)
    export(
        "Production",
        "Code Mois Tonnes KWh CibleKWh Matiere Recyclee Prevus Realises Conformes GainsAttendus GainsValides",
        production,
    )


if __name__ == "__main__":
    simulate()

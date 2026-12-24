
import sqlite3
import random
from datetime import date, timedelta
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "quality.db"

random.seed(42)
today = date(2026, 12, 24)
records = []

conn = sqlite3.connect(DB_PATH)

gauges = [
    row[0] for row in conn.execute(
        "SELECT gauge_id FROM gauges"
    ).fetchall()
]

if not gauges:
    raise RuntimeError("Generate gauge records first!")

for i in range(1, 1001):
    gauge_id = random.choice(gauges)

    if i <= 200:
        batch_id = f"B{i:03d}"
    else:
        batch_id = f"B{random.randint(1, 200):03d}"

    inspection_date = today - timedelta(
        days=random.randint(1, 180)
    )

    reference_value = round(random.uniform(10, 100), 2)
    measured_value = round(
        reference_value + random.uniform(-0.5, 0.5), 2
    )

    if gauge_id in [f"G{x:03d}" for x in range(1, 11)]:
        measured_value = round(
            reference_value + random.uniform(0.3, 0.8), 2
        )

    result = (
        "FAIL"
        if abs(measured_value - reference_value) > 0.4
        else "PASS"
    )

    records.append((
        f"I{i:04d}",
        gauge_id,
        f"P{random.randint(1, 300):03d}",
        batch_id,
        inspection_date.isoformat(),
        measured_value,
        reference_value,
        result
    ))

conn.executemany("""
    INSERT OR REPLACE INTO inspections
    (inspection_id, gauge_id, product_id, batch_id,
     inspection_date, measured_value, reference_value, result)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
""", records)

conn.commit()

print("Inspection records generated:", len(records))
print(
    "Unique batches:",
    conn.execute(
        "SELECT COUNT(DISTINCT batch_id) FROM inspections"
    ).fetchone()[0]
)

conn.close()


import sqlite3
import random
from datetime import date, timedelta
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "quality.db"

random.seed(42)

products = [
    "Automobile Bracket",
    "Engine Component",
    "Brake Component",
    "Metal Housing",
    "Transmission Gear",
    "Hydraulic Valve",
    "Steering Assembly",
    "Precision Shaft"
]

today = date(2026, 12, 24)
batches = []

for i in range(1, 201):
    batch_id = f"B{i:03d}"
    production_date = today - timedelta(
        days=random.randint(1, 180)
    )

    quantity = random.randint(50, 500)

    status = random.choice([
        "COMPLETED",
        "COMPLETED",
        "UNDER_REVIEW",
        "IN_PRODUCTION"
    ])

    batches.append((
        batch_id,
        random.choice(products),
        production_date.isoformat(),
        quantity,
        status
    ))

conn = sqlite3.connect(DB_PATH)

conn.executemany("""
    INSERT OR REPLACE INTO batches
    (batch_id, product_name, production_date,
     quantity, production_status)
    VALUES (?, ?, ?, ?, ?)
""", batches)

conn.commit()

print("Production batches generated:", len(batches))
print("Total batches:", conn.execute(
    "SELECT COUNT(*) FROM batches"
).fetchone()[0])

conn.close()


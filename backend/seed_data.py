
import sqlite3
import random
from datetime import date, timedelta
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "quality.db"

random.seed(42)

gauge_types = [
    "Digital Vernier Caliper",
    "Digital Micrometer",
    "Pressure Gauge",
    "Height Gauge",
    "Bore Gauge",
    "Dial Indicator",
    "Torque Wrench",
    "Temperature Gauge",
    "Depth Gauge",
    "Digital Multimeter"
]

today = date(2026, 12, 24)
gauges = []

for i in range(1, 101):
    gauge_id = f"G{i:03d}"
    gauge_name = random.choice(gauge_types)

    calibration_date = today - timedelta(
        days=random.randint(30, 400)
    )

    next_due = calibration_date + timedelta(days=180)

    if i <= 10:
        status = "OUT_OF_TOLERANCE"
    elif next_due < today:
        status = "CALIBRATION_DUE"
    else:
        status = "ACTIVE"

    gauges.append((
        gauge_id,
        gauge_name,
        calibration_date.isoformat(),
        next_due.isoformat(),
        status
    ))

conn = sqlite3.connect(DB_PATH)

conn.executemany("""
    INSERT OR REPLACE INTO gauges
    (gauge_id, gauge_name, calibration_date,
     next_calibration_due, status)
    VALUES (?, ?, ?, ?, ?)
""", gauges)

conn.commit()

total = conn.execute(
    "SELECT COUNT(*) FROM gauges"
).fetchone()[0]

print("Gauge data generation completed!")
print("Total gauges:", total)
print("\nStatus summary:")

for row in conn.execute(
    "SELECT status, COUNT(*) FROM gauges GROUP BY status"
):
    print(row)

conn.close()

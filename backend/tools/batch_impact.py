
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "quality.db"


def analyze_batch_impact(gauge_id: str):
    """Find production batches inspected using a specific gauge."""

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        rows = conn.execute("""
            SELECT
                i.inspection_id,
                i.gauge_id,
                i.product_id,
                i.batch_id,
                i.inspection_date,
                i.measured_value,
                i.reference_value,
                i.result,
                b.product_name,
                b.production_date,
                b.quantity,
                b.production_status
            FROM inspections i
            JOIN batches b ON i.batch_id = b.batch_id
            WHERE i.gauge_id = ?
            ORDER BY i.inspection_date DESC
        """, (gauge_id.upper(),)).fetchall()

        if not rows:
            return {
                "status": "not_found",
                "message": f"No inspections found for {gauge_id}"
            }

        records = [dict(row) for row in rows]

        batch_ids = sorted(set(row["batch_id"] for row in records))

        return {
            "status": "success",
            "gauge_id": gauge_id.upper(),
            "total_inspections": len(records),
            "potentially_affected_batches": len(batch_ids),
            "batches": batch_ids,
            "inspection_records": records
        }

    finally:
        conn.close()


if __name__ == "__main__":
    result = analyze_batch_impact("G001")

    print("Gauge:", result.get("gauge_id"))
    print("Total inspections:", result.get("total_inspections"))
    print(
        "Potentially affected batches:",
        result.get("potentially_affected_batches")
    )
    print("Batch IDs:", result.get("batches"))


import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "quality.db"


def assess_risk(gauge_id: str):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        gauge = conn.execute(
            "SELECT * FROM gauges WHERE gauge_id = ?",
            (gauge_id.upper(),)
        ).fetchone()

        if not gauge:
            return {"status": "not_found", "gauge_id": gauge_id}

        stats = conn.execute("""
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN result = 'FAIL' THEN 1 ELSE 0 END) AS failures,
                COUNT(DISTINCT batch_id) AS batches
            FROM inspections
            WHERE gauge_id = ?
        """, (gauge_id.upper(),)).fetchone()

        total = stats["total"]
        failures = stats["failures"] or 0
        batches = stats["batches"]

        gauge_status = gauge["status"]

        if gauge_status == "OUT_OF_TOLERANCE" and failures > 0:
            risk = "HIGH"
        elif gauge_status == "OUT_OF_TOLERANCE":
            risk = "HIGH"
        elif failures >= 5 or gauge_status == "CALIBRATION_DUE":
            risk = "MEDIUM"
        else:
            risk = "LOW"

        return {
            "status": "success",
            "gauge_id": gauge_id.upper(),
            "gauge_status": gauge_status,
            "total_inspections": total,
            "failed_inspections": failures,
            "potentially_affected_batches": batches,
            "risk_level": risk,
            "requires_quality_review": risk in ["HIGH", "MEDIUM"]
        }

    finally:
        conn.close()


if __name__ == "__main__":
    print(assess_risk("G001"))


import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "quality.db"


def search_gauge_history(gauge_id: str):
    """Retrieve calibration history for a specific gauge."""

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        cursor = conn.execute(
            """
            SELECT *
            FROM gauges
            WHERE gauge_id = ?
            """,
            (gauge_id.upper(),)
        )

        records = [dict(row) for row in cursor.fetchall()]

        if not records:
            return {
                "status": "not_found",
                "message": f"No gauge found with ID {gauge_id}"
            }

        return {
            "status": "success",
            "gauge": records[0]
        }

    finally:
        conn.close()


if __name__ == "__main__":
    print(search_gauge_history("G101"))

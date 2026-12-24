
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SECOM_DIR = DATA_DIR / "secom"
DB_PATH = BASE_DIR / "quality.db"


def initialize_database():
    conn = sqlite3.connect(DB_PATH)

    # 1. Load real manufacturing dataset
    measurements = pd.read_csv(
        SECOM_DIR / "secom.data",
        sep=r"\s+",
        header=None
    )

    labels = pd.read_csv(
        SECOM_DIR / "secom_labels.data",
        sep=r"\s+",
        header=None
    )

    measurements["result"] = labels.iloc[:, 0].values
    measurements["timestamp"] = labels.iloc[:, 1].values

    measurements.to_sql(
        "secom_quality",
        conn,
        if_exists="replace",
        index=False
    )

    # 2. Create empty tables for our demo records
    conn.execute("""
        CREATE TABLE IF NOT EXISTS gauges (
            gauge_id TEXT PRIMARY KEY,
            gauge_name TEXT,
            calibration_date TEXT,
            next_calibration_due TEXT,
            status TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS inspections (
            inspection_id TEXT PRIMARY KEY,
            gauge_id TEXT,
            product_id TEXT,
            batch_id TEXT,
            inspection_date TEXT,
            measured_value REAL,
            reference_value REAL,
            result TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS batches (
            batch_id TEXT PRIMARY KEY,
            product_name TEXT,
            production_date TEXT,
            quantity INTEGER,
            production_status TEXT
        )
    """)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS agent_logs (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_query TEXT,
        tool_name TEXT,
        execution_status TEXT,
        execution_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

    print("Database created successfully!")
    print("SECOM records:", len(measurements))
    print("Tables created: secom_quality, gauges, inspections, batches, agent_logs")


if __name__ == "__main__":
    initialize_database()

from dotenv import load_dotenv
import os
import jwt
from datetime import datetime, timedelta, timezone
from pwdlib import PasswordHash
import sqlite3
from pathlib import Path
from tools.report_generator import generate_investigation_report
from tools.pdf_generator import generate_pdf_report
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.responses import FileResponse
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

from tools.agent_graph import run_agent

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "quality.db"
load_dotenv(BASE_DIR / ".env")

app = FastAPI(
    title="Quality Incident Investigation Agent",
    description="AI-powered manufacturing quality investigation API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.middleware("http")
async def verify_jwt_token(request: Request, call_next):

    if request.method == "OPTIONS":
        return await call_next(request)

    public_paths = [
        "/",
        "/api/health",
        "/api/auth/login",
        "/docs",
        "/openapi.json",
        "/redoc",
    ]

    if request.url.path in public_paths:
        return await call_next(request)

    if request.url.path.startswith("/api/"):
        authorization = request.headers.get("Authorization", "")

        if not authorization.startswith("Bearer "):
            return JSONResponse(
                status_code=401,
                content={"detail": "Authentication required"}
            )

        token = authorization.split(" ", 1)[1]

        try:
            jwt.decode(
                token,
                JWT_SECRET,
                algorithms=["HS256"]
            )
        except jwt.InvalidTokenError:
            return JSONResponse(
                status_code=401,
                content={"detail": "Invalid or expired token"}
            )

    return await call_next(request)

class ChatRequest(BaseModel):
    message: str
class LoginRequest(BaseModel):
    email: str
    password: str
password_hasher = PasswordHash.recommended()

ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")
JWT_SECRET = os.getenv("JWT_SECRET")
ADMIN_PASSWORD_HASH = (
    password_hasher.hash(ADMIN_PASSWORD)
    if ADMIN_PASSWORD else None
)
@app.post("/api/auth/login")
def login(request: LoginRequest):
    if not ADMIN_EMAIL or not ADMIN_PASSWORD_HASH or not JWT_SECRET:
        raise HTTPException(
            status_code=500,
            detail="Authentication configuration missing"
        )

    if (
        request.email != ADMIN_EMAIL
        or not password_hasher.verify(
            request.password,
            ADMIN_PASSWORD_HASH
        )
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = jwt.encode(
        {
            "sub": ADMIN_EMAIL,
            "exp": datetime.now(timezone.utc) + timedelta(hours=8)
        },
        JWT_SECRET,
        algorithm="HS256"
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }
def get_db_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


@app.get("/")
def home():
    return {
        "status": "success",
        "message": "Quality Incident Investigation Agent API is running"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Quality Incident Investigation Agent"
    }


@app.get("/api/dashboard/stats")
def dashboard_stats():
    connection = get_db_connection()

    try:
        gauges = connection.execute("""
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN status = 'OUT_OF_TOLERANCE' THEN 1 ELSE 0 END) AS out_of_tolerance,
                SUM(CASE WHEN status = 'CALIBRATION_DUE' THEN 1 ELSE 0 END) AS calibration_due,
                SUM(CASE WHEN status = 'ACTIVE' THEN 1 ELSE 0 END) AS active
            FROM gauges
        """).fetchone()

        inspections = connection.execute("""
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN UPPER(result) = 'PASS' THEN 1 ELSE 0 END) AS passed,
                SUM(CASE WHEN UPPER(result) = 'FAIL' THEN 1 ELSE 0 END) AS failed
            FROM inspections
        """).fetchone()

        batches = connection.execute("""
            SELECT COUNT(*) AS total FROM batches
        """).fetchone()

        return {
            "status": "success",
            "data": {
                "gauges": dict(gauges),
                "inspections": dict(inspections),
                "batches": dict(batches)
            },
            "data_notice": "Gauge and batch records are simulated demonstration data."
        }

    finally:
        connection.close()

@app.get("/api/reports/{gauge_id}/pdf")
def download_pdf_report(gauge_id: str):

    gauge_id = gauge_id.upper()

    report_result = generate_investigation_report(gauge_id)

    if report_result.get("status") != "success":
        raise HTTPException(
            status_code=404,
            detail=report_result.get("message", "Report generation failed")
        )

    pdf_result = generate_pdf_report(gauge_id)

    if pdf_result.get("status") != "success":
        raise HTTPException(
            status_code=500,
            detail="PDF generation failed"
        )

    report_path = Path(pdf_result["pdf_path"])

    return FileResponse(
        path=report_path,
        media_type="application/pdf",
        filename=f"investigation_{gauge_id}.pdf"
    )
@app.get("/api/batch-impact/{gauge_id}")
def get_batch_impact(gauge_id: str):
    from tools.batch_impact import analyze_batch_impact

    result = analyze_batch_impact(gauge_id)

    if result.get("status") != "success":
        raise HTTPException(
            status_code=404,
            detail="Batch impact data not found"
        )

    return result
@app.post("/api/agent/chat")
def chat_with_agent(request: ChatRequest):
    try:
        response = run_agent(request.message)
        return {
            "status": "success",
            "user_message": request.message,
            "agent_response": response
        }
    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }
@app.get("/api/gauges")
def get_all_gauges():
    conn = get_db_connection()
    cursor = conn.cursor()

    gauges = cursor.execute("""
        SELECT
            gauge_id,
            gauge_name,
            calibration_date,
            next_calibration_due,
            status
        FROM gauges
        ORDER BY gauge_id
    """).fetchall()

    conn.close()

    return [dict(gauge) for gauge in gauges]
@app.get("/api/gauges/{gauge_id}/summary")
def get_gauge_summary(gauge_id: str):
    conn = get_db_connection()
    cursor = conn.cursor()

    gauge = cursor.execute("""
        SELECT gauge_id, gauge_name, status
        FROM gauges
        WHERE gauge_id = ?
    """, (gauge_id.upper(),)).fetchone()

    if not gauge:
        conn.close()
        raise HTTPException(status_code=404, detail="Gauge not found")

    inspections = cursor.execute("""
        SELECT
            COUNT(*) AS total,
            SUM(CASE WHEN result = 'PASS' THEN 1 ELSE 0 END) AS passed,
            SUM(CASE WHEN result = 'FAIL' THEN 1 ELSE 0 END) AS failed,
            COUNT(DISTINCT CASE WHEN result = 'FAIL' THEN batch_id END) AS batches
        FROM inspections
        WHERE gauge_id = ?
    """, (gauge_id.upper(),)).fetchone()

    conn.close()

    return {
        "gauge": dict(gauge),
        "inspections": dict(inspections)
    }
@app.get("/api/incidents")
def get_incidents():
    import sqlite3
    from pathlib import Path

    db_path = Path(__file__).resolve().parent.parent / "quality.db"
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("""
            SELECT gauge_id, gauge_name, calibration_date,
                   next_calibration_due, status
            FROM gauges
            WHERE status = 'OUT_OF_TOLERANCE'
            ORDER BY gauge_id
        """).fetchall()

    return {
        "status": "success",
        "incidents": [dict(row) for row in rows],
        "data_notice": "Simulated gauge data for demonstration."
    }
@app.get("/api/agent/logs")
def get_agent_logs():
    import sqlite3
    from pathlib import Path

    db_path = Path(__file__).resolve().parent.parent / "quality.db"

    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("""
            SELECT log_id, user_query, tool_name,
                   execution_status, execution_time,
                   tool_input, tool_output
            FROM agent_logs
            ORDER BY log_id DESC
            LIMIT 100
        """).fetchall()

    return {
        "status": "success",
        "total": len(rows),
        "logs": [dict(row) for row in rows]
    }
@app.get("/api/dashboard/inspection-trends")
def get_inspection_trends():
    import sqlite3
    from pathlib import Path

    db_path = Path(__file__).resolve().parent.parent / "quality.db"

    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT
                inspection_date,
                COUNT(*) AS total,
                SUM(CASE WHEN result = 'PASS' THEN 1 ELSE 0 END) AS passed,
                SUM(CASE WHEN result = 'FAIL' THEN 1 ELSE 0 END) AS failed
            FROM inspections
            GROUP BY inspection_date
            ORDER BY inspection_date DESC
            LIMIT 7
        """).fetchall()

    return {
        "status": "success",
        "trends": [dict(row) for row in reversed(rows)]
    }
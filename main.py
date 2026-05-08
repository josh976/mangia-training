"""
Mangia Kickoff Training — Evaluation Platform
FastAPI backend + SQLite
"""
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse, StreamingResponse

app = FastAPI(title="Mangia Training Evaluation")

BASE_DIR = Path(__file__).parent
DATA_DIR = Path.home() / ".hermes" / "mangia-training"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "data.db"

STATIC_DIR = BASE_DIR / "static"
STATIC_DIR.mkdir(exist_ok=True)
TEMPLATES_DIR = BASE_DIR / "templates"
TEMPLATES_DIR.mkdir(exist_ok=True)

STATIONS = ["Uniforms", "Ops/Warehouse", "Buffet Setup & Teardown", "Culinary", "Sales/FOH"]
POSITIONS = ["FOH", "BOH", "Warehouse", "Sales", "Management", "Other"]
START_YEARS = ["New", "2024", "2023", "2022", "2021", "2020", "Pre-2020"]
COMPARISON = ["Much Better", "Somewhat Better", "Same", "Somewhat Worse", "Much Worse"]
K4_INDICATORS = ["Error-free shift", "Retraining needed", "Policy violation", "Above expectations"]

# Dashboard password
DASHBOARD_PASSWORD = "mangia2025"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS station_visits (
            id TEXT PRIMARY KEY,
            timestamp TEXT NOT NULL,
            name TEXT NOT NULL,
            position TEXT NOT NULL,
            start_year TEXT NOT NULL,
            is_returning INTEGER NOT NULL,
            attended_last_year INTEGER NOT NULL,
            comparison_to_last_year TEXT,
            station TEXT NOT NULL,
            k1_usefulness INTEGER NOT NULL,
            k1_open TEXT,
            k2_three_things TEXT NOT NULL,
            k2_trainer_check TEXT DEFAULT 'Pending',
            event_id TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS captain_observations (
            id TEXT PRIMARY KEY,
            timestamp TEXT NOT NULL,
            observer_name TEXT NOT NULL,
            employee_name TEXT NOT NULL,
            station TEXT NOT NULL,
            k3_behavior_score INTEGER NOT NULL,
            k3_notes TEXT,
            k4_result_indicator TEXT
        )
    """)

    conn.commit()
    conn.close()


init_db()


# ─── STATIC FILE SERVING ──────────────────────────────────────────────────────

@app.get("/static/{filename}")
async def serve_static(filename: str):
    from fastapi.responses import FileResponse
    file_path = STATIC_DIR / filename
    if file_path.exists():
        return FileResponse(file_path)
    return {"error": "not found"}


# ─── HOME / STATION SELECT ────────────────────────────────────────────────────

@app.get("/")
async def home():
    return FileResponse(str(STATIC_DIR / "index.html"))


# ─── EMPLOYEE ENTRY FORM ──────────────────────────────────────────────────────

@app.get("/station/{station_name}")
async def station_form(station_name: str):
    return FileResponse(str(STATIC_DIR / "station.html"))


@app.post("/api/submit-station")
async def submit_station(
    name: str = Form(...),
    position: str = Form(...),
    start_year: str = Form(...),
    attended_last_year: str = Form(...),
    comparison_to_last_year: Optional[str] = Form(None),
    station: str = Form(...),
    k1_usefulness: int = Form(...),
    k1_open: str = Form(""),
    k2_three_things: str = Form(...),
):
    returning = attended_last_year.lower() == "yes"
    comparison = comparison_to_last_year if returning else None

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT INTO station_visits
        (id, timestamp, name, position, start_year, is_returning, attended_last_year,
         comparison_to_last_year, station, k1_usefulness, k1_open, k2_three_things, k2_trainer_check)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending')
    """, (
        str(uuid.uuid4()),
        datetime.utcnow().isoformat(),
        name, position, start_year,
        int(returning), int(returning),
        comparison, station,
        k1_usefulness, k1_open, k2_three_things
    ))
    conn.commit()
    conn.close()

    return {"success": True, "station": station}


# ─── TRAINER QUICK CHECK ─────────────────────────────────────────────────────

@app.post("/api/trainer-check")
async def trainer_check(
    visit_id: str = Form(...),
    check: str = Form(...),  # "Got It" or "Needs Review"
):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "UPDATE station_visits SET k2_trainer_check = ? WHERE id = ?",
        (check, visit_id)
    )
    conn.commit()
    conn.close()
    return {"success": True}


@app.get("/api/pending-reviews")
async def pending_reviews():
    """Return all pending K2 reviews for trainer dashboard"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("""
        SELECT id, name, station, k2_three_things, k2_trainer_check, timestamp
        FROM station_visits
        WHERE k2_trainer_check = 'Pending'
        ORDER BY timestamp DESC
    """)
    rows = c.fetchall()
    conn.close()
    return {"pending": [dict(r) for r in rows]}


# ─── CAPTAIN OBSERVATION (K3/K4) ─────────────────────────────────────────────

@app.get("/captain")
async def captain_form():
    return FileResponse(str(STATIC_DIR / "captain.html"))


@app.post("/api/submit-observation")
async def submit_observation(
    observer_name: str = Form(...),
    employee_name: str = Form(...),
    station: str = Form(...),
    k3_behavior_score: int = Form(...),
    k3_notes: str = Form(""),
    k4_result_indicator: str = Form(""),
):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT INTO captain_observations
        (id, timestamp, observer_name, employee_name, station,
         k3_behavior_score, k3_notes, k4_result_indicator)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        str(uuid.uuid4()),
        datetime.utcnow().isoformat(),
        observer_name, employee_name, station,
        k3_behavior_score, k3_notes, k4_result_indicator
    ))
    conn.commit()
    conn.close()
    return {"success": True}


# ─── DASHBOARD ───────────────────────────────────────────────────────────────

@app.get("/dashboard")
async def dashboard():
    return FileResponse(str(STATIC_DIR / "dashboard.html"))


@app.post("/api/dashboard-login")
async def dashboard_login(request: Request):
    form = await request.form()
    password = form.get("password", "")
    if password == DASHBOARD_PASSWORD:
        return {"success": True, "token": "authorized"}
    return {"success": False, "error": "Incorrect password"}


@app.get("/api/dashboard-data")
async def dashboard_data():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    # Station visit stats
    c.execute("SELECT COUNT(*) as total FROM station_visits")
    total_visits = c.fetchone()["total"]

    # K1 averages by station
    c.execute("""
        SELECT station,
               ROUND(AVG(k1_usefulness), 2) as avg_usefulness,
               COUNT(*) as count
        FROM station_visits
        GROUP BY station
    """)
    station_stats = [dict(r) for r in c.fetchall()]

    # K2 completion
    c.execute("""
        SELECT station,
               COUNT(*) as total,
               SUM(CASE WHEN k2_trainer_check = 'Got It' THEN 1 ELSE 0 END) as got_it,
               SUM(CASE WHEN k2_trainer_check = 'Needs Review' THEN 1 ELSE 0 END) as needs_review
        FROM station_visits
        GROUP BY station
    """)
    k2_stats = [dict(r) for r in c.fetchall()]

    # All station visits (for detailed view)
    c.execute("""
        SELECT * FROM station_visits ORDER BY timestamp DESC LIMIT 500
    """)
    visits = [dict(r) for r in c.fetchall()]

    # Captain observations
    c.execute("""
        SELECT * FROM captain_observations ORDER BY timestamp DESC LIMIT 200
    """)
    observations = [dict(r) for r in c.fetchall()]

    # Comparison breakdown (for returning employees)
    c.execute("""
        SELECT comparison_to_last_year, COUNT(*) as count
        FROM station_visits
        WHERE comparison_to_last_year IS NOT NULL
        GROUP BY comparison_to_last_year
    """)
    comparison_stats = [dict(r) for r in c.fetchall()]

    conn.close()

    return {
        "total_visits": total_visits,
        "station_stats": station_stats,
        "k2_stats": k2_stats,
        "comparison_stats": comparison_stats,
        "visits": visits,
        "observations": observations,
    }


@app.get("/api/export")
async def export_csv():
    """Export all data as CSV"""
    import csv
    from fastapi.responses import StreamingResponse

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    c.execute("SELECT * FROM station_visits ORDER BY timestamp DESC")
    visits = c.fetchall()
    c.execute("SELECT * FROM captain_observations ORDER BY timestamp DESC")
    observations = c.fetchall()
    conn.close()

    def generate():
        # Station visits
        yield "=== STATION VISITS ===\n"
        if visits:
            yield ",".join(visits[0].keys()) + "\n"
            for row in visits:
                yield ",".join(str(v) for v in row.values()) + "\n"
        yield "\n=== CAPTAIN OBSERVATIONS ===\n"
        if observations:
            yield ",".join(observations[0].keys()) + "\n"
            for row in observations:
                yield ",".join(str(v) for v in row.values()) + "\n"

    return StreamingResponse(
        generate(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=mangia-training-export.csv"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8765)

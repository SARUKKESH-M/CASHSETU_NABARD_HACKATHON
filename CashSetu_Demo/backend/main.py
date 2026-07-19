"""
CashSetu - Backend (FastAPI)
-----------------------------
Single-process demo server: serves the JSON API AND the frontend static
files, so the whole prototype runs with one command:

    python backend/main.py

Then open http://localhost:8000 in a browser.
"""

import os
import sys
import webbrowser
import threading

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

sys.path.append(os.path.dirname(__file__))
from mock_data import generate_enterprises, generate_forecast, SECTORS  # noqa: E402

app = FastAPI(title="CashSetu API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory "database" for the demo - regenerated fresh each server start
ENTERPRISES = {e["id"]: e for e in generate_enterprises(n=10)}


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "CashSetu API"}


@app.get("/api/sectors")
def get_sectors():
    return SECTORS


@app.get("/api/enterprises")
def list_enterprises():
    """Field officer dashboard: portfolio list sorted by risk (worst first)."""
    order = {"red": 0, "orange": 1, "yellow": 2, "green": 3}
    items = sorted(ENTERPRISES.values(), key=lambda e: order[e["risk"]["color"]])
    return [
        {
            "id": e["id"],
            "name": e["name"],
            "sector": e["sector"],
            "village": e["village"],
            "risk_score": e["risk"]["score"],
            "risk_color": e["risk"]["color"],
            "loan_outstanding": e["loan_outstanding"],
        }
        for e in items
    ]


@app.get("/api/enterprises/{enterprise_id}")
def get_enterprise(enterprise_id: str):
    e = ENTERPRISES.get(enterprise_id)
    if not e:
        raise HTTPException(status_code=404, detail="Enterprise not found")
    return e


@app.get("/api/enterprises/{enterprise_id}/forecast")
def get_forecast(enterprise_id: str, horizon_weeks: int = 24):
    e = ENTERPRISES.get(enterprise_id)
    if not e:
        raise HTTPException(status_code=404, detail="Enterprise not found")
    return generate_forecast(e, horizon_weeks=horizon_weeks)


@app.get("/api/portfolio/summary")
def portfolio_summary():
    """Aggregate stats for the field officer's portfolio performance view."""
    items = list(ENTERPRISES.values())
    total = len(items)
    by_color = {"green": 0, "yellow": 0, "orange": 0, "red": 0}
    total_outstanding = 0
    sector_counts = {}

    for e in items:
        by_color[e["risk"]["color"]] += 1
        total_outstanding += e["loan_outstanding"]
        sector_counts[e["sector"]] = sector_counts.get(e["sector"], 0) + 1

    avg_score = round(sum(e["risk"]["score"] for e in items) / total, 1)

    return {
        "total_enterprises": total,
        "by_risk_color": by_color,
        "total_loan_outstanding": total_outstanding,
        "average_risk_score": avg_score,
        "sector_breakdown": sector_counts,
    }


class NewEnterprise:
    pass


@app.post("/api/enterprises/onboard")
def onboard_enterprise(payload: dict):
    """
    Simulates manual / voice onboarding of a new enterprise.
    Expects: {"name": str, "sector": str, "village": str, "base_weekly_cashflow": int}
    Generates a synthetic history + risk profile the same way seed data was built,
    so a freshly onboarded enterprise immediately gets a forecast + risk score.
    """
    from mock_data import _trend_curve, _risk_flag  # local import - internal helper reuse

    name = payload.get("name", "New Enterprise")
    sector = payload.get("sector")
    village = payload.get("village", "Unknown")
    base = int(payload.get("base_weekly_cashflow", 15000))

    if sector not in SECTORS:
        raise HTTPException(status_code=400, detail=f"sector must be one of {list(SECTORS.keys())}")

    cfg = SECTORS[sector]
    new_id = f"ENT{1000 + len(ENTERPRISES)}"
    history = _trend_curve(
        weeks=20, base=base, trend_per_week=base * 0.002,
        seasonality_strength=cfg["seasonality_strength"],
        volatility=cfg["volatility"],
    )
    enterprise = {
        "id": new_id,
        "name": name,
        "sector": sector,
        "village": village,
        "onboarded_on": "just now",
        "base_weekly_cashflow": base,
        "history": history,
        "shock_active": False,
        "repayment_delay_days": 0,
        "loan_outstanding": 0,
        "language": payload.get("language", "English"),
    }
    enterprise["risk"] = _risk_flag(enterprise)
    ENTERPRISES[new_id] = enterprise
    return enterprise


# ---- Serve frontend static files ----
# Works both when run normally (python backend/main.py) and when bundled
# into a single .exe with PyInstaller (files are unpacked to sys._MEIPASS).
if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
    FRONTEND_DIR = os.path.join(sys._MEIPASS, "frontend")
else:
    FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")

if os.path.isdir(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

    @app.get("/")
    def serve_index():
        return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))

    @app.get("/{filename}")
    def serve_frontend_file(filename: str):
        path = os.path.join(FRONTEND_DIR, filename)
        if os.path.isfile(path):
            return FileResponse(path)
        raise HTTPException(status_code=404, detail="Not found")


def _open_browser():
    webbrowser.open("http://localhost:8000")


if __name__ == "__main__":
    import uvicorn

    threading.Timer(1.5, _open_browser).start()
    print("=" * 60)
    print("  CashSetu demo server starting...")
    print("  Open http://localhost:8000 in your browser")
    print("  Press CTRL+C to stop")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=8000)

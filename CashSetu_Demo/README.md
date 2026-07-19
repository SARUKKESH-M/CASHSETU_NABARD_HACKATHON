# CashSetu — Cash Flow Prediction & Early-Warning System for Rural Micro Enterprises

**NABARD Hackathon @ GFF 2026 — AI for Rural Finance**
Team: Sarukkesh M & Shankar M — B.E. CSE, Bannari Amman Institute of Technology (BIT), Sathyamangalam

This is the working demo prototype referenced in the final submission document
(`CashSetu_FINAL_SUBMIT.md`). It is a **runnable, self-contained web app** —
not slides, not a mockup — that shows the actual product flow: an enterprise
data view, a field-officer portfolio dashboard, 24-week cash-flow forecasting
with best/likely/worst bands, and sector-tuned risk scoring with plain-language
reasons and a suggested next action.

Per the hackathon brief's own constraint, **all data is mock/simulated**
(10 seeded rural micro-enterprises across Dairy, Poultry, Food Processing,
Handicrafts and Rural Retail). No live bank, UPI, or Account Aggregator
integration is claimed — that's the scoped production path, not the prototype.

---

## What's actually in this prototype

- **Backend** (`backend/`) — Python + FastAPI. Generates the mock enterprise
  data, runs the sector-weighted forecasting logic, and runs the rule-based
  risk-scoring engine (this stands in for the XGBoost+SHAP model described in
  the pitch — same input→output shape, so it's a genuine drop-in point for
  the real model later).
- **Frontend** (`frontend/`) — plain HTML/CSS/JavaScript. No build step, no
  npm, no external CDN — it renders its own forecast chart on an HTML canvas,
  so it's genuinely offline-capable the way the pitch describes, with nothing
  to break if there's no internet at the venue.
- **Two views**, exactly as in the submission doc:
  - **Field Officer Dashboard** — portfolio list sorted by risk, summary
    cards, and a detail panel per enterprise (profile, forecast chart, risk
    breakdown, recommended action).
  - **Enterprise App** — self-view of one enterprise's own forecast/risk, plus
    a live onboarding form (stands in for the voice/manual entry flow) that
    instantly generates a forecast and risk score for a newly added business.

---

## How to run it (Windows — easiest)

1. Extract this ZIP anywhere.
2. Double-click **`run_windows.bat`**.
   - First run installs Python dependencies automatically (needs Python 3.10+
     — if you don't have Python, install it from
     [python.org/downloads](https://www.python.org/downloads/) and tick
     **"Add python.exe to PATH"** during setup).
   - Your browser opens automatically to `http://localhost:8000`.
3. To stop the server, close the window or press `CTRL+C`.

## How to run it (Mac / Linux)

```bash
chmod +x run_mac_linux.sh
./run_mac_linux.sh
```

Then open `http://localhost:8000` if it doesn't open automatically.

## Manual run (any OS, if you prefer)

```bash
cd backend
pip install -r requirements.txt
python main.py
```

---

## About the `.exe`

A genuine Windows `.exe` has to be **compiled on a Windows machine** — it
can't be produced from a non-Windows build environment. So instead of a fake
or broken binary, this ZIP includes **`build_exe_windows.bat`**, which builds
a real standalone `CashSetu.exe` for you:

1. On a Windows machine with Python installed, double-click
   `build_exe_windows.bat`.
2. Wait for it to finish (installs PyInstaller, bundles the app).
3. Your `.exe` will be at `dist\CashSetu.exe` — double-click it any time to
   launch the demo, no Python or setup required after that.

This is the standard, honest way demo `.exe`s get made for hackathon
submissions — the `.bat` does the real compilation for you in one click.

---

## Project structure

```
CashSetu_Demo/
├── README.md
├── run_windows.bat            ← one-click run (Windows)
├── run_mac_linux.sh           ← one-click run (Mac/Linux)
├── build_exe_windows.bat      ← builds a real CashSetu.exe (run on Windows)
├── backend/
│   ├── main.py                ← FastAPI app + API routes + serves frontend
│   ├── mock_data.py           ← mock enterprise generator, forecasting, risk engine
│   └── requirements.txt
└── frontend/
    ├── index.html
    ├── style.css
    └── app.js                 ← no build step, no dependencies, works offline
```

## API endpoints (for reference / extending)

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/enterprises` | Portfolio list, sorted by risk |
| GET | `/api/enterprises/{id}` | Full enterprise profile + risk breakdown |
| GET | `/api/enterprises/{id}/forecast` | 24-week best/likely/worst cash-flow forecast |
| GET | `/api/portfolio/summary` | Aggregate stats for the dashboard summary cards |
| GET | `/api/sectors` | Sector config (risk drivers, signals used) |
| POST | `/api/enterprises/onboard` | Add a new enterprise, instantly scored |

---

## Mapping this demo back to the pitch (for your presentation)

| Pitch component | What stands in for it here |
|---|---|
| Prophet/LightGBM + LSTM forecasting | `generate_forecast()` in `mock_data.py` — trend + seasonality + sector-tuned volatility bands. Same output shape (weekly best/likely/worst) the real model would produce. |
| XGBoost + SHAP risk engine | `_risk_flag()` — rule-based scoring with the same sector-weighted inputs (trend, volatility, shocks, repayment delay) and the same output (score, color, plain-language reasons, action). |
| LangChain + LLM advisor layer | The `reasons` + `action` fields already return plain-language explanations — swap in an LLM call over the same SHAP-style inputs for the production version. |
| Offline-capable, multilingual | Frontend has zero external dependencies (works with no internet) and a language selector stub in the header, ready to wire up to translated strings. |
| Two delivery surfaces | The two tabs — Field Officer Dashboard and Enterprise App — in one running app. |

**Still to fill in before final submission** (from the draft doc): demo video
link, GitHub repo link.

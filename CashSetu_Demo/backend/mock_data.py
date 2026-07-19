"""
CashSetu - Mock Data Layer
---------------------------
Per the hackathon brief, no live bank/UPI integration is used in this
prototype. Everything here is simulated but structured exactly the way
real Account Aggregator / UPI / Agmarknet / IMD data would be structured,
so swapping in real data sources later is a plumbing change, not a
redesign.
"""

import random
import math
from datetime import date, timedelta

random.seed(42)  # deterministic demo data - same every run

SECTORS = {
    "Dairy": {
        "risk_driver": "Milk yield drop, cattle health, feed cost",
        "signal": "Pouring volume trend, feed price index",
        "seasonality_strength": 0.10,
        "volatility": 0.08,
    },
    "Poultry": {
        "risk_driver": "Feed cost spikes, disease outbreaks",
        "signal": "Feed/commodity price trend, outbreak advisories",
        "seasonality_strength": 0.12,
        "volatility": 0.14,
    },
    "Food Processing": {
        "risk_driver": "Raw material price volatility, seasonal demand",
        "signal": "Mandi price swings, festival/demand calendar",
        "seasonality_strength": 0.25,
        "volatility": 0.11,
    },
    "Handicrafts": {
        "risk_driver": "Order seasonality, export/tourism demand",
        "signal": "Festival calendar, historical order volume",
        "seasonality_strength": 0.35,
        "volatility": 0.16,
    },
    "Rural Retail (Kirana)": {
        "risk_driver": "Footfall and local purchasing power",
        "signal": "UPI settlement regularity, wage/harvest cycle",
        "seasonality_strength": 0.15,
        "volatility": 0.09,
    },
}

FIRST_NAMES = ["Muthu", "Kavitha", "Ravi", "Priya", "Selvam", "Anjali",
               "Manikandan", "Lakshmi", "Suresh", "Deepa", "Karthik", "Meena"]
BUSINESS_SUFFIX = {
    "Dairy": "Dairy Co-op",
    "Poultry": "Poultry Farm",
    "Food Processing": "Food Processors",
    "Handicrafts": "Handicrafts Unit",
    "Rural Retail (Kirana)": "General Store",
}
VILLAGES = ["Sathyamangalam", "Bhavani", "Erode", "Gobichettipalayam",
            "Anthiyur", "Perundurai", "Chennimalai", "Kodumudi"]


def _trend_curve(weeks, base, trend_per_week, seasonality_strength, volatility, shock_week=None, shock_mag=0.0):
    """Generate a synthetic weekly net-cash-flow series."""
    series = []
    for w in range(weeks):
        seasonal = math.sin(w / 6.0) * seasonality_strength * base
        trend = trend_per_week * w
        noise = random.uniform(-volatility, volatility) * base
        shock = shock_mag * base if (shock_week is not None and w >= shock_week) else 0.0
        val = base + trend + seasonal + noise + shock
        series.append(round(max(val, -0.5 * base), 2))
    return series


def _risk_flag(enterprise):
    """Rule-based (SHAP-style) risk scoring, sector-weighted."""
    hist = enterprise["history"]
    recent = hist[-6:]
    older = hist[-12:-6] if len(hist) >= 12 else hist[:6]
    recent_avg = sum(recent) / len(recent)
    older_avg = sum(older) / len(older) if older else recent_avg
    trend_pct = (recent_avg - older_avg) / (abs(older_avg) + 1) * 100
    volatility = (max(recent) - min(recent)) / (abs(recent_avg) + 1)

    score = 100
    reasons = []

    if trend_pct < -15:
        score -= 35
        reasons.append(f"Cash flow declined {abs(round(trend_pct))}% over the last 6 weeks vs the prior 6")
    elif trend_pct < -5:
        score -= 15
        reasons.append(f"Mild downward trend ({round(trend_pct)}%) in recent weeks")

    if volatility > 0.5:
        score -= 20
        reasons.append("High week-to-week volatility relative to average cash flow")

    if enterprise.get("shock_active"):
        score -= 20
        reasons.append(enterprise["shock_reason"])

    if enterprise["repayment_delay_days"] > 15:
        score -= 15
        reasons.append(f"Loan repayment delayed by {enterprise['repayment_delay_days']} days")

    score = max(0, min(100, score))

    if score >= 75:
        color = "green"
        action = "No action needed. Continue standard monitoring cycle."
    elif score >= 55:
        color = "yellow"
        action = "Schedule a check-in call within 2 weeks; watch next month's trend."
    elif score >= 35:
        color = "orange"
        action = "Field visit recommended this week. Consider a short-term working-capital bridge."
    else:
        color = "red"
        action = "Immediate field visit. Flag for restructuring / emergency credit line before default risk rises."

    if not reasons:
        reasons.append("Cash flow stable, within normal seasonal range")

    return {
        "score": score,
        "color": color,
        "reasons": reasons,
        "action": action,
        "trend_pct": round(trend_pct, 1),
        "volatility_index": round(volatility, 2),
    }


def generate_enterprises(n=10):
    enterprises = []
    sector_names = list(SECTORS.keys())

    shock_scenarios = [
        (2, "Poultry", True, "Regional bird-flu advisory issued in district"),
        (5, "Handicrafts", True, "Export order cancelled due to demand slump"),
        (7, "Food Processing", True, "Local mandi shut for 10 days, raw material delay"),
    ]
    shock_map = {idx: (sector, reason) for idx, sector, active, reason in shock_scenarios}

    for i in range(n):
        sector = sector_names[i % len(sector_names)]
        cfg = SECTORS[sector]
        name = f"{random.choice(FIRST_NAMES)} {BUSINESS_SUFFIX[sector]}"
        village = random.choice(VILLAGES)
        base = random.randint(8000, 35000)
        trend_per_week = base * random.uniform(-0.01, 0.015)

        shock_active = i in shock_map
        shock_week = 14 if shock_active else None
        shock_mag = -0.35 if shock_active else 0.0
        shock_reason = shock_map[i][1] if shock_active else None

        history = _trend_curve(
            weeks=20, base=base, trend_per_week=trend_per_week,
            seasonality_strength=cfg["seasonality_strength"],
            volatility=cfg["volatility"],
            shock_week=shock_week, shock_mag=shock_mag,
        )

        enterprise = {
            "id": f"ENT{1000 + i}",
            "name": name,
            "sector": sector,
            "village": village,
            "onboarded_on": str(date.today() - timedelta(weeks=20)),
            "base_weekly_cashflow": base,
            "history": history,
            "shock_active": shock_active,
            "shock_reason": shock_reason,
            "repayment_delay_days": random.choice([0, 0, 0, 5, 12, 20, 32]),
            "loan_outstanding": random.randint(15000, 150000),
            "language": random.choice(["Tamil", "Hindi", "English"]),
        }
        enterprise["risk"] = _risk_flag(enterprise)
        enterprise.pop("shock_reason", None) if not shock_active else None
        enterprises.append(enterprise)

    return enterprises


def generate_forecast(enterprise, horizon_weeks=24):
    """Forecast forward with best/likely/worst bands, sector-tuned width."""
    cfg = SECTORS[enterprise["sector"]]
    base = enterprise["base_weekly_cashflow"]
    last_val = enterprise["history"][-1]
    trend = (enterprise["history"][-1] - enterprise["history"][-6]) / 6

    likely, best, worst = [], [], []
    val = last_val
    for w in range(1, horizon_weeks + 1):
        seasonal = math.sin((len(enterprise["history"]) + w) / 6.0) * cfg["seasonality_strength"] * base
        val = last_val + trend * w + seasonal
        band_width = base * cfg["volatility"] * (1 + w / horizon_weeks)
        likely.append(round(val, 2))
        best.append(round(val + band_width, 2))
        worst.append(round(val - band_width, 2))

    return {
        "weeks": list(range(1, horizon_weeks + 1)),
        "best": best,
        "likely": likely,
        "worst": worst,
    }

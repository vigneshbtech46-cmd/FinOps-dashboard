from pathlib import Path
import os

from flask import (
    Flask,
    render_template,
    jsonify,
    send_file
)

from finops.analytics import (
    load_costs,
    build_summary,
    build_recommendations,
    build_forecast,
    build_budget_status
)


BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "data" / "azure_costs.csv"

MONTHLY_BUDGET = float(
    os.environ.get("MONTHLY_BUDGET", "2500")
)

app = Flask(__name__)


def dashboard_data():
    print("[DEBUG] Building dashboard data")
    rows = load_costs(DATA_FILE)
    print(f"[DEBUG] Loaded {len(rows)} cost records")

    summary = build_summary(rows)
    recommendations = build_recommendations(rows)
    forecast = build_forecast(rows)
    budget = build_budget_status(rows, MONTHLY_BUDGET)
    print(
        "[DEBUG] Dashboard data built:",
        {
            "summary": bool(summary),
            "recommendations": len(recommendations),
            "forecast": bool(forecast),
            "budget": budget["status"]
        }
    )

    return {
        "summary": summary,
        "recommendations": recommendations,
        "forecast": forecast,
        "budget": budget
    }


@app.route("/")
def index():
    print("[DEBUG] GET / - rendering dashboard")
    data = dashboard_data()
    return render_template(
        "index.html",
        **data
    )


@app.route("/health")
def health():
    print("[DEBUG] GET /health")
    return jsonify({
        "status": "ok",
        "application": "Azure FinOps Platform"
    })


@app.route("/api/summary")
def api_summary():
    print("[DEBUG] GET /api/summary")
    return jsonify(
        dashboard_data()["summary"]
    )


@app.route("/api/recommendations")
def api_recommendations():
    print("[DEBUG] GET /api/recommendations")
    return jsonify(
        dashboard_data()["recommendations"]
    )


@app.route("/api/forecast")
def api_forecast():
    print("[DEBUG] GET /api/forecast")
    return jsonify(
        dashboard_data()["forecast"]
    )


@app.route("/api/budget")
def api_budget():
    print("[DEBUG] GET /api/budget")
    return jsonify(
        dashboard_data()["budget"]
    )


@app.route("/download/report.csv")
def download_report():
    print("[DEBUG] GET /download/report.csv")
    return send_file(
        DATA_FILE,
        as_attachment=True,
        download_name="azure-finops-report.csv"
    )


if __name__ == "__main__":
    print(f"[DEBUG] Starting Azure FinOps Platform on 127.0.0.1:5000")
    print(f"[DEBUG] Data file: {DATA_FILE}")
    app.run(
        host="127.0.0.1",
        port=5000
    )
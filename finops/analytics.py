import csv
from collections import defaultdict
from datetime import date
from pathlib import Path


def load_costs(csv_path):
    """Load cloud billing records from CSV."""
    print(f"[DEBUG] Loading cost data from {csv_path}")
    rows = []

    with Path(csv_path).open(
        newline="",
        encoding="utf-8-sig"
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:
            rows.append({
                **row,
                "cost": float(row["cost"]),
                "usage_quantity": float(
                    row["usage_quantity"] or 0
                ),
                "utilization_percent": float(
                    row["utilization_percent"] or 0
                )
            })

    print(f"[DEBUG] Finished loading {len(rows)} cost records")
    return rows


def build_summary(rows):
    print("[DEBUG] Building cost summary")
    service_costs = defaultdict(float)
    subscription_costs = defaultdict(float)
    environment_costs = defaultdict(float)
    resource_costs = defaultdict(float)

    for row in rows:

        service_costs[row["service"]] += row["cost"]

        subscription_costs[
            row["subscription"]
        ] += row["cost"]

        environment_costs[
            row["environment"]
        ] += row["cost"]

        resource_costs[
            row["resource"]
        ] += row["cost"]

    total_cost = sum(
        row["cost"] for row in rows
    )

    currencies = {
        row["currency"] for row in rows
    }

    currency = (
        next(iter(currencies))
        if len(currencies) == 1
        else "Mixed"
    )

    summary = {
        "total_cost": round(total_cost, 2),
        "currency": currency,
        "record_count": len(rows),

        "service_costs": dict(
            sorted(
                service_costs.items(),
                key=lambda x: x[1],
                reverse=True
            )
        ),

        "subscription_costs": dict(
            subscription_costs
        ),

        "environment_costs": dict(
            environment_costs
        ),

        "resource_costs": dict(
            resource_costs
        )
    }
    print(
        "[DEBUG] Summary:",
        {
            "total_cost": summary["total_cost"],
            "record_count": summary["record_count"],
            "currency": summary["currency"]
        }
    )
    return summary


def build_recommendations(rows):
    print("[DEBUG] Building recommendations")
    resources = defaultdict(
        lambda: {
            "cost": 0,
            "utilization": [],
            "service": "",
            "environment": ""
        }
    )

    for row in rows:

        resource = row["resource"]

        resources[resource]["cost"] += row["cost"]

        resources[resource]["utilization"].append(
            row["utilization_percent"]
        )

        resources[resource]["service"] = row["service"]

        resources[resource]["environment"] = row["environment"]

    recommendations = []

    for resource, data in resources.items():

        avg_utilization = (
            sum(data["utilization"])
            / len(data["utilization"])
        )

        monthly_cost = data["cost"]

        if (
            avg_utilization < 20
            and data["service"] in [
                "Virtual Machines",
                "Azure SQL Database"
            ]
        ):

            recommendations.append({

                "resource": resource,

                "service": data["service"],

                "environment": data["environment"],

                "monthly_cost": round(
                    monthly_cost, 2
                ),

                "average_utilization": round(
                    avg_utilization, 1
                ),

                "priority": (
                    "High"
                    if monthly_cost >= 250
                    else "Medium"
                ),

                "recommendation":
                    "Review right-sizing and workload utilization.",

                "estimated_saving": round(
                    monthly_cost * 0.20, 2
                )

            })

        elif monthly_cost >= 350:

            recommendations.append({

                "resource": resource,

                "service": data["service"],

                "environment": data["environment"],

                "monthly_cost": round(
                    monthly_cost, 2
                ),

                "average_utilization": round(
                    avg_utilization, 1
                ),

                "priority": "Medium",

                "recommendation":
                    "Review SKU, reservations and usage patterns.",

                "estimated_saving": round(
                    monthly_cost * 0.10, 2
                )

            })

    recommendations = sorted(
        recommendations,
        key=lambda x: x["estimated_saving"],
        reverse=True
    )
    print(f"[DEBUG] Generated {len(recommendations)} recommendations")
    return recommendations


def build_forecast(rows, today=None):
    print("[DEBUG] Building forecast")
    today = today or date.today()

    month_rows = []

    for row in rows:

        record_date = date.fromisoformat(
            row["date"]
        )

        if (
            record_date.year == today.year
            and record_date.month == today.month
        ):

            month_rows.append(
                (record_date, row["cost"])
            )

    if not month_rows:
        print("[DEBUG] No cost records found for the forecast month")
        return {
            "month_to_date": 0,
            "days_observed": 0,
            "projected_month_end": 0,
            "daily_average": 0
        }

    total = sum(
        cost for _, cost in month_rows
    )

    observed_days = len({
        day for day, _ in month_rows
    })

    next_month = date(
        today.year + (today.month == 12),
        1 if today.month == 12 else today.month + 1,
        1
    )

    days_in_month = (
        next_month - date(
            today.year,
            today.month,
            1
        )
    ).days

    daily_average = total / observed_days

    forecast = {

        "month_to_date": round(total, 2),

        "days_observed": observed_days,

        "daily_average": round(
            daily_average, 2
        ),

        "projected_month_end": round(
            daily_average * days_in_month, 2
        )
    }
    print(
        "[DEBUG] Forecast:",
        {
            "month_to_date": forecast["month_to_date"],
            "days_observed": forecast["days_observed"],
            "projected_month_end": forecast["projected_month_end"]
        }
    )
    return forecast


def build_budget_status(rows, monthly_budget=2500):

    forecast = build_forecast(rows)

    spent = forecast["month_to_date"]

    percent = (
        spent / monthly_budget * 100
        if monthly_budget > 0
        else 0
    )

    if spent > monthly_budget:
        status = "Over budget"
    elif percent >= 80:
        status = "Warning"
    else:
        status = "Within budget"

    currency = (
        rows[0]["currency"] if rows else "EUR"
    )

    return {

        "monthly_budget": monthly_budget,

        "month_to_date": round(spent, 2),

        "remaining": round(
            monthly_budget - spent, 2
        ),

        "percent_used": round(percent, 1),

        "status": status,

        "currency": currency

    }
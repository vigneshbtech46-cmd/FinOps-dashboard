import unittest

from pathlib import Path
from datetime import date

from finops.analytics import (
    load_costs,
    build_summary,
    build_recommendations,
    build_forecast,
    build_budget_status
)


DATA_FILE = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "azure_costs.csv"
)


class FinOpsTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.rows = load_costs(DATA_FILE)


    def test_data_loading(self):

        self.assertGreater(
            len(self.rows),
            0
        )


    def test_total_cost(self):

        summary = build_summary(self.rows)

        self.assertGreater(
            summary["total_cost"],
            0
        )


    def test_service_analysis(self):

        summary = build_summary(self.rows)

        self.assertIn(
            "Virtual Machines",
            summary["service_costs"]
        )


    def test_recommendations(self):

        recommendations = build_recommendations(
            self.rows
        )

        self.assertGreater(
            len(recommendations),
            0
        )


    def test_forecast(self):

        forecast = build_forecast(
            self.rows,
            today=date(2026, 12, 15)
        )

        self.assertGreater(
            forecast["projected_month_end"],
            0
        )


    def test_budget(self):

        budget = build_budget_status(
            self.rows,
            2500
        )

        self.assertEqual(
            budget["monthly_budget"],
            2500
        )


if __name__ == "__main__":

    unittest.main()
"""Automated unit tests (run with: pytest  OR  python -m unittest)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from app import create_app, models  # noqa: E402


class ExpenseAppTests(unittest.TestCase):
    def setUp(self):
        self.db_file = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.db_file.close()
        self.app = create_app(
            {"TESTING": True, "DATABASE_URL": f"sqlite:///{self.db_file.name}"}
        )
        self.client = self.app.test_client()

    def tearDown(self):
        os.unlink(self.db_file.name)

    def add(self, **overrides):
        form = {"title": "Lunch", "amount": "120.50", "category": "Food",
                "spent_on": "2026-01-15", "note": ""}
        form.update(overrides)
        return self.client.post("/add", data=form, follow_redirects=True)

    # --- tests ---------------------------------------------------------
    def test_health_endpoint_returns_ok(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")

    def test_add_expense_appears_in_list(self):
        response = self.add()
        self.assertIn(b"Expense added.", response.data)
        items = self.client.get("/api/expenses").get_json()
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["title"], "Lunch")
        self.assertAlmostEqual(items[0]["amount"], 120.50)

    def test_negative_amount_is_rejected(self):
        response = self.add(amount="-5")
        self.assertIn(b"Amount must be greater than zero.", response.data)
        self.assertEqual(self.client.get("/api/expenses").get_json(), [])

    def test_missing_title_is_rejected(self):
        response = self.add(title="  ")
        self.assertIn(b"Title is required.", response.data)

    def test_delete_expense(self):
        self.add()
        expense_id = self.client.get("/api/expenses").get_json()[0]["id"]
        self.client.post(f"/delete/{expense_id}", follow_redirects=True)
        self.assertEqual(self.client.get("/api/expenses").get_json(), [])

    def test_filter_by_category(self):
        self.add(title="Bus pass", category="Transport", amount="300")
        self.add(title="Pizza", category="Food", amount="250")
        food = self.client.get("/api/expenses?category=Food").get_json()
        self.assertEqual([e["title"] for e in food], ["Pizza"])

    def test_summary_totals(self):
        self.add(amount="100", category="Food")
        self.add(amount="50", category="Transport")
        with self.app.app_context():
            summary = models.get_summary()
        self.assertEqual(summary["total"], 150.0)
        self.assertEqual(summary["count"], 2)
        self.assertEqual(summary["top_category"], "Food")

    def test_validate_expense_accepts_good_data(self):
        data, errors = models.validate_expense(
            {"title": "Notebook", "amount": "45", "category": "Books & Supplies",
             "spent_on": "2026-02-01"})
        self.assertEqual(errors, [])
        self.assertEqual(data["amount"], 45.0)


if __name__ == "__main__":
    unittest.main()

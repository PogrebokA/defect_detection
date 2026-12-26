"""Run from abac_app with python -m unittest -v."""
import unittest

from fastapi.testclient import TestClient

from app.main import app, history


class AccessTests(unittest.TestCase):
    def setUp(self):
        history.clear()
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def check(self, employee="anna", defect="D-101", action="read", shift="День", **extra):
        return self.client.post("/api/check", json=dict(
            employee=employee, defect=defect, action=action, shift=shift, **extra))

    def test_read_and_deny_other_shop(self):
        first = self.check()
        self.assertEqual(first.status_code, 200)
        self.assertTrue(first.json()["report"])
        other = self.check("ivan")
        self.assertEqual(other.status_code, 403)
        self.assertNotIn("report", other.json())
        self.assertEqual([r["rule"] for r in other.json()["checks"] if not r["ok"]], ["Цех"])
        self.assertNotIn(first.json()["report"], self.client.get("/api/history").text)
        self.assertNotIn(first.json()["report"], self.client.get("/api/catalog").text)

    def test_role(self):
        self.assertTrue(self.check(action="register").json()["allowed"])
        self.assertFalse(self.check(action="approve").json()["allowed"])
        self.assertTrue(self.check("lev", "D-103", "approve").json()["allowed"])

    def test_criticality(self):
        self.assertTrue(self.check("oleg", "D-102", "review").json()["allowed"])
        self.assertFalse(self.check("oleg", "D-103", "review").json()["allowed"])

    def test_shift(self):
        self.assertFalse(self.check("vera", "D-205", "review").json()["allowed"])
        self.assertTrue(self.check("vera", "D-205", "review", "Ночь").json()["allowed"])

    def test_invalid_input(self):
        self.assertEqual(self.check(clearance=3).status_code, 422)
        self.assertEqual(self.check(shift="test").status_code, 422)
        self.assertEqual(self.check(action="delete").status_code, 400)
        self.assertEqual(self.check(employee="none").status_code, 400)

    def test_journal(self):
        self.check()
        self.check("ivan")
        entries = self.client.get("/api/history").json()
        self.assertEqual([entry["allowed"] for entry in entries], [False, True])

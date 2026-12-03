import unittest
from datetime import date
from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src import database
from src.main import app


class TestReturnApi(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        self.engine_patcher = patch.object(database, "engine", self.engine)
        self.session_patcher = patch.object(
            database,
            "SessionLocal",
            sessionmaker(bind=self.engine, expire_on_commit=False),
        )
        self.engine_patcher.start()
        self.session_patcher.start()
        self.client = TestClient(app)
        self.client.__enter__()

    def tearDown(self):
        self.client.__exit__(None, None, None)
        self.session_patcher.stop()
        self.engine_patcher.stop()
        self.engine.dispose()

    def create_request(self, request_type="return", reason="defective"):
        return self.client.post(
            "/returns",
            json={
                "order_id": "ORD-001",
                "product_code": "SKU-001",
                "request_type": request_type,
                "reason": reason,
                "purchase_date": date.today().isoformat(),
            },
        )

    def test_create_list_retrieve_and_validate_requests(self):
        created = self.create_request()
        self.assertEqual(created.status_code, 201)
        request_id = created.json()["id"]

        listed = self.client.get("/returns")
        self.assertEqual(listed.status_code, 200)
        self.assertEqual([item["id"] for item in listed.json()], [request_id])

        detail = self.client.get(f"/returns/{request_id}")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.json()["status"], "Pending")
        self.assertEqual(self.client.get("/returns/999").status_code, 404)
        self.assertEqual(
            self.client.post("/returns", json={}).status_code,
            422,
        )

    def test_policy_eligibility_and_status_updates(self):
        request_id = self.create_request().json()["id"]
        self.assertEqual(self.client.get("/policy").status_code, 404)
        self.assertEqual(
            self.client.get(f"/returns/{request_id}/eligibility").status_code,
            409,
        )

        policy = self.client.put("/policy", json={"return_window_days": 30})
        self.assertEqual(policy.status_code, 200)
        self.assertEqual(self.client.get("/policy").json()["return_window_days"], 30)
        self.assertEqual(
            self.client.get(f"/returns/{request_id}/eligibility").json(),
            {"return_id": request_id, "eligible": True},
        )

        approved = self.client.patch(
            f"/returns/{request_id}/status",
            json={"status": "Approved"},
        )
        self.assertEqual(approved.status_code, 200)
        self.assertEqual(approved.json()["status"], "Approved")

        collected = self.client.patch(
            f"/returns/{request_id}/status",
            json={"status": "Collected"},
        )
        self.assertEqual(collected.status_code, 200)
        self.assertEqual(collected.json()["status"], "Collected")
        self.assertEqual(
            self.client.put("/policy", json={"return_window_days": -1}).status_code,
            422,
        )

    def test_status_errors_and_reports(self):
        request_id = self.create_request().json()["id"]
        self.client.put("/policy", json={"return_window_days": 30})

        self.assertEqual(
            self.client.patch(
                f"/returns/{request_id}/status",
                json={"status": "Unknown"},
            ).status_code,
            422,
        )
        self.assertEqual(
            self.client.patch(
                f"/returns/{request_id}/status",
                json={"status": "Resolved"},
            ).status_code,
            409,
        )
        self.assertEqual(
            self.client.patch(
                "/returns/999/status",
                json={"status": "Approved"},
            ).status_code,
            404,
        )

        self.create_request(request_type="exchange", reason="wrong_product")
        report = self.client.get("/reports")
        self.assertEqual(report.status_code, 200)
        self.assertEqual(report.json()["total_requests"], 2)
        self.assertEqual(report.json()["total_returns"], 1)
        self.assertEqual(report.json()["total_exchanges"], 1)
        self.assertEqual(report.json()["top_reason"], "defective")

    def test_swagger_lists_all_api_routes(self):
        self.assertEqual(self.client.get("/docs").status_code, 200)
        self.assertEqual(
            self.client.get("/").json(),
            {"message": "Return & Exchange Management API"},
        )
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})
        paths = self.client.get("/openapi.json").json()["paths"]
        self.assertTrue(
            {
                "/",
                "/health",
                "/returns",
                "/returns/{id}",
                "/returns/{id}/status",
                "/returns/{id}/eligibility",
                "/policy",
                "/reports",
            }.issubset(paths)
        )
        self.assertIn("put", paths["/policy"])


if __name__ == "__main__":
    unittest.main()


import unittest
from datetime import date
from unittest.mock import patch

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src import database
from src.models import Base


class TestDatabase(unittest.TestCase):

    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)

        test_session = sessionmaker(
            bind=self.engine,
            expire_on_commit=False
        )

        self.patcher = patch.object(
            database, "SessionLocal", test_session
        )
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()
        self.engine.dispose()

    def create_sample_request(self):
        return database.create_return(
            order_id="ORD001",
            product_code="PRD001",
            request_type="Return",
            reason="Damaged product",
            purchase_date=date(2026, 11, 20)
        )

    def test_create_return(self):
        request = self.create_sample_request()
        self.assertIsNotNone(request.id)
        self.assertEqual(request.status, "Pending")

    def test_get_returns(self):
        self.create_sample_request()
        requests = database.get_returns()
        self.assertEqual(len(requests), 1)

    def test_get_return_by_id(self):
        request = self.create_sample_request()
        result = database.get_return_by_id(request.id)
        self.assertEqual(result.order_id, "ORD001")

    def test_update_return_status(self):
        request = self.create_sample_request()

        database.update_return_status(
            request.id, "Approved"
        )

        result = database.get_return_by_id(request.id)
        self.assertEqual(result.status, "Approved")

    def test_get_policy(self):
        database.update_policy(30)
        policy = database.get_policy()
        self.assertEqual(policy.return_window_days, 30)

    def test_update_policy(self):
        database.update_policy(14)
        database.update_policy(30)

        policy = database.get_policy()
        self.assertEqual(policy.return_window_days, 30)

    def test_missing_request(self):
        self.assertIsNone(
            database.get_return_by_id(999)
        )
        self.assertIsNone(
            database.update_return_status(999, "Approved")
        )

    def test_missing_policy(self):
        self.assertIsNone(database.get_policy())


if __name__ == "__main__":
    unittest.main()

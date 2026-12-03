import unittest
from datetime import date
from unittest.mock import patch

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src import database, policies
from src.models import Base


class TestEligibility(unittest.TestCase):

    def test_purchase_is_eligible_within_window(self):
        eligible = policies.calculate_return_eligibility(
            date(2026, 11, 20),
            30,
            date(2026, 12, 2),
        )
        self.assertTrue(eligible)

    def test_purchase_is_eligible_on_last_day(self):
        eligible = policies.calculate_return_eligibility(
            date(2026, 11, 2),
            30,
            date(2026, 12, 2),
        )
        self.assertTrue(eligible)

    def test_purchase_is_ineligible_outside_window(self):
        eligible = policies.calculate_return_eligibility(
            date(2026, 10, 1),
            30,
            date(2026, 12, 2),
        )
        self.assertFalse(eligible)

    def test_future_purchase_is_ineligible(self):
        eligible = policies.calculate_return_eligibility(
            date(2026, 12, 3),
            30,
            date(2026, 12, 2),
        )
        self.assertFalse(eligible)

    def test_invalid_window_is_ineligible(self):
        self.assertFalse(
            policies.calculate_return_eligibility(
                date(2026, 12, 1),
                -1,
                date(2026, 12, 2),
            )
        )


class TestStatusTransitions(unittest.TestCase):

    def test_all_allowed_transitions(self):
        allowed = {
            ("Pending", "Approved"),
            ("Pending", "Rejected"),
            ("Approved", "Collected"),
            ("Collected", "Received"),
            ("Received", "Resolved"),
        }

        for current, next_status in allowed:
            with self.subTest(current=current, next_status=next_status):
                self.assertTrue(
                    policies.is_status_transition_allowed(current, next_status)
                )

    def test_status_names_are_case_insensitive(self):
        self.assertTrue(
            policies.is_status_transition_allowed("pending", "approved")
        )

    def test_invalid_status_transition_is_rejected(self):
        invalid = {
            ("Pending", "Collected"),
            ("Approved", "Resolved"),
            ("Collected", "Approved"),
            ("Received", "Pending"),
            ("Resolved", "Approved"),
        }

        for current, next_status in invalid:
            with self.subTest(current=current, next_status=next_status):
                self.assertFalse(
                    policies.is_status_transition_allowed(current, next_status)
                )


class TestDatabaseValidation(unittest.TestCase):

    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)

        test_session = sessionmaker(
            bind=self.engine,
            expire_on_commit=False,
        )
        self.patcher = patch.object(database, "SessionLocal", test_session)
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()
        self.engine.dispose()

    def create_request(self, purchase_date=None):
        return database.create_return(
            order_id="ORD001",
            product_code="PRD001",
            request_type="return",
            reason="changed_mind",
            purchase_date=purchase_date or date(2026, 11, 20),
        )

    def test_stored_request_is_eligible(self):
        database.update_policy(30)
        request = self.create_request()

        eligible = policies.check_request_eligibility(
            request.id,
            date(2026, 12, 2),
        )

        self.assertTrue(eligible)

    def test_stored_request_outside_window_is_ineligible(self):
        database.update_policy(30)
        request = self.create_request(date(2026, 10, 1))

        eligible = policies.check_request_eligibility(
            request.id,
            date(2026, 12, 2),
        )

        self.assertFalse(eligible)

    def test_missing_request_is_handled(self):
        database.update_policy(30)
        self.assertIsNone(policies.check_request_eligibility(999))
        self.assertIsNone(
            policies.update_status_if_allowed(999, "Approved")
        )

    def test_missing_policy_is_handled(self):
        request = self.create_request()

        self.assertIsNone(policies.check_request_eligibility(request.id))
        self.assertIsNone(
            policies.update_status_if_allowed(request.id, "Approved")
        )

    def test_valid_status_change_is_applied(self):
        database.update_policy(30)
        request = self.create_request()

        updated = policies.update_status_if_allowed(
            request.id,
            "Approved",
            date(2026, 12, 2),
        )

        self.assertIsNotNone(updated)
        self.assertEqual(updated.status, "Approved")

    def test_invalid_status_change_does_not_apply(self):
        database.update_policy(30)
        request = self.create_request()

        updated = policies.update_status_if_allowed(
            request.id,
            "Resolved",
            date(2026, 12, 2),
        )

        self.assertIsNone(updated)
        self.assertEqual(
            database.get_return_by_id(request.id).status,
            "Pending",
        )

    def test_outside_window_status_change_does_not_apply(self):
        database.update_policy(30)
        request = self.create_request(date(2026, 10, 1))

        updated = policies.update_status_if_allowed(
            request.id,
            "Approved",
            date(2026, 12, 2),
        )

        self.assertIsNone(updated)
        self.assertEqual(
            database.get_return_by_id(request.id).status,
            "Pending",
        )

    def test_status_progression_can_continue_after_return_window(self):
        database.update_policy(30)
        request = self.create_request(date(2026, 11, 2))

        approved = policies.update_status_if_allowed(
            request.id,
            "Approved",
            date(2026, 12, 2),
        )
        self.assertEqual(approved.status, "Approved")

        collected = policies.update_status_if_allowed(
            request.id,
            "Collected",
            date(2026, 12, 3),
        )
        self.assertEqual(collected.status, "Collected")

    def test_expired_request_can_be_rejected(self):
        database.update_policy(30)
        request = self.create_request(date(2026, 10, 1))

        rejected = policies.update_status_if_allowed(
            request.id,
            "Rejected",
            date(2026, 12, 2),
        )
        self.assertEqual(rejected.status, "Rejected")


if __name__ == "__main__":
    unittest.main()

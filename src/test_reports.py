import unittest
from types import SimpleNamespace
from unittest.mock import patch

from src.reports import generate_report


class TestReports(unittest.TestCase):
    def setUp(self):
        self.sample_requests = [
            SimpleNamespace(request_type="Return", status="Approved", reason="Defective"),
            SimpleNamespace(request_type="return", status="Approved", reason="defective"),
            SimpleNamespace(request_type="Exchange", status="Rejected", reason="Wrong product"),
            SimpleNamespace(request_type="Return", status="Resolved", reason="Defective"),
            SimpleNamespace(request_type="exchange", status="Approved", reason="Wrong product"),
            SimpleNamespace(request_type="Return", status="Rejected", reason="Changed mind"),
            SimpleNamespace(request_type="Return", status="Approved", reason="Defective"),
            SimpleNamespace(request_type="Exchange", status="Resolved", reason="Wrong product"),
            SimpleNamespace(request_type="Return", status="Approved", reason="Changed mind"),
            SimpleNamespace(request_type="Exchange", status="Resolved", reason="Wrong product"),
        ]

    @patch("src.reports.get_returns")
    def test_generate_report_counts_all_statistics(self, mock_get_returns):
        mock_get_returns.return_value = self.sample_requests
        result = generate_report()

        self.assertEqual(result, {
            "total_requests": 10,
            "total_returns": 6,
            "total_exchanges": 4,
            "approved": 5,
            "rejected": 2,
            "resolved": 3,
            "top_reason": "defective",
        })
        mock_get_returns.assert_called_once_with()

    @patch("src.reports.get_returns")
    def test_empty_database(self, mock_get_returns):
        mock_get_returns.return_value = []
        result = generate_report()

        self.assertEqual(result, {
            "total_requests": 0,
            "total_returns": 0,
            "total_exchanges": 0,
            "approved": 0,
            "rejected": 0,
            "resolved": 0,
            "top_reason": None,
        })

    @patch("src.reports.get_returns")
    def test_no_return_requests(self, mock_get_returns):
        mock_get_returns.return_value = [
            SimpleNamespace(request_type="Exchange", status="Pending", reason="Wrong product"),
            SimpleNamespace(request_type="Exchange", status="Approved", reason="Wrong product"),
        ]
        result = generate_report()

        self.assertEqual(result["total_requests"], 2)
        self.assertEqual(result["total_returns"], 0)
        self.assertEqual(result["total_exchanges"], 2)
        self.assertIsNone(result["top_reason"])


if __name__ == "__main__":
    unittest.main()

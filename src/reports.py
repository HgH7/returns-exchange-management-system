"""Statistics and reporting for existing return/exchange requests."""

from collections import Counter
from src.database import get_returns


def generate_report():
    """Return summary statistics for all existing return/exchange requests."""
    requests = get_returns()

    total_requests = len(requests)
    total_returns = 0
    total_exchanges = 0
    approved = 0
    rejected = 0
    resolved = 0
    return_reasons = Counter()

    for request in requests:
        request_type = request.request_type.strip().lower()
        status = request.status.strip().lower()

        if request_type == "return":
            total_returns += 1
            return_reasons[request.reason.strip().lower()] += 1
        elif request_type == "exchange":
            total_exchanges += 1

        if status == "approved":
            approved += 1
        elif status == "rejected":
            rejected += 1
        elif status == "resolved":
            resolved += 1

    top_reason = return_reasons.most_common(1)
    top_reason = top_reason[0][0] if top_reason else None

    return {
        "total_requests": total_requests,
        "total_returns": total_returns,
        "total_exchanges": total_exchanges,
        "approved": approved,
        "rejected": rejected,
        "resolved": resolved,
        "top_reason": top_reason,
    }

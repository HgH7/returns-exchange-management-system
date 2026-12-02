
from datetime import date, datetime

import database


# These are the only status changes allowed in the system.
ALLOWED_STATUS_TRANSITIONS = {
    "Pending": {"Approved", "Rejected"},
    "Approved": {"Collected"},
    "Collected": {"Received"},
    "Received": {"Resolved"},
}


def _as_date(value):
    # Convert datetime to date if needed.
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    raise TypeError("purchase_date must be a date or datetime")


def _normalize_status(status):
    # Remove extra spaces and make the first letter uppercase.
    if not isinstance(status, str):
        return None

    return status.strip().title()


def calculate_return_eligibility(purchase_date, return_window_days, today=None):
    """Check if a purchase is still within the return period."""

    # Make sure the return period is a valid non-negative number.
    if type(return_window_days) != int or return_window_days < 0:
        return False

    purchased_on = _as_date(purchase_date)
    comparison_date = date.today() if today is None else _as_date(today)

    # Calculate how many days have passed since the purchase.
    elapsed_days = (comparison_date - purchased_on).days

    # The purchase must not be in the future or past the return deadline.
    return 0 <= elapsed_days <= return_window_days


def is_return_eligible(purchase_date, return_window_days, today=None):
    """Another name for calculate_return_eligibility."""
    return calculate_return_eligibility(purchase_date, return_window_days, today)


def check_request_eligibility(request_id, today=None):
    """Check whether a stored return request is eligible."""

    # Find the return request in the database.
    request = database.get_return_by_id(request_id)
    if request is None:
        return None

    # Get the return policy.
    policy = database.get_policy()
    if policy is None:
        return None

    # Check the purchase date using the policy's return period.
    return calculate_return_eligibility(
        request.purchase_date,
        policy.return_window_days,
        today,
    )


def is_status_transition_allowed(current_status, next_status):
    """Check whether a status change is allowed."""

    # Make sure both statuses have the correct format.
    current = _normalize_status(current_status)
    next_status = _normalize_status(next_status)

    if current is None or next_status is None:
        return False

    # Check if the new status is allowed for the current status.
    return next_status in ALLOWED_STATUS_TRANSITIONS.get(current, set())


def validate_status_transition(current_status, next_status):
    """Another name for is_status_transition_allowed."""
    return is_status_transition_allowed(current_status, next_status)


def can_change_status(current_status, next_status):
    """Another name for is_status_transition_allowed."""
    return is_status_transition_allowed(current_status, next_status)


def update_status_if_allowed(request_id, next_status, today=None):
    """Change a return request's status if all conditions are met."""

    # Find the request first.
    request = database.get_return_by_id(request_id)
    if request is None:
        return None

    # Get the return policy before checking eligibility.
    policy = database.get_policy()
    if policy is None:
        return None

    # Check whether the purchase is still within the return period.
    eligible = calculate_return_eligibility(
        request.purchase_date,
        policy.return_window_days,
        today,
    )

    if not eligible:
        return None

    # Make sure the requested status change is allowed.
    if not is_status_transition_allowed(request.status, next_status):
        return None

    # Update the status in the database.
    normalized_status = _normalize_status(next_status)
    return database.update_return_status(request_id, normalized_status)


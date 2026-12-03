from datetime import date
from enum import Enum
from typing import Annotated

from fastapi import APIRouter, HTTPException, Path
from pydantic import BaseModel, Field

from src import database, policies, reports

router = APIRouter()


class RequestType(str, Enum):
    RETURN = "return"
    EXCHANGE = "exchange"


class ReturnReason(str, Enum):
    DEFECTIVE = "defective"
    WRONG_PRODUCT = "wrong_product"
    CHANGED_MIND = "changed_mind"


class RequestStatus(str, Enum):
    PENDING = "Pending"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    COLLECTED = "Collected"
    RECEIVED = "Received"
    RESOLVED = "Resolved"


class ReturnRequestCreate(BaseModel):
    order_id: str = Field(min_length=1)
    product_code: str = Field(min_length=1)
    request_type: RequestType
    reason: ReturnReason
    purchase_date: date


class StatusUpdate(BaseModel):
    status: RequestStatus


class ReturnPolicyUpdate(BaseModel):
    return_window_days: int = Field(ge=0)


def _return_response(request):
    return {
        "id": request.id,
        "order_id": request.order_id,
        "product_code": request.product_code,
        "request_type": request.request_type,
        "reason": request.reason,
        "purchase_date": request.purchase_date,
        "status": request.status,
        "created_at": request.created_at,
    }


@router.post("/returns", status_code=201)
def create_return(return_request: ReturnRequestCreate):
    request = database.create_return(
        order_id=return_request.order_id,
        product_code=return_request.product_code,
        request_type=return_request.request_type.value,
        reason=return_request.reason.value,
        purchase_date=return_request.purchase_date,
    )
    return _return_response(request)


@router.get("/returns")
def get_all_returns():
    return [_return_response(request) for request in database.get_returns()]


@router.get("/returns/{id}")
def get_return(id: Annotated[int, Path(ge=1)]):
    request = database.get_return_by_id(id)
    if request is None:
        raise HTTPException(status_code=404, detail="Return request not found")
    return _return_response(request)


@router.patch("/returns/{id}/status")
def update_return_status(
    status_update: StatusUpdate,
    id: Annotated[int, Path(ge=1)],
):
    request = database.get_return_by_id(id)
    if request is None:
        raise HTTPException(status_code=404, detail="Return request not found")

    updated = policies.update_status_if_allowed(id, status_update.status.value)
    if updated is None:
        raise HTTPException(
            status_code=409,
            detail=(
                "Status transition is not allowed, the request is ineligible, "
                "or the return policy is not configured."
            ),
        )
    return _return_response(updated)


@router.get("/returns/{id}/eligibility")
def get_return_eligibility(id: Annotated[int, Path(ge=1)]):
    if database.get_return_by_id(id) is None:
        raise HTTPException(status_code=404, detail="Return request not found")

    eligible = policies.check_request_eligibility(id)
    if eligible is None:
        raise HTTPException(
            status_code=409,
            detail="Return policy is not configured",
        )
    return {"return_id": id, "eligible": eligible}


@router.get("/policy")
def get_return_policy():
    policy = database.get_policy()
    if policy is None:
        raise HTTPException(status_code=404, detail="Return policy not configured")
    return {
        "id": policy.id,
        "return_window_days": policy.return_window_days,
    }


@router.put("/policy")
def update_return_policy(policy_update: ReturnPolicyUpdate):
    policy = database.update_policy(policy_update.return_window_days)
    return {
        "id": policy.id,
        "return_window_days": policy.return_window_days,
    }


@router.get("/reports")
def get_reports():
    return reports.generate_report()

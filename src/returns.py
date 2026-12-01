from enum import Enum

from fastapi import APIRouter
from pydantic import BaseModel, Field
from datetime import date
from database import create_return as db_create_return
from database import get_returns
from database import get_return_by_id
router = APIRouter()


class RequestType(Enum):
    RETURN = "return"
    EXCHANGE = "exchange"


class ReturnReason(Enum):
    DEFECTIVE = "defective"
    WRONG_PRODUCT = "wrong_product"
    CHANGED_MIND = "changed_mind"


class ReturnRequest(BaseModel):
    order_id: str = Field(min_length=1)
    product_code: str = Field(min_length=1)
    request_type: RequestType
    reason: ReturnReason
    purchase_date: date


@router.post("/returns")
def create_return(return_request: ReturnRequest):
    request = db_create_return(
        order_id=return_request.order_id,
        product_code=return_request.product_code,
        request_type=return_request.request_type.value,
        reason=return_request.reason.value,
        purchase_date=return_request.purchase_date
    )

    return {
        "id": request.id,
        "order_id": request.order_id,
        "product_code": request.product_code,
        "request_type": request.request_type,
        "reason": request.reason,
        "purchase_date": request.purchase_date,
        "status": request.status,
        "created_at": request.created_at
    }

@router.get("/returns")
def get_all_returns():
    requests = get_returns()
    return [
        {
            "id": request.id,
            "order_id": request.order_id,
            "product_code": request.product_code,
            "request_type": request.request_type,
            "reason": request.reason,
            "purchase_date": request.purchase_date,
            "status": request.status,
            "created_at": request.created_at
        }
        for request in requests
    ]


@router.get("/returns/{id}")
def get_returns(id:int):
    request = get_return_by_id(id)
    if request is None:
        return {"error": "Return request not found"}
    return {
        "id": request.id,
        "order_id": request.order_id,
        "product_code": request.product_code,
        "request_type": request.request_type,
        "reason": request.reason,
        "purchase_date": request.purchase_date,
        "status": request.status,
        "created_at": request.created_at
    }
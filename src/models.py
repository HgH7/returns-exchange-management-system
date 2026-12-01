
from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Date, DateTime
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class ReturnRequest(Base):
    __tablename__ = "return_requests"

    id = Column(Integer, primary_key=True)
    order_id = Column(String, nullable=False)
    product_code = Column(String, nullable=False)
    request_type = Column(String, nullable=False)
    reason = Column(String, nullable=False)
    purchase_date = Column(Date, nullable=False)
    status = Column(String, nullable=False, default="Pending")
    created_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )


class ReturnPolicy(Base):
    __tablename__ = "return_policy"

    id = Column(Integer, primary_key=True)
    return_window_days = Column(Integer, nullable=False)

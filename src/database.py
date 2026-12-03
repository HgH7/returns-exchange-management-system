
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.models import Base, ReturnRequest, ReturnPolicy


# Database connection
DB_PATH = Path(__file__).resolve().parent / "returns.db"

engine = create_engine(
    f"sqlite:///{DB_PATH}",
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    bind=engine,
    expire_on_commit=False
)


# Create database tables
def init_db():
    Base.metadata.create_all(bind=engine)


# Create a return request
def create_return(
    order_id,
    product_code,
    request_type,
    reason,
    purchase_date,
    status="Pending"
):
    with SessionLocal() as db:
        request = ReturnRequest(
            order_id=order_id,
            product_code=product_code,
            request_type=request_type,
            reason=reason,
            purchase_date=purchase_date,
            status=status
        )

        db.add(request)
        db.commit()
        db.refresh(request)

        return request


# Retrieve all return requests
def get_returns():
    with SessionLocal() as db:
        return db.query(ReturnRequest).all()


# Retrieve a request by ID
def get_return_by_id(id):
    with SessionLocal() as db:
        return db.get(ReturnRequest, id)


# Update request status
def update_return_status(id, status):
    with SessionLocal() as db:
        request = db.get(ReturnRequest, id)

        if request is None:
            return None

        request.status = status
        db.commit()
        db.refresh(request)

        return request


# Retrieve return policy
def get_policy():
    with SessionLocal() as db:
        return db.get(ReturnPolicy, 1)


# Create or update return policy
def update_policy(return_window_days):
    with SessionLocal() as db:
        policy = db.get(ReturnPolicy, 1)

        if policy is None:
            policy = ReturnPolicy(
                id=1,
                return_window_days=return_window_days
            )
            db.add(policy)
        else:
            policy.return_window_days = return_window_days

        db.commit()
        db.refresh(policy)

        return policy

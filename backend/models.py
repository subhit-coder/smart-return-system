
from sqlalchemy import Column, Integer, String, Text, Float, DateTime
from .database import Base
from datetime import datetime, timezone


# =================================
# CURRENT SERVER TIME
# =================================

def current_time():
    return datetime.now(timezone.utc).replace(tzinfo=None)


# =================================
# PURCHASE MODEL
# =================================

class Purchase(Base):

    __tablename__ = "purchases"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    order_id = Column(
        String(100),
        unique=True,
        nullable=False
    )

    product_name = Column(
        String(100)
    )

    price = Column(
        Float,
        nullable=False
    )

    purchase_time = Column(
        DateTime,
        default=current_time
    )

    # Original purchased product image
    product_image = Column(
        String(255),
        nullable=True
    )


# =================================
# RETURN / EXCHANGE MODEL
# =================================

class ReturnRequest(Base):

    __tablename__ = "return_requests"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    product_name = Column(
        String(100)
    )

    order_id = Column(
        String(100)
    )

    reason = Column(
        String(200)
    )

    description = Column(
        Text
    )

    # Customer uploaded return product image
    image_path = Column(
        String(255)
    )

    status = Column(
        String(50),
        default="Pending"
    )

    request_type = Column(
        String(50)
    )

    deduction_percent = Column(
        Float
    )

    deduction_amount = Column(
        Float
    )

    refund_amount = Column(
        Float
    )

    request_time = Column(
        DateTime,
        default=current_time
    )


# =================================
# USER AUTHENTICATION MODEL
# =================================

class User(Base):

    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(
        String(100),
        nullable=False
    )

    email = Column(
        String(150),
        unique=True,
        nullable=False,
        index=True
    )

    password_hash = Column(
        String(255),
        nullable=False
    )

    role = Column(
        String(20),
        nullable=False,
        default="customer"
    )

    created_at = Column(
        DateTime,
        default=current_time
    )


from datetime import datetime, timedelta, timezone
import os
import jwt

from pwdlib import PasswordHash
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)
from jwt.exceptions import InvalidTokenError
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from .database import get_db
from .models import User


# =================================
# AUTHENTICATION ROUTER
# =================================

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

password_hash = PasswordHash.recommended()

SECRET_KEY = os.getenv("JWT_SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError(
        "JWT_SECRET_KEY environment variable is missing"
    )

ALGORITHM = "HS256"

security = HTTPBearer()


# =================================
# REQUEST SCHEMAS
# =================================

class SignupSchema(BaseModel):
    name: str
    email: EmailStr
    password: str


class LoginSchema(BaseModel):
    email: EmailStr
    password: str


# =================================
# CREATE ACCESS TOKEN
# =================================

def create_access_token(user):

    payload = {
        "sub": str(user.id),
        "role": user.role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=24)
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


# =================================
# VERIFY JWT TOKEN
# =================================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):

    token = credentials.credentials

    try:

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = int(payload.get("sub"))

    except (InvalidTokenError, TypeError, ValueError):

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )

    return user


# =================================
# ADMIN ROLE VERIFICATION
# =================================

def require_admin(
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "admin":

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    return current_user


# =================================
# CUSTOMER ROLE VERIFICATION
# =================================

def require_customer(
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "customer":

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Customer access required"
        )

    return current_user


# =================================
# CUSTOMER SIGNUP
# =================================

@router.post("/signup")
def signup(
    data: SignupSchema,
    db: Session = Depends(get_db)
):

    name = data.name.strip()
    email = str(data.email).strip().lower()

    if not name:

        raise HTTPException(
            status_code=400,
            detail="Name is required"
        )

    if len(data.password) < 8:

        raise HTTPException(
            status_code=400,
            detail="Password must contain at least 8 characters"
        )

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:

        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    user = User(
        name=name,
        email=email,
        password_hash=password_hash.hash(data.password),
        role="customer"
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "message": "Customer registered successfully",
        "user_id": user.id,
        "name": user.name,
        "role": user.role
    }


# =================================
# LOGIN
# =================================

@router.post("/login")
def login(
    data: LoginSchema,
    db: Session = Depends(get_db)
):

    email = str(data.email).strip().lower()

    user = db.query(User).filter(
        User.email == email
    ).first()

    if not user or not password_hash.verify(
        data.password,
        user.password_hash
    ):

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    token = create_access_token(user)

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
    }


# =================================
# GET LOGGED-IN USER PROFILE
# =================================

@router.get("/me")
def get_my_profile(
    current_user: User = Depends(get_current_user)
):

    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "role": current_user.role
    }


# =================================
# ADMIN PROFILE TEST
# =================================

@router.get("/admin-check")
def admin_check(
    current_user: User = Depends(require_admin)
):

    return {
        "message": "Admin access verified successfully",
        "name": current_user.name,
        "role": current_user.role
    }


# =================================
# CUSTOMER PROFILE TEST
# =================================

@router.get("/customer-check")
def customer_check(
    current_user: User = Depends(require_customer)
):

    return {
        "message": "Customer access verified successfully",
        "name": current_user.name,
        "role": current_user.role
    }

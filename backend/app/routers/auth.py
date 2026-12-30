from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from pydantic import BaseModel, EmailStr, Field

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse
from app.core.security import hash_password, verify_password
from app.core.jwt import create_access_token
from app.core.dependencies import get_current_user, require_role

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# USER LOGIN SCHEMA
class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


# TOKEN RESPONSE SCHEMA
class TokenResponse(BaseModel):
    access_token: str
    token_type: str


# USER REGISTRATION
@router.post("/register", response_model=UserResponse, status_code=201)
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    # Check whether email already exists
    existing_user = db.query(User).filter(
        User.email == user_data.email.lower()
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email address is already registered"
        )

    # Hash the password
    hashed_password = hash_password(user_data.password)

    # Create new customer
    new_user = User(
        full_name=user_data.full_name,
        email=user_data.email.lower(),
        phone_number=user_data.phone_number,
        hashed_password=hashed_password,
        role="customer"
    )

    db.add(new_user)

    try:
        db.commit()
        db.refresh(new_user)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email address is already registered"
        )

    return new_user


# USER LOGIN
@router.post("/login", response_model=TokenResponse)
def login_user(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == user_data.email.lower()
    ).first()

    if not user or not verify_password(
        user_data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Account is inactive"
        )

    access_token = create_access_token(
        data={"sub": str(user.id), "role": user.role}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# GET CURRENT LOGGED-IN USER
@router.get("/me", response_model=UserResponse)
def get_logged_in_user(
    current_user: User = Depends(get_current_user)
):
    return current_user


# PROTECTED ADMIN API
@router.get("/admin-dashboard")
def admin_dashboard(
    current_user: User = Depends(require_role(["admin"]))
):
    return {
        "message": "Welcome Resort Admin!",
        "user": current_user.full_name,
        "role": current_user.role
    }
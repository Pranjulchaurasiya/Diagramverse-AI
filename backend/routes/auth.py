from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from database import get_db
from models import User, Credit
from auth import hash_password, verify_password, create_access_token, get_current_user
import os

router = APIRouter(prefix="/api/auth", tags=["auth"])

class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    phone: str
    password: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

@router.post("/register")
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    # Check if user exists
    existing = db.query(User).filter(User.email == req.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    user = User(
        name=req.name,
        email=req.email,
        phone=req.phone,
        password=hash_password(req.password)
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Create credits (5 free)
    credit = Credit(user_id=user.id, credits=5)
    db.add(credit)
    db.commit()
    
    # Generate token
    token = create_access_token({"user_id": user.id, "email": user.email})
    
    return {
        "token": token,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "credits": 5
        }
    }

@router.post("/login")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    
    if not user or not verify_password(req.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if user.is_frozen:
        raise HTTPException(status_code=403, detail="Account is frozen")
    
    # Get credits
    credit = db.query(Credit).filter(Credit.user_id == user.id).first()
    
    token = create_access_token({"user_id": user.id, "email": user.email})
    
    return {
        "token": token,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "credits": credit.credits if credit else 0
        }
    }

@router.get("/me")
def get_me(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    credit = db.query(Credit).filter(Credit.user_id == user.id).first()
    
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "credits": credit.credits if credit else 0,
        "is_frozen": user.is_frozen
    }
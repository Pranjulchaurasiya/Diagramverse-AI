from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
from models import User, Credit, PromoCode, Payment, Diagram, AboutOwner
from auth import verify_password
from datetime import datetime
import os

router = APIRouter(prefix="/api/admin", tags=["admin"])

class AdminLoginRequest(BaseModel):
    email: str
    password: str

def verify_admin_credentials(email: str, password: str):
    admin_email = os.getenv("ADMIN_EMAIL")
    admin_password = os.getenv("ADMIN_PASSWORD")
    
    if email != admin_email or password != admin_password:
        raise HTTPException(status_code=401, detail="Invalid admin credentials")

@router.post("/login")
def admin_login(req: AdminLoginRequest):
    verify_admin_credentials(req.email, req.password)
    return {"message": "Admin authenticated", "role": "admin"}

@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    total_users = db.query(User).count()
    total_diagrams = db.query(Diagram).count()
    total_revenue = db.query(Payment).filter(Payment.status == "completed").count()
    
    return {
        "total_users": total_users,
        "total_diagrams": total_diagrams,
        "total_payments": total_revenue
    }

@router.get("/users")
def get_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    result = []
    
    for user in users:
        credit = db.query(Credit).filter(Credit.user_id == user.id).first()
        result.append({
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "credits": credit.credits if credit else 0,
            "is_frozen": user.is_frozen,
            "created_at": user.created_at.isoformat()
        })
    
    return result

@router.post("/users/{user_id}/freeze")
def freeze_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.is_frozen = True
    db.commit()
    return {"message": "User frozen"}

@router.post("/users/{user_id}/unfreeze")
def unfreeze_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.is_frozen = False
    db.commit()
    return {"message": "User unfrozen"}

class CreatePromoRequest(BaseModel):
    code: str
    credits: int
    expiry: str = None
    max_uses: int = None

@router.post("/promo")
def create_promo(req: CreatePromoRequest, db: Session = Depends(get_db)):
    existing = db.query(PromoCode).filter(PromoCode.code == req.code.upper()).first()
    if existing:
        raise HTTPException(status_code=400, detail="Promo code already exists")
    
    expiry = datetime.fromisoformat(req.expiry) if req.expiry else None
    
    promo = PromoCode(
        code=req.code.upper(),
        credits=req.credits,
        expiry=expiry,
        max_uses=req.max_uses
    )
    db.add(promo)
    db.commit()
    
    return {"message": "Promo code created"}

@router.get("/promo")
def get_promos(db: Session = Depends(get_db)):
    promos = db.query(PromoCode).all()
    return [{
        "id": p.id,
        "code": p.code,
        "credits": p.credits,
        "expiry": p.expiry.isoformat() if p.expiry else None,
        "max_uses": p.max_uses,
        "used_by_count": p.used_by_count
    } for p in promos]

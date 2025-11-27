from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
from models import User, Credit, PromoCode, UserPromo
from auth import get_current_user
from datetime import datetime

router = APIRouter(prefix="/api/promo", tags=["promo"])

class RedeemRequest(BaseModel):
    code: str

@router.post("/redeem")
def redeem_promo(req: RedeemRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Find promo code
    promo = db.query(PromoCode).filter(PromoCode.code == req.code.upper()).first()
    
    if not promo:
        raise HTTPException(status_code=404, detail="Invalid promo code")
    
    # Check expiry
    if promo.expiry and promo.expiry < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Promo code expired")
    
    # Check max uses
    if promo.max_uses and promo.used_by_count >= promo.max_uses:
        raise HTTPException(status_code=400, detail="Promo code limit reached")
    
    # Check if user already used
    existing = db.query(UserPromo).filter(UserPromo.user_id == user.id, UserPromo.code == req.code.upper()).first()
    if existing:
        raise HTTPException(status_code=400, detail="You already used this promo code")
    
    # Add credits
    credit = db.query(Credit).filter(Credit.user_id == user.id).first()
    credit.credits += promo.credits
    
    # Track usage
    promo.used_by_count += 1
    user_promo = UserPromo(user_id=user.id, code=req.code.upper())
    db.add(user_promo)
    db.commit()
    
    return {
        "message": f"Successfully redeemed {promo.credits} credits",
        "credits_added": promo.credits,
        "total_credits": credit.credits
    }

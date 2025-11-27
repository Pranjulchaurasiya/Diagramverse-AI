from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
from models import User, Credit, Payment
from auth import get_current_user
import os

router = APIRouter(prefix="/api/payments", tags=["payments"])

CREDIT_PACKS = {
    "pack_20": {"credits": 20, "price": 199},
    "pack_75": {"credits": 75, "price": 599},
    "pack_200": {"credits": 200, "price": 1299},
    "unlimited": {"credits": 999999, "price": 2999}
}

class CreateOrderRequest(BaseModel):
    pack_id: str

class VerifyPaymentRequest(BaseModel):
    payment_id: str
    pack_id: str
    method: str

@router.get("/packs")
def get_packs():
    return CREDIT_PACKS

@router.post("/create-order")
def create_order(req: CreateOrderRequest, user: User = Depends(get_current_user)):
    if req.pack_id not in CREDIT_PACKS:
        raise HTTPException(status_code=400, detail="Invalid pack")
    
    pack = CREDIT_PACKS[req.pack_id]
    
    # Return order details (frontend handles payment gateway)
    return {
        "pack_id": req.pack_id,
        "credits": pack["credits"],
        "amount": pack["price"],
        "razorpay_key": os.getenv("RAZORPAY_KEY_ID"),
        "stripe_key": os.getenv("STRIPE_PUBLISHABLE_KEY")
    }

@router.post("/verify")
def verify_payment(req: VerifyPaymentRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if req.pack_id not in CREDIT_PACKS:
        raise HTTPException(status_code=400, detail="Invalid pack")
    
    pack = CREDIT_PACKS[req.pack_id]
    
    # Add credits
    credit = db.query(Credit).filter(Credit.user_id == user.id).first()
    credit.credits += pack["credits"]
    
    # Record payment
    payment = Payment(
        user_id=user.id,
        credits_added=pack["credits"],
        amount=pack["price"],
        method=req.method,
        status="completed",
        transaction_id=req.payment_id
    )
    db.add(payment)
    db.commit()
    
    return {
        "message": "Payment successful",
        "credits_added": pack["credits"],
        "total_credits": credit.credits
    }

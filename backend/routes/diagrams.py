from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
from models import User, Credit, Diagram
from auth import get_current_user
from bedrock import generate_diagram_json, json_to_mermaid
import json

router = APIRouter(prefix="/api/diagrams", tags=["diagrams"])

class GenerateRequest(BaseModel):
    prompt: str
    orientation: str = "TB"

@router.post("/generate")
def generate_diagram(req: GenerateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Check credits
    credit = db.query(Credit).filter(Credit.user_id == user.id).first()
    if not credit or credit.credits < 1:
        raise HTTPException(status_code=402, detail="Insufficient credits")
    
    # Generate diagram
    try:
        diagram_json = generate_diagram_json(req.prompt)
        mermaid_code = json_to_mermaid(diagram_json, req.orientation)
        
        # Deduct credit
        credit.credits -= 1
        db.commit()
        
        # Save diagram
        diagram = Diagram(
            user_id=user.id,
            prompt=req.prompt,
            json_data=json.dumps(diagram_json),
            mermaid_code=mermaid_code
        )
        db.add(diagram)
        db.commit()
        
        return {
            "diagram_json": diagram_json,
            "mermaid_code": mermaid_code,
            "credits_remaining": credit.credits
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history")
def get_history(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    diagrams = db.query(Diagram).filter(Diagram.user_id == user.id).order_by(Diagram.timestamp.desc()).limit(50).all()
    
    return [{
        "id": d.id,
        "prompt": d.prompt,
        "timestamp": d.timestamp.isoformat()
    } for d in diagrams]

@router.get("/{diagram_id}")
def get_diagram(diagram_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    diagram = db.query(Diagram).filter(Diagram.id == diagram_id, Diagram.user_id == user.id).first()
    
    if not diagram:
        raise HTTPException(status_code=404, detail="Diagram not found")
    
    return {
        "id": diagram.id,
        "prompt": diagram.prompt,
        "diagram_json": json.loads(diagram.json_data),
        "mermaid_code": diagram.mermaid_code,
        "timestamp": diagram.timestamp.isoformat()
    }

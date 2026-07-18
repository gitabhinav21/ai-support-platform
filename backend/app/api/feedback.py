from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.database import SessionLocal
from app.models.models import Message
import uuid

router = APIRouter(prefix="/feedback", tags=["Feedback"])


class FeedbackCreate(BaseModel):
    message_id: str
    rating: int  # 1-5
    comment: str = ""


feedback_store = []  # Simple in-memory store for now


@router.post("/")
async def submit_feedback(feedback: FeedbackCreate):
    """Submit feedback for a message"""
    if feedback.rating < 1 or feedback.rating > 5:
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")
    
    feedback_store.append({
        "id": str(uuid.uuid4()),
        "message_id": feedback.message_id,
        "rating": feedback.rating,
        "comment": feedback.comment
    })
    
    return {
        "success": True,
        "message": "Thank you for your feedback!"
    }


@router.get("/stats")
async def get_feedback_stats():
    """Get feedback statistics"""
    if not feedback_store:
        return {
            "total_feedback": 0,
            "average_rating": 0,
            "ratings": {}
        }
    
    total = len(feedback_store)
    avg = sum(f["rating"] for f in feedback_store) / total
    ratings = {}
    for i in range(1, 6):
        ratings[str(i)] = len([f for f in feedback_store if f["rating"] == i])
    
    return {
        "total_feedback": total,
        "average_rating": round(avg, 2),
        "ratings": ratings
    }
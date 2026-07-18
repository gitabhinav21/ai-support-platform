from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.models import Ticket
from app.schemas.schemas import TicketCreate, TicketResponse
import uuid

router = APIRouter(prefix="/tickets", tags=["Tickets"])


@router.get("/")
async def get_tickets(db: Session = Depends(get_db)):
    """Get all tickets"""
    tickets = db.query(Ticket).order_by(Ticket.created_at.desc()).all()
    return [
        {
            "id": str(t.id),
            "ticket_number": str(t.ticket_number),
            "title": str(t.title),
            "description": str(t.description),
            "status": str(t.status.value),
            "priority": str(t.priority.value),
            "created_at": str(t.created_at),
            "resolution": str(t.resolution) if bool(t.resolution) else None
        }
        for t in tickets
    ]


@router.get("/{ticket_id}")
async def get_ticket(ticket_id: str, db: Session = Depends(get_db)):
    """Get a specific ticket by ID"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return {
        "id": str(ticket.id),
        "ticket_number": str(ticket.ticket_number),
        "title": str(ticket.title),
        "description": str(ticket.description),
        "status": str(ticket.status.value),
        "priority": str(ticket.priority.value),
        "created_at": str(ticket.created_at),
        "resolution": str(ticket.resolution) if bool(ticket.resolution) else None
    }
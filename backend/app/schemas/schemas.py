from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from app.models.models import UserRole, TicketStatus, TicketPriority, OrderStatus


# ─── User Schemas ─────────────────────────────────────

class UserCreate(BaseModel):
    """What we receive when user registers"""
    email: EmailStr
    full_name: str
    password: str
    phone: Optional[str] = None


class UserLogin(BaseModel):
    """What we receive when user logs in"""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """What we send back about a user — never include password!"""
    id: str
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    phone: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True  # allows converting SQLAlchemy model to Pydantic


# ─── Token Schemas ────────────────────────────────────

class Token(BaseModel):
    """What we send back after successful login"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class TokenData(BaseModel):
    """Data stored inside the JWT token"""
    user_id: Optional[str] = None
    email: Optional[str] = None


# ─── Ticket Schemas ───────────────────────────────────

class TicketCreate(BaseModel):
    """What we receive when creating a ticket"""
    title: str
    description: str
    priority: TicketPriority = TicketPriority.medium


class TicketResponse(BaseModel):
    """What we send back about a ticket"""
    id: str
    ticket_number: str
    title: str
    description: str
    status: TicketStatus
    priority: TicketPriority
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ─── Chat Schemas ─────────────────────────────────────

class MessageCreate(BaseModel):
    """What we receive when user sends a message"""
    content: str
    conversation_id: Optional[str] = None


class MessageResponse(BaseModel):
    """What we send back for a message"""
    id: str
    role: str
    content: str
    agent_type: Optional[str] = None
    sentiment: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationResponse(BaseModel):
    """What we send back for a conversation"""
    id: str
    title: Optional[str] = None
    is_active: bool
    created_at: datetime
    messages: list[MessageResponse] = []

    class Config:
        from_attributes = True
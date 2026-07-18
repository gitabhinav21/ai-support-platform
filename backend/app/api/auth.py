from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token, verify_token
from app.models.models import User, UserRole
from app.schemas.schemas import UserCreate, UserLogin, UserResponse, Token
from datetime import timedelta
from app.core.config import settings
import uuid
import re

router = APIRouter(prefix="/auth", tags=["Authentication"])
security = HTTPBearer()


# ─── Email Validation ─────────────────────────────────

def is_valid_email(email: str) -> bool:
    """
    Validates email format properly
    Rejects fake emails like test@test.com, abc@xyz.com
    Accepts only real domain formats
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return False
    
    # Block obvious fake/test domains
    blocked_domains = [
        'test.com', 'fake.com', 'example.com', 
        'abc.com', 'xyz.com', 'temp.com',
        'mailinator.com', 'guerrillamail.com'
    ]
    domain = email.split('@')[1].lower()
    if domain in blocked_domains:
        return False
    
    return True


# ─── Helper Functions ─────────────────────────────────

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()


def create_user(db: Session, user_data: UserCreate, role: UserRole = UserRole.customer):
    db_user = User(
        id=str(uuid.uuid4()),
        email=user_data.email,
        full_name=user_data.full_name,
        hashed_password=hash_password(user_data.password),
        phone=user_data.phone,
        role=role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Extracts and validates current user from JWT token"""
    token = credentials.credentials
    token_data = verify_token(token)
    
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    user = db.query(User).filter(User.id == token_data.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    return user


def require_admin(current_user: User = Depends(get_current_user)):
    """Only allows admin users"""
    if str(current_user.role.value) != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied — admin only"
        )
    return current_user


# ─── Endpoints ────────────────────────────────────────

@router.post("/register", response_model=UserResponse, status_code=201)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new customer account"""
    
    # Validate email format
    if not is_valid_email(user_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please use a valid email address"
        )
    
    # Check if email already registered
    if get_user_by_email(db, user_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Validate password strength
    if len(user_data.password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters"
        )
    
    return create_user(db, user_data, role=UserRole.customer)


@router.post("/register/admin", response_model=UserResponse, status_code=201)
async def register_admin(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    admin_key: str = ""
):
    """
    Register a new admin account
    Requires secret admin key for security
    """
    # Admin registration requires secret key
    if admin_key != settings.secret_key:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid admin registration key"
        )
    
    if not is_valid_email(user_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please use a valid email address"
        )
    
    if get_user_by_email(db, user_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    return create_user(db, user_data, role=UserRole.admin)


@router.post("/login", response_model=Token)
async def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """Login with email and password"""
    
    # Validate email format
    if not is_valid_email(user_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please use a valid email address"
        )
    
    user = get_user_by_email(db, user_data.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    if not verify_password(user_data.password, str(user.hashed_password)):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    if not bool(user.is_active):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account is disabled"
        )
    
    access_token = create_access_token(
        data={"sub": user.id, "email": user.email, "role": str(user.role.value)},
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes)
    )
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """Get current logged in user info"""
    return current_user


@router.get("/admin/users")
async def get_all_users(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """Get all users — admin only"""
    users = db.query(User).all()
    return [
        {
            "id": str(u.id),
            "email": str(u.email),
            "full_name": str(u.full_name),
            "role": str(u.role.value),
            "is_active": bool(u.is_active),
            "created_at": str(u.created_at)
        }
        for u in users
    ]
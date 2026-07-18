from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings
from app.schemas.schemas import TokenData

# Password hashing context — uses bcrypt algorithm
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ─── Password Functions ───────────────────────────────

def hash_password(password: str) -> str:
    """
    Converts plain password to hashed version
    Example: "mypassword123" → "$2b$12$random_hash_here"
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Checks if plain password matches the stored hash
    Returns True if match, False if not
    """
    return pwd_context.verify(plain_password, hashed_password)


# ─── JWT Token Functions ──────────────────────────────

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Creates a JWT token containing user data
    Token expires after 30 minutes by default
    """
    to_encode = data.copy()

    # Set expiry time
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.access_token_expire_minutes
        )

    to_encode.update({"exp": expire})

    # Create the token
    encoded_jwt = jwt.encode(
        to_encode,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm
    )

    return encoded_jwt


def verify_token(token: str) -> Optional[TokenData]:
    """
    Verifies a JWT token and returns the data inside it
    Returns None if token is invalid or expired
    """
    try:
        # Decode the token
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm]
        )

        # Extract user info from token
        user_id: Optional[str] = payload.get("sub")
        email: Optional[str] = payload.get("email")

        if user_id is None:
            return None

        return TokenData(user_id=user_id, email=email)

    except JWTError:
        return None
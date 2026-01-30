"""
Authentication endpoints
"""
from fastapi import APIRouter, HTTPException, status
from typing import Dict

from app.schemas.user import UserCreate, UserLogin, TokenResponse, UserResponse
from app.core.security import get_password_hash, verify_password, create_access_token

router = APIRouter()

# In-memory user storage for demo (replace with database in production)
USERS_DB: Dict[str, dict] = {}


@router.post("/register", response_model=TokenResponse)
async def register(user_data: UserCreate):
    """Register a new user"""
    # Check if user already exists
    if user_data.email in USERS_DB:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create user
    import uuid
    user_id = str(uuid.uuid4())
    hashed_password = get_password_hash(user_data.password)
    
    user = {
        "id": user_id,
        "email": user_data.email,
        "hashed_password": hashed_password,
        "full_name": user_data.full_name,
        "phone_number": user_data.phone_number,
        "is_active": True,
        "created_at": "2024-01-01T00:00:00"
    }
    
    USERS_DB[user_data.email] = user
    
    # Generate token
    access_token = create_access_token(data={"sub": user_id})
    
    # Create response
    user_response = UserResponse(
        id=user["id"],
        email=user["email"],
        full_name=user["full_name"],
        phone_number=user["phone_number"],
        is_active=user["is_active"],
        created_at=user["created_at"]
    )
    
    return TokenResponse(
        access_token=access_token,
        user=user_response
    )


@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    """Login user and return JWT token"""
    # Find user
    user = USERS_DB.get(credentials.email)
    
    if not user or not verify_password(credentials.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Generate token
    access_token = create_access_token(data={"sub": user["id"]})
    
    # Create response
    user_response = UserResponse(
        id=user["id"],
        email=user["email"],
        full_name=user["full_name"],
        phone_number=user["phone_number"],
        is_active=user["is_active"],
        created_at=user["created_at"]
    )
    
    return TokenResponse(
        access_token=access_token,
        user=user_response
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user(user_id: str):
    """Get current user info (requires authentication)"""
    # In production, use the get_current_user_id dependency
    # For demo, we'll accept user_id as parameter
    
    for user in USERS_DB.values():
        if user["id"] == user_id:
            return UserResponse(
                id=user["id"],
                email=user["email"],
                full_name=user["full_name"],
                phone_number=user["phone_number"],
                is_active=user["is_active"],
                created_at=user["created_at"]
            )
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="User not found"
    )

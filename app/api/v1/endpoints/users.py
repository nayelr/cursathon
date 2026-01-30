"""
User profile and preferences endpoints
"""
from fastapi import APIRouter, HTTPException, status
from typing import Dict

from app.schemas.user import UserUpdate, UserResponse, UserPreferenceCreate, UserPreferenceResponse

router = APIRouter()

# In-memory storage for demo
USER_PREFERENCES: Dict[str, dict] = {}


@router.get("/me", response_model=UserResponse)
async def get_current_user():
    """
    Get current user profile
    """
    # In production, use authentication dependency
    return UserResponse(
        id="demo-user-id",
        email="demo@example.com",
        full_name="Demo User",
        phone_number="+12025550123",
        is_active=True,
        created_at="2024-01-01T00:00:00"
    )


@router.put("/me", response_model=UserResponse)
async def update_profile(update_data: UserUpdate):
    """
    Update user profile
    """
    # In production, update database
    return UserResponse(
        id="demo-user-id",
        email="demo@example.com",
        full_name=update_data.full_name or "Demo User",
        phone_number=update_data.phone_number or "+12025550123",
        is_active=True,
        created_at="2024-01-01T00:00:00"
    )


@router.get("/preferences", response_model=UserPreferenceResponse)
async def get_preferences():
    """
    Get user preferences
    """
    user_id = "demo-user-id"  # In production, get from auth
    
    if user_id not in USER_PREFERENCES:
        # Return default preferences
        return UserPreferenceResponse(
            id="pref-id",
            user_id=user_id,
            favorite_cuisines=[],
            dietary_restrictions=[],
            price_preference=None,
            preferred_neighborhoods=[],
            occasion_preferences={}
        )
    
    return UserPreferenceResponse(**USER_PREFERENCES[user_id])


@router.put("/preferences", response_model=UserPreferenceResponse)
async def update_preferences(preferences: UserPreferenceCreate):
    """
    Update user preferences
    """
    user_id = "demo-user-id"  # In production, get from auth
    
    pref_data = {
        "id": f"pref-{user_id}",
        "user_id": user_id,
        "favorite_cuisines": preferences.favorite_cuisines,
        "dietary_restrictions": preferences.dietary_restrictions,
        "price_preference": preferences.price_preference,
        "preferred_neighborhoods": preferences.preferred_neighborhoods,
        "occasion_preferences": {}
    }
    
    USER_PREFERENCES[user_id] = pref_data
    
    return UserPreferenceResponse(**pref_data)

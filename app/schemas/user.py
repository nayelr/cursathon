"""
Pydantic schemas for User operations
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)
    full_name: Optional[str] = None
    phone_number: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: str
    email: str
    full_name: Optional[str]
    phone_number: Optional[str]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone_number: Optional[str] = None


class UserPreferenceCreate(BaseModel):
    favorite_cuisines: List[str] = []
    dietary_restrictions: List[str] = []
    price_preference: Optional[str] = None
    preferred_neighborhoods: List[str] = []


class UserPreferenceResponse(BaseModel):
    id: str
    user_id: str
    favorite_cuisines: List[str]
    dietary_restrictions: List[str]
    price_preference: Optional[str]
    preferred_neighborhoods: List[str]
    occasion_preferences: dict
    
    class Config:
        from_attributes = True

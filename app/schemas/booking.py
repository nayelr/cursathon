"""
Pydantic schemas for Booking operations
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class BookingCreate(BaseModel):
    restaurant_id: str
    booking_date: datetime
    party_size: int = Field(..., ge=1, le=20)
    special_requests: Optional[str] = None
    occasion: Optional[str] = None


class BookingUpdate(BaseModel):
    booking_date: Optional[datetime] = None
    party_size: Optional[int] = Field(None, ge=1, le=20)
    special_requests: Optional[str] = None


class BookingResponse(BaseModel):
    id: str
    user_id: str
    restaurant_id: str
    booking_date: datetime
    party_size: int
    status: str
    special_requests: Optional[str]
    occasion: Optional[str]
    confirmation_code: Optional[str]
    created_at: datetime
    
    # Include restaurant details
    restaurant: Optional[dict] = None
    
    class Config:
        from_attributes = True


class BookingListResponse(BaseModel):
    bookings: List[BookingResponse]
    total: int


# Frontend booking draft schema (for /booking/confirm endpoint)
class BookingDraft(BaseModel):
    title: str
    time: Optional[str] = None
    duration: Optional[str] = None
    location: Optional[str] = None
    participants: Optional[List[str]] = None
    notes: Optional[str] = None
    ready_to_confirm: bool


class ConfirmResponse(BaseModel):
    success: bool
    booking_id: Optional[str] = None
    ics_data: Optional[str] = None
    message: Optional[str] = None

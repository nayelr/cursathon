"""
Pydantic schemas for Restaurant operations
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class RestaurantBase(BaseModel):
    name: str
    cuisine_type: Optional[str] = None
    description: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    phone_number: Optional[str] = None
    price_range: Optional[str] = None
    rating: Optional[float] = None


class RestaurantResponse(RestaurantBase):
    id: str
    latitude: Optional[float]
    longitude: Optional[float]
    review_count: int
    website: Optional[str]
    photos: List[str] = []
    amenities: List[str] = []
    hours: Optional[dict] = None
    
    class Config:
        from_attributes = True


class RestaurantSearchParams(BaseModel):
    query: Optional[str] = None
    cuisine: Optional[str] = None
    location: Optional[str] = None
    price_range: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    radius_miles: float = 5.0
    limit: int = Field(default=20, le=50)


class RestaurantSearchResponse(BaseModel):
    restaurants: List[RestaurantResponse]
    total: int
    page: int = 1

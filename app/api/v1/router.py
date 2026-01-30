"""
Main API router that combines all endpoint modules
"""
from fastapi import APIRouter

from app.api.v1.endpoints import auth, chat, restaurants, bookings, users, voice, booking

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(voice.router, prefix="/voice", tags=["Voice Interface"])
api_router.include_router(chat.router, prefix="/chat", tags=["Chat"])
api_router.include_router(restaurants.router, prefix="/restaurants", tags=["Restaurants"])
api_router.include_router(bookings.router, prefix="/bookings", tags=["Bookings"])
api_router.include_router(booking.router, prefix="/booking", tags=["Booking"])  # Frontend-specific booking endpoint
api_router.include_router(users.router, prefix="/users", tags=["Users"])

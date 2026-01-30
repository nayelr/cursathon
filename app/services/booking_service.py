"""
Booking Service - Handles restaurant reservations
"""
import logging
import random
import string
from datetime import datetime
from typing import Optional, Dict

from app.core.config import settings

logger = logging.getLogger(__name__)


class BookingService:
    def __init__(self):
        self.mock_mode = settings.MOCK_BOOKING_API
        self.opentable_api_key = settings.OPENTABLE_API_KEY
    
    def generate_confirmation_code(self) -> str:
        """Generate a random confirmation code"""
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    
    async def create_booking(
        self,
        restaurant_id: str,
        restaurant_name: str,
        booking_date: datetime,
        party_size: int,
        user_email: str,
        user_name: str,
        special_requests: Optional[str] = None
    ) -> Dict:
        """
        Create a restaurant booking
        For demo, we always use mock bookings
        """
        if self.mock_mode or not self.opentable_api_key:
            return self._create_mock_booking(
                restaurant_id,
                restaurant_name,
                booking_date,
                party_size,
                user_email,
                user_name,
                special_requests
            )
        
        # Real OpenTable API integration would go here
        # For now, fallback to mock
        return self._create_mock_booking(
            restaurant_id,
            restaurant_name,
            booking_date,
            party_size,
            user_email,
            user_name,
            special_requests
        )
    
    def _create_mock_booking(
        self,
        restaurant_id: str,
        restaurant_name: str,
        booking_date: datetime,
        party_size: int,
        user_email: str,
        user_name: str,
        special_requests: Optional[str]
    ) -> Dict:
        """Create a mock booking for demo purposes"""
        confirmation_code = self.generate_confirmation_code()
        
        # Simulate 95% success rate
        success = random.random() < 0.95
        
        if success:
            return {
                "success": True,
                "confirmation_code": confirmation_code,
                "restaurant_id": restaurant_id,
                "restaurant_name": restaurant_name,
                "booking_date": booking_date.isoformat(),
                "party_size": party_size,
                "status": "confirmed",
                "message": f"Your reservation at {restaurant_name} has been confirmed!",
                "cancellation_policy": "Cancel up to 2 hours before your reservation"
            }
        else:
            return {
                "success": False,
                "message": f"Unfortunately, {restaurant_name} doesn't have availability at that time. Would you like to see alternative times?",
                "alternative_times": [
                    booking_date.replace(hour=booking_date.hour + 1).isoformat(),
                    booking_date.replace(hour=booking_date.hour - 1).isoformat(),
                ]
            }
    
    async def cancel_booking(
        self,
        booking_id: str,
        confirmation_code: str
    ) -> Dict:
        """Cancel a booking"""
        if self.mock_mode:
            return {
                "success": True,
                "message": "Your reservation has been cancelled successfully.",
                "refund_info": "No cancellation fee applied"
            }
        
        # Real API cancellation would go here
        return {
            "success": True,
            "message": "Your reservation has been cancelled successfully."
        }
    
    async def modify_booking(
        self,
        booking_id: str,
        new_date: Optional[datetime] = None,
        new_party_size: Optional[int] = None
    ) -> Dict:
        """Modify an existing booking"""
        if self.mock_mode:
            return {
                "success": True,
                "message": "Your reservation has been updated successfully.",
                "new_confirmation_code": self.generate_confirmation_code()
            }
        
        # Real API modification would go here
        return {
            "success": True,
            "message": "Your reservation has been updated successfully."
        }
    
    async def check_availability(
        self,
        restaurant_id: str,
        date: datetime,
        party_size: int
    ) -> Dict:
        """Check if a restaurant has availability"""
        if self.mock_mode:
            # Simulate availability check
            available = random.random() < 0.8
            
            if available:
                # Generate some available time slots
                available_times = [
                    date.replace(hour=h, minute=m).isoformat()
                    for h in [17, 18, 19, 20, 21]
                    for m in [0, 30]
                    if random.random() < 0.7
                ]
                
                return {
                    "available": True,
                    "available_times": available_times[:5],
                    "message": "This restaurant has availability!"
                }
            else:
                return {
                    "available": False,
                    "message": "No availability for the selected date",
                    "alternative_dates": []
                }
        
        # Real API availability check would go here
        return {"available": True, "available_times": []}


# Singleton instance
booking_service = BookingService()

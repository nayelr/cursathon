"""
Notification Service - Send SMS and email notifications
"""
import logging
from typing import Optional
from datetime import datetime

from app.core.config import settings

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(self):
        self.twilio_sid = settings.TWILIO_ACCOUNT_SID
        self.twilio_token = settings.TWILIO_AUTH_TOKEN
        self.twilio_phone = settings.TWILIO_PHONE_NUMBER
        
        # Initialize Twilio client if credentials are available
        if self.twilio_sid and self.twilio_token:
            try:
                from twilio.rest import Client
                self.twilio_client = Client(self.twilio_sid, self.twilio_token)
            except Exception as e:
                logger.warning(f"Could not initialize Twilio: {e}")
                self.twilio_client = None
        else:
            self.twilio_client = None
    
    async def send_booking_confirmation_sms(
        self,
        phone_number: str,
        restaurant_name: str,
        booking_date: datetime,
        party_size: int,
        confirmation_code: str
    ) -> bool:
        """Send SMS confirmation for booking"""
        message = (
            f"Booking Confirmed! 🎉\n"
            f"{restaurant_name}\n"
            f"Date: {booking_date.strftime('%B %d, %Y at %I:%M %p')}\n"
            f"Party Size: {party_size}\n"
            f"Confirmation: {confirmation_code}\n"
            f"See you there!"
        )
        
        return await self._send_sms(phone_number, message)
    
    async def send_booking_reminder_sms(
        self,
        phone_number: str,
        restaurant_name: str,
        booking_date: datetime,
        restaurant_address: str
    ) -> bool:
        """Send SMS reminder before booking"""
        message = (
            f"Reminder: You have a reservation today!\n"
            f"{restaurant_name}\n"
            f"Time: {booking_date.strftime('%I:%M %p')}\n"
            f"Address: {restaurant_address}\n"
            f"See you soon!"
        )
        
        return await self._send_sms(phone_number, message)
    
    async def send_cancellation_sms(
        self,
        phone_number: str,
        restaurant_name: str,
        booking_date: datetime
    ) -> bool:
        """Send SMS for booking cancellation"""
        message = (
            f"Booking Cancelled\n"
            f"{restaurant_name}\n"
            f"Date: {booking_date.strftime('%B %d, %Y at %I:%M %p')}\n"
            f"Your reservation has been cancelled."
        )
        
        return await self._send_sms(phone_number, message)
    
    async def _send_sms(self, phone_number: str, message: str) -> bool:
        """Send SMS using Twilio"""
        if not self.twilio_client or not self.twilio_phone:
            logger.info(f"[MOCK SMS] To: {phone_number}, Message: {message}")
            return True  # Simulate success for demo
        
        try:
            # Format phone number
            if not phone_number.startswith('+'):
                phone_number = f"+1{phone_number}"
            
            message_obj = self.twilio_client.messages.create(
                body=message,
                from_=self.twilio_phone,
                to=phone_number
            )
            
            logger.info(f"SMS sent successfully. SID: {message_obj.sid}")
            return True
        
        except Exception as e:
            logger.error(f"Failed to send SMS: {e}")
            return False
    
    async def send_booking_confirmation_email(
        self,
        email: str,
        restaurant_name: str,
        booking_date: datetime,
        confirmation_code: str
    ) -> bool:
        """Send email confirmation (placeholder)"""
        # Email sending would be implemented here using SendGrid or similar
        logger.info(f"[MOCK EMAIL] Booking confirmation sent to {email}")
        return True


# Singleton instance
notification_service = NotificationService()

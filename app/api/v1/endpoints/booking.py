"""
Frontend booking confirmation endpoint (singular /booking/confirm)
This matches the frontend's expected API structure
"""
from fastapi import APIRouter, HTTPException, status
from typing import List
import uuid
import logging
from datetime import datetime, timedelta
import re

from app.schemas.booking import BookingDraft, ConfirmResponse
from app.services.calendar_service import calendar_service

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/confirm", response_model=ConfirmResponse)
async def confirm_booking(draft: BookingDraft):
    """
    Confirm a booking draft from the frontend
    Creates a calendar event and returns ICS data
    """
    try:
        # Parse time string (e.g., "Saturday, 2:30 PM" or "2:30 PM")
        start_time = None
        end_time = None
        
        if draft.time:
            # Try to parse the time
            time_str = draft.time
            # Remove day names and other text, keep just time
            time_match = re.search(r'(\d{1,2}):(\d{2})\s*(AM|PM)', time_str, re.IGNORECASE)
            
            if time_match:
                hour = int(time_match.group(1))
                minute = int(time_match.group(2))
                period = time_match.group(3).upper()
                
                if period == 'PM' and hour != 12:
                    hour += 12
                elif period == 'AM' and hour == 12:
                    hour = 0
                
                # Use today's date (or could parse from time_str if it includes date)
                today = datetime.now().date()
                start_time = datetime(today.year, today.month, today.day, hour, minute)
                
                # Parse duration or default to 1 hour
                duration_hours = 1
                if draft.duration:
                    duration_match = re.search(r'(\d+)', draft.duration)
                    if duration_match:
                        duration_hours = int(duration_match.group(1))
                        if 'minute' in draft.duration.lower():
                            duration_hours = duration_hours / 60
                
                end_time = start_time + timedelta(hours=duration_hours)
            else:
                # Default to 1 hour from now if we can't parse
                start_time = datetime.now() + timedelta(hours=1)
                end_time = start_time + timedelta(hours=1)
        else:
            # Default to 1 hour from now
            start_time = datetime.now() + timedelta(hours=1)
            end_time = start_time + timedelta(hours=1)
        
        # Create calendar event
        calendar_event = None
        try:
            calendar_event = await calendar_service.create_event(
                title=draft.title,
                start_time=start_time,
                end_time=end_time,
                description=draft.notes or "",
                location=draft.location or ""
            )
        except Exception as e:
            logger.warning(f"Could not create calendar event: {e}")
        
        # Generate ICS data
        def format_datetime(dt: datetime) -> str:
            return dt.strftime("%Y%m%dT%H%M%S")
        
        participants_str = ", ".join(draft.participants) if draft.participants else "You"
        ics_data = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//AI Concierge//Booking//EN
BEGIN:VEVENT
UID:{uuid.uuid4()}@ai-concierge
DTSTART:{format_datetime(start_time)}
DTEND:{format_datetime(end_time)}
SUMMARY:{draft.title}
LOCATION:{draft.location or "TBD"}
DESCRIPTION:{draft.notes or ""}
ATTENDEE:mailto:user@example.com
END:VEVENT
END:VCALENDAR""".strip()
        
        booking_id = f"norma-{uuid.uuid4().hex[:8]}"
        
        return ConfirmResponse(
            success=True,
            booking_id=booking_id,
            ics_data=ics_data,
            message="Booking confirmed successfully"
        )
        
    except Exception as e:
        logger.error(f"Error confirming booking: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to confirm booking: {str(e)}"
        )

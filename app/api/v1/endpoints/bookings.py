"""
Booking endpoints
"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import Dict, List
import uuid
import logging
from datetime import datetime, timedelta

from app.schemas.booking import BookingCreate, BookingUpdate, BookingResponse, BookingListResponse
from app.services.booking_service import booking_service
from app.services.notification_service import notification_service
from app.services.restaurant_service import restaurant_service
from app.services.calendar_service import calendar_service

router = APIRouter()
logger = logging.getLogger(__name__)

# In-memory booking storage for demo
BOOKINGS_DB: Dict[str, dict] = {}


@router.post("/", response_model=BookingResponse)
async def create_booking(booking_data: BookingCreate):
    """
    Create a new restaurant booking
    """
    # Get restaurant details
    restaurant = await restaurant_service.get_restaurant_details(booking_data.restaurant_id)
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    # Create booking using booking service
    booking_result = await booking_service.create_booking(
        restaurant_id=booking_data.restaurant_id,
        restaurant_name=restaurant["name"],
        booking_date=booking_data.booking_date,
        party_size=booking_data.party_size,
        user_email="user@example.com",  # In production, get from auth
        user_name="Demo User",
        special_requests=booking_data.special_requests
    )
    
    if not booking_result["success"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=booking_result["message"]
        )
    
    # Create booking record
    booking_id = str(uuid.uuid4())
    booking = {
        "id": booking_id,
        "user_id": "demo-user-id",  # In production, get from auth
        "restaurant_id": booking_data.restaurant_id,
        "booking_date": booking_data.booking_date.isoformat(),
        "party_size": booking_data.party_size,
        "status": "confirmed",
        "special_requests": booking_data.special_requests,
        "occasion": booking_data.occasion,
        "confirmation_code": booking_result["confirmation_code"],
        "created_at": datetime.utcnow().isoformat(),
        "restaurant": restaurant
    }
    
    BOOKINGS_DB[booking_id] = booking
    
    # Create calendar event
    try:
        duration = timedelta(hours=2)  # Default 2-hour booking
        calendar_event = await calendar_service.create_event(
            title=f"Dinner at {restaurant['name']}",
            start_time=booking_data.booking_date,
            end_time=booking_data.booking_date + duration,
            description=f"Reservation for {booking_data.party_size} people\n"
                       f"Confirmation: {booking['confirmation_code']}\n"
                       f"{booking_data.special_requests or ''}",
            location=restaurant.get("address", "")
        )
        booking["calendar_event_id"] = calendar_event["id"]
        booking["calendar_link"] = calendar_event.get("link", "")
    except Exception as e:
        logger.warning(f"Could not create calendar event: {e}")
    
    # Send SMS confirmation (if phone number available)
    # await notification_service.send_booking_confirmation_sms(...)
    
    return BookingResponse(**booking)


@router.get("/", response_model=BookingListResponse)
async def list_bookings(
    status_filter: str = None,
    upcoming_only: bool = True
):
    """
    List all bookings for the current user
    """
    bookings = list(BOOKINGS_DB.values())
    
    # Filter by status
    if status_filter:
        bookings = [b for b in bookings if b["status"] == status_filter]
    
    # Filter upcoming only
    if upcoming_only:
        now = datetime.utcnow()
        bookings = [
            b for b in bookings 
            if datetime.fromisoformat(b["booking_date"]) > now
        ]
    
    # Sort by date
    bookings.sort(key=lambda x: x["booking_date"])
    
    return BookingListResponse(
        bookings=[BookingResponse(**b) for b in bookings],
        total=len(bookings)
    )


@router.get("/{booking_id}", response_model=BookingResponse)
async def get_booking(booking_id: str):
    """
    Get a specific booking by ID
    """
    booking = BOOKINGS_DB.get(booking_id)
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    return BookingResponse(**booking)


@router.put("/{booking_id}", response_model=BookingResponse)
async def update_booking(booking_id: str, update_data: BookingUpdate):
    """
    Update an existing booking
    """
    booking = BOOKINGS_DB.get(booking_id)
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # Update booking
    if update_data.booking_date:
        booking["booking_date"] = update_data.booking_date.isoformat()
    if update_data.party_size:
        booking["party_size"] = update_data.party_size
    if update_data.special_requests is not None:
        booking["special_requests"] = update_data.special_requests
    
    # Call booking service to modify
    await booking_service.modify_booking(
        booking_id=booking_id,
        new_date=update_data.booking_date,
        new_party_size=update_data.party_size
    )
    
    BOOKINGS_DB[booking_id] = booking
    
    return BookingResponse(**booking)


@router.delete("/{booking_id}")
async def cancel_booking(booking_id: str):
    """
    Cancel a booking
    """
    booking = BOOKINGS_DB.get(booking_id)
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # Call booking service to cancel
    result = await booking_service.cancel_booking(
        booking_id=booking_id,
        confirmation_code=booking["confirmation_code"]
    )
    
    # Update status
    booking["status"] = "cancelled"
    BOOKINGS_DB[booking_id] = booking
    
    # Delete calendar event if it exists
    if booking.get("calendar_event_id"):
        try:
            await calendar_service.delete_event(booking["calendar_event_id"])
        except Exception as e:
            logger.warning(f"Could not delete calendar event: {e}")
    
    # Send cancellation notification
    # await notification_service.send_cancellation_sms(...)
    
    return {
        "message": "Booking cancelled successfully",
        "booking_id": booking_id
    }


@router.get("/{restaurant_id}/availability")
async def check_availability(
    restaurant_id: str,
    date: str = "tonight",
    party_size: int = 2
):
    """
    Check availability for a restaurant
    Returns available time slots (demo data)
    """
    # Use restaurant service for availability
    availability = await restaurant_service.check_availability(
        restaurant_id=restaurant_id,
        date=date,
        party_size=party_size
    )
    
    return availability


@router.post("/quick-book")
async def quick_book(
    restaurant_id: str,
    time_slot: str,
    party_size: int = 2,
    customer_name: str = "Guest",
    customer_phone: str = "",
    customer_email: str = ""
):
    """
    Quick booking endpoint - creates a demo reservation and adds to Google Calendar
    """
    from datetime import date as date_module
    
    # Create booking via restaurant service
    result = await restaurant_service.create_booking(
        restaurant_id=restaurant_id,
        date=str(date_module.today()),
        time=time_slot,
        party_size=party_size,
        customer_name=customer_name,
        customer_phone=customer_phone,
        customer_email=customer_email
    )
    
    if result.get("success"):
        # Store in bookings DB
        booking_id = str(uuid.uuid4())
        booking_record = {
            "id": booking_id,
            "confirmation_code": result["confirmation_code"],
            "restaurant_name": result["restaurant_name"],
            "restaurant_address": result["restaurant_address"],
            "date": result["date"],
            "time": result["time"],
            "party_size": result["party_size"],
            "customer_name": customer_name,
            "status": "confirmed",
            "created_at": datetime.utcnow().isoformat(),
            "yelp_url": result.get("yelp_url"),
            "reservation_url": result.get("reservation_url")
        }
        
        # Create Google Calendar event
        try:
            # Parse the time slot (e.g., "7:00 PM")
            from datetime import date as date_module
            import re
            
            time_match = re.match(r'(\d{1,2}):(\d{2})\s*(AM|PM)', time_slot, re.IGNORECASE)
            if time_match:
                hour = int(time_match.group(1))
                minute = int(time_match.group(2))
                period = time_match.group(3).upper()
                
                if period == 'PM' and hour != 12:
                    hour += 12
                elif period == 'AM' and hour == 12:
                    hour = 0
                
                today = date_module.today()
                start_time = datetime(today.year, today.month, today.day, hour, minute)
                end_time = start_time + timedelta(hours=2)  # 2 hour reservation
                
                calendar_event = await calendar_service.create_event(
                    title=f"🍽️ Dinner at {result['restaurant_name']}",
                    start_time=start_time,
                    end_time=end_time,
                    description=(
                        f"Restaurant Reservation\n"
                        f"━━━━━━━━━━━━━━━━━━━━\n"
                        f"📍 {result['restaurant_address']}\n"
                        f"👥 Party of {party_size}\n"
                        f"📞 {result.get('restaurant_phone', 'N/A')}\n"
                        f"🎫 Confirmation: {result['confirmation_code']}\n"
                        f"\n"
                        f"Booked via AI Concierge"
                    ),
                    location=result['restaurant_address']
                )
                
                booking_record["calendar_event_id"] = calendar_event.get("id")
                booking_record["calendar_link"] = calendar_event.get("link")
                result["calendar_event_id"] = calendar_event.get("id")
                result["calendar_link"] = calendar_event.get("link")
                result["calendar_added"] = True
                
                logger.info(f"Calendar event created: {calendar_event.get('id')}")
                
        except Exception as e:
            logger.warning(f"Could not create calendar event: {e}")
            result["calendar_added"] = False
            result["calendar_error"] = str(e)
        
        BOOKINGS_DB[booking_id] = booking_record
    
    return result

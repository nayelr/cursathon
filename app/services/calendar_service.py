"""
Google Calendar Service
Handles calendar integration for checking availability and creating events
"""
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import pytz

from app.core.config import settings

logger = logging.getLogger(__name__)


class CalendarService:
    def __init__(self):
        self.credentials_path = settings.GOOGLE_CALENDAR_CREDENTIALS_PATH
        self.calendar_id = settings.DEFAULT_CALENDAR_ID
        self.timezone = pytz.timezone(settings.CALENDAR_TIMEZONE)
        self.mock_mode = settings.MOCK_CALENDAR_API
        self.service = None
        
        if not self.mock_mode:
            try:
                self._initialize_calendar()
                logger.info("Google Calendar initialized successfully")
            except Exception as e:
                logger.warning(f"Could not initialize Google Calendar: {e}")
                self.mock_mode = True
        else:
            logger.info("Using mock calendar mode")
    
    def _initialize_calendar(self):
        """Initialize Google Calendar API"""
        from google.oauth2 import service_account
        from googleapiclient.discovery import build
        
        try:
            # Try service account credentials
            credentials = service_account.Credentials.from_service_account_file(
                self.credentials_path,
                scopes=['https://www.googleapis.com/auth/calendar']
            )
            self.service = build('calendar', 'v3', credentials=credentials)
        except Exception as e:
            logger.error(f"Failed to initialize calendar: {e}")
            raise
    
    async def check_availability(
        self,
        start_time: datetime,
        end_time: datetime,
        calendar_id: Optional[str] = None
    ) -> bool:
        """
        Check if a time slot is available in the calendar
        
        Args:
            start_time: Start of time slot
            end_time: End of time slot
            calendar_id: Optional specific calendar ID
            
        Returns:
            bool: True if available, False if busy
        """
        if self.mock_mode:
            # Mock: return True for most times
            logger.info(f"[MOCK] Checking availability for {start_time} to {end_time}")
            return True
        
        try:
            cal_id = calendar_id or self.calendar_id
            
            # Query for events in the time range
            events_result = self.service.events().list(
                calendarId=cal_id,
                timeMin=start_time.isoformat(),
                timeMax=end_time.isoformat(),
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            # If no events, time is available
            if not events:
                logger.info(f"Time slot available: {start_time} to {end_time}")
                return True
            
            # Check for overlapping events
            for event in events:
                event_start = datetime.fromisoformat(event['start'].get('dateTime', event['start'].get('date')))
                event_end = datetime.fromisoformat(event['end'].get('dateTime', event['end'].get('date')))
                
                # Check if there's any overlap
                if (start_time < event_end and end_time > event_start):
                    logger.info(f"Time slot busy: {start_time} to {end_time}")
                    return False
            
            logger.info(f"Time slot available: {start_time} to {end_time}")
            return True
        
        except Exception as e:
            logger.error(f"Error checking availability: {e}")
            return True  # Default to available on error
    
    async def create_event(
        self,
        title: str,
        start_time: datetime,
        end_time: datetime,
        description: Optional[str] = None,
        location: Optional[str] = None,
        calendar_id: Optional[str] = None
    ) -> Dict:
        """
        Create a calendar event
        
        Args:
            title: Event title
            start_time: Start time
            end_time: End time
            description: Optional event description
            location: Optional location
            calendar_id: Optional specific calendar ID
            
        Returns:
            dict: Created event details
        """
        if self.mock_mode:
            logger.info(f"[MOCK] Creating event: {title} at {start_time}")
            return {
                "id": "mock-event-123",
                "title": title,
                "start": start_time.isoformat(),
                "end": end_time.isoformat(),
                "link": "https://calendar.google.com/calendar/mock-event-123",
                "status": "confirmed"
            }
        
        try:
            cal_id = calendar_id or self.calendar_id
            
            event = {
                'summary': title,
                'description': description or '',
                'location': location or '',
                'start': {
                    'dateTime': start_time.isoformat(),
                    'timeZone': settings.CALENDAR_TIMEZONE,
                },
                'end': {
                    'dateTime': end_time.isoformat(),
                    'timeZone': settings.CALENDAR_TIMEZONE,
                },
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'popup', 'minutes': 60},  # 1 hour before
                        {'method': 'popup', 'minutes': 15},  # 15 min before
                    ],
                },
            }
            
            created_event = self.service.events().insert(
                calendarId=cal_id,
                body=event
            ).execute()
            
            logger.info(f"Created event: {created_event['id']}")
            
            return {
                "id": created_event['id'],
                "title": created_event['summary'],
                "start": created_event['start'].get('dateTime'),
                "end": created_event['end'].get('dateTime'),
                "link": created_event.get('htmlLink', ''),
                "status": created_event.get('status', 'confirmed')
            }
        
        except Exception as e:
            logger.error(f"Error creating event: {e}")
            raise
    
    async def get_upcoming_events(
        self,
        max_results: int = 10,
        calendar_id: Optional[str] = None
    ) -> List[Dict]:
        """
        Get upcoming events from calendar
        
        Args:
            max_results: Maximum number of events to return
            calendar_id: Optional specific calendar ID
            
        Returns:
            list: List of upcoming events
        """
        if self.mock_mode:
            logger.info("[MOCK] Getting upcoming events")
            return [
                {
                    "id": "mock-1",
                    "title": "Team Meeting",
                    "start": (datetime.now() + timedelta(hours=2)).isoformat(),
                    "end": (datetime.now() + timedelta(hours=3)).isoformat(),
                }
            ]
        
        try:
            cal_id = calendar_id or self.calendar_id
            now = datetime.utcnow().isoformat() + 'Z'
            
            events_result = self.service.events().list(
                calendarId=cal_id,
                timeMin=now,
                maxResults=max_results,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            return [
                {
                    "id": event['id'],
                    "title": event['summary'],
                    "start": event['start'].get('dateTime', event['start'].get('date')),
                    "end": event['end'].get('dateTime', event['end'].get('date')),
                    "description": event.get('description', ''),
                    "location": event.get('location', ''),
                }
                for event in events
            ]
        
        except Exception as e:
            logger.error(f"Error getting upcoming events: {e}")
            return []
    
    async def update_event(
        self,
        event_id: str,
        title: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        description: Optional[str] = None,
        location: Optional[str] = None,
        calendar_id: Optional[str] = None
    ) -> Dict:
        """Update an existing calendar event"""
        if self.mock_mode:
            logger.info(f"[MOCK] Updating event: {event_id}")
            return {"id": event_id, "status": "updated"}
        
        try:
            cal_id = calendar_id or self.calendar_id
            
            # Get existing event
            event = self.service.events().get(
                calendarId=cal_id,
                eventId=event_id
            ).execute()
            
            # Update fields
            if title:
                event['summary'] = title
            if start_time:
                event['start'] = {
                    'dateTime': start_time.isoformat(),
                    'timeZone': settings.CALENDAR_TIMEZONE,
                }
            if end_time:
                event['end'] = {
                    'dateTime': end_time.isoformat(),
                    'timeZone': settings.CALENDAR_TIMEZONE,
                }
            if description is not None:
                event['description'] = description
            if location is not None:
                event['location'] = location
            
            updated_event = self.service.events().update(
                calendarId=cal_id,
                eventId=event_id,
                body=event
            ).execute()
            
            logger.info(f"Updated event: {event_id}")
            return {
                "id": updated_event['id'],
                "status": "updated",
                "link": updated_event.get('htmlLink', '')
            }
        
        except Exception as e:
            logger.error(f"Error updating event: {e}")
            raise
    
    async def delete_event(
        self,
        event_id: str,
        calendar_id: Optional[str] = None
    ) -> bool:
        """Delete a calendar event"""
        if self.mock_mode:
            logger.info(f"[MOCK] Deleting event: {event_id}")
            return True
        
        try:
            cal_id = calendar_id or self.calendar_id
            
            self.service.events().delete(
                calendarId=cal_id,
                eventId=event_id
            ).execute()
            
            logger.info(f"Deleted event: {event_id}")
            return True
        
        except Exception as e:
            logger.error(f"Error deleting event: {e}")
            return False
    
    async def find_available_slots(
        self,
        date: datetime,
        duration_minutes: int = 120,
        earliest_hour: int = 17,  # 5 PM
        latest_hour: int = 22,    # 10 PM
        calendar_id: Optional[str] = None
    ) -> List[datetime]:
        """
        Find available time slots for a given date
        
        Args:
            date: Date to search for slots
            duration_minutes: Duration of desired slot
            earliest_hour: Earliest hour to consider (24-hour format)
            latest_hour: Latest hour to consider (24-hour format)
            calendar_id: Optional specific calendar ID
            
        Returns:
            list: List of available start times
        """
        if self.mock_mode:
            # Return mock available times
            base_time = date.replace(hour=earliest_hour, minute=0, second=0, microsecond=0)
            return [
                base_time,
                base_time + timedelta(hours=1),
                base_time + timedelta(hours=2),
                base_time + timedelta(hours=3),
            ]
        
        available_slots = []
        current_time = date.replace(hour=earliest_hour, minute=0, second=0, microsecond=0)
        end_time = date.replace(hour=latest_hour, minute=0, second=0, microsecond=0)
        
        duration = timedelta(minutes=duration_minutes)
        
        # Check every 30-minute interval
        while current_time + duration <= end_time:
            slot_end = current_time + duration
            
            if await self.check_availability(current_time, slot_end, calendar_id):
                available_slots.append(current_time)
            
            current_time += timedelta(minutes=30)
        
        return available_slots


# Singleton instance
calendar_service = CalendarService()

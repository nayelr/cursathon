"""
Google Calendar Service with OAuth Support
Alternative to service account - uses OAuth client credentials
"""
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import pytz
import pickle
import os

from app.core.config import settings

logger = logging.getLogger(__name__)


class CalendarServiceOAuth:
    """Calendar service using OAuth instead of service account"""
    
    def __init__(self):
        self.calendar_id = settings.DEFAULT_CALENDAR_ID
        self.timezone = pytz.timezone(settings.CALENDAR_TIMEZONE)
        self.mock_mode = settings.MOCK_CALENDAR_API
        self.service = None
        self.token_file = 'token.pickle'
        
        if not self.mock_mode:
            try:
                self._initialize_calendar_oauth()
                logger.info("Google Calendar (OAuth) initialized successfully")
            except Exception as e:
                logger.warning(f"Could not initialize Google Calendar: {e}")
                self.mock_mode = True
        else:
            logger.info("Using mock calendar mode")
    
    def _initialize_calendar_oauth(self):
        """Initialize Google Calendar API with OAuth"""
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        
        SCOPES = ['https://www.googleapis.com/auth/calendar']
        creds = None
        
        # Load existing token
        if os.path.exists(self.token_file):
            with open(self.token_file, 'rb') as token:
                creds = pickle.load(token)
        
        # If no valid credentials, do OAuth flow
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                # Use client ID and secret from environment
                client_config = {
                    "installed": {
                        "client_id": settings.GOOGLE_CALENDAR_CLIENT_ID,
                        "client_secret": settings.GOOGLE_CALENDAR_CLIENT_SECRET,
                        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                        "token_uri": "https://oauth2.googleapis.com/token",
                        "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                        "redirect_uris": ["http://localhost:8080/"]
                    }
                }
                
                flow = InstalledAppFlow.from_client_config(client_config, SCOPES)
                creds = flow.run_local_server(port=8080)
            
            # Save the credentials for next run
            with open(self.token_file, 'wb') as token:
                pickle.dump(creds, token)
        
        self.service = build('calendar', 'v3', credentials=creds)
    
    async def check_availability(
        self,
        start_time: datetime,
        end_time: datetime,
        calendar_id: Optional[str] = None
    ) -> bool:
        """Check if a time slot is available in the calendar"""
        if self.mock_mode:
            logger.info(f"[MOCK] Checking availability for {start_time} to {end_time}")
            return True
        
        try:
            cal_id = calendar_id or self.calendar_id
            
            events_result = self.service.events().list(
                calendarId=cal_id,
                timeMin=start_time.isoformat(),
                timeMax=end_time.isoformat(),
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            if not events:
                logger.info(f"Time slot available: {start_time} to {end_time}")
                return True
            
            for event in events:
                event_start = datetime.fromisoformat(event['start'].get('dateTime', event['start'].get('date')))
                event_end = datetime.fromisoformat(event['end'].get('dateTime', event['end'].get('date')))
                
                if (start_time < event_end and end_time > event_start):
                    logger.info(f"Time slot busy: {start_time} to {end_time}")
                    return False
            
            logger.info(f"Time slot available: {start_time} to {end_time}")
            return True
        
        except Exception as e:
            logger.error(f"Error checking availability: {e}")
            return True
    
    async def create_event(
        self,
        title: str,
        start_time: datetime,
        end_time: datetime,
        description: Optional[str] = None,
        location: Optional[str] = None,
        calendar_id: Optional[str] = None
    ) -> Dict:
        """Create a calendar event"""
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
                        {'method': 'popup', 'minutes': 60},
                        {'method': 'popup', 'minutes': 15},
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
    
    # Other methods same as original calendar_service.py
    async def get_upcoming_events(self, max_results: int = 10, calendar_id: Optional[str] = None) -> List[Dict]:
        """Get upcoming events from calendar"""
        if self.mock_mode:
            logger.info("[MOCK] Getting upcoming events")
            return []
        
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
    
    async def delete_event(self, event_id: str, calendar_id: Optional[str] = None) -> bool:
        """Delete a calendar event"""
        if self.mock_mode:
            logger.info(f"[MOCK] Deleting event: {event_id}")
            return True
        
        try:
            cal_id = calendar_id or self.calendar_id
            self.service.events().delete(calendarId=cal_id, eventId=event_id).execute()
            logger.info(f"Deleted event: {event_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting event: {e}")
            return False


# Singleton instance for OAuth
calendar_service_oauth = CalendarServiceOAuth()

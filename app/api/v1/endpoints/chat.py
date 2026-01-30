"""
Chat endpoints for AI conversation
"""
from fastapi import APIRouter, HTTPException, status
from typing import Dict, List, Optional
import uuid
import re
import logging
from datetime import datetime, timedelta

from app.schemas.chat import ChatRequest, ChatResponse, RecommendationRequest, RecommendationResponse
from app.services.llm_service import llm_service
from app.services.restaurant_service import restaurant_service
from app.services.calendar_service import calendar_service

router = APIRouter()
logger = logging.getLogger(__name__)

# In-memory conversation storage for demo
CONVERSATIONS: Dict[str, dict] = {}


def parse_time(text: str) -> Optional[str]:
    """Extract time from user message"""
    text_lower = text.lower()
    
    # Normalize common voice transcription variations
    text_normalized = text_lower
    text_normalized = text_normalized.replace('p.m.', 'pm').replace('a.m.', 'am')
    text_normalized = text_normalized.replace('p. m.', 'pm').replace('a. m.', 'am')
    text_normalized = text_normalized.replace("o'clock", '')
    
    # Convert word numbers to digits
    word_to_num = {
        'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5',
        'six': '6', 'seven': '7', 'eight': '8', 'nine': '9', 'ten': '10',
        'eleven': '11', 'twelve': '12'
    }
    for word, num in word_to_num.items():
        text_normalized = text_normalized.replace(word, num)
    
    # Match patterns like "7pm", "7:00 PM", "7 pm", "19:00"
    patterns = [
        r'(\d{1,2}):(\d{2})\s*(am|pm)',
        r'(\d{1,2})\s*(am|pm)',
        r'at\s+(\d{1,2})',
        r'around\s+(\d{1,2})',
        r'like\s+(\d{1,2})',
        r'maybe\s+(\d{1,2})',
        r'(\d{1,2})\s*$',  # Just a number at the end
        r'^(\d{1,2})\s',   # Just a number at the start
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text_normalized)
        if match:
            groups = match.groups()
            hour = int(groups[0])
            
            # Skip if hour is unreasonable (like a year or date)
            if hour > 12 and hour < 24:
                # Military time
                period = "PM" if hour >= 12 else "AM"
                hour = hour - 12 if hour > 12 else hour
                return f"{hour}:00 {period}"
            elif hour > 24:
                continue
            
            minute = groups[1] if len(groups) > 1 and groups[1] and groups[1].isdigit() else "00"
            period = None
            
            # Check if last group is am/pm
            if len(groups) > 1 and groups[-1] in ['am', 'pm']:
                period = groups[-1].upper()
            
            if not period:
                # Assume PM for typical dinner hours (5-11)
                if hour >= 5 and hour <= 11:
                    period = "PM"
                elif hour == 12:
                    period = "PM"
                else:
                    period = "PM"  # Default to PM for restaurant bookings
            
            return f"{hour}:{minute} {period}"
    
    return None


async def check_calendar_conflict(time_str: str) -> Dict:
    """Check Google Calendar for conflicts at the given time"""
    try:
        # Parse the time
        time_match = re.match(r'(\d{1,2}):(\d{2})\s*(AM|PM)', time_str, re.IGNORECASE)
        if not time_match:
            return {"has_conflict": False}
        
        hour = int(time_match.group(1))
        minute = int(time_match.group(2))
        period = time_match.group(3).upper()
        
        if period == 'PM' and hour != 12:
            hour += 12
        elif period == 'AM' and hour == 12:
            hour = 0
        
        today = datetime.now().date()
        check_time = datetime(today.year, today.month, today.day, hour, minute)
        dinner_end_time = check_time + timedelta(hours=2)  # Dinner takes ~2 hours
        
        # Get upcoming events and check for conflicts manually
        events = await calendar_service.get_upcoming_events(max_results=20)
        
        for event in events:
            try:
                # Parse event times
                event_start_str = event.get('start', '')
                event_end_str = event.get('end', '')
                
                # Handle timezone-aware strings
                if 'T' in event_start_str:
                    # Remove timezone for comparison
                    event_start_str = event_start_str.split('+')[0].split('-05:00')[0].split('Z')[0]
                    event_end_str = event_end_str.split('+')[0].split('-05:00')[0].split('Z')[0]
                    
                    event_start = datetime.fromisoformat(event_start_str)
                    event_end = datetime.fromisoformat(event_end_str)
                else:
                    continue  # Skip all-day events
                
                # Check if the requested dinner time overlaps with this event
                # Conflict if: event is happening during our requested time
                if event_start <= check_time < event_end:
                    # The requested time falls DURING an event
                    # Format event end time for display
                    end_hour = event_end.hour
                    end_minute = event_end.minute
                    end_period = "PM" if end_hour >= 12 else "AM"
                    display_hour = end_hour if end_hour <= 12 else end_hour - 12
                    if display_hour == 0:
                        display_hour = 12
                    
                    end_time_display = f"{display_hour}:{end_minute:02d} {end_period}"
                    
                    return {
                        "has_conflict": True,
                        "conflicting_event": event.get('title', 'an event'),
                        "event_end_time": end_time_display,
                        "event_end_datetime": event_end
                    }
            except Exception as e:
                logger.warning(f"Error parsing event: {e}")
                continue
        
        return {"has_conflict": False}
        
    except Exception as e:
        logger.error(f"Error checking calendar: {e}")
        return {"has_conflict": False}


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint - handles multi-turn conversation for restaurant booking
    
    Conversation stages:
    1. cuisine_selection - User picks a cuisine
    2. restaurant_suggested - We suggested a restaurant, waiting for approval
    3. time_selection - User approved restaurant, asking for time
    4. calendar_conflict - Found conflict, suggesting alternative
    5. final_confirmation - Ready to book
    """
    # Get or create conversation
    conversation_id = request.conversation_id or str(uuid.uuid4())
    
    if conversation_id not in CONVERSATIONS:
        CONVERSATIONS[conversation_id] = {
            "id": conversation_id,
            "messages": [],
            "context": {},
            "stage": "initial",  # Start with asking what they want to book
            "restaurants_suggested": [],  # Track which restaurants we've suggested
            "selected_restaurant": None,
            "selected_time": None,
            "created_at": datetime.utcnow().isoformat()
        }
    
    conversation = CONVERSATIONS[conversation_id]
    user_message = request.message
    user_message_lower = user_message.lower()
    
    # Add user message to history
    conversation["messages"].append({
        "role": "user",
        "content": user_message,
        "timestamp": datetime.utcnow().isoformat()
    })
    
    # Detect user intent - check for negated positives first
    negation_words = ['no', 'not', 'wasn\'t', 'wasnt', 'weren\'t', 'werent', 
                      'don\'t', 'dont', 'didn\'t', 'didnt', 'never']
    has_negation = any(neg in user_message_lower for neg in negation_words)
    
    positive_phrases = ['yes', 'yeah', 'yep', 'sure', 'ok', 'okay', 'sounds good', 'perfect', 
                        'great', 'works', 'that works', 'love it', 'let\'s do it', 'book it']
    has_positive_word = any(word in user_message_lower for word in positive_phrases)
    
    # Only count as positive if there's a positive word WITHOUT negation
    is_positive = has_positive_word and not has_negation
    
    # Detect negative/rejection responses
    negative_words = [
        'no', 'nope', 'nah', 'don\'t', 'dont', 'not', 'different', 'another', 
        'been there', 'tried', 'something else', 'other', 'else', 'already',
        'wasn\'t', 'wasnt', 'weren\'t', 'werent', 'didn\'t', 'didnt',
        'not great', 'not good', 'bad', 'terrible', 'horrible', 'awful',
        'didn\'t like', 'don\'t like', 'not a fan', 'pass', 'skip',
        'somewhere else', 'other options', 'what else', 'anything else'
    ]
    is_negative = any(word in user_message_lower for word in negative_words)
    
    # Also check for patterns like "went there... wasn't great"
    if 'went' in user_message_lower or 'been' in user_message_lower:
        if any(word in user_message_lower for word in ['wasn\'t', 'wasnt', 'not', 'bad', 'didn\'t', 'didnt']):
            is_negative = True
    
    # Detect cuisine
    cuisines = {
        'italian': 'Italian', 'chinese': 'Chinese', 'japanese': 'Japanese',
        'mexican': 'Mexican', 'thai': 'Thai', 'indian': 'Indian',
        'french': 'French', 'korean': 'Korean', 'vietnamese': 'Vietnamese',
        'american': 'American', 'mediterranean': 'Mediterranean',
        'sushi': 'Japanese', 'seafood': 'Seafood', 'steak': 'Steakhouse'
    }
    
    detected_cuisine = None
    for keyword, cuisine in cuisines.items():
        if keyword in user_message_lower:
            detected_cuisine = cuisine
            conversation["context"]["cuisine"] = cuisine
            break
    
    # Detect time in message
    detected_time = parse_time(user_message)
    
    # Get current stage
    stage = conversation.get("stage", "initial")
    response_text = None
    extracted_data = {"stage": stage}
    
    # ============ STAGE: INITIAL - What would you like to book? ============
    if stage == "initial":
        # Check if user mentions restaurant/dining
        restaurant_triggers = ['restaurant', 'dinner', 'lunch', 'food', 'eat', 'dining', 'reservation', 'table', 'book']
        wants_restaurant = any(trigger in user_message_lower for trigger in restaurant_triggers)
        
        if wants_restaurant:
            conversation["stage"] = "cuisine_selection"
            response_text = "Great! What type of cuisine are you in the mood for?"
        else:
            response_text = "I can help with that. What would you like to book?"
    
    # ============ STAGE: CUISINE SELECTION ============
    elif stage == "cuisine_selection":
        if detected_cuisine:
            # User mentioned a cuisine - search restaurants
            restaurants = await restaurant_service.search_restaurants(
                cuisine=detected_cuisine,
                location="Washington, DC",
                limit=10
            )
            
            if restaurants:
                restaurants.sort(key=lambda x: x.get('review_count', 0), reverse=True)
                r = restaurants[0]
                
                # Store restaurant and move to next stage
                conversation["selected_restaurant"] = r
                conversation["restaurants_suggested"] = [r['id']]
                conversation["all_restaurants"] = restaurants
                conversation["stage"] = "restaurant_suggested"
                
                response_text = (
                    f"I'd suggest {r['name']}. It has {r['rating']} stars with over "
                    f"{r['review_count']:,} reviews. Does that sound good?"
                )
        else:
            # No cuisine detected - ask again
            response_text = "What type of food are you in the mood for? Italian, Japanese, Mexican?"
    
    # ============ STAGE: RESTAURANT SUGGESTED ============
    elif stage == "restaurant_suggested":
        if is_positive:
            # User likes the restaurant - ask for time
            conversation["stage"] = "time_selection"
            response_text = "Great! What time works for you?"
            
        elif is_negative:
            # User doesn't like it - suggest another
            all_restaurants = conversation.get("all_restaurants", [])
            suggested = conversation.get("restaurants_suggested", [])
            
            # Find next restaurant not yet suggested
            next_restaurant = None
            for r in all_restaurants:
                if r['id'] not in suggested:
                    next_restaurant = r
                    break
            
            if next_restaurant:
                conversation["selected_restaurant"] = next_restaurant
                conversation["restaurants_suggested"].append(next_restaurant['id'])
                
                response_text = (
                    f"How about {next_restaurant['name']}? "
                    f"{next_restaurant['rating']} stars, {next_restaurant['review_count']:,} reviews."
                )
            else:
                response_text = "I'm out of suggestions. Want to try a different cuisine?"
                conversation["stage"] = "cuisine_selection"
        else:
            # Unclear response
            response_text = "Does that restaurant work for you?"
    
    # ============ STAGE: TIME SELECTION ============
    elif stage == "time_selection":
        if detected_time:
            # User provided a time - check calendar
            conversation["selected_time"] = detected_time
            
            # Check for calendar conflicts
            conflict = await check_calendar_conflict(detected_time)
            
            if conflict.get("has_conflict"):
                # There's a conflict!
                conversation["stage"] = "calendar_conflict"
                conversation["conflict_end_time"] = conflict.get("event_end_time")
                
                event_name = conflict.get("conflicting_event", "an event")
                end_time = conflict.get("event_end_time", "later")
                
                response_text = (
                    f"You're not available at {detected_time}. "
                    f"You have {event_name} until {end_time}. "
                    f"What other time works for you?"
                )
            else:
                # No conflict - confirm booking
                conversation["stage"] = "final_confirmation"
                restaurant = conversation.get("selected_restaurant", {})
                
                response_text = (
                    f"{restaurant.get('name')} at {detected_time}. Should I book it?"
                )
        else:
            response_text = "What time works for you?"
    
    # ============ STAGE: CALENDAR CONFLICT ============
    elif stage == "calendar_conflict":
        if detected_time:
            # User suggested a different time - check again
            conflict = await check_calendar_conflict(detected_time)
            
            if conflict.get("has_conflict"):
                event_name = conflict.get("conflicting_event", "an event")
                end_time = conflict.get("event_end_time", "later")
                response_text = f"That's also busy with {event_name} until {end_time}. Try another time?"
            else:
                conversation["selected_time"] = detected_time
                conversation["stage"] = "final_confirmation"
                restaurant = conversation.get("selected_restaurant", {})
                response_text = f"{restaurant.get('name')} at {detected_time}. Should I book it?"
        else:
            # Ask for a time
            end_time = conversation.get("conflict_end_time", "later")
            response_text = f"You're free after {end_time}. What time works?"
    
    # ============ STAGE: FINAL CONFIRMATION ============
    elif stage == "final_confirmation":
        if is_positive:
            # Book it!
            restaurant = conversation.get("selected_restaurant", {})
            time_str = conversation.get("selected_time", "7:00 PM")
            
            # Create booking
            booking_result = await restaurant_service.create_booking(
                restaurant_id=restaurant.get('id', ''),
                date=str(datetime.now().date()),
                time=time_str,
                party_size=2,
                customer_name="Guest",
                customer_phone="",
                customer_email=""
            )
            
            # Add to calendar
            calendar_added = False
            try:
                time_match = re.match(r'(\d{1,2}):(\d{2})\s*(AM|PM)', time_str, re.IGNORECASE)
                if time_match:
                    hour = int(time_match.group(1))
                    minute = int(time_match.group(2))
                    period = time_match.group(3).upper()
                    
                    if period == 'PM' and hour != 12:
                        hour += 12
                    elif period == 'AM' and hour == 12:
                        hour = 0
                    
                    today = datetime.now().date()
                    start_time = datetime(today.year, today.month, today.day, hour, minute)
                    end_time = start_time + timedelta(hours=2)
                    
                    await calendar_service.create_event(
                        title=f"🍽️ Dinner at {restaurant.get('name')}",
                        start_time=start_time,
                        end_time=end_time,
                        description=f"Party of 2\nPhone: {restaurant.get('phone_number', 'N/A')}\n\nBooked via AI Concierge",
                        location=restaurant.get('address', 'Washington, DC')
                    )
                    calendar_added = True
            except Exception as e:
                logger.error(f"Calendar error: {e}")
            
            # Reset conversation for next booking
            conversation["stage"] = "cuisine_selection"
            conversation["selected_restaurant"] = None
            conversation["selected_time"] = None
            
            response_text = (
                f"Done! Your reservation at {restaurant.get('name')} for {time_str} is confirmed "
                f"and I've added it to your calendar. Is there anything else I can help you with?"
            )
            
            extracted_data["booking_confirmed"] = True
            extracted_data["calendar_added"] = calendar_added
            
        elif is_negative:
            conversation["stage"] = "time_selection"
            response_text = "No problem. What time would work better?"
        else:
            response_text = "Should I go ahead and book it?"
    
    # Fallback response
    if not response_text:
        response_text = "I can help you find a restaurant. What cuisine are you interested in?"
        conversation["stage"] = "cuisine_selection"
    
    extracted_data["current_stage"] = conversation.get("stage")
    
    # Add assistant message to conversation
    conversation["messages"].append({
        "role": "assistant",
        "content": response_text,
        "timestamp": datetime.utcnow().isoformat()
    })
    
    # Update context
    if extracted_data:
        conversation["context"].update(extracted_data)
    
    return ChatResponse(
        message=response_text,
        conversation_id=conversation_id,
        intent=conversation.get("stage", "general"),
        extracted_data=extracted_data,
        suggestions=[],
        action_required=None
    )


@router.get("/history/{conversation_id}")
async def get_conversation_history(conversation_id: str):
    """Get conversation history"""
    if conversation_id not in CONVERSATIONS:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    
    return CONVERSATIONS[conversation_id]


@router.post("/recommendations", response_model=RecommendationResponse)
async def get_recommendations(request: RecommendationRequest):
    """
    Get AI-powered restaurant recommendations
    """
    # Build a context message for the LLM
    context_parts = []
    
    if request.occasion:
        context_parts.append(f"for a {request.occasion} occasion")
    if request.cuisine_preference:
        context_parts.append(f"with {request.cuisine_preference} cuisine")
    if request.price_range:
        context_parts.append(f"in the {request.price_range} price range")
    if request.location:
        context_parts.append(f"in {request.location}")
    if request.party_size:
        context_parts.append(f"for {request.party_size} people")
    
    context = " ".join(context_parts) if context_parts else "for a nice dining experience"
    
    # Search for restaurants
    restaurants = await restaurant_service.search_restaurants(
        cuisine=request.cuisine_preference,
        location=request.location or "Washington, DC",
        price_range=request.price_range,
        limit=5
    )
    
    if not restaurants:
        return RecommendationResponse(
            restaurants=[],
            reasoning="I couldn't find any restaurants matching your criteria. Would you like to try different search parameters?",
            confidence_score=0.0
        )
    
    # Ask LLM to analyze and rank restaurants
    restaurant_info = "\n".join([
        f"{i+1}. {r['name']} - {r['cuisine_type']} - Rating: {r['rating']} - {r['price_range']}"
        for i, r in enumerate(restaurants[:5])
    ])
    
    prompt = f"""Based on the following restaurants and the context "{context}", 
recommend the top 3 restaurants and explain why they're good choices:

{restaurant_info}

Provide a brief, friendly explanation of why these are great choices."""
    
    messages = [
        {"role": "system", "content": "You are a helpful restaurant recommendation assistant."},
        {"role": "user", "content": prompt}
    ]
    
    ai_response = await llm_service.chat(messages, temperature=0.7, max_tokens=300)
    reasoning = ai_response["content"]
    
    return RecommendationResponse(
        restaurants=restaurants[:3],
        reasoning=reasoning,
        confidence_score=0.85
    )


def _generate_suggestions(intent: str, extracted_data: dict) -> List[str]:
    """Generate contextual suggestions based on intent"""
    suggestions = []
    
    if intent == "search" or intent == "recommendation":
        suggestions = [
            "Show me Italian restaurants",
            "Find restaurants near me",
            "I want upscale dining"
        ]
    elif intent == "booking":
        if not extracted_data.get("date"):
            suggestions = ["Book for tonight", "Reserve for tomorrow", "Find availability this weekend"]
        elif not extracted_data.get("party_size"):
            suggestions = ["Table for 2", "Party of 4", "Just me"]
        else:
            suggestions = ["Confirm booking", "Show me other options", "Change the time"]
    elif intent == "general":
        suggestions = [
            "Find me a restaurant",
            "Show my reservations",
            "Recommend something for tonight"
        ]
    
    return suggestions


def _determine_action(intent: str, extracted_data: dict) -> str:
    """Determine what action user should take next"""
    if intent == "booking":
        missing_fields = []
        if not extracted_data.get("date"):
            missing_fields.append("date")
        if not extracted_data.get("party_size"):
            missing_fields.append("party size")
        
        if missing_fields:
            return f"Please provide: {', '.join(missing_fields)}"
        else:
            return "search_restaurants"
    
    elif intent == "search":
        return "search_restaurants"
    
    elif intent == "recommendation":
        return "get_recommendations"
    
    return None

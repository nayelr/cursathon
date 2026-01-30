"""
Restaurant Service - Integrates with Yelp and Google Places APIs
"""
import logging
import requests
from typing import List, Dict, Optional
import googlemaps

from app.core.config import settings

logger = logging.getLogger(__name__)


class RestaurantService:
    def __init__(self):
        self.yelp_api_key = settings.YELP_API_KEY
        self.google_places_key = settings.GOOGLE_PLACES_API_KEY
        self.mock_mode = settings.MOCK_RESTAURANT_API
        
        # Initialize Google Maps client if key is available
        if self.google_places_key:
            try:
                self.gmaps = googlemaps.Client(key=self.google_places_key)
            except:
                self.gmaps = None
        else:
            self.gmaps = None
    
    async def search_restaurants(
        self,
        query: Optional[str] = None,
        cuisine: Optional[str] = None,
        location: str = "Washington, DC",
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        price_range: Optional[str] = None,
        radius_miles: float = 5.0,
        limit: int = 20
    ) -> List[Dict]:
        """
        Search for restaurants using Yelp API (primary) or Google Places (fallback)
        """
        if self.mock_mode or not (self.yelp_api_key or self.google_places_key):
            return self._get_mock_restaurants(cuisine, location)
        
        # Try Yelp first
        if self.yelp_api_key:
            try:
                return await self._search_yelp(
                    query, cuisine, location, latitude, longitude, price_range, radius_miles, limit
                )
            except Exception as e:
                logger.error(f"Yelp API error: {e}")
        
        # Fallback to Google Places
        if self.gmaps:
            try:
                return await self._search_google_places(
                    query, cuisine, location, latitude, longitude, radius_miles, limit
                )
            except Exception as e:
                logger.error(f"Google Places API error: {e}")
        
        # Final fallback to mock data
        return self._get_mock_restaurants(cuisine, location)
    
    async def _search_yelp(
        self,
        query: Optional[str],
        cuisine: Optional[str],
        location: str,
        latitude: Optional[float],
        longitude: Optional[float],
        price_range: Optional[str],
        radius_miles: float,
        limit: int
    ) -> List[Dict]:
        """Search using Yelp Fusion API"""
        url = "https://api.yelp.com/v3/businesses/search"
        headers = {"Authorization": f"Bearer {self.yelp_api_key}"}
        
        # Build search parameters
        params = {
            "limit": limit,
            "radius": int(radius_miles * 1609.34),  # Convert miles to meters
            "categories": "restaurants"
        }
        
        # Location
        if latitude and longitude:
            params["latitude"] = latitude
            params["longitude"] = longitude
        else:
            params["location"] = location
        
        # Search term
        if query:
            params["term"] = query
        elif cuisine:
            params["term"] = cuisine
        
        # Price filter (Yelp uses 1-4)
        if price_range:
            price_map = {
                "budget": "1,2",
                "moderate": "2,3",
                "upscale": "3,4",
                "fine_dining": "4"
            }
            params["price"] = price_map.get(price_range, "1,2,3,4")
        
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        
        data = response.json()
        restaurants = []
        
        for business in data.get("businesses", []):
            restaurant = {
                "id": business.get("id"),
                "name": business.get("name"),
                "cuisine_type": ", ".join([cat["title"] for cat in business.get("categories", [])]),
                "rating": business.get("rating"),
                "review_count": business.get("review_count"),
                "price_range": business.get("price", "$$"),
                "phone_number": business.get("phone"),
                "address": ", ".join(business.get("location", {}).get("display_address", [])),
                "city": business.get("location", {}).get("city"),
                "latitude": business.get("coordinates", {}).get("latitude"),
                "longitude": business.get("coordinates", {}).get("longitude"),
                "photos": business.get("photos", []),
                "yelp_id": business.get("id"),
                "url": business.get("url")
            }
            restaurants.append(restaurant)
        
        return restaurants
    
    async def _search_google_places(
        self,
        query: Optional[str],
        cuisine: Optional[str],
        location: str,
        latitude: Optional[float],
        longitude: Optional[float],
        radius_miles: float,
        limit: int
    ) -> List[Dict]:
        """Search using Google Places API"""
        search_query = query or cuisine or "restaurant"
        
        if latitude and longitude:
            # Use nearby search
            results = self.gmaps.places_nearby(
                location=(latitude, longitude),
                radius=radius_miles * 1609.34,
                keyword=search_query,
                type="restaurant"
            )
        else:
            # Use text search
            results = self.gmaps.places(
                query=f"{search_query} restaurant in {location}",
                type="restaurant"
            )
        
        restaurants = []
        for place in results.get("results", [])[:limit]:
            # Get additional details
            place_id = place.get("place_id")
            details = self.gmaps.place(place_id=place_id).get("result", {})
            
            restaurant = {
                "id": place_id,
                "name": place.get("name"),
                "cuisine_type": ", ".join(place.get("types", [])),
                "rating": place.get("rating"),
                "review_count": place.get("user_ratings_total", 0),
                "price_range": "$" * place.get("price_level", 2),
                "phone_number": details.get("formatted_phone_number"),
                "address": details.get("formatted_address"),
                "latitude": place.get("geometry", {}).get("location", {}).get("lat"),
                "longitude": place.get("geometry", {}).get("location", {}).get("lng"),
                "photos": [photo.get("photo_reference") for photo in place.get("photos", [])[:5]],
                "google_place_id": place_id,
                "url": details.get("website")
            }
            restaurants.append(restaurant)
        
        return restaurants
    
    def _get_mock_restaurants(self, cuisine: Optional[str], location: str) -> List[Dict]:
        """Return mock restaurant data for demo"""
        mock_restaurants = [
            {
                "id": "mock-1",
                "name": "Bella Italia",
                "cuisine_type": "Italian",
                "description": "Authentic Italian cuisine with a modern twist",
                "rating": 4.5,
                "review_count": 234,
                "price_range": "$$$",
                "phone_number": "(202) 555-0101",
                "address": "123 Main St, Washington, DC 20001",
                "city": "Washington",
                "latitude": 38.9072,
                "longitude": -77.0369,
                "photos": ["https://images.unsplash.com/photo-1555396273-367ea4eb4db5"],
                "amenities": ["outdoor seating", "reservations", "full bar"]
            },
            {
                "id": "mock-2",
                "name": "Sakura Sushi Bar",
                "cuisine_type": "Japanese",
                "description": "Fresh sushi and traditional Japanese dishes",
                "rating": 4.7,
                "review_count": 456,
                "price_range": "$$$$",
                "phone_number": "(202) 555-0102",
                "address": "456 K Street NW, Washington, DC 20001",
                "city": "Washington",
                "latitude": 38.9027,
                "longitude": -77.0364,
                "photos": ["https://images.unsplash.com/photo-1579584425555-c3ce17fd4351"],
                "amenities": ["reservations", "omakase menu", "sake bar"]
            },
            {
                "id": "mock-3",
                "name": "The French Corner",
                "cuisine_type": "French",
                "description": "Elegant French dining experience",
                "rating": 4.8,
                "review_count": 312,
                "price_range": "$$$$",
                "phone_number": "(202) 555-0103",
                "address": "789 Connecticut Ave, Washington, DC 20006",
                "city": "Washington",
                "latitude": 38.9047,
                "longitude": -77.0405,
                "photos": ["https://images.unsplash.com/photo-1414235077428-338989a2e8c0"],
                "amenities": ["romantic", "wine selection", "prix fixe menu"]
            },
            {
                "id": "mock-4",
                "name": "Taco Fiesta",
                "cuisine_type": "Mexican",
                "description": "Vibrant Mexican flavors and margaritas",
                "rating": 4.3,
                "review_count": 567,
                "price_range": "$$",
                "phone_number": "(202) 555-0104",
                "address": "321 14th Street, Washington, DC 20005",
                "city": "Washington",
                "latitude": 38.8977,
                "longitude": -77.0319,
                "photos": ["https://images.unsplash.com/photo-1565299585323-38d6b0865b47"],
                "amenities": ["outdoor seating", "happy hour", "family-friendly"]
            },
            {
                "id": "mock-5",
                "name": "The Steakhouse",
                "cuisine_type": "Steakhouse",
                "description": "Premium cuts and classic sides",
                "rating": 4.6,
                "review_count": 890,
                "price_range": "$$$$",
                "phone_number": "(202) 555-0105",
                "address": "555 Pennsylvania Ave, Washington, DC 20004",
                "city": "Washington",
                "latitude": 38.8935,
                "longitude": -77.0247,
                "photos": ["https://images.unsplash.com/photo-1544025162-d76694265947"],
                "amenities": ["business dining", "private rooms", "extensive wine list"]
            }
        ]
        
        # Filter by cuisine if specified
        if cuisine:
            mock_restaurants = [
                r for r in mock_restaurants 
                if cuisine.lower() in r["cuisine_type"].lower()
            ]
        
        return mock_restaurants
    
    async def get_restaurant_details(self, restaurant_id: str) -> Optional[Dict]:
        """Get detailed information about a specific restaurant including booking info"""
        if self.mock_mode:
            mock_data = self._get_mock_restaurants(None, "Washington, DC")
            return next((r for r in mock_data if r["id"] == restaurant_id), None)
        
        # Get from Yelp
        if self.yelp_api_key:
            try:
                url = f"https://api.yelp.com/v3/businesses/{restaurant_id}"
                headers = {"Authorization": f"Bearer {self.yelp_api_key}"}
                response = requests.get(url, headers=headers)
                response.raise_for_status()
                
                business = response.json()
                
                # Extract reservation info if available
                reservation_url = None
                if "attributes" in business:
                    reservation_url = business.get("attributes", {}).get("reservation_url")
                
                # Some businesses have transactions that include reservations
                transactions = business.get("transactions", [])
                supports_reservation = "restaurant_reservation" in transactions
                
                return {
                    "id": business.get("id"),
                    "name": business.get("name"),
                    "cuisine_type": ", ".join([cat["title"] for cat in business.get("categories", [])]),
                    "rating": business.get("rating"),
                    "review_count": business.get("review_count"),
                    "price_range": business.get("price", "$$"),
                    "phone_number": business.get("display_phone") or business.get("phone"),
                    "address": ", ".join(business.get("location", {}).get("display_address", [])),
                    "city": business.get("location", {}).get("city"),
                    "latitude": business.get("coordinates", {}).get("latitude"),
                    "longitude": business.get("coordinates", {}).get("longitude"),
                    "photos": business.get("photos", []),
                    "yelp_url": business.get("url"),
                    "reservation_url": reservation_url,
                    "supports_reservation": supports_reservation,
                    "hours": business.get("hours", []),
                    "is_open_now": business.get("hours", [{}])[0].get("is_open_now") if business.get("hours") else None
                }
            except Exception as e:
                logger.error(f"Error getting Yelp business details: {e}")
        
        return None
    
    async def check_availability(self, restaurant_id: str, date: str, party_size: int) -> Dict:
        """
        Check availability for a restaurant (mock for demo)
        In production, this would integrate with OpenTable/Resy API
        """
        # Get restaurant details first
        restaurant = await self.get_restaurant_details(restaurant_id)
        
        if not restaurant:
            return {
                "available": False,
                "message": "Restaurant not found",
                "time_slots": []
            }
        
        # Generate mock availability slots
        import random
        from datetime import datetime, timedelta
        
        base_times = ["5:00 PM", "5:30 PM", "6:00 PM", "6:30 PM", "7:00 PM", 
                      "7:30 PM", "8:00 PM", "8:30 PM", "9:00 PM"]
        
        # Randomly select available slots (simulate real availability)
        available_slots = random.sample(base_times, k=random.randint(3, 7))
        available_slots.sort()
        
        return {
            "available": True,
            "restaurant_name": restaurant.get("name"),
            "restaurant_id": restaurant_id,
            "date": date,
            "party_size": party_size,
            "time_slots": available_slots,
            "yelp_url": restaurant.get("yelp_url"),
            "reservation_url": restaurant.get("reservation_url"),
            "phone": restaurant.get("phone_number"),
            "message": f"Found {len(available_slots)} available time slots at {restaurant.get('name')} for {party_size} people on {date}"
        }
    
    async def create_booking(self, restaurant_id: str, date: str, time: str, party_size: int, 
                            customer_name: str, customer_phone: str, customer_email: str) -> Dict:
        """
        Create a mock booking (demo purposes)
        Returns booking confirmation with real restaurant details
        """
        import uuid
        from datetime import datetime
        
        restaurant = await self.get_restaurant_details(restaurant_id)
        
        if not restaurant:
            return {
                "success": False,
                "message": "Restaurant not found"
            }
        
        # Generate confirmation
        confirmation_code = f"DC{uuid.uuid4().hex[:8].upper()}"
        
        return {
            "success": True,
            "confirmation_code": confirmation_code,
            "restaurant_name": restaurant.get("name"),
            "restaurant_address": restaurant.get("address"),
            "restaurant_phone": restaurant.get("phone_number"),
            "date": date,
            "time": time,
            "party_size": party_size,
            "customer_name": customer_name,
            "yelp_url": restaurant.get("yelp_url"),
            "reservation_url": restaurant.get("reservation_url"),
            "message": f"Reservation confirmed at {restaurant.get('name')} for {party_size} on {date} at {time}. Confirmation: {confirmation_code}",
            "note": "This is a demo booking. For real reservations, please call the restaurant or use the Yelp reservation link."
        }


# Singleton instance
restaurant_service = RestaurantService()

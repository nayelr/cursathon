# API Examples & Testing Guide

This document provides practical examples for testing the AI Concierge Service API.

## Base URL
```
http://localhost:8000
```

## Authentication Flow

### 1. Register a New User
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "secure123",
    "full_name": "John Doe",
    "phone_number": "+12025550123"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "uuid-here",
    "email": "user@example.com",
    "full_name": "John Doe",
    "phone_number": "+12025550123",
    "is_active": true,
    "created_at": "2024-01-01T00:00:00"
  }
}
```

### 2. Login
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "secure123"
  }'
```

## Chat / Conversation Flow

### 1. Start a Conversation
```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I want to find a romantic Italian restaurant for tomorrow at 7 PM"
  }'
```

**Response:**
```json
{
  "message": "I'd love to help you find the perfect romantic Italian restaurant! Let me search for some great options for tomorrow at 7 PM. How many people will be joining you?",
  "conversation_id": "conv-uuid-123",
  "intent": "booking",
  "extracted_data": {
    "intent": "booking",
    "cuisine": "Italian",
    "occasion": "romantic",
    "time": "7 PM",
    "date": "tomorrow"
  },
  "suggestions": [
    "Table for 2",
    "Party of 4",
    "Just me"
  ],
  "action_required": "Please provide: party size"
}
```

### 2. Continue Conversation
```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Table for 2",
    "conversation_id": "conv-uuid-123"
  }'
```

### 3. Get Conversation History
```bash
curl -X GET "http://localhost:8000/api/v1/chat/history/conv-uuid-123"
```

## Restaurant Search

### 1. Search by Cuisine
```bash
curl -X GET "http://localhost:8000/api/v1/restaurants/search?cuisine=Italian&location=Washington,%20DC&limit=10"
```

### 2. Search by Query
```bash
curl -X GET "http://localhost:8000/api/v1/restaurants/search?query=romantic%20dinner&price_range=upscale"
```

### 3. Location-Based Search
```bash
curl -X GET "http://localhost:8000/api/v1/restaurants/search?latitude=38.9072&longitude=-77.0369&radius_miles=3"
```

**Response:**
```json
{
  "restaurants": [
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
      "photos": ["https://images.unsplash.com/..."],
      "amenities": ["outdoor seating", "reservations", "full bar"]
    }
  ],
  "total": 5,
  "page": 1
}
```

### 4. Get Restaurant Details
```bash
curl -X GET "http://localhost:8000/api/v1/restaurants/mock-1"
```

## AI Recommendations

### Get Personalized Recommendations
```bash
curl -X POST "http://localhost:8000/api/v1/chat/recommendations" \
  -H "Content-Type: application/json" \
  -d '{
    "occasion": "anniversary",
    "cuisine_preference": "Italian",
    "price_range": "upscale",
    "location": "Washington, DC",
    "party_size": 2,
    "date": "tomorrow"
  }'
```

**Response:**
```json
{
  "restaurants": [
    {
      "id": "mock-1",
      "name": "Bella Italia",
      "cuisine_type": "Italian",
      "rating": 4.5,
      "price_range": "$$$"
    }
  ],
  "reasoning": "For your anniversary dinner, I recommend Bella Italia because it offers an intimate, romantic atmosphere with authentic Italian cuisine. The restaurant has excellent reviews (4.5 stars) and is known for its cozy ambiance and attentive service, making it perfect for special occasions.",
  "confidence_score": 0.85
}
```

## Booking Management

### 1. Create a Booking
```bash
curl -X POST "http://localhost:8000/api/v1/bookings" \
  -H "Content-Type: application/json" \
  -d '{
    "restaurant_id": "mock-1",
    "booking_date": "2024-02-01T19:00:00",
    "party_size": 2,
    "special_requests": "Window seat if possible",
    "occasion": "anniversary"
  }'
```

**Response:**
```json
{
  "id": "booking-uuid-123",
  "user_id": "demo-user-id",
  "restaurant_id": "mock-1",
  "booking_date": "2024-02-01T19:00:00",
  "party_size": 2,
  "status": "confirmed",
  "special_requests": "Window seat if possible",
  "occasion": "anniversary",
  "confirmation_code": "ABC12345",
  "created_at": "2024-01-30T12:00:00",
  "restaurant": {
    "id": "mock-1",
    "name": "Bella Italia",
    "address": "123 Main St, Washington, DC 20001"
  }
}
```

### 2. List User Bookings
```bash
curl -X GET "http://localhost:8000/api/v1/bookings?upcoming_only=true"
```

### 3. Get Booking Details
```bash
curl -X GET "http://localhost:8000/api/v1/bookings/booking-uuid-123"
```

### 4. Update Booking
```bash
curl -X PUT "http://localhost:8000/api/v1/bookings/booking-uuid-123" \
  -H "Content-Type: application/json" \
  -d '{
    "booking_date": "2024-02-01T20:00:00",
    "party_size": 3
  }'
```

### 5. Cancel Booking
```bash
curl -X DELETE "http://localhost:8000/api/v1/bookings/booking-uuid-123"
```

### 6. Check Availability
```bash
curl -X GET "http://localhost:8000/api/v1/bookings/mock-1/availability?date=2024-02-01T19:00:00&party_size=2"
```

**Response:**
```json
{
  "available": true,
  "available_times": [
    "2024-02-01T17:00:00",
    "2024-02-01T17:30:00",
    "2024-02-01T18:00:00",
    "2024-02-01T19:00:00",
    "2024-02-01T20:00:00"
  ],
  "message": "This restaurant has availability!"
}
```

## User Profile & Preferences

### 1. Get Current User
```bash
curl -X GET "http://localhost:8000/api/v1/users/me" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 2. Update Profile
```bash
curl -X PUT "http://localhost:8000/api/v1/users/me" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "full_name": "John Smith",
    "phone_number": "+12025550199"
  }'
```

### 3. Get User Preferences
```bash
curl -X GET "http://localhost:8000/api/v1/users/preferences" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 4. Update Preferences
```bash
curl -X PUT "http://localhost:8000/api/v1/users/preferences" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "favorite_cuisines": ["Italian", "Japanese", "French"],
    "dietary_restrictions": ["vegetarian"],
    "price_preference": "moderate",
    "preferred_neighborhoods": ["Downtown", "Georgetown"]
  }'
```

## Complete User Journey Example

### Step 1: User asks for restaurant
```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Find me a romantic Italian restaurant for tonight at 8 PM for 2 people"
  }'
```

### Step 2: Search restaurants based on conversation
```bash
curl -X GET "http://localhost:8000/api/v1/restaurants/search?cuisine=Italian&location=Washington,%20DC"
```

### Step 3: Get AI recommendations
```bash
curl -X POST "http://localhost:8000/api/v1/chat/recommendations" \
  -H "Content-Type: application/json" \
  -d '{
    "occasion": "romantic",
    "cuisine_preference": "Italian",
    "party_size": 2
  }'
```

### Step 4: User selects restaurant and confirms
```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Book Bella Italia for me",
    "conversation_id": "conv-uuid-123"
  }'
```

### Step 5: Create the booking
```bash
curl -X POST "http://localhost:8000/api/v1/bookings" \
  -H "Content-Type: application/json" \
  -d '{
    "restaurant_id": "mock-1",
    "booking_date": "2024-01-30T20:00:00",
    "party_size": 2,
    "occasion": "romantic"
  }'
```

### Step 6: Receive confirmation
*System sends SMS notification via Twilio (if configured)*

## Testing with Postman

Import this collection URL:
```
http://localhost:8000/openapi.json
```

Or use the Swagger UI at:
```
http://localhost:8000/docs
```

## Testing with Python

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# Register user
response = requests.post(f"{BASE_URL}/auth/register", json={
    "email": "test@example.com",
    "password": "secure123",
    "full_name": "Test User"
})
token = response.json()["access_token"]

# Chat with AI
response = requests.post(f"{BASE_URL}/chat", json={
    "message": "Find me Italian restaurants"
})
print(response.json())

# Search restaurants
response = requests.get(f"{BASE_URL}/restaurants/search", params={
    "cuisine": "Italian",
    "location": "Washington, DC"
})
print(response.json())

# Create booking
response = requests.post(f"{BASE_URL}/bookings", json={
    "restaurant_id": "mock-1",
    "booking_date": "2024-02-01T19:00:00",
    "party_size": 2
})
print(response.json())
```

## Testing with JavaScript/Fetch

```javascript
const BASE_URL = "http://localhost:8000/api/v1";

// Chat with AI
async function chat(message) {
  const response = await fetch(`${BASE_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message })
  });
  return await response.json();
}

// Search restaurants
async function searchRestaurants(cuisine) {
  const response = await fetch(
    `${BASE_URL}/restaurants/search?cuisine=${cuisine}&location=Washington, DC`
  );
  return await response.json();
}

// Create booking
async function createBooking(bookingData) {
  const response = await fetch(`${BASE_URL}/bookings`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(bookingData)
  });
  return await response.json();
}

// Usage
chat("Find me Italian restaurants").then(console.log);
searchRestaurants("Italian").then(console.log);
```

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message here"
}
```

Common status codes:
- `400` - Bad Request (invalid input)
- `401` - Unauthorized (missing/invalid token)
- `404` - Not Found (resource doesn't exist)
- `500` - Internal Server Error

## Rate Limiting

Default: 60 requests per minute per IP

Response headers:
```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 59
X-RateLimit-Reset: 1643644800
```

## WebSocket Support (Coming Soon)

Real-time chat updates via WebSocket:
```javascript
const ws = new WebSocket("ws://localhost:8000/ws/chat");
ws.onmessage = (event) => {
  console.log("Message:", JSON.parse(event.data));
};
```

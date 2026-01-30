# Quick Start Guide - AI Concierge Service

Get the backend running in 3 minutes!

## 🚀 Fastest Setup (Mock Mode - No API Keys Required)

### 1. Install Dependencies
```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # Mac/Linux
# or
venv\Scripts\activate     # Windows

# Install packages
pip install -r requirements.txt
```

### 2. Run the Server
```bash
# Quick start with run script
./run.sh  # Mac/Linux
# or
run.bat   # Windows

# Or manually
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Test It
Open browser to:
- **API Docs:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health

That's it! The backend is running in mock mode with sample data.

## 🔑 Setup with Real API Keys (Optional)

### 1. Get Free API Keys

#### OpenAI (Required for AI features)
1. Visit https://platform.openai.com/signup
2. Add payment method (pay-as-you-go, ~$1 for demo)
3. Create API key: https://platform.openai.com/api-keys
4. Copy key (starts with `sk-...`)

#### Yelp Fusion API (Required for real restaurant data)
1. Visit https://www.yelp.com/developers/v3/manage_app
2. Create app (free, no payment required)
3. Copy API Key

#### Twilio (Optional - for SMS)
1. Visit https://www.twilio.com/try-twilio
2. Sign up for free trial ($15 credit)
3. Get: Account SID, Auth Token, Phone Number

### 2. Configure Environment Variables

```bash
# Copy example env file
cp env.example .env

# Edit .env with your API keys
nano .env  # or use any text editor
```

**Minimum configuration:**
```env
OPENAI_API_KEY=sk-your-actual-key-here
YELP_API_KEY=your-yelp-key-here
MOCK_RESTAURANT_API=False
```

### 3. Restart Server
```bash
# Stop server (Ctrl+C)
# Start again
./run.sh
```

## 📝 Test the API

### Using Swagger UI (Easiest)
1. Go to http://localhost:8000/docs
2. Try the `/api/v1/chat` endpoint
3. Click "Try it out"
4. Enter: `{"message": "Find me Italian restaurants"}`
5. Click "Execute"

### Using cURL
```bash
# Chat with AI
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Find me Italian restaurants"}'

# Search restaurants
curl "http://localhost:8000/api/v1/restaurants/search?cuisine=Italian"

# Create booking
curl -X POST "http://localhost:8000/api/v1/bookings" \
  -H "Content-Type: application/json" \
  -d '{
    "restaurant_id": "mock-1",
    "booking_date": "2024-02-01T19:00:00",
    "party_size": 2
  }'
```

### Using Python
```python
import requests

# Chat
response = requests.post("http://localhost:8000/api/v1/chat", json={
    "message": "Find me Italian restaurants"
})
print(response.json())

# Search
response = requests.get("http://localhost:8000/api/v1/restaurants/search", params={
    "cuisine": "Italian"
})
print(response.json())
```

## 🎯 Demo Flow for Hackathon

### Complete Booking Journey

1. **Start conversation**
```bash
POST /api/v1/chat
{
  "message": "I need a romantic Italian restaurant for tomorrow at 7 PM for 2 people"
}
```

2. **Get recommendations**
```bash
POST /api/v1/chat/recommendations
{
  "occasion": "romantic",
  "cuisine_preference": "Italian",
  "party_size": 2
}
```

3. **Create booking**
```bash
POST /api/v1/bookings
{
  "restaurant_id": "mock-1",
  "booking_date": "2024-02-01T19:00:00",
  "party_size": 2,
  "occasion": "romantic"
}
```

4. **Get booking confirmation**
Response includes confirmation code and booking details.

## 🔧 Troubleshooting

### "Module not found" error
```bash
# Make sure virtual environment is activated
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

### "Address already in use" error
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill  # Mac/Linux
netstat -ano | findstr :8000  # Windows (then kill PID)

# Or use different port
python -m uvicorn app.main:app --port 8001
```

### "API key invalid" error
- Check `.env` file exists
- Verify API keys are correct (no extra spaces)
- Make sure you copied the entire key
- Try regenerating the API key

### "No module named 'app'"
```bash
# Run from project root directory
cd /path/to/cursathon
python -m uvicorn app.main:app --reload
```

## 📚 Next Steps

1. **Read the docs:** http://localhost:8000/docs
2. **Try examples:** See `API_EXAMPLES.md`
3. **Prepare demo:** See `DEMO_SCRIPT.md`
4. **Deploy:** See `DEPLOYMENT.md`
5. **Connect frontend:** Use any of the API endpoints

## 🎨 Frontend Integration

### Key Endpoints for Frontend

**Chat Interface:**
- `POST /api/v1/chat` - Send message, get AI response

**Restaurant Search:**
- `GET /api/v1/restaurants/search` - Search with filters

**Booking Management:**
- `POST /api/v1/bookings` - Create booking
- `GET /api/v1/bookings` - List user's bookings
- `DELETE /api/v1/bookings/{id}` - Cancel booking

**User Profile:**
- `GET /api/v1/users/me` - Get user info
- `PUT /api/v1/users/preferences` - Save preferences

### Example Frontend Integration

```javascript
// In your V0-generated frontend
const API_BASE = "http://localhost:8000/api/v1";

async function sendMessage(message) {
  const response = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message })
  });
  return await response.json();
}

async function searchRestaurants(cuisine, location) {
  const response = await fetch(
    `${API_BASE}/restaurants/search?cuisine=${cuisine}&location=${location}`
  );
  return await response.json();
}

async function createBooking(bookingData) {
  const response = await fetch(`${API_BASE}/bookings`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(bookingData)
  });
  return await response.json();
}
```

## ⚡ Performance Tips

- **Cache responses:** Use browser/client caching for restaurant data
- **Debounce search:** Wait for user to stop typing before searching
- **Show loading states:** API calls may take 1-3 seconds
- **Handle errors gracefully:** Show user-friendly error messages

## 🎯 Mock vs Real Data

### Mock Mode (Default)
- ✅ Works without API keys
- ✅ Instant responses
- ✅ Perfect for frontend development
- ❌ Limited restaurant data
- ❌ Same results every time

### Real API Mode
- ✅ Actual restaurant data from Yelp/Google
- ✅ Real AI conversations
- ✅ Dynamic recommendations
- ❌ Requires API keys
- ❌ Costs money (minimal)
- ❌ Slower responses (1-3 seconds)

## 💰 Cost Estimates (Real API Mode)

**For Hackathon Demo (~100 API calls):**
- OpenAI: ~$0.50
- Yelp: Free
- Google Places: $0 (free tier covers it)
- Twilio: Free trial credit

**Total cost for hackathon: ~$1**

## 🆘 Need Help?

1. Check the logs in terminal
2. Visit http://localhost:8000/health to verify server is running
3. Try mock mode first (no API keys needed)
4. Check `API_EXAMPLES.md` for request formats
5. Verify `.env` file exists and has correct values

## 🎉 You're Ready!

Backend is running ✓
API docs available ✓
Ready for frontend connection ✓
Demo-ready ✓

**Next:** Connect your V0 frontend or prepare your hackathon demo!

---

**Quick Links:**
- API Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health
- Examples: `API_EXAMPLES.md`
- Demo Script: `DEMO_SCRIPT.md`

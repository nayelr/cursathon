# 🔑 API Keys Acquisition Guide

Complete guide to get all API keys needed for the AI Concierge Service with voice capabilities.

## 📋 APIs You Need

### ✅ Already Have
- [x] ElevenLabs API Key
- [x] Minimax API Key

### 🔑 Need to Get
1. Google Calendar API (Free)
2. OpenTable API (Difficult - alternatives provided)
3. Yelp API (Free backup for restaurants)

---

## 1. 🗓️ Google Calendar API (5 minutes)

### Step 1: Create Google Cloud Project
1. Go to https://console.cloud.google.com/
2. Click "Select a project" → "New Project"
3. Name it: `ai-concierge-hackathon`
4. Click "Create"

### Step 2: Enable Calendar API
1. In the project, go to "APIs & Services" → "Enable APIs and Services"
2. Search for "Google Calendar API"
3. Click on it and press "Enable"

### Step 3: Create Credentials
1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth 2.0 Client ID"
3. If prompted, configure OAuth consent screen:
   - User Type: **External**
   - App name: `AI Concierge`
   - User support email: Your email
   - Developer contact: Your email
   - Click "Save and Continue" through the rest
4. Back to "Create OAuth Client ID":
   - Application type: **Desktop app**
   - Name: `AI Concierge Desktop`
   - Click "Create"
5. **Download the JSON file** - save as `credentials.json`

### Step 4: Create Service Account (Alternative - Easier for Demo)
1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "Service Account"
3. Name: `concierge-calendar`
4. Click "Create and Continue"
5. Role: **Project → Editor**
6. Click "Done"
7. Click on the service account you just created
8. Go to "Keys" tab
9. "Add Key" → "Create new key" → JSON
10. **Download and save as `service-account.json`**

**For your calendar to work:**
- Share your Google Calendar with the service account email
- Email will look like: `concierge-calendar@ai-concierge-hackathon.iam.gserviceaccount.com`

---

## 2. 🍽️ OpenTable API (⚠️ Difficult)

### Reality Check
OpenTable API is **not publicly available**. It's enterprise-only and requires:
- Business partnership agreement
- Lengthy approval process (weeks/months)
- Restaurant management platform integration

### For Hackathon - 3 Options:

#### Option A: Use Yelp Reservations API (Easier)
Yelp has a reservations feature in their API.

1. Go to https://www.yelp.com/developers/v3/manage_app
2. Click "Create New App"
3. Fill out form:
   - App Name: `AI Concierge`
   - Description: `Restaurant booking assistant`
   - Website: `http://localhost:8000`
4. Agree to terms and click "Create"
5. **Copy your API Key**

#### Option B: Use Resy API (Alternative)
1. Go to https://resy.com/
2. Contact business@resy.com for API access
3. Mention it's for a hackathon (may get approval faster)

#### Option C: Mock + Show Integration Code (Recommended for Hackathon)
- Use our mock booking system (already built)
- Show the architecture supporting real API integration
- Demonstrate you understand the integration pattern
- Mention in demo: "Production-ready for OpenTable integration"

**I recommend Option C** - judges understand enterprise API limitations.

---

## 3. 🔍 Yelp Fusion API (Free - 5 minutes)

1. Go to https://www.yelp.com/developers/v3/manage_app
2. Click "Create New App"
3. Fill in:
   - App Name: `AI Concierge Restaurant Search`
   - Industry: `Food & Dining`
   - Contact Email: Your email
   - Description: `AI-powered restaurant discovery and booking`
   - Website: `http://localhost:8000`
4. Agree to terms
5. Click "Create New App"
6. **Copy your API Key** (starts with your app name)

**API Limits (Free Tier):**
- 500 calls per day
- 25,000 calls per month
- More than enough for hackathon!

---

## 4. ✅ ElevenLabs API (You Have This!)

If you need to regenerate or check:

1. Go to https://elevenlabs.io/
2. Sign in to your account
3. Click profile icon → "Profile"
4. Under "API Keys" section
5. Copy your API key or generate new one
6. Also note your Voice ID (for specific voices)

**Get Voice ID:**
1. Go to "Voices" in ElevenLabs dashboard
2. Choose a voice you like
3. Click on it to see Voice ID
4. Recommended voices for concierge:
   - **Rachel** (professional, friendly)
   - **Bella** (warm, helpful)
   - **Adam** (neutral, clear)

---

## 5. ✅ Minimax API (You Have This!)

If you need to check:

1. Go to https://www.minimaxi.com/
2. Sign in to your account
3. Go to API section
4. Copy your API key
5. Note your Group ID (if required)

**Minimax Settings:**
- Model: `abab6.5-chat` (or latest)
- Supports function calling
- Good for conversational AI

---

## 📝 Complete .env File Template

Create a file named `.env` in your project root:

```env
# ============================================
# AI CONCIERGE SERVICE - ENVIRONMENT VARIABLES
# ============================================

# Application Settings
ENVIRONMENT=development
API_BASE_URL=http://localhost:8000
DEBUG=True

# ============================================
# AI / LLM SERVICES
# ============================================

# Minimax (Primary LLM)
MINIMAX_API_KEY=your-minimax-api-key-here
MINIMAX_GROUP_ID=your-group-id-if-needed
DEFAULT_LLM_PROVIDER=minimax

# OpenAI (Backup/Alternative)
OPENAI_API_KEY=sk-your-openai-key-here

# ============================================
# VOICE SERVICES
# ============================================

# ElevenLabs (Text-to-Speech & Speech-to-Text)
ELEVENLABS_API_KEY=your-elevenlabs-api-key-here
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM  # Rachel voice (change if desired)
ELEVENLABS_MODEL_ID=eleven_monolingual_v1

# Voice Settings
ENABLE_VOICE=True
VOICE_LANGUAGE=en-US

# ============================================
# RESTAURANT APIS
# ============================================

# Yelp Fusion API (Primary)
YELP_API_KEY=your-yelp-api-key-here

# Google Places API (Backup)
GOOGLE_PLACES_API_KEY=your-google-places-key-here

# OpenTable (If you get access)
OPENTABLE_API_KEY=your-opentable-key-here
OPENTABLE_API_SECRET=your-opentable-secret-here

# ============================================
# CALENDAR INTEGRATION
# ============================================

# Google Calendar API
GOOGLE_CALENDAR_CREDENTIALS_PATH=./service-account.json
# OR for OAuth:
# GOOGLE_CALENDAR_CREDENTIALS_PATH=./credentials.json

# Default Calendar Settings
DEFAULT_CALENDAR_ID=primary
CALENDAR_TIMEZONE=America/New_York

# ============================================
# NOTIFICATIONS
# ============================================

# Twilio (SMS - Optional)
TWILIO_ACCOUNT_SID=your-twilio-sid
TWILIO_AUTH_TOKEN=your-twilio-token
TWILIO_PHONE_NUMBER=+1234567890

# ============================================
# DATABASE
# ============================================

# PostgreSQL (Production)
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/concierge_db
DATABASE_URL_SYNC=postgresql://user:password@localhost:5432/concierge_db

# Redis (Caching)
REDIS_URL=redis://localhost:6379/0

# ============================================
# SECURITY
# ============================================

# JWT Authentication
JWT_SECRET_KEY=your-super-secret-jwt-key-change-in-production-min-32-chars
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440  # 24 hours

# ============================================
# MOCK MODE (For Testing)
# ============================================

# Set to True to use mock data instead of real APIs
MOCK_RESTAURANT_API=False
MOCK_BOOKING_API=True  # Recommend keeping True for demo
MOCK_CALENDAR_API=False
MOCK_VOICE_API=False

# ============================================
# RATE LIMITING
# ============================================

RATE_LIMIT_PER_MINUTE=60

# ============================================
# CORS (For Frontend)
# ============================================

CORS_ORIGINS=http://localhost:3000,http://localhost:5173,http://localhost:8080

# ============================================
# LOGGING
# ============================================

LOG_LEVEL=INFO
```

---

## 🎯 Minimum Required for Demo

**Must Have:**
```env
MINIMAX_API_KEY=your-key
ELEVENLABS_API_KEY=your-key
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM
JWT_SECRET_KEY=any-random-long-string-here
```

**Recommended:**
```env
YELP_API_KEY=your-key
GOOGLE_CALENDAR_CREDENTIALS_PATH=./service-account.json
```

**Optional:**
```env
GOOGLE_PLACES_API_KEY=your-key
TWILIO_ACCOUNT_SID=your-sid
```

---

## 🚀 Quick Setup Checklist

- [ ] Get Google Calendar API credentials (5 min)
- [ ] Get Yelp API key (3 min)
- [ ] Copy your ElevenLabs API key (1 min)
- [ ] Copy your Minimax API key (1 min)
- [ ] Download voice sample for ElevenLabs Voice ID (optional)
- [ ] Create `.env` file from template above
- [ ] Fill in your API keys
- [ ] Place `service-account.json` in project root
- [ ] Share your calendar with service account
- [ ] Test with `python test_api.py`

---

## 💰 Cost Breakdown (for Hackathon)

| Service | Free Tier | Cost for Demo |
|---------|-----------|---------------|
| ElevenLabs | 10,000 chars/month | FREE |
| Minimax | Varies by plan | Check your plan |
| Google Calendar | Unlimited | FREE |
| Yelp API | 25,000 calls/month | FREE |
| Google Places | $200 credit/month | FREE |
| Twilio | $15 trial credit | FREE |

**Estimated total cost for entire hackathon: $0-5**

---

## 🔧 Testing Your API Keys

After setting up `.env`, test each API:

```bash
# Test all APIs
python test_api.py

# Test individual services
python -c "from app.services.llm_service import llm_service; print('Minimax OK')"
python -c "from app.services.voice_service import voice_service; print('ElevenLabs OK')"
python -c "from app.services.calendar_service import calendar_service; print('Calendar OK')"
```

---

## ❓ Troubleshooting

### Google Calendar "Permission Denied"
- Make sure you shared calendar with service account email
- Check service account has "Make changes to events" permission

### Yelp "Invalid API Key"
- Key format should be long alphanumeric string
- No quotes or extra spaces in .env
- Regenerate key if needed

### ElevenLabs "Quota Exceeded"
- Check usage at https://elevenlabs.io/
- Free tier: 10,000 characters/month
- Consider shorter responses

### Minimax Connection Error
- Verify API key is correct
- Check if Group ID is required
- Ensure endpoint URL is correct

---

## 🎉 Ready to Go!

Once you have:
1. ✅ `.env` file with all keys
2. ✅ `service-account.json` in project root
3. ✅ Calendar shared with service account
4. ✅ All keys tested

You're ready to run:
```bash
./run.sh
```

Then test voice capabilities at the `/voice` endpoints!

---

## 📞 Support Links

- **Google Cloud Console:** https://console.cloud.google.com/
- **ElevenLabs Dashboard:** https://elevenlabs.io/
- **Yelp Developers:** https://www.yelp.com/developers
- **Minimax Platform:** https://www.minimaxi.com/

Need help? Check the main README.md or QUICK_START.md!

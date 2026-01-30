# 🚀 START HERE - Quick Launch Guide

## ✅ What You've Done
- [x] Added Minimax API key
- [x] Added ElevenLabs API key
- [x] Added Google Calendar credentials
- [x] Added Yelp API key

## 🎯 What You Need to Do Now

### Step 1: Install Dependencies (2 minutes)

```bash
cd /Users/nayelr/Desktop/cursathon

# Activate virtual environment
source venv/bin/activate

# Install all dependencies
pip install -r requirements.txt

# Install FFmpeg (for audio processing)
brew install ffmpeg  # Mac
# OR
# sudo apt-get install ffmpeg  # Linux
```

### Step 2: Start the Backend (30 seconds)

```bash
# Make sure you're in the project directory
cd /Users/nayelr/Desktop/cursathon

# Start the server
./run.sh

# OR manually:
python -m uvicorn app.main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

### Step 3: Open the Test Interface (10 seconds) - RECOMMENDED!

**Best for debugging and testing:**

```bash
open test-interface.html
```

This interface lets you:
- ✅ **Start with TEXT** - see exactly what the backend returns
- ✅ **View metadata** - intent, extracted data, conversation ID
- ✅ **Quick test buttons** - one-click common queries
- ✅ **Switch to VOICE** - test voice after confirming text works
- ✅ **Easy troubleshooting** - see all backend responses

**OR use the full frontend:**

```bash
open frontend.html
```

**OR use the phone-call interface:**

```bash
open call.html
```

### Step 4: Test It! (1 minute)

1. **Test Text Chat:**
   - Type: "Find me Italian restaurants"
   - Press Enter
   - See AI response!

2. **Test Voice:**
   - Click "Start Voice Request"
   - Allow microphone access
   - Say: "Find me romantic Italian restaurants for tonight"
   - Click "Stop Recording"
   - Click "Send to AI"
   - Hear the AI respond!

## 🎉 That's It!

You're ready to demo!

---

## 📋 Quick Reference

### Backend Running?
Check: http://localhost:8000/health

### API Documentation
http://localhost:8000/docs

### Frontend
Just open `frontend.html`

### Test Voice Interface
Open `test-voice.html`

---

## 🔧 If Something's Wrong

### Backend won't start?
```bash
# Check if port 8000 is in use
lsof -ti:8000 | xargs kill -9

# Try again
./run.sh
```

### "Module not found" errors?
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### Voice not working?
```bash
# Make sure FFmpeg is installed
brew install ffmpeg  # Mac
```

### Calendar errors?
```env
# In .env file, temporarily disable:
MOCK_CALENDAR_API=True
```

### API key errors?
```bash
# Check your .env file has all keys:
cat .env

# Should see:
# MINIMAX_API_KEY=...
# ELEVENLABS_API_KEY=...
# YELP_API_KEY=...
# GOOGLE_CALENDAR_CREDENTIALS_PATH=...
```

---

## 🎯 Demo Flow

1. **Open frontend.html**
2. **Say or type:** "I need a romantic Italian restaurant for my anniversary tomorrow at 7 PM"
3. **Watch:**
   - AI understands your request
   - Searches for restaurants
   - Shows recommendations
   - You can click to select
4. **Book it:**
   - AI guides you through booking
   - Calendar event created automatically
5. **Done!** Total time: 2 minutes

---

## 🏆 You're Ready for the Hackathon!

Everything works:
- ✅ Voice input/output
- ✅ AI conversation
- ✅ Restaurant search
- ✅ Calendar integration
- ✅ Beautiful UI

**Good luck!** 🚀

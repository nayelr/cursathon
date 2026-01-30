# 🎤 ElevenLabs API Key Setup Guide

## 🔑 What Your API Key Needs

Your ElevenLabs API key needs access to:

### ✅ **Required Endpoints**
1. **Text-to-Speech (TTS)** - Convert AI responses to speech
2. **Voice Library Access** - Get available voices

### ❌ **NOT Required**
- Speech-to-Text (ElevenLabs doesn't offer this - we use OpenAI Whisper as fallback)
- Voice cloning (unless you want custom voices)
- Audio isolation

## 📝 **Getting Your ElevenLabs API Key**

### Step 1: Sign Up / Log In
1. Go to https://elevenlabs.io/
2. Sign up or log in to your account

### Step 2: Get API Key
1. Click on your **profile icon** (top right)
2. Select **"Profile"** from dropdown
3. Scroll to **"API Key"** section
4. Click **"Generate new key"** (or copy existing one)
5. **Copy the key** - it looks like: `abc123def456...`

### Step 3: Check Your Plan

**Free Tier Includes:**
- ✅ 10,000 characters/month
- ✅ Text-to-Speech access
- ✅ Voice library access
- ✅ Everything you need for the hackathon!

**Perfect for demo!** You can generate ~100-200 responses easily.

## 🎵 **Choosing a Voice**

### Step 1: Browse Voices
1. Go to https://elevenlabs.io/voice-library
2. Or in your dashboard: Click **"Voices"** tab

### Step 2: Find a Voice You Like

**Recommended for Concierge:**
- **Rachel** (Default) - Professional, friendly female voice
  - Voice ID: `21m00Tcm4TlvDq8ikWAM`
- **Bella** - Warm, helpful female voice
  - Voice ID: `EXAVITQu4vr4xnSDxMaL`
- **Adam** - Clear, neutral male voice
  - Voice ID: `pNInz6obpgDQGcFmaJgB`
- **Antoni** - Calm, professional male voice
  - Voice ID: `ErXwobaYiN019PkySvjV`

### Step 3: Get Voice ID
1. Click on any voice
2. Look for **"Voice ID"** 
3. Copy it

## 🔧 **Configure in `.env`**

Add to your `.env` file:

```env
# ElevenLabs Configuration
ELEVENLABS_API_KEY=your-api-key-here
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM
ELEVENLABS_MODEL_ID=eleven_monolingual_v1
ENABLE_VOICE=true
```

### Available Models:
- `eleven_monolingual_v1` - English only (faster, recommended)
- `eleven_multilingual_v1` - Multiple languages
- `eleven_multilingual_v2` - Latest multilingual (may cost more)

## ✅ **Test Your API Key**

### Method 1: Quick Test (cURL)
```bash
curl -X POST "https://api.elevenlabs.io/v1/text-to-speech/21m00Tcm4TlvDq8ikWAM" \
  -H "xi-api-key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hello, this is a test of the ElevenLabs API!",
    "model_id": "eleven_monolingual_v1"
  }' \
  --output test.mp3

# Play the audio
afplay test.mp3  # Mac
# or
ffplay test.mp3  # Linux
```

### Method 2: Test in Your App
```bash
# Start your server
./run.sh

# Open test interface
open test-voice.html

# Click "Speak Text" button
```

### Method 3: Using API Docs
```bash
# Start server
./run.sh

# Go to http://localhost:8000/docs
# Try POST /api/v1/voice/text-to-speech/audio
```

## 🎯 **API Endpoint Permissions**

Your ElevenLabs API key has access to these endpoints (automatically):

### ✅ **Used by AI Concierge**
```
POST /v1/text-to-speech/{voice_id}
  - Convert text to speech
  - Used for: AI responses

GET /v1/voices
  - Get available voices
  - Used for: Voice selection
```

### ⚠️ **Optional (not used)**
```
POST /v1/speech-to-text
  - NOT available in ElevenLabs
  - We use OpenAI Whisper instead

POST /v1/voice-cloning
  - Only if you want custom voices
  - Not needed for demo
```

## 📊 **Usage Tracking**

Monitor your usage:
1. Go to https://elevenlabs.io/
2. Dashboard shows: **Characters used / Characters remaining**
3. For hackathon: ~100-200 responses = ~5,000-10,000 characters

### Character Count Examples:
- "Hello, how can I help you?" = ~30 characters
- Full restaurant recommendation = ~200-300 characters
- Booking confirmation = ~150 characters

**10,000 free characters = plenty for hackathon demo!**

## 🔐 **API Key Security**

### ✅ **DO:**
- Keep in `.env` file (not in code)
- Add `.env` to `.gitignore`
- Never commit API keys to git
- Regenerate if accidentally exposed

### ❌ **DON'T:**
- Share your API key publicly
- Commit it to GitHub
- Use in client-side code (frontend)
- Hard-code in your application

## 🚨 **Troubleshooting**

### "Invalid API Key"
1. Check you copied the entire key
2. No extra spaces in `.env`
3. Key format: should be long alphanumeric string
4. Regenerate key if needed

### "Quota Exceeded"
1. Check usage at https://elevenlabs.io/
2. Free tier: 10,000 chars/month
3. Upgrade plan or wait for reset
4. Set `MOCK_VOICE_API=true` temporarily

### "Voice ID not found"
1. Voice ID must be exact (case-sensitive)
2. Check available voices in dashboard
3. Use default: `21m00Tcm4TlvDq8ikWAM`

### "Model not available"
1. Use `eleven_monolingual_v1` (most compatible)
2. Check your plan includes the model
3. Some models need paid plan

## 🎨 **Voice Customization**

### In `.env` - Change These Settings:

```env
# Voice Selection
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM  # Rachel (default)
# Or try:
# ELEVENLABS_VOICE_ID=EXAVITQu4vr4xnSDxMaL  # Bella
# ELEVENLABS_VOICE_ID=pNInz6obpgDQGcFmaJgB  # Adam

# Model (language support)
ELEVENLABS_MODEL_ID=eleven_monolingual_v1  # English only (faster)
# Or:
# ELEVENLABS_MODEL_ID=eleven_multilingual_v2  # Multiple languages
```

### In API Call - Adjust Quality:

When calling the API, you can adjust:
- **Stability** (0.0-1.0): Higher = more consistent voice
- **Similarity Boost** (0.0-1.0): Higher = closer to training voice

Default values in the code:
```python
stability=0.5          # Good balance
similarity_boost=0.75  # Close to original voice
```

## 💡 **For Hackathon Demo**

### Recommended Settings:
```env
ELEVENLABS_API_KEY=your-key-here
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM  # Rachel - professional
ELEVENLABS_MODEL_ID=eleven_monolingual_v1  # English, faster
ENABLE_VOICE=true
MOCK_VOICE_API=false  # Use real voice for impact!
```

### Tips:
1. **Test beforehand** - Make sure voice works
2. **Check quota** - Ensure you have characters left
3. **Backup plan** - Set `MOCK_VOICE_API=true` if needed
4. **Volume up** - Test audio levels before demo
5. **Clear responses** - Keep AI responses concise for faster TTS

## 📱 **Advanced: Speech-to-Text**

**Note:** ElevenLabs doesn't provide Speech-to-Text yet.

For STT (voice input), we use **OpenAI Whisper**:

```env
# For voice input (recording → text)
OPENAI_API_KEY=sk-your-openai-key

# ElevenLabs is only for output (text → speech)
ELEVENLABS_API_KEY=your-elevenlabs-key
```

**Both needed for full voice conversation:**
- User speaks → **Whisper** (STT) → Text
- AI processes → Response text
- Response text → **ElevenLabs** (TTS) → Audio

## ✅ **Final Checklist**

Before demo:
- [ ] ElevenLabs API key in `.env`
- [ ] Voice ID set (or use default)
- [ ] Tested text-to-speech works
- [ ] Check character quota remaining
- [ ] Audio output volume tested
- [ ] Backup `MOCK_VOICE_API=true` ready if needed

## 🔗 **Useful Links**

- **Dashboard:** https://elevenlabs.io/
- **Voice Library:** https://elevenlabs.io/voice-library
- **API Docs:** https://elevenlabs.io/docs
- **Usage/Billing:** https://elevenlabs.io/subscription

---

## 🎉 **You're All Set!**

Your ElevenLabs API key is ready to use once you:
1. ✅ Copy it from dashboard
2. ✅ Add to `.env` file
3. ✅ Choose a voice ID
4. ✅ Test with `test-voice.html`

**The free tier is perfect for your hackathon demo!** 🚀

---

Need help? Check `VOICE_SETUP.md` for complete voice interface guide!

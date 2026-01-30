# 🎤 Voice Interface Setup Guide

Complete guide to set up and use the voice interface for your AI Concierge.

## 🎯 What You Get

- **Voice Input**: Speak naturally to the concierge
- **AI Understanding**: Minimax processes your request
- **Voice Output**: ElevenLabs responds with natural speech
- **Real-time Interaction**: Conversation flows naturally
- **Calendar Integration**: Bookings automatically added to your calendar

## 📋 Prerequisites

You need:
1. ✅ **Minimax API Key** (you have this)
2. ✅ **ElevenLabs API Key** (you have this)
3. 🔑 **Google Calendar API** (follow guide to get)
4. 🔑 **Yelp API Key** (optional, for restaurant data)

## 🚀 Quick Setup (15 minutes)

### Step 1: Get Google Calendar Credentials

1. Go to https://console.cloud.google.com/
2. Create a new project: `ai-concierge`
3. Enable Google Calendar API
4. Create Service Account:
   - Go to "IAM & Admin" → "Service Accounts"
   - Click "Create Service Account"
   - Name: `concierge-calendar`
   - Role: **Editor**
   - Click "Create Key" → JSON
   - Download and save as `service-account.json` in project root

5. **Share your calendar:**
   - Open Google Calendar (calendar.google.com)
   - Click ⚙️ Settings
   - Click your calendar name
   - Scroll to "Share with specific people"
   - Add the service account email (from the JSON file)
   - Give it "Make changes to events" permission

### Step 2: Create .env File

```bash
cd /Users/nayelr/Desktop/cursathon
cp env.example .env
```

Edit `.env` and add your keys:

```env
# AI Services
MINIMAX_API_KEY=your-actual-minimax-key
MINIMAX_GROUP_ID=your-group-id-if-needed
DEFAULT_LLM_PROVIDER=minimax

# Voice Services
ELEVENLABS_API_KEY=your-actual-elevenlabs-key
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM
ENABLE_VOICE=True

# Google Calendar
GOOGLE_CALENDAR_CREDENTIALS_PATH=./service-account.json
DEFAULT_CALENDAR_ID=primary
CALENDAR_TIMEZONE=America/New_York

# Restaurant APIs (optional)
YELP_API_KEY=your-yelp-key-if-you-have-it

# Mock Settings
MOCK_RESTAURANT_API=True  # Set to False if you have Yelp key
MOCK_BOOKING_API=True
MOCK_CALENDAR_API=False  # Set to True if no calendar setup
MOCK_VOICE_API=False  # Set to True if no ElevenLabs key

# Security
JWT_SECRET_KEY=any-long-random-string-here-min-32-chars
```

### Step 3: Install Dependencies

```bash
# Activate virtual environment
source venv/bin/activate  # Mac/Linux
# or
venv\Scripts\activate  # Windows

# Install updated dependencies
pip install -r requirements.txt
```

### Step 4: Install FFmpeg (for audio processing)

**Mac:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt-get install ffmpeg
```

**Windows:**
Download from https://ffmpeg.org/download.html

### Step 5: Start the Server

```bash
./run.sh
# or
python -m uvicorn app.main:app --reload
```

## 🎤 Testing Voice Interface

### Option A: API Documentation (Easiest)

1. Go to http://localhost:8000/docs
2. Find `/api/v1/voice/text-to-speech` endpoint
3. Click "Try it out"
4. Enter test text: `"Welcome to AI Concierge. How can I help you today?"`
5. Click "Execute"
6. Download the audio response

### Option B: Using cURL

```bash
# Test text-to-speech
curl -X POST "http://localhost:8000/api/v1/voice/text-to-speech/audio" \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello! I can help you find and book restaurants."}' \
  --output test-speech.mp3

# Play the audio
# Mac:
afplay test-speech.mp3
# Linux:
ffplay test-speech.mp3
# Windows:
start test-speech.mp3
```

### Option C: Web Interface (Coming next)

We'll create a simple HTML page for testing.

## 🌐 Simple Web Interface for Testing

Create `test-voice.html` in your project root:

```html
<!DOCTYPE html>
<html>
<head>
    <title>AI Concierge - Voice Test</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
            background: #f5f5f5;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            text-align: center;
        }
        .test-section {
            margin: 30px 0;
            padding: 20px;
            background: #f9f9f9;
            border-radius: 5px;
        }
        button {
            background: #4CAF50;
            color: white;
            padding: 12px 24px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            margin: 5px;
        }
        button:hover {
            background: #45a049;
        }
        button:disabled {
            background: #ccc;
            cursor: not-allowed;
        }
        .recording {
            background: #f44336 !important;
        }
        input[type="text"], textarea {
            width: 100%;
            padding: 10px;
            margin: 10px 0;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 14px;
        }
        textarea {
            min-height: 100px;
            font-family: monospace;
        }
        .response {
            margin-top: 20px;
            padding: 15px;
            background: #e8f5e9;
            border-radius: 5px;
            white-space: pre-wrap;
        }
        .error {
            background: #ffebee;
            color: #c62828;
        }
        .status {
            text-align: center;
            margin: 10px 0;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎤 AI Concierge Voice Test</h1>
        
        <!-- Text to Speech Test -->
        <div class="test-section">
            <h2>1. Test Text-to-Speech</h2>
            <p>Type text and hear the AI speak:</p>
            <input type="text" id="ttsInput" placeholder="Enter text to speak..." 
                   value="Hello! I can help you find amazing restaurants in your area.">
            <button onclick="testTextToSpeech()">🔊 Speak Text</button>
            <div id="ttsStatus" class="status"></div>
            <audio id="ttsAudio" controls style="width: 100%; margin-top: 10px;"></audio>
        </div>

        <!-- Voice Recording Test (requires HTTPS or localhost) -->
        <div class="test-section">
            <h2>2. Test Voice Recording</h2>
            <p>Click to record your voice (make sure to allow microphone access):</p>
            <button id="recordBtn" onclick="toggleRecording()">🎤 Start Recording</button>
            <button onclick="sendVoiceMessage()" id="sendBtn" disabled>📤 Send to AI</button>
            <div id="recordStatus" class="status"></div>
            <audio id="recordedAudio" controls style="width: 100%; margin-top: 10px;"></audio>
            <div id="voiceResponse"></div>
        </div>

        <!-- API Test -->
        <div class="test-section">
            <h2>3. Test API Endpoints</h2>
            <button onclick="testHealth()">✅ Test Health</button>
            <button onclick="testVoices()">🎵 Get Available Voices</button>
            <button onclick="testChat()">💬 Test Chat</button>
            <div id="apiResponse"></div>
        </div>
    </div>

    <script>
        const API_BASE = 'http://localhost:8000/api/v1';
        let mediaRecorder;
        let audioChunks = [];
        let isRecording = false;

        // Text-to-Speech Test
        async function testTextToSpeech() {
            const text = document.getElementById('ttsInput').value;
            const statusDiv = document.getElementById('ttsStatus');
            
            if (!text) {
                statusDiv.textContent = 'Please enter some text';
                statusDiv.className = 'status error';
                return;
            }

            statusDiv.textContent = '🔄 Generating speech...';
            statusDiv.className = 'status';

            try {
                const response = await fetch(`${API_BASE}/voice/text-to-speech/audio`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ text: text })
                });

                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }

                const audioBlob = await response.blob();
                const audioUrl = URL.createObjectURL(audioBlob);
                const audio = document.getElementById('ttsAudio');
                audio.src = audioUrl;
                audio.play();

                statusDiv.textContent = '✅ Playing audio!';
                statusDiv.className = 'status';
            } catch (error) {
                statusDiv.textContent = '❌ Error: ' + error.message;
                statusDiv.className = 'status error';
                console.error('Error:', error);
            }
        }

        // Voice Recording
        async function toggleRecording() {
            const btn = document.getElementById('recordBtn');
            const statusDiv = document.getElementById('recordStatus');

            if (!isRecording) {
                try {
                    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                    mediaRecorder = new MediaRecorder(stream);
                    audioChunks = [];

                    mediaRecorder.ondataavailable = (event) => {
                        audioChunks.push(event.data);
                    };

                    mediaRecorder.onstop = () => {
                        const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
                        const audioUrl = URL.createObjectURL(audioBlob);
                        document.getElementById('recordedAudio').src = audioUrl;
                        document.getElementById('sendBtn').disabled = false;
                    };

                    mediaRecorder.start();
                    isRecording = true;
                    btn.textContent = '⏹️ Stop Recording';
                    btn.className = 'recording';
                    statusDiv.textContent = '🎤 Recording... speak now!';
                    statusDiv.className = 'status';
                } catch (error) {
                    statusDiv.textContent = '❌ Microphone access denied';
                    statusDiv.className = 'status error';
                    console.error('Error:', error);
                }
            } else {
                mediaRecorder.stop();
                mediaRecorder.stream.getTracks().forEach(track => track.stop());
                isRecording = false;
                btn.textContent = '🎤 Start Recording';
                btn.className = '';
                statusDiv.textContent = '✅ Recording complete! Click Send to AI';
                statusDiv.className = 'status';
            }
        }

        async function sendVoiceMessage() {
            const statusDiv = document.getElementById('recordStatus');
            const responseDiv = document.getElementById('voiceResponse');
            
            statusDiv.textContent = '🔄 Processing your voice...';
            statusDiv.className = 'status';

            try {
                const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
                const formData = new FormData();
                formData.append('audio', audioBlob, 'recording.webm');

                const response = await fetch(`${API_BASE}/voice/upload-audio`, {
                    method: 'POST',
                    body: formData
                });

                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }

                const data = await response.json();
                
                statusDiv.textContent = '✅ Response received!';
                statusDiv.className = 'status';

                responseDiv.innerHTML = `
                    <div class="response">
                        <strong>AI Response:</strong><br>
                        ${data.text_response}
                        <br><br>
                        <strong>Intent:</strong> ${data.intent || 'N/A'}
                    </div>
                `;

                // Play audio response
                if (data.audio_response) {
                    const audioData = atob(data.audio_response);
                    const audioArray = new Uint8Array(audioData.length);
                    for (let i = 0; i < audioData.length; i++) {
                        audioArray[i] = audioData.charCodeAt(i);
                    }
                    const audioBlob = new Blob([audioArray], { type: 'audio/mpeg' });
                    const audioUrl = URL.createObjectURL(audioBlob);
                    const audio = new Audio(audioUrl);
                    audio.play();
                }
            } catch (error) {
                statusDiv.textContent = '❌ Error: ' + error.message;
                statusDiv.className = 'status error';
                responseDiv.innerHTML = `<div class="response error">${error.message}</div>`;
                console.error('Error:', error);
            }
        }

        // API Tests
        async function testHealth() {
            const div = document.getElementById('apiResponse');
            div.innerHTML = '<div class="response">🔄 Testing...</div>';
            
            try {
                const response = await fetch('http://localhost:8000/health');
                const data = await response.json();
                div.innerHTML = `<div class="response">✅ API is healthy!<br><pre>${JSON.stringify(data, null, 2)}</pre></div>`;
            } catch (error) {
                div.innerHTML = `<div class="response error">❌ Error: ${error.message}</div>`;
            }
        }

        async function testVoices() {
            const div = document.getElementById('apiResponse');
            div.innerHTML = '<div class="response">🔄 Fetching voices...</div>';
            
            try {
                const response = await fetch(`${API_BASE}/voice/voices`);
                const data = await response.json();
                div.innerHTML = `<div class="response">🎵 Available Voices:<br><pre>${JSON.stringify(data, null, 2)}</pre></div>`;
            } catch (error) {
                div.innerHTML = `<div class="response error">❌ Error: ${error.message}</div>`;
            }
        }

        async function testChat() {
            const div = document.getElementById('apiResponse');
            div.innerHTML = '<div class="response">🔄 Testing chat...</div>';
            
            try {
                const response = await fetch(`${API_BASE}/chat`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ message: 'Find me Italian restaurants' })
                });
                const data = await response.json();
                div.innerHTML = `<div class="response">💬 Chat Response:<br><pre>${JSON.stringify(data, null, 2)}</pre></div>`;
            } catch (error) {
                div.innerHTML = `<div class="response error">❌ Error: ${error.message}</div>`;
            }
        }

        // Test on load
        window.onload = () => {
            console.log('AI Concierge Voice Test Interface Ready!');
            console.log('API Base:', API_BASE);
        };
    </script>
</body>
</html>
```

## 🎯 Usage

### 1. Open Test Interface

1. Make sure server is running
2. Open `test-voice.html` in your browser
3. Allow microphone access when prompted

### 2. Test Text-to-Speech

1. Type any text in the input box
2. Click "Speak Text"
3. Listen to the AI voice!

### 3. Test Voice Recording

1. Click "Start Recording"
2. Speak your request (e.g., "Find me Italian restaurants")
3. Click "Stop Recording"
4. Click "Send to AI"
5. Hear the AI response!

## 📱 Mobile/Tablet Testing

The voice interface works on mobile devices:

1. Deploy backend to a server (see DEPLOYMENT.md)
2. Update `API_BASE` in the HTML to your deployed URL
3. Open the HTML on your mobile device
4. Speak naturally!

## 🎭 Voice Customization

### Change Voice

1. Get available voices:
```bash
curl http://localhost:8000/api/v1/voice/voices
```

2. Update .env with desired voice_id:
```env
ELEVENLABS_VOICE_ID=your-chosen-voice-id
```

### Voice Settings

Adjust in the API request:
- **Stability** (0-1): Higher = more consistent
- **Similarity Boost** (0-1): Higher = closer to training voice

## 🔧 Troubleshooting

### "Microphone not working"
- Check browser permissions
- Must use HTTPS or localhost
- Try different browser

### "Audio not playing"
- Check browser audio permissions
- Verify ElevenLabs API key is correct
- Check server logs for errors

### "Calendar not working"
- Verify `service-account.json` is in project root
- Check calendar is shared with service account
- Set `MOCK_CALENDAR_API=True` for demo

### "Voice sounds robotic"
- Adjust stability (try 0.5-0.7)
- Try different voice_id
- Ensure good API key

## 🎉 Demo Tips

1. **Test beforehand**: Make sure everything works
2. **Use mock mode**: For demo, use `MOCK_BOOKING_API=True`
3. **Prepare phrases**: Have test phrases ready
4. **Check audio**: Test speaker volume
5. **Backup plan**: Have text chat ready if voice fails

## 📊 API Endpoints Reference

### Voice Endpoints

- `POST /api/v1/voice/message` - Full voice interaction
- `POST /api/v1/voice/upload-audio` - Upload audio file
- `POST /api/v1/voice/text-to-speech` - Convert text to speech
- `GET /api/v1/voice/voices` - Get available voices
- `GET /api/v1/voice/conversation/{id}` - Get conversation history

## 🚀 Next Steps

1. ✅ Test voice interface locally
2. ✅ Create calendar events with bookings
3. ✅ Connect your V0 frontend
4. ✅ Practice demo flow
5. ✅ Deploy for hackathon

---

**You now have a fully voice-enabled AI concierge! 🎤✨**

"""
Voice Service using ElevenLabs
Handles speech-to-text and text-to-speech conversion
"""
import logging
import io
import base64
from typing import Optional
from elevenlabs import generate, Voice, VoiceSettings, set_api_key

from app.core.config import settings

logger = logging.getLogger(__name__)


class VoiceService:
    def __init__(self):
        self.api_key = settings.ELEVENLABS_API_KEY
        self.voice_id = settings.ELEVENLABS_VOICE_ID
        self.model_id = settings.ELEVENLABS_MODEL_ID
        self.mock_mode = settings.MOCK_VOICE_API
        
        if self.api_key:
            try:
                set_api_key(self.api_key)
                logger.info("ElevenLabs initialized successfully")
            except Exception as e:
                logger.warning(f"Could not initialize ElevenLabs: {e}")
                self.mock_mode = True
        else:
            logger.warning("No ElevenLabs API key, using mock mode")
            self.mock_mode = True
    
    async def text_to_speech(
        self,
        text: str,
        voice_id: Optional[str] = None,
        stability: float = 0.5,
        similarity_boost: float = 0.75
    ) -> bytes:
        """
        Convert text to speech audio
        
        Args:
            text: Text to convert to speech
            voice_id: Optional specific voice ID (uses default if not provided)
            stability: Voice stability (0-1)
            similarity_boost: How much to boost similarity to original voice (0-1)
            
        Returns:
            bytes: Audio data in MP3 format
        """
        if self.mock_mode:
            logger.info(f"[MOCK TTS] Would speak: {text[:100]}...")
            return self._generate_mock_audio()
        
        try:
            audio = generate(
                text=text,
                voice=Voice(
                    voice_id=voice_id or self.voice_id,
                    settings=VoiceSettings(
                        stability=stability,
                        similarity_boost=similarity_boost
                    )
                ),
                model=self.model_id
            )
            
            logger.info(f"Generated speech for text: {text[:50]}...")
            return audio
        
        except Exception as e:
            logger.error(f"Text-to-speech error: {e}")
            return self._generate_mock_audio()
    
    async def speech_to_text(
        self,
        audio_data: bytes,
        language: str = "en"
    ) -> str:
        """
        Convert speech audio to text
        
        Note: ElevenLabs doesn't have STT, so we'll use a mock or integrate
        with another service like OpenAI Whisper
        
        Args:
            audio_data: Audio data in bytes
            language: Language code
            
        Returns:
            str: Transcribed text
        """
        if self.mock_mode or not settings.OPENAI_API_KEY:
            logger.info("[MOCK STT] Received audio, returning mock transcription")
            return "I want to book a romantic Italian restaurant for tomorrow at 7 PM"
        
        # Use OpenAI Whisper for STT (ElevenLabs doesn't have STT)
        try:
            from openai import OpenAI
            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            
            # Create a file-like object from bytes
            audio_file = io.BytesIO(audio_data)
            audio_file.name = "audio.mp3"
            
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                language=language
            )
            
            logger.info(f"Transcribed: {transcript.text}")
            return transcript.text
        
        except Exception as e:
            logger.error(f"Speech-to-text error: {e}")
            return ""
    
    def _generate_mock_audio(self) -> bytes:
        """Generate silent audio for mock mode"""
        # Return a minimal valid MP3 header
        return b'\xff\xfb\x90\x00' + b'\x00' * 100
    
    async def stream_text_to_speech(
        self,
        text: str,
        voice_id: Optional[str] = None
    ):
        """
        Stream text-to-speech for real-time audio
        (Generator for streaming responses)
        """
        if self.mock_mode:
            logger.info(f"[MOCK TTS STREAM] Would stream: {text[:100]}...")
            yield self._generate_mock_audio()
            return
        
        try:
            from elevenlabs import stream
            
            audio_stream = generate(
                text=text,
                voice=voice_id or self.voice_id,
                model=self.model_id,
                stream=True
            )
            
            for chunk in audio_stream:
                yield chunk
        
        except Exception as e:
            logger.error(f"Streaming TTS error: {e}")
            yield self._generate_mock_audio()
    
    def get_available_voices(self) -> list:
        """Get list of available voices"""
        if self.mock_mode:
            return [
                {"id": "mock-1", "name": "Rachel", "description": "Professional female voice"},
                {"id": "mock-2", "name": "Adam", "description": "Clear male voice"},
            ]
        
        try:
            from elevenlabs import voices
            available_voices = voices()
            
            return [
                {
                    "id": voice.voice_id,
                    "name": voice.name,
                    "description": voice.description or "",
                    "preview_url": voice.preview_url or ""
                }
                for voice in available_voices
            ]
        
        except Exception as e:
            logger.error(f"Error fetching voices: {e}")
            return []


# Singleton instance
voice_service = VoiceService()

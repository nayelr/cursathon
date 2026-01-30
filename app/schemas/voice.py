"""
Pydantic schemas for Voice operations
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class VoiceMessageRequest(BaseModel):
    audio_data: str = Field(..., description="Base64 encoded audio data")
    language: str = Field(default="en", description="Language code")
    conversation_id: Optional[str] = None


class VoiceMessageResponse(BaseModel):
    text_response: str
    audio_response: str = Field(..., description="Base64 encoded audio response")
    conversation_id: str
    intent: Optional[str] = None
    extracted_data: Optional[dict] = None


class TextToSpeechRequest(BaseModel):
    text: str
    voice_id: Optional[str] = None
    stability: float = Field(default=0.5, ge=0, le=1)
    similarity_boost: float = Field(default=0.75, ge=0, le=1)


class TextToSpeechResponse(BaseModel):
    audio_data: str = Field(..., description="Base64 encoded audio data")
    text: str


class VoiceAvailableVoice(BaseModel):
    id: str
    name: str
    description: str
    preview_url: Optional[str] = None

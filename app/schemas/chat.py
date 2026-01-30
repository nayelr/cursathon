"""
Pydantic schemas for Chat operations
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime


class ChatMessage(BaseModel):
    role: str = Field(..., pattern="^(user|assistant|system)$")
    content: str
    timestamp: Optional[datetime] = None


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    context: Optional[dict] = None


class ChatResponse(BaseModel):
    message: str
    conversation_id: str
    intent: Optional[str] = None  # booking, search, recommendation, general
    extracted_data: Optional[dict] = None  # Structured data from message
    suggestions: Optional[List[str]] = None
    action_required: Optional[str] = None  # What user should do next


class ConversationResponse(BaseModel):
    id: str
    user_id: str
    messages: List[dict]
    context: dict
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class RecommendationRequest(BaseModel):
    occasion: Optional[str] = None
    cuisine_preference: Optional[str] = None
    price_range: Optional[str] = None
    location: Optional[str] = None
    party_size: Optional[int] = None
    date: Optional[str] = None


class RecommendationResponse(BaseModel):
    restaurants: List[dict]
    reasoning: str
    confidence_score: Optional[float] = None

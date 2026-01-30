"""
Voice interaction endpoints
"""
from fastapi import APIRouter, HTTPException, status, UploadFile, File
from fastapi.responses import Response
import base64
import uuid
from datetime import datetime

from app.schemas.voice import (
    VoiceMessageRequest,
    VoiceMessageResponse,
    TextToSpeechRequest,
    TextToSpeechResponse,
    VoiceAvailableVoice
)
from app.services.voice_service import voice_service
from app.services.llm_service import llm_service

router = APIRouter()

# In-memory conversation storage
VOICE_CONVERSATIONS = {}


@router.post("/message", response_model=VoiceMessageResponse)
async def voice_message(request: VoiceMessageRequest):
    """
    Process voice message: transcribe speech, get AI response, convert to speech
    This is the main endpoint for voice interaction
    """
    try:
        # Decode audio from base64
        audio_bytes = base64.b64decode(request.audio_data)
        
        # Convert speech to text
        transcribed_text = await voice_service.speech_to_text(
            audio_data=audio_bytes,
            language=request.language
        )
        
        if not transcribed_text:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Could not transcribe audio"
            )
        
        # Get or create conversation
        conversation_id = request.conversation_id or str(uuid.uuid4())
        
        if conversation_id not in VOICE_CONVERSATIONS:
            VOICE_CONVERSATIONS[conversation_id] = {
                "id": conversation_id,
                "messages": [],
                "context": {},
                "created_at": datetime.utcnow().isoformat()
            }
        
        conversation = VOICE_CONVERSATIONS[conversation_id]
        
        # Add user message
        conversation["messages"].append({
            "role": "user",
            "content": transcribed_text,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Extract intent
        extracted_data = await llm_service.extract_intent_and_entities(transcribed_text)
        intent = extracted_data.get("intent", "general")
        
        # Build conversation for LLM
        system_message = """You are a helpful AI concierge assistant. You speak naturally and conversationally.
Keep your responses concise and friendly - you're having a voice conversation, not writing an essay.
Help users find restaurants and make reservations."""
        
        messages = [{"role": "system", "content": system_message}]
        for msg in conversation["messages"][-10:]:  # Last 10 messages
            messages.append({"role": msg["role"], "content": msg["content"]})
        
        # Get AI response
        ai_response = await llm_service.chat(messages, temperature=0.7, max_tokens=300)
        response_text = ai_response["content"]
        
        # Add assistant message
        conversation["messages"].append({
            "role": "assistant",
            "content": response_text,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Convert response to speech
        audio_response = await voice_service.text_to_speech(response_text)
        audio_base64 = base64.b64encode(audio_response).decode('utf-8')
        
        return VoiceMessageResponse(
            text_response=response_text,
            audio_response=audio_base64,
            conversation_id=conversation_id,
            intent=intent,
            extracted_data=extracted_data
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing voice message: {str(e)}"
        )


@router.post("/upload-audio", response_model=VoiceMessageResponse)
async def upload_audio(
    audio: UploadFile = File(...),
    conversation_id: str = None,
    language: str = "en"
):
    """
    Upload audio file for voice interaction
    Alternative to base64-encoded audio
    """
    try:
        # Read audio file
        audio_bytes = await audio.read()
        
        # Convert to base64 and use main voice endpoint
        audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
        
        request = VoiceMessageRequest(
            audio_data=audio_base64,
            language=language,
            conversation_id=conversation_id
        )
        
        return await voice_message(request)
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing audio upload: {str(e)}"
        )


@router.post("/text-to-speech", response_model=TextToSpeechResponse)
async def text_to_speech(request: TextToSpeechRequest):
    """
    Convert text to speech
    """
    try:
        audio_bytes = await voice_service.text_to_speech(
            text=request.text,
            voice_id=request.voice_id,
            stability=request.stability,
            similarity_boost=request.similarity_boost
        )
        
        audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
        
        return TextToSpeechResponse(
            audio_data=audio_base64,
            text=request.text
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error converting text to speech: {str(e)}"
        )


@router.post("/text-to-speech/audio")
async def text_to_speech_audio(request: TextToSpeechRequest):
    """
    Convert text to speech and return audio file directly
    """
    try:
        audio_bytes = await voice_service.text_to_speech(
            text=request.text,
            voice_id=request.voice_id,
            stability=request.stability,
            similarity_boost=request.similarity_boost
        )
        
        return Response(
            content=audio_bytes,
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": "attachment; filename=speech.mp3"
            }
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error converting text to speech: {str(e)}"
        )


@router.get("/voices", response_model=list[VoiceAvailableVoice])
async def get_available_voices():
    """
    Get list of available voices for text-to-speech
    """
    try:
        voices = voice_service.get_available_voices()
        return [VoiceAvailableVoice(**voice) for voice in voices]
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching voices: {str(e)}"
        )


@router.get("/conversation/{conversation_id}")
async def get_voice_conversation(conversation_id: str):
    """
    Get voice conversation history
    """
    if conversation_id not in VOICE_CONVERSATIONS:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    
    return VOICE_CONVERSATIONS[conversation_id]


@router.delete("/conversation/{conversation_id}")
async def delete_voice_conversation(conversation_id: str):
    """
    Delete voice conversation
    """
    if conversation_id in VOICE_CONVERSATIONS:
        del VOICE_CONVERSATIONS[conversation_id]
        return {"message": "Conversation deleted"}
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Conversation not found"
    )

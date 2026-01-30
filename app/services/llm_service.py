"""
LLM Service for AI-powered conversations
Supports Minimax, OpenAI, and Anthropic
"""
import json
import logging
from typing import List, Dict, Optional, Any
import httpx
from openai import OpenAI
from anthropic import Anthropic

from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self):
        self.provider = settings.DEFAULT_LLM_PROVIDER
        
        if self.provider == "minimax" and settings.MINIMAX_API_KEY:
            self.client = None  # HTTP requests for Minimax
            self.model = "abab6.5-chat"
            self.api_key = settings.MINIMAX_API_KEY
            self.group_id = settings.MINIMAX_GROUP_ID
            logger.info("Using Minimax LLM")
        elif self.provider == "openai" and settings.OPENAI_API_KEY:
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
            self.model = "gpt-4-turbo-preview"
            logger.info("Using OpenAI LLM")
        elif self.provider == "anthropic" and settings.ANTHROPIC_API_KEY:
            self.client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)
            self.model = "claude-3-sonnet-20240229"
            logger.info("Using Anthropic LLM")
        else:
            logger.warning("No LLM API key configured, using mock responses")
            self.client = None
            self.provider = "mock"
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        functions: Optional[List[Dict]] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> Dict[str, Any]:
        """
        Send a chat request to the LLM
        """
        if not self.client:
            return self._mock_response(messages)
        
        try:
            if self.provider == "minimax":
                return await self._minimax_chat(messages, functions, temperature, max_tokens)
            elif self.provider == "openai":
                return await self._openai_chat(messages, functions, temperature, max_tokens)
            elif self.provider == "anthropic":
                return await self._anthropic_chat(messages, temperature, max_tokens)
            else:
                return self._mock_response(messages)
        except Exception as e:
            logger.error(f"LLM API error: {e}")
            return self._mock_response(messages)
    
    async def _minimax_chat(
        self,
        messages: List[Dict[str, str]],
        functions: Optional[List[Dict]],
        temperature: float,
        max_tokens: int
    ) -> Dict[str, Any]:
        """Minimax API call"""
        url = "https://api.minimax.chat/v1/text/chatcompletion_v2"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        
        if self.group_id:
            payload["group_id"] = self.group_id
        
        if functions:
            payload["functions"] = functions
            payload["function_call"] = "auto"
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json=payload, timeout=30.0)
            response.raise_for_status()
            data = response.json()
        
        choice = data["choices"][0]
        message = choice["message"]
        
        result = {
            "content": message.get("content", ""),
            "role": "assistant"
        }
        
        # Check for function call
        if message.get("function_call"):
            result["function_call"] = {
                "name": message["function_call"]["name"],
                "arguments": json.loads(message["function_call"]["arguments"])
            }
        
        return result
    
    async def _openai_chat(
        self,
        messages: List[Dict[str, str]],
        functions: Optional[List[Dict]],
        temperature: float,
        max_tokens: int
    ) -> Dict[str, Any]:
        """OpenAI API call"""
        kwargs = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        if functions:
            kwargs["functions"] = functions
            kwargs["function_call"] = "auto"
        
        response = self.client.chat.completions.create(**kwargs)
        message = response.choices[0].message
        
        result = {
            "content": message.content,
            "role": "assistant"
        }
        
        # Check for function call
        if hasattr(message, "function_call") and message.function_call:
            result["function_call"] = {
                "name": message.function_call.name,
                "arguments": json.loads(message.function_call.arguments)
            }
        
        return result
    
    async def _anthropic_chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int
    ) -> Dict[str, Any]:
        """Anthropic API call"""
        # Convert messages format
        system_message = next((m["content"] for m in messages if m["role"] == "system"), None)
        chat_messages = [m for m in messages if m["role"] != "system"]
        
        kwargs = {
            "model": self.model,
            "messages": chat_messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        if system_message:
            kwargs["system"] = system_message
        
        response = self.client.messages.create(**kwargs)
        
        return {
            "content": response.content[0].text,
            "role": "assistant"
        }
    
    def _mock_response(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """Mock response when no API key is available"""
        last_message = messages[-1]["content"].lower()
        
        # Simple keyword-based mock responses
        if "restaurant" in last_message or "book" in last_message:
            return {
                "content": "I'd be happy to help you find a restaurant! Could you tell me what type of cuisine you're interested in and when you'd like to dine?",
                "role": "assistant"
            }
        elif "italian" in last_message:
            return {
                "content": "Great choice! I found some excellent Italian restaurants in your area. Would you like me to show you options with high ratings?",
                "role": "assistant"
            }
        else:
            return {
                "content": "I'm here to help you with restaurant reservations and recommendations. What can I assist you with today?",
                "role": "assistant"
            }
    
    async def extract_intent_and_entities(self, user_message: str) -> Dict[str, Any]:
        """
        Extract intent and entities from user message using function calling
        """
        functions = [{
            "name": "extract_booking_info",
            "description": "Extract restaurant booking information from user message",
            "parameters": {
                "type": "object",
                "properties": {
                    "intent": {
                        "type": "string",
                        "enum": ["booking", "search", "recommendation", "modify", "cancel", "general"],
                        "description": "User's primary intent"
                    },
                    "cuisine": {
                        "type": "string",
                        "description": "Type of cuisine (e.g., Italian, Japanese)"
                    },
                    "location": {
                        "type": "string",
                        "description": "Desired location or neighborhood"
                    },
                    "date": {
                        "type": "string",
                        "description": "Date for booking (natural language)"
                    },
                    "time": {
                        "type": "string",
                        "description": "Time for booking"
                    },
                    "party_size": {
                        "type": "integer",
                        "description": "Number of people"
                    },
                    "occasion": {
                        "type": "string",
                        "description": "Special occasion (birthday, anniversary, etc.)"
                    },
                    "price_range": {
                        "type": "string",
                        "enum": ["budget", "moderate", "upscale", "fine_dining"],
                        "description": "Price range preference"
                    },
                    "dietary_restrictions": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Dietary restrictions"
                    }
                },
                "required": ["intent"]
            }
        }]
        
        messages = [
            {
                "role": "system",
                "content": "You are a helpful assistant that extracts booking information from user messages."
            },
            {
                "role": "user",
                "content": user_message
            }
        ]
        
        response = await self.chat(messages, functions=functions)
        
        if "function_call" in response:
            return response["function_call"]["arguments"]
        
        # Fallback if no function call
        return {"intent": "general"}


# Singleton instance
llm_service = LLMService()

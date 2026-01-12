"""OpenAI LLM client wrapper"""
import os
from typing import List, Dict, Optional
from openai import OpenAI
from app.core.logging import get_logger
from app.core.exceptions import LLMError
from config.settings import LLM_MODEL, LLM_TEMPERATURE, LLM_MAX_TOKENS
from dotenv import load_dotenv

load_dotenv()
logger = get_logger("llm_client")


class LLMClient:
    """OpenAI LLM client for chat completions"""
    
    def __init__(self):
        """Initialize OpenAI client"""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise LLMError("OPENAI_API_KEY not found in environment variables")
        
        self.client = OpenAI(api_key=api_key)
        self.model = LLM_MODEL
        self.temperature = LLM_TEMPERATURE
        self.max_tokens = LLM_MAX_TOKENS
        
        logger.info(f"LLMClient initialized with model: {self.model}")
    
    def generate_response(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        model: Optional[str] = None
    ) -> Dict:
        """
        Generate a response from the LLM
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            temperature: Optional override for temperature
            max_tokens: Optional override for max tokens
            model: Optional override for model
            
        Returns:
            Dictionary with 'content' and metadata
            
        Raises:
            LLMError: If generation fails
        """
        try:
            logger.debug(f"Generating response with {len(messages)} messages")
            
            response = self.client.chat.completions.create(
                model=model or self.model,
                messages=messages,
                temperature=temperature if temperature is not None else self.temperature,
                max_tokens=max_tokens or self.max_tokens
            )
            
            result = {
                "content": response.choices[0].message.content,
                "model": response.model,
                "finish_reason": response.choices[0].finish_reason,
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                }
            }
            
            logger.info(
                f"Generated response: {result['usage']['total_tokens']} tokens, "
                f"finish_reason={result['finish_reason']}"
            )
            
            return result
        
        except Exception as e:
            raise LLMError(f"Failed to generate response: {str(e)}")
    
    def generate_simple_response(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: Optional[float] = None
    ) -> str:
        """
        Generate a simple response with system and user prompts
        
        Args:
            system_prompt: System instruction
            user_prompt: User message
            temperature: Optional temperature override
            
        Returns:
            Response text
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        result = self.generate_response(messages, temperature=temperature)
        return result["content"]

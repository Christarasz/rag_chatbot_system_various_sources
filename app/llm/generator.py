"""Answer generation using RAG pattern"""
from typing import List, Dict, Optional
from app.core.logging import get_logger
from app.llm.client import LLMClient
from config.prompts import (
    DEFAULT_SYSTEM_PROMPT,
    RAG_PROMPT_TEMPLATE,
    NO_CONTEXT_MESSAGE
)

logger = get_logger("generator")


class AnswerGenerator:
    """Generate answers using RAG pattern"""
    
    def __init__(self):
        """Initialize generator with LLM client"""
        self.llm_client = LLMClient()
        logger.info("AnswerGenerator initialized")
    
    def generate_answer(
        self,
        question: str,
        context: str,
        system_prompt: Optional[str] = None,
        conversation_history: Optional[str] = None,
        include_context_check: bool = True
    ) -> Dict:
        """
        Generate an answer using RAG pattern
        
        Args:
            question: User's question
            context: Retrieved context from documents
            system_prompt: Optional custom system prompt
            conversation_history: Optional conversation history for context
            include_context_check: Whether to check if context exists
            
        Returns:
            Dictionary with answer and metadata
        """
        logger.info(f"Generating answer for question: {question[:100]}...")
        
        # Check if context exists
        if not context or not context.strip():
            if include_context_check:
                logger.warning("No context provided for answer generation")
                return {
                    "answer": NO_CONTEXT_MESSAGE,
                    "model_used": self.llm_client.model,
                    "context_found": False
                }
        
        # Use default system prompt if not provided
        if not system_prompt:
            system_prompt = DEFAULT_SYSTEM_PROMPT
        
        # Format the RAG prompt with optional conversation history
        if conversation_history:
            user_prompt = f"""{conversation_history}

{RAG_PROMPT_TEMPLATE.format(context=context, question=question)}"""
            logger.debug("Including conversation history in prompt")
        else:
            user_prompt = RAG_PROMPT_TEMPLATE.format(
                context=context,
                question=question
            )
        
        # Generate response
        try:
            result = self.llm_client.generate_response(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
            )
            
            return {
                "answer": result["content"],
                "model_used": result["model"],
                "context_found": True,
                "token_usage": result["usage"]
            }
        
        except Exception as e:
            logger.error(f"Error generating answer: {str(e)}")
            return {
                "answer": f"I encountered an error while generating the answer: {str(e)}",
                "model_used": self.llm_client.model,
                "context_found": bool(context),
                "error": str(e)
            }
    
    def format_answer_with_sources(
        self,
        answer: str,
        sources: List[Dict],
        include_sources: bool = True
    ) -> str:
        """
        Format answer with source citations
        
        Args:
            answer: Generated answer text
            sources: List of source documents
            include_sources: Whether to append sources
            
        Returns:
            Formatted answer with citations
        """
        if not include_sources or not sources:
            return answer
        
        # Add sources section
        sources_text = "\n\n---\n**Sources:**\n"
        
        for i, source in enumerate(sources, 1):
            pdf_name = source.get("pdf_name", "Unknown")
            page = source.get("page", "Unknown")
            score = source.get("similarity_score", 0.0)
            
            sources_text += f"{i}. {pdf_name} (Page {page}) - Relevance: {score:.2f}\n"
        
        return answer + sources_text

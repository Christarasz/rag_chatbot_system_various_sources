"""Chat endpoints for question answering"""
from fastapi import APIRouter, HTTPException
from app.core.logging import get_logger
from app.core.memory import memory_manager
from app.schemas.chat import ChatRequest, ChatResponse, ErrorResponse
from app.retrieval.retriever import DocumentRetriever
from app.llm.generator import AnswerGenerator
from config.settings import TOP_K_RESULTS

router = APIRouter()
logger = get_logger("chat_api")

# Initialize components
retriever = DocumentRetriever()
generator = AnswerGenerator()


@router.post("/ask", response_model=ChatResponse)
async def ask_question(request: ChatRequest):
    """
    Ask a question and get an answer based on the knowledge base
    
    Supports conversation memory for multi-turn interactions.
    Set use_memory=true and provide session_id for context-aware responses.
    
    Args:
        request: ChatRequest with question and optional parameters
        
    Returns:
        ChatResponse with answer and sources
        
    Raises:
        HTTPException: If processing fails
    """
    try:
        logger.info(f"Received question: {request.question[:100]}...")
        
        # Handle session management
        session_id = request.session_id
        if request.use_memory:
            if not session_id:
                # Create new session
                session_id = memory_manager.create_session()
                logger.info(f"Created new session: {session_id[:8]}...")
            
            # Add user question to history
            memory_manager.add_message(session_id, "user", request.question)
        
        # Determine top_k
        top_k = request.top_k if request.top_k else TOP_K_RESULTS
        
        # Retrieve relevant documents
        results = retriever.retrieve(
            query=request.question,
            top_k=top_k
        )
        
        # Format context
        context = retriever.format_context(results)
        
        # Add conversation history if using memory
        conversation_context = ""
        if request.use_memory and session_id:
            history = memory_manager.get_history(session_id)
            if history and len(history) > 1:  # Only if there's actual history (more than current question)
                conversation_context = memory_manager.format_history_for_llm(session_id)
                logger.info(f"Including conversation history: {len(history)} messages")
        
        # Generate answer (with optional conversation context)
        answer_data = generator.generate_answer(
            question=request.question,
            context=context,
            system_prompt=request.custom_system_prompt,
            conversation_history=conversation_context if conversation_context else None
        )
        
        # Add assistant response to history
        if request.use_memory and session_id:
            memory_manager.add_message(session_id, "assistant", answer_data["answer"])
        
        # Get sources if requested
        sources = None
        if request.include_sources and results:
            sources = retriever.get_sources(results)
        
        # Format final answer with sources if requested
        final_answer = answer_data["answer"]
        if request.include_sources and sources:
            final_answer = generator.format_answer_with_sources(
                answer=final_answer,
                sources=sources,
                include_sources=True
            )
        
        response = ChatResponse(
            answer=final_answer,
            sources=sources,
            context_found=answer_data["context_found"],
            model_used=answer_data["model_used"],
            session_id=session_id if request.use_memory else None
        )
        
        logger.info("Successfully generated response")
        return response
    
    except Exception as e:
        logger.error(f"Error processing question: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process question: {str(e)}"
        )


@router.post("/clear-session")
async def clear_session(session_id: str):
    """
    Clear a conversation session
    
    Args:
        session_id: Session to clear
        
    Returns:
        Confirmation message
    """
    try:
        memory_manager.clear_session(session_id)
        return {"status": "success", "message": f"Session {session_id[:8]}... cleared"}
    except Exception as e:
        logger.error(f"Error clearing session: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/session-stats")
async def get_session_stats():
    """
    Get statistics about active sessions
    
    Returns:
        Session statistics
    """
    try:
        # Cleanup expired sessions first
        memory_manager.cleanup_expired_sessions()
        return memory_manager.get_session_stats()
    except Exception as e:
        logger.error(f"Error getting session stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

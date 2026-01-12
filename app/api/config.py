"""Configuration endpoints for system customization"""
from fastapi import APIRouter, HTTPException
from app.core.logging import get_logger
from app.schemas.config import (
    PromptConfigRequest,
    PromptConfigResponse,
    SystemConfigResponse
)
from config import prompts, settings
from app.ingestion.state_manager import StateManager
from app.ingestion.indexer import PineconeIndexer

router = APIRouter()
logger = get_logger("config_api")

# Initialize components
state_manager = StateManager()
indexer = PineconeIndexer()

# Store runtime prompt overrides
_prompt_overrides = {}


@router.post("/prompts", response_model=PromptConfigResponse)
async def update_prompts(request: PromptConfigRequest):
    """
    Update prompt configuration
    
    Args:
        request: PromptConfigRequest with new prompt settings
        
    Returns:
        PromptConfigResponse with confirmation
    """
    try:
        logger.info("Updating prompt configuration")
        
        # Update system prompt
        if request.system_prompt:
            _prompt_overrides["system_prompt"] = request.system_prompt
            logger.info("System prompt updated")
        
        # Update user prompt template
        if request.user_prompt_template:
            _prompt_overrides["user_prompt_template"] = request.user_prompt_template
            logger.info("User prompt template updated")
        
        # Update RAG prompt template
        if request.rag_prompt_template:
            _prompt_overrides["rag_prompt_template"] = request.rag_prompt_template
            logger.info("RAG prompt template updated")
        
        # Use domain-specific prompt if specified
        if request.domain:
            domain_prompt = prompts.get_domain_prompt(request.domain)
            _prompt_overrides["system_prompt"] = domain_prompt
            logger.info(f"Applied domain prompt: {request.domain}")
        
        return PromptConfigResponse(
            status="success",
            message="Prompt configuration updated successfully",
            current_config={
                "system_prompt": _prompt_overrides.get(
                    "system_prompt",
                    prompts.DEFAULT_SYSTEM_PROMPT
                )[:100] + "...",
                "user_prompt_template": _prompt_overrides.get(
                    "user_prompt_template",
                    prompts.USER_PROMPT_TEMPLATE
                ),
                "rag_prompt_template": _prompt_overrides.get(
                    "rag_prompt_template",
                    prompts.RAG_PROMPT_TEMPLATE
                )[:100] + "..."
            }
        )
    
    except Exception as e:
        logger.error(f"Error updating prompts: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update prompts: {str(e)}"
        )


@router.get("/prompts")
async def get_current_prompts():
    """
    Get current prompt configuration
    
    Returns:
        Current prompt settings
    """
    return {
        "system_prompt": _prompt_overrides.get(
            "system_prompt",
            prompts.DEFAULT_SYSTEM_PROMPT
        ),
        "user_prompt_template": _prompt_overrides.get(
            "user_prompt_template",
            prompts.USER_PROMPT_TEMPLATE
        ),
        "rag_prompt_template": _prompt_overrides.get(
            "rag_prompt_template",
            prompts.RAG_PROMPT_TEMPLATE
        )
    }


@router.get("/system", response_model=SystemConfigResponse)
async def get_system_config():
    """
    Get current system configuration and statistics
    
    Returns:
        SystemConfigResponse with configuration details
    """
    try:
        # Get state statistics
        stats = state_manager.get_statistics()
        
        # Get index statistics
        index_stats = indexer.get_index_stats()
        
        return SystemConfigResponse(
            pinecone_index=settings.PINECONE_INDEX_NAME,
            embedding_model=settings.EMBEDDING_MODEL,
            llm_model=settings.LLM_MODEL,
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            top_k_results=settings.TOP_K_RESULTS,
            total_documents=stats["total_files"],
            total_chunks=index_stats.get("total_vectors", 0)
        )
    
    except Exception as e:
        logger.error(f"Error getting system config: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get system configuration: {str(e)}"
        )


@router.post("/reset-prompts")
async def reset_prompts():
    """
    Reset all prompts to default values
    
    Returns:
        Confirmation message
    """
    global _prompt_overrides
    _prompt_overrides = {}
    logger.info("Prompts reset to defaults")
    
    return {
        "status": "success",
        "message": "All prompts reset to default values"
    }

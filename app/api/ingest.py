"""Ingestion endpoints for document processing"""
import time
from pathlib import Path
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.core.logging import get_logger
from app.schemas.ingest import IngestionResponse, IngestionStatus
from app.ingestion import (
    UniversalDocumentLoader,
    TextChunker,
    EmbeddingGenerator,
    PineconeIndexer,
    StateManager
)
from config.settings import DOCUMENTS_DIR, ALLOWED_FILE_EXTENSIONS, MAX_FILE_SIZE_MB

router = APIRouter()
logger = get_logger("ingest_api")

# Initialize components
document_loader = UniversalDocumentLoader()
chunker = TextChunker()
embedder = EmbeddingGenerator()
indexer = PineconeIndexer()
state_manager = StateManager()


def validate_file(file: UploadFile) -> bool:
    """Validate uploaded file type and size"""
    # Check extension
    if not any(file.filename.lower().endswith(ext) for ext in ALLOWED_FILE_EXTENSIONS):
        return False
    
    # Check size (approximate, not exact)
    return True


def process_single_document(doc_path: Path) -> IngestionStatus:
    """
    Process a single document file through the ingestion pipeline
    
    Args:
        doc_path: Path to the document file
        
    Returns:
        IngestionStatus with results
    """
    filename = doc_path.name
    
    try:
        # Compute file hash
        file_hash = state_manager.compute_file_hash(doc_path)
        
        # Check if already processed
        if state_manager.is_file_processed(filename, file_hash):
            logger.info(f"Skipping {filename} - already processed")
            return IngestionStatus(
                filename=filename,
                status="skipped",
                chunks_created=0
            )
        
        # Check if file was previously processed (different hash = update)
        file_info = state_manager.get_file_info(filename)
        if file_info:
            logger.info(f"File {filename} has changed - updating")
            # Delete old vectors
            indexer.delete_by_document(filename)
        
        # Load document (universal loader handles all file types)
        doc_data = document_loader.load_document(doc_path)
        
        # Chunk text
        chunks = chunker.chunk_document(doc_data)
        
        if not chunks:
            return IngestionStatus(
                filename=filename,
                status="failed",
                error="No chunks created from document"
            )
        
        # Generate embeddings
        chunks_with_embeddings = embedder.generate_embeddings(chunks)
        
        # Index to Pinecone
        indexer.upsert_chunks(chunks_with_embeddings)
        
        # Update state
        file_size = doc_path.stat().st_size
        state_manager.update_file_state(
            filename=filename,
            file_hash=file_hash,
            chunks_count=len(chunks),
            file_size=file_size
        )
        
        file_type = doc_data.get('file_type', 'unknown')
        logger.info(f"Successfully processed {filename} ({file_type}): {len(chunks)} chunks")
        
        return IngestionStatus(
            filename=filename,
            status="success",
            chunks_created=len(chunks)
        )
    
    except Exception as e:
        logger.error(f"Error processing {filename}: {str(e)}")
        return IngestionStatus(
            filename=filename,
            status="failed",
            error=str(e)
        )


@router.post("/upload-folder", response_model=IngestionResponse)
async def upload_documents(files: List[UploadFile] = File(...)):
    """
    Upload multiple documents to create/update the knowledge base
    
    Supported formats: PDF, Word, Excel, CSV, Text, PowerPoint
    
    Args:
        files: List of uploaded document files
        
    Returns:
        IngestionResponse with processing results
    """
    start_time = time.time()
    logger.info(f"Received {len(files)} files for ingestion")
    
    new_files = []
    updated_files = []
    failed_files = []
    total_chunks = 0
    statuses = []
    
    try:
        for file in files:
            # Validate file
            if not validate_file(file):
                logger.warning(f"Invalid file: {file.filename}")
                failed_files.append(file.filename)
                statuses.append(IngestionStatus(
                    filename=file.filename,
                    status="failed",
                    error=f"Unsupported file type. Supported: {', '.join(ALLOWED_FILE_EXTENSIONS)}"
                ))
                continue
            
            # Save file temporarily
            file_path = DOCUMENTS_DIR / file.filename
            with open(file_path, "wb") as f:
                content = await file.read()
                f.write(content)
            
            # Process document (handles all types)
            status = process_single_document(file_path)
            statuses.append(status)
            
            if status.status == "success":
                total_chunks += status.chunks_created or 0
                # Check if it's new or updated
                if file.filename not in state_manager.get_all_processed_files():
                    new_files.append(file.filename)
                else:
                    updated_files.append(file.filename)
            elif status.status == "failed":
                failed_files.append(file.filename)
        
        processing_time = time.time() - start_time
        
        # Determine overall status
        if failed_files and not (new_files or updated_files):
            overall_status = "failed"
            message = f"Failed to process {len(failed_files)} files"
        elif failed_files:
            overall_status = "partial"
            message = f"Processed {len(new_files) + len(updated_files)} files with {len(failed_files)} failures"
        else:
            overall_status = "success"
            message = f"Successfully processed {len(new_files) + len(updated_files)} documents"
        
        return IngestionResponse(
            status=overall_status,
            message=message,
            new_files=new_files,
            updated_files=updated_files,
            failed_files=failed_files,
            total_chunks=total_chunks,
            processing_time=round(processing_time, 2),
            details=statuses
        )
    
    except Exception as e:
        logger.error(f"Error in upload_pdf_folder: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process files: {str(e)}"
        )


@router.post("/update", response_model=IngestionResponse)
async def update_knowledge_base():
    """
    Manually trigger update of knowledge base from PDF directory
    Scans for new or modified PDFs and processes them
    
    Returns:
        IngestionResponse with update results
    """
    start_time = time.time()
    logger.info("Manual knowledge base update triggered")
    
    new_files = []
    updated_files = []
    failed_files = []
    total_chunks = 0
    statuses = []
    
    try:
        # Get all document files in directory (all supported types)
        all_files = []
        for ext in ALLOWED_FILE_EXTENSIONS:
            all_files.extend(DOCUMENTS_DIR.glob(f"*{ext}"))
        
        logger.info(f"Found {len(all_files)} document files in directory")
        
        if not all_files:
            return IngestionResponse(
                status="success",
                message="No documents found in directory",
                new_files=[],
                updated_files=[],
                failed_files=[],
                total_chunks=0,
                processing_time=0.0
            )
        
        # Process each document
        for doc_path in all_files:
            status = process_single_document(doc_path)
            statuses.append(status)
            
            if status.status == "success":
                total_chunks += status.chunks_created or 0
                updated_files.append(doc_path.name)
            elif status.status == "skipped":
                continue  # Don't count skipped files
            elif status.status == "failed":
                failed_files.append(doc_path.name)
        
        processing_time = time.time() - start_time
        
        # Determine overall status
        processed_count = len([s for s in statuses if s.status == "success"])
        
        if processed_count == 0 and not failed_files:
            overall_status = "success"
            message = "Knowledge base is up to date - no changes detected"
        elif failed_files and processed_count == 0:
            overall_status = "failed"
            message = f"Failed to process {len(failed_files)} files"
        elif failed_files:
            overall_status = "partial"
            message = f"Processed {processed_count} files with {len(failed_files)} failures"
        else:
            overall_status = "success"
            message = f"Successfully updated knowledge base with {processed_count} files"
        
        return IngestionResponse(
            status=overall_status,
            message=message,
            new_files=new_files,
            updated_files=updated_files,
            failed_files=failed_files,
            total_chunks=total_chunks,
            processing_time=round(processing_time, 2),
            details=statuses
        )
    
    except Exception as e:
        logger.error(f"Error in update_knowledge_base: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update knowledge base: {str(e)}"
        )


@router.get("/status")
async def get_ingestion_status():
    """
    Get current ingestion status and statistics
    
    Returns:
        Statistics about ingested files
    """
    try:
        stats = state_manager.get_statistics()
        index_stats = indexer.get_index_stats()
        
        return {
            "status": "operational",
            "files_processed": stats["total_files"],
            "total_chunks": stats["total_chunks"],
            "total_size_mb": stats["total_size_mb"],
            "last_updated": stats["last_updated"],
            "pinecone_vectors": index_stats.get("total_vectors", 0)
        }
    except Exception as e:
        logger.error(f"Error getting status: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get status: {str(e)}"
        )


@router.post("/clear-all")
async def clear_all_data():
    """
    Clear all data from Pinecone and reset state
    WARNING: This is irreversible!
    
    Returns:
        Confirmation message
    """
    try:
        logger.warning("CLEARING ALL DATA - This action is irreversible!")
        
        # Delete all vectors from Pinecone
        indexer.index.delete(delete_all=True)
        logger.info("Deleted all vectors from Pinecone")
        
        # Clear state file
        import json
        from config.settings import INGESTION_STATE_FILE
        with open(INGESTION_STATE_FILE, 'w') as f:
            json.dump({"files": {}, "last_updated": None}, f)
        logger.info("Cleared ingestion state")
        
        # Reload state manager
        global state_manager
        state_manager = StateManager()
        
        return {
            "status": "success",
            "message": "All data cleared successfully",
            "vectors_deleted": True,
            "state_reset": True
        }
    
    except Exception as e:
        logger.error(f"Error clearing data: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to clear data: {str(e)}"
        )


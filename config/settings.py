"""
Static Configuration Parameters
All non-sensitive configuration should be defined here.
Sensitive data (API keys) should be in .env file.
"""
import os
from pathlib import Path

# ===========================
# PROJECT PATHS
# ===========================
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DOCUMENTS_DIR = DATA_DIR / "documents"  # Changed from pdfs to documents
STATE_DIR = DATA_DIR / "state"
INGESTION_STATE_FILE = STATE_DIR / "ingestion_state.json"

# Ensure directories exist
DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
STATE_DIR.mkdir(parents=True, exist_ok=True)

# ===========================
# PINECONE CONFIGURATION
# ===========================
PINECONE_INDEX_NAME = "company-knowledge-base"
PINECONE_DIMENSION = 1536  # For text-embedding-3-small
PINECONE_METRIC = "cosine"
PINECONE_CLOUD = "aws"
PINECONE_REGION = "us-east-1"
AUTO_CREATE_INDEX = True  # Automatically create index if it doesn't exist

# ===========================
# OPENAI CONFIGURATION
# ===========================
EMBEDDING_MODEL = "text-embedding-3-small"
LLM_MODEL = "gpt-4o-mini"  # Cost-effective, high-quality
LLM_TEMPERATURE = 0.0  # Deterministic responses for factual Q&A
LLM_MAX_TOKENS = 800  # Maximum response length

# ===========================
# CHUNKING STRATEGY
# ===========================
CHUNK_SIZE = 1000  # Characters per chunk
CHUNK_OVERLAP = 200  # Overlap between chunks for context continuity
MIN_CHUNK_SIZE = 100  # Minimum viable chunk size

# ===========================
# RETRIEVAL CONFIGURATION
# ===========================
TOP_K_RESULTS = 5  # Number of similar chunks to retrieve
SIMILARITY_THRESHOLD = 0.0  # Minimum similarity score (0-1) - Set to 0 to accept all results

# ===========================
# FILE VALIDATION
# ===========================
ALLOWED_FILE_EXTENSIONS = [
    ".pdf",   # PDF documents
    ".docx", ".doc",  # Word documents
    ".xlsx", ".xls",  # Excel spreadsheets
    ".csv",  # CSV files
    ".txt", ".md",  # Text files
    ".pptx", ".ppt"  # PowerPoint presentations
]
MAX_FILE_SIZE_MB = 50  # Maximum file size in MB
MAX_FOLDER_SIZE_MB = 500  # Maximum total folder size

# ===========================
# LOGGING
# ===========================
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# ===========================
# API CONFIGURATION
# ===========================
API_V1_PREFIX = "/api/v1"
API_TITLE = "RAG Chatbot System"
API_DESCRIPTION = "Professional RAG-based chatbot with Pinecone and OpenAI"
API_VERSION = "1.0.0"

# ===========================
# RATE LIMITING (Production)
# ===========================
RATE_LIMIT_REQUESTS = 100  # Requests per minute per IP
ENABLE_RATE_LIMITING = False  # Set to True in production

# ===========================
# CORS CONFIGURATION
# ===========================
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8000",
]
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_METHODS = ["*"]
CORS_ALLOW_HEADERS = ["*"]

# Project Structure & Architecture

## 📁 Complete File Structure

```
rag-chatbot-system/
│
├── app/                                    # Main application code
│   ├── __init__.py
│   ├── main.py                            # FastAPI application entry
│   │
│   ├── api/                               # API endpoints
│   │   ├── __init__.py
│   │   ├── health.py                      # Health check
│   │   ├── chat.py                        # Question answering
│   │   ├── ingest.py                      # PDF ingestion
│   │   └── config.py                      # Configuration
│   │
│   ├── core/                              # Core utilities
│   │   ├── __init__.py
│   │   ├── logging.py                     # Logging setup
│   │   └── exceptions.py                  # Custom exceptions
│   │
│   ├── ingestion/                         # PDF → Vector DB pipeline
│   │   ├── __init__.py
│   │   ├── pdf_loader.py                  # Extract text from PDFs
│   │   ├── chunking.py                    # Split text into chunks
│   │   ├── embeddings.py                  # Create embeddings
│   │   ├── indexer.py                     # Store in Pinecone
│   │   └── state_manager.py              # Track processed files
│   │
│   ├── retrieval/                         # Vector search
│   │   ├── __init__.py
│   │   ├── vector_store.py                # Pinecone client
│   │   └── retriever.py                   # Semantic search
│   │
│   ├── llm/                               # LLM interaction
│   │   ├── __init__.py
│   │   ├── client.py                      # OpenAI wrapper
│   │   └── generator.py                   # RAG answer generation
│   │
│   └── schemas/                           # Pydantic models
│       ├── __init__.py
│       ├── chat.py                        # Chat models
│       ├── ingest.py                      # Ingestion models
│       └── config.py                      # Config models
│
├── config/                                # Configuration (NON-SENSITIVE)
│   ├── __init__.py
│   ├── settings.py                        # ⭐ Static parameters
│   └── prompts.py                         # ⭐ Prompt templates
│
├── data/                                  # Data storage
│   ├── pdfs/                              # PDF files location
│   │   └── .gitkeep
│   └── state/                             # Ingestion state
│       └── ingestion_state.json           # (auto-generated)
│
├── tests/                                 # Unit tests
│   ├── __init__.py
│   ├── test_ingestion.py
│   └── test_retrieval.py
│
├── .env                                   # ⚠️ SENSITIVE - API keys
├── .env.example                           # Template for .env
├── .gitignore                             # Git ignore rules
├── requirements.txt                       # Python dependencies
├── README.md                              # Main documentation
└── USAGE_GUIDE.md                         # Detailed usage guide
```

---

## 🏗️ Architecture Overview

### High-Level Flow

```
┌─────────────┐
│ User Upload │
│   PDFs      │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────┐
│   INGESTION PIPELINE (One-time)    │
├─────────────────────────────────────┤
│ 1. PDF Loader    → Extract text    │
│ 2. Chunker       → Split into parts│
│ 3. Embeddings    → Create vectors  │
│ 4. Indexer       → Store Pinecone  │
│ 5. State Manager → Track files     │
└──────┬──────────────────────────────┘
       │
       ▼
┌─────────────┐
│  Pinecone   │
│ Vector DB   │
└──────┬──────┘
       │
       │ (Runtime - per question)
       │
       ▼
┌─────────────────────────────────────┐
│      CHAT PIPELINE (Runtime)        │
├─────────────────────────────────────┤
│ 1. User Question                    │
│ 2. Embed Question                   │
│ 3. Search Pinecone (similarity)     │
│ 4. Retrieve Top-K chunks            │
│ 5. Format Context                   │
│ 6. LLM Generate Answer              │
│ 7. Return with Sources              │
└─────────────────────────────────────┘
       │
       ▼
┌─────────────┐
│    User     │
│   Answer    │
└─────────────┘
```

---

## 🔧 Component Responsibilities

### Ingestion Pipeline (app/ingestion/)

| Component | File | Responsibility |
|-----------|------|----------------|
| **PDF Loader** | `pdf_loader.py` | Extract text from PDF files |
| **Chunker** | `chunking.py` | Split text into overlapping chunks |
| **Embedder** | `embeddings.py` | Generate vector embeddings (OpenAI) |
| **Indexer** | `indexer.py` | Store/delete vectors in Pinecone |
| **State Manager** | `state_manager.py` | Track which files are processed |

### Retrieval Pipeline (app/retrieval/)

| Component | File | Responsibility |
|-----------|------|----------------|
| **Vector Store** | `vector_store.py` | Query Pinecone for similar vectors |
| **Retriever** | `retriever.py` | Format results, extract sources |

### LLM Pipeline (app/llm/)

| Component | File | Responsibility |
|-----------|------|----------------|
| **LLM Client** | `client.py` | Call OpenAI API |
| **Generator** | `generator.py` | RAG answer generation with context |

### API Layer (app/api/)

| Endpoint | File | Purpose |
|----------|------|---------|
| `/health` | `health.py` | Health check |
| `/chat/ask` | `chat.py` | Answer questions |
| `/ingest/upload-folder` | `ingest.py` | Upload PDFs |
| `/ingest/update` | `ingest.py` | Manual DB update |
| `/config/prompts` | `config.py` | Customize prompts |

---

## 📊 Data Flow

### Ingestion (One-Time)

```
PDF File
  ↓
[pdf_loader.py]     → Extract text per page
  ↓
[chunking.py]       → Split into chunks (size: 1000, overlap: 200)
  ↓
[embeddings.py]     → text-embedding-3-small (1536 dimensions)
  ↓
[indexer.py]        → Upsert to Pinecone
  ↓
[state_manager.py]  → Save hash in ingestion_state.json
```

### Query (Runtime)

```
User Question
  ↓
[embeddings.py]     → Embed question
  ↓
[vector_store.py]   → Query Pinecone (cosine similarity)
  ↓
[retriever.py]      → Format top-k results as context
  ↓
[generator.py]      → Combine: system prompt + context + question
  ↓
[client.py]         → Call OpenAI (gpt-4o-mini)
  ↓
Answer + Sources
```

---

## ⚙️ Configuration System

### Sensitive Data (.env)
```bash
OPENAI_API_KEY=sk-...
PINECONE_API_KEY=...
```

### Static Parameters (config/settings.py)
```python
# All non-sensitive configuration
PINECONE_INDEX_NAME = "company-knowledge-base"
CHUNK_SIZE = 1000
TOP_K_RESULTS = 5
LLM_MODEL = "gpt-4o-mini"
# etc.
```

### Prompts (config/prompts.py)
```python
# Customizable prompt templates
DEFAULT_SYSTEM_PROMPT = """..."""
RAG_PROMPT_TEMPLATE = """..."""
```

**Design Decision:** Separation of concerns:
- `.env` → Secrets (never committed)
- `settings.py` → Static config (committed)
- `prompts.py` → Domain logic (committed)

---

## 🎯 Key Design Patterns

### 1. Single Responsibility Principle
Each module has one clear purpose:
- `pdf_loader.py` → ONLY loads PDFs
- `chunking.py` → ONLY chunks text
- `embeddings.py` → ONLY creates embeddings

### 2. Dependency Injection
Components don't create dependencies:
```python
# Good (used in this project)
retriever = DocumentRetriever()  # Creates its own dependencies
```

### 3. Configuration Over Code
Behavior changes via config, not code:
```python
# Change behavior
config/prompts.py → Different domain
config/settings.py → Different parameters
```

### 4. State Management
Incremental updates via state file:
```json
{
  "files": {
    "manual.pdf": {
      "file_hash": "abc123...",
      "chunks_count": 45
    }
  }
}
```

### 5. Error Handling
Custom exceptions for different failure modes:
```python
raise PDFProcessingError("...")
raise VectorStoreError("...")
raise LLMError("...")
```

---

## 🚀 Extension Points

### Add New Embedding Model
```python
# config/settings.py
EMBEDDING_MODEL = "text-embedding-3-large"
PINECONE_DIMENSION = 3072
```

### Add New LLM
```python
# config/settings.py
LLM_MODEL = "gpt-4o"
```

### Add Caching
```python
# app/llm/generator.py
from functools import lru_cache

@lru_cache(maxsize=100)
def generate_answer_cached(question, context):
    ...
```

### Add Authentication
```python
# app/main.py
from fastapi.security import HTTPBearer

security = HTTPBearer()

@app.get("/api/v1/chat/ask")
async def ask(request, token = Depends(security)):
    # Verify token
    ...
```

---

## 📝 Files You'll Modify Most

### For Domain Adaptation:
1. **config/prompts.py** ⭐ (90% of customization)
   - Change system prompt
   - Adjust RAG template
   - Add domain-specific examples

2. **config/settings.py** (Occasional)
   - Change index name
   - Adjust chunk sizes
   - Tune retrieval parameters

### Files You'll NEVER Modify:
- ❌ app/ingestion/* (generic pipeline)
- ❌ app/retrieval/* (generic search)
- ❌ app/llm/* (generic generation)
- ❌ app/api/* (standard endpoints)

---

## 🧪 Testing Strategy

```
tests/
├── test_ingestion.py     → Test chunking, state management
├── test_retrieval.py     → Test context formatting, sources
└── test_chat.py          → (Not included, add integration tests)
```

Run tests:
```bash
pytest
pytest --cov=app tests/
```

---

## 📦 Deployment Structure

```
Production:
├── app/          → Application code
├── config/       → Configuration
├── data/
│   ├── pdfs/     → Persistent volume
│   └── state/    → Persistent volume
├── .env          → Environment-specific secrets
└── logs/         → Application logs
```

---

## 🔒 Security Considerations

1. **Never commit .env**
   - ✅ Added to .gitignore
   
2. **Validate uploads**
   - ✅ PDF-only check
   - ✅ Size limits
   
3. **Rate limiting**
   - ⚠️ Implement in production
   
4. **Authentication**
   - ⚠️ Add for production
   
5. **Input sanitization**
   - ✅ Pydantic validation

---

This architecture is:
- ✅ Production-ready
- ✅ Easily testable
- ✅ Domain-agnostic
- ✅ Maintainable
- ✅ Scalable

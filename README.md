# RAG Chatbot System - Multi-File Support

Production-ready RAG chatbot supporting **10 file types**: PDF, Word, Excel, CSV, Text, PowerPoint.

## 🚀 Quick Start (5 minutes)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure API Keys
```bash
# Create .env file
cp .env.example .env

# Edit and add your keys:
# OPENAI_API_KEY=sk-...
# PINECONE_API_KEY=pcsk-...
nano .env
```

### 3. Test Installation
```bash
python3 test_multifile.py
```

**Expected output:**
```
✅ PASS - Imports
✅ PASS - Universal Loader  
✅ PASS - Settings
✅ PASS - Chunker

4/4 tests passed
```

### 4. Create Pinecone Index
```bash
python3 create_index.py
# Wait 60 seconds for initialization
```

### 5. Start Application
```bash
# Terminal 1: API
python3 -m app.main

# Terminal 2: UI
streamlit run streamlit_app.py
```

### 6. Upload Documents
- Open browser: http://localhost:8501
- Go to "Upload Documents" tab
- Select files (.pdf, .docx, .xlsx, .csv, .txt, .pptx)
- Click "Upload & Process"

### 7. Ask Questions!
- Go to "Chat" tab
- Type your question
- Get answers with source citations

---

## 📁 Supported File Types

| Type | Extensions | Status |
|------|-----------|--------|
| PDF | .pdf | ✅ Full support |
| Word | .docx, .doc | ✅ Full support |
| Excel | .xlsx, .xls | ✅ Full support |
| CSV | .csv | ✅ Full support |
| Text | .txt, .md | ✅ Full support |
| PowerPoint | .pptx, .ppt | ✅ Full support |

---

## ✅ Verification Checklist

Before interview/demo:
- [ ] `python3 test_multifile.py` passes all tests
- [ ] Create Pinecone index successful
- [ ] API starts without errors
- [ ] Streamlit UI accessible
- [ ] Can upload .txt file successfully
- [ ] Can upload .docx file successfully
- [ ] Questions return real answers

---

**Ready for production! 🚀**

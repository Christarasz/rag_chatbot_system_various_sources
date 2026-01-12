"""
Streamlit UI for RAG Chatbot System
Simple, professional interface
"""
import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000/api/v1"

st.set_page_config(page_title="RAG Chatbot", page_icon="🤖", layout="wide")

st.markdown("""
<style>
.main-title {text-align: center; color: #1f77b4; margin-bottom: 2rem;}
.chat-user {background-color: #e3f2fd; padding: 1rem; border-radius: 10px; margin: 0.5rem 0;}
.chat-bot {background-color: #f5f5f5; padding: 1rem; border-radius: 10px; margin: 0.5rem 0;}
</style>
""", unsafe_allow_html=True)

if 'messages' not in st.session_state:
    st.session_state.messages = []

def check_api():
    try:
        return requests.get(f"{API_URL}/health", timeout=2).status_code == 200
    except:
        return False

def ask(q, top_k=5, session_id=None, use_memory=False):
    try:
        payload = {
            "question": q,
            "top_k": top_k,
            "include_sources": True,
            "use_memory": use_memory
        }
        if session_id:
            payload["session_id"] = session_id
        
        r = requests.post(f"{API_URL}/chat/ask", json=payload, timeout=60)
        return r.json() if r.status_code == 200 else None
    except Exception as e:
        st.error(f"Error: {e}")
        return None

def upload(files):
    try:
        # Map extensions to MIME types
        mime_types = {
            '.pdf': 'application/pdf',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.doc': 'application/msword',
            '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            '.xls': 'application/vnd.ms-excel',
            '.csv': 'text/csv',
            '.txt': 'text/plain',
            '.md': 'text/markdown',
            '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
            '.ppt': 'application/vnd.ms-powerpoint'
        }
        
        data = []
        for f in files:
            ext = '.' + f.name.split('.')[-1].lower()
            mime_type = mime_types.get(ext, 'application/octet-stream')
            data.append(("files", (f.name, f, mime_type)))
        
        r = requests.post(f"{API_URL}/ingest/upload-folder", files=data, timeout=300)
        return r.json() if r.status_code == 200 else None
    except Exception as e:
        st.error(f"Error: {e}")
        return None

def get_status():
    try:
        r = requests.get(f"{API_URL}/ingest/status", timeout=5)
        return r.json() if r.status_code == 200 else None
    except:
        return None

def update_prompts(system=None, user=None):
    try:
        payload = {}
        if system:
            payload["system_prompt"] = system
        if user:
            payload["user_prompt_template"] = user
        r = requests.post(f"{API_URL}/config/prompts", json=payload)
        return r.status_code == 200
    except:
        return False

def get_prompts():
    try:
        r = requests.get(f"{API_URL}/config/prompts")
        return r.json() if r.status_code == 200 else None
    except:
        return None

def clear_database():
    """Clear all data from Pinecone"""
    try:
        r = requests.post(f"{API_URL}/ingest/clear-all", timeout=30)
        return r.json() if r.status_code == 200 else None
    except Exception as e:
        st.error(f"Error: {e}")
        return None

# Main UI
st.markdown("<h1 class='main-title'>🤖 RAG Chatbot System</h1>", unsafe_allow_html=True)

if not check_api():
    st.error("❌ API not running! Start with: `python -m app.main`")
    st.stop()

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    
    status = get_status()
    if status:
        st.metric("📄 Documents", status.get("files_processed", 0))
        st.metric("🧩 Chunks", status.get("total_chunks", 0))
    
    st.divider()
    top_k = st.slider("Top-K", 1, 10, 5)
    
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    
    st.divider()
    with st.expander("❓ Help"):
        st.markdown("""
        1. Upload Documents
        2. Ask questions  
        3. Customize prompts (optional)
        """)

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["💬 Chat", "📤 Upload", "✏️ Prompts", "🗑️ Clear Data"])

# CHAT
with tab1:
    st.subheader("Ask Questions")
    
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(f"<div class='chat-user'><b>You:</b> {msg['content']}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='chat-bot'><b>Assistant:</b> {msg['content']}</div>", unsafe_allow_html=True)
            if msg.get("sources"):
                with st.expander("📚 Sources"):
                    for i, s in enumerate(msg["sources"], 1):
                        st.write(f"{i}. {s['pdf_name']} (p.{s['page']}) - {s['similarity_score']:.2f}")
    
    st.divider()
    
    col1, col2 = st.columns([5, 1])
    with col1:
        q = st.text_input("Question:", placeholder="What are the safety procedures?")
    with col2:
        st.write("")
        st.write("")
        ask_btn = st.button("Ask", use_container_width=True, type="primary")
    
    if ask_btn and q:
        st.session_state.messages.append({"role": "user", "content": q})
        
        with st.spinner("Thinking..."):
            result = ask(q, top_k)
            if result:
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result.get("answer"),
                    "sources": result.get("sources", [])
                })
                if not result.get("context_found"):
                    st.warning("⚠️ No context found")
                st.rerun()

# UPLOAD
with tab2:
    st.subheader("Upload Documents")
    
    # Add a key that changes after upload to reset the file uploader
    if 'upload_key' not in st.session_state:
        st.session_state.upload_key = 0
    
    files = st.file_uploader(
        "Select Documents", 
        type=['pdf', 'docx', 'doc', 'xlsx', 'xls', 'csv', 'txt', 'md', 'pptx', 'ppt'],
        accept_multiple_files=True,
        key=f"uploader_{st.session_state.upload_key}",  # ← ADD THIS LINE
        help="Supported: PDF, Word, Excel, CSV, Text, PowerPoint"
    )
    
    if files:
        st.success(f"✅ {len(files)} files")
        
        if st.button("⬆️ Upload", type="primary", use_container_width=True):
            with st.spinner("Processing..."):
                result = upload(files)
                if result:
                    st.success(result.get('message'))
                    col1, col2 = st.columns(2)
                    col1.metric("New", len(result.get('new_files', [])))
                    col2.metric("Chunks", result.get('total_chunks', 0))
                    st.info("✅ Done! Go to Chat tab")
                    
                    st.session_state.upload_key += 1  
                    st.rerun()  

# PROMPTS
with tab3:
    st.subheader("✏️ Customize Prompts")
    
    st.info("💡 Customize how the AI responds to adapt to your business")
    
    # Load current
    if st.button("🔄 Load Current"):
        p = get_prompts()
        if p:
            st.session_state['sys_prompt'] = p.get('system_prompt', '')
            st.session_state['user_prompt'] = p.get('user_prompt_template', '')
            st.success("Loaded!")
    
    st.divider()
    
    # System Prompt
    st.markdown("**System Prompt** (Defines AI behavior)")
    sys_prompt = st.text_area(
        "System Prompt",
        value=st.session_state.get('sys_prompt', ''),
        height=200,
        placeholder="You are an intelligent assistant...",
        label_visibility="collapsed"
    )
    
    st.divider()
    
    # User Prompt Template  
    st.markdown("**User Prompt Template** (How questions are formatted)")
    user_prompt = st.text_area(
        "User Prompt",
        value=st.session_state.get('user_prompt', ''),
        height=100,
        placeholder="Based on context, answer: {question}",
        label_visibility="collapsed"
    )
    
    st.divider()
    
    # Save
    if st.button("💾 Save Prompts", type="primary", use_container_width=True):
        if update_prompts(sys_prompt, user_prompt):
            st.success("✅ Saved!")
            st.session_state['sys_prompt'] = sys_prompt
            st.session_state['user_prompt'] = user_prompt
        else:
            st.error("❌ Failed")
    
    st.divider()
    
    # Examples
    with st.expander("📚 Example Prompts"):
        st.markdown("""
        **Shipping Company:**
        ```
        You are a maritime assistant.
        Answer based on shipping procedures.
        Prioritize safety and compliance.
        ```
        
        **Medical:**
        ```
        You are a medical practice assistant.
        Answer based on procedures and policies.
        Never provide medical advice.
        ```
        
        **Legal:**
        ```
        You are a legal documentation assistant.
        Reference existing documents only.
        Never provide legal advice.
        ```
        """)

# CLEAR DATA
with tab4:
    st.subheader("🗑️ Clear Knowledge Database")
    
    st.warning("⚠️ **WARNING: This action is PERMANENT and cannot be undone!**")
    
    st.markdown("""
    This will:
    - ✅ Delete ALL vectors from Pinecone
    - ✅ Reset the ingestion state
    - ✅ Clear all document records
    
    **Use this when:**
    - You want to start fresh with new documents
    - You're switching to a completely different domain
    - You need to completely reset the system
    
    **After clearing:**
    - Go to Upload tab
    - Upload your new PDFs
    - Start chatting with the new knowledge base
    """)
    
    st.divider()
    
    # Current status
    if status:
        st.info(f"**Current Database:** {status.get('files_processed', 0)} files, {status.get('total_chunks', 0)} chunks")
    
    st.divider()
    
    # Confirmation checkbox
    confirm = st.checkbox("⚠️ I understand this will delete ALL data permanently")
    
    if confirm:
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🗑️ CLEAR ALL DATA", type="primary", use_container_width=True):
                with st.spinner("Clearing database... This may take a moment..."):
                    result = clear_database()
                    
                    if result and result.get("status") == "success":
                        st.success("✅ **All data cleared successfully!**")
                        st.balloons()
                        st.info("You can now upload new documents in the Upload tab")
                        
                        # Wait a moment then rerun to update status
                        import time
                        time.sleep(2)
                        st.rerun()
                    else:
                        st.error("❌ Failed to clear data. Check API logs for details.")
        
        with col2:
            if st.button("❌ Cancel", use_container_width=True):
                st.info("Cancelled - no data was deleted")
    else:
        st.info("☝️ Check the box above to enable the Clear button")

st.divider()
st.caption("RAG Chatbot v1.0 - Professional Document Q&A System")

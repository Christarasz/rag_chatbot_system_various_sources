"""
Conversation Memory Manager
Simple session-based memory for multi-turn conversations
"""
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import uuid
from app.core.logging import get_logger

logger = get_logger("memory")


class ConversationMemory:
    """Manages conversation history for multi-turn interactions"""
    
    def __init__(self, max_history: int = 5, session_timeout_minutes: int = 30):
        """
        Initialize conversation memory
        
        Args:
            max_history: Maximum number of turns to remember
            session_timeout_minutes: Session expires after this many minutes of inactivity
        """
        self.max_history = max_history
        self.session_timeout = timedelta(minutes=session_timeout_minutes)
        self.sessions: Dict[str, Dict] = {}
        logger.info(f"ConversationMemory initialized: max_history={max_history}, timeout={session_timeout_minutes}min")
    
    def create_session(self) -> str:
        """
        Create a new conversation session
        
        Returns:
            session_id: Unique session identifier
        """
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = {
            "history": [],
            "last_activity": datetime.now(),
            "created_at": datetime.now()
        }
        logger.info(f"Created new session: {session_id}")
        return session_id
    
    def add_message(self, session_id: str, role: str, content: str):
        """
        Add a message to conversation history
        
        Args:
            session_id: Session identifier
            role: 'user' or 'assistant'
            content: Message content
        """
        if session_id not in self.sessions:
            logger.warning(f"Session {session_id} not found, creating new session")
            self.sessions[session_id] = {
                "history": [],
                "last_activity": datetime.now(),
                "created_at": datetime.now()
            }
        
        session = self.sessions[session_id]
        session["history"].append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        session["last_activity"] = datetime.now()
        
        # Keep only recent history
        if len(session["history"]) > self.max_history * 2:  # *2 for user+assistant pairs
            session["history"] = session["history"][-(self.max_history * 2):]
        
        logger.debug(f"Added {role} message to session {session_id[:8]}...")
    
    def get_history(self, session_id: str, include_system: bool = False) -> List[Dict[str, str]]:
        """
        Get conversation history for a session
        
        Args:
            session_id: Session identifier
            include_system: Whether to include system prompt
            
        Returns:
            List of message dicts with 'role' and 'content'
        """
        if session_id not in self.sessions:
            logger.warning(f"Session {session_id} not found")
            return []
        
        # Check if session expired
        session = self.sessions[session_id]
        if datetime.now() - session["last_activity"] > self.session_timeout:
            logger.info(f"Session {session_id[:8]}... expired, clearing")
            del self.sessions[session_id]
            return []
        
        history = [
            {"role": msg["role"], "content": msg["content"]}
            for msg in session["history"]
        ]
        
        return history
    
    def clear_session(self, session_id: str):
        """Clear a specific session"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"Cleared session {session_id[:8]}...")
    
    def cleanup_expired_sessions(self):
        """Remove expired sessions"""
        now = datetime.now()
        expired = [
            sid for sid, session in self.sessions.items()
            if now - session["last_activity"] > self.session_timeout
        ]
        
        for sid in expired:
            del self.sessions[sid]
            logger.info(f"Removed expired session {sid[:8]}...")
        
        if expired:
            logger.info(f"Cleaned up {len(expired)} expired sessions")
    
    def get_session_stats(self) -> Dict:
        """Get statistics about active sessions"""
        return {
            "total_sessions": len(self.sessions),
            "sessions": {
                sid[:8]: {
                    "messages": len(session["history"]),
                    "last_activity": session["last_activity"].isoformat(),
                    "age_minutes": (datetime.now() - session["created_at"]).total_seconds() / 60
                }
                for sid, session in self.sessions.items()
            }
        }
    
    def format_history_for_llm(self, session_id: str, max_tokens: int = 2000) -> str:
        """
        Format conversation history as context for LLM
        
        Args:
            session_id: Session identifier
            max_tokens: Approximate token limit (chars * 0.25)
            
        Returns:
            Formatted conversation history string
        """
        history = self.get_history(session_id)
        if not history:
            return ""
        
        formatted = "Previous conversation:\n"
        char_limit = max_tokens * 4  # Rough estimate: 1 token ≈ 4 chars
        
        for msg in history:
            line = f"{msg['role'].title()}: {msg['content']}\n"
            if len(formatted) + len(line) > char_limit:
                break
            formatted += line
        
        return formatted


# Global memory instance
memory_manager = ConversationMemory(max_history=5, session_timeout_minutes=30)

"""
Session Manager - Handles user sessions and tokens
"""
import secrets
from datetime import datetime, timedelta
from typing import Optional, Tuple
from src.database.database import DatabaseManager
from config import SESSION_TIMEOUT_MINUTES


class SessionManager:
    """
    Manages user sessions and session tokens
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize session manager
        
        Args:
            db_manager: Database manager instance
        """
        self.db = db_manager
        self.active_sessions = {}  # In-memory cache of active sessions
    
    def create_session(self, user_id: int) -> str:
        """
        Create a new session for a user
        
        Args:
            user_id: User's ID
            
        Returns:
            Session token
        """
        # Generate secure random token
        session_token = secrets.token_urlsafe(32)
        
        # Calculate expiration time
        expires_at = (datetime.now() + timedelta(minutes=SESSION_TIMEOUT_MINUTES)).isoformat()
        
        # Store in database
        self.db.create_session(user_id, session_token, expires_at)
        
        # Cache in memory
        self.active_sessions[session_token] = {
            'user_id': user_id,
            'expires_at': expires_at
        }
        
        return session_token
    
    def validate_session(self, session_token: str) -> Tuple[bool, Optional[int]]:
        """
        Validate a session token
        
        Args:
            session_token: Token to validate
            
        Returns:
            Tuple of (is_valid, user_id)
        """
        # Check in-memory cache first
        if session_token in self.active_sessions:
            session = self.active_sessions[session_token]
            expires_at = datetime.fromisoformat(session['expires_at'])
            
            if datetime.now() < expires_at:
                return True, session['user_id']
            else:
                # Session expired, remove it
                self.invalidate_session(session_token)
                return False, None
        
        # Check in database
        session = self.db.get_session(session_token)
        
        if not session:
            return False, None
        
        expires_at = datetime.fromisoformat(session['expires_at'])
        
        if datetime.now() < expires_at:
            # Cache it
            self.active_sessions[session_token] = {
                'user_id': session['user_id'],
                'expires_at': session['expires_at']
            }
            return True, session['user_id']
        else:
            # Session expired
            self.invalidate_session(session_token)
            return False, None
    
    def invalidate_session(self, session_token: str):
        """
        Invalidate a session
        
        Args:
            session_token: Token to invalidate
        """
        # Remove from cache
        if session_token in self.active_sessions:
            del self.active_sessions[session_token]
        
        # Remove from database
        self.db.delete_session(session_token)
    
    def invalidate_user_sessions(self, user_id: int):
        """
        Invalidate all sessions for a user
        
        Args:
            user_id: User's ID
        """
        # Remove from cache
        to_remove = [token for token, session in self.active_sessions.items() 
                     if session['user_id'] == user_id]
        
        for token in to_remove:
            del self.active_sessions[token]
        
        # Remove from database
        self.db.delete_user_sessions(user_id)
    
    def refresh_session(self, session_token: str) -> bool:
        """
        Extend session expiration time
        
        Args:
            session_token: Token to refresh
            
        Returns:
            True if successful, False otherwise
        """
        is_valid, user_id = self.validate_session(session_token)
        
        if not is_valid:
            return False
        
        # Delete old session
        self.invalidate_session(session_token)
        
        # Create new session with same token but new expiration
        expires_at = (datetime.now() + timedelta(minutes=SESSION_TIMEOUT_MINUTES)).isoformat()
        
        self.db.create_session(user_id, session_token, expires_at)
        
        self.active_sessions[session_token] = {
            'user_id': user_id,
            'expires_at': expires_at
        }
        
        return True
    
    def get_session_info(self, session_token: str) -> Optional[dict]:
        """
        Get session information
        
        Args:
            session_token: Session token
            
        Returns:
            Session info dictionary or None
        """
        is_valid, user_id = self.validate_session(session_token)
        
        if is_valid:
            session = self.active_sessions.get(session_token) or self.db.get_session(session_token)
            if session:
                return {
                    'user_id': user_id,
                    'expires_at': session['expires_at'],
                    'is_valid': True
                }
        
        return None

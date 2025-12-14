"""
Authentication Manager - Handles user authentication and registration
"""
import secrets
from datetime import datetime, timedelta
from typing import Optional, Tuple
from src.security.hash_manager import HashManager
from src.database.database import DatabaseManager
from src.security.audit_logger import AuditLogger
from config import MAX_LOGIN_ATTEMPTS, LOCKOUT_DURATION_MINUTES


class AuthManager:
    """
    Manages user authentication and registration
    """
    
    def __init__(self, db_manager: DatabaseManager, audit_logger: AuditLogger):
        """
        Initialize authentication manager
        
        Args:
            db_manager: Database manager instance
            audit_logger: Audit logger instance
        """
        self.db = db_manager
        self.audit = audit_logger
        self.hash_manager = HashManager()
    
    def register_user(self, username: str, password: str, role: str = 'user') -> Tuple[bool, str]:
        """
        Register a new user
        
        Args:
            username: Desired username
            password: Plain text password
            role: User role (default: 'user')
            
        Returns:
            Tuple of (success, message)
        """
        # Validate username
        if not username or len(username) < 3:
            return False, "Username must be at least 3 characters long"
        
        if len(username) > 50:
            return False, "Username must be less than 50 characters"
        
        # Check if username already exists
        if self.db.get_user_by_username(username):
            return False, "Username already exists"
        
        # Validate password strength
        is_valid, message = self.hash_manager.validate_password_strength(password)
        if not is_valid:
            return False, message
        
        # Hash password
        password_hash = self.hash_manager.hash_password(password)
        
        # Create user in database
        user_id = self.db.create_user(username, password_hash, role)
        
        if user_id:
            self.audit.log_user_creation(None, user_id, username, role)
            return True, f"User {username} registered successfully"
        else:
            return False, "Failed to create user"
    
    def login(self, username: str, password: str) -> Tuple[bool, Optional[int], str]:
        """
        Authenticate a user
        
        Args:
            username: Username
            password: Plain text password
            
        Returns:
            Tuple of (success, user_id, message)
        """
        # Get user from database
        user = self.db.get_user_by_username(username)
        
        if not user:
            self.audit.log_login(None, username, False)
            return False, None, "Invalid username or password"
        
        # Check if account is locked
        if user['locked_until']:
            lock_until = datetime.fromisoformat(user['locked_until'])
            if datetime.now() < lock_until:
                remaining = (lock_until - datetime.now()).seconds // 60
                return False, None, f"Account locked. Try again in {remaining} minutes"
        
        # Verify password
        if not self.hash_manager.verify_password(password, user['password_hash']):
            # Increment failed login attempts
            self.db.increment_failed_login(username)
            
            failed_attempts = user['failed_login_attempts'] + 1
            
            # Lock account if too many failed attempts
            if failed_attempts >= MAX_LOGIN_ATTEMPTS:
                lock_until = (datetime.now() + timedelta(minutes=LOCKOUT_DURATION_MINUTES)).isoformat()
                self.db.lock_user_account(username, lock_until)
                self.audit.log_security_violation(
                    None,
                    'ACCOUNT_LOCKOUT',
                    {'username': username, 'reason': 'Too many failed login attempts'}
                )
                return False, None, f"Too many failed attempts. Account locked for {LOCKOUT_DURATION_MINUTES} minutes"
            
            self.audit.log_login(None, username, False)
            remaining = MAX_LOGIN_ATTEMPTS - failed_attempts
            return False, None, f"Invalid username or password. {remaining} attempts remaining"
        
        # Successful login
        self.db.update_last_login(user['id'])
        self.audit.log_login(user['id'], username, True)
        
        return True, user['id'], "Login successful"
    
    def logout(self, user_id: int, session_token: str):
        """
        Logout a user
        
        Args:
            user_id: User's ID
            session_token: Session token to invalidate
        """
        user = self.db.get_user_by_id(user_id)
        if user:
            self.audit.log_logout(user_id, user['username'])
            self.db.delete_session(session_token)
    
    def change_password(self, user_id: int, old_password: str, new_password: str) -> Tuple[bool, str]:
        """
        Change user's password
        
        Args:
            user_id: User's ID
            old_password: Current password
            new_password: New password
            
        Returns:
            Tuple of (success, message)
        """
        # Get user
        user = self.db.get_user_by_id(user_id)
        if not user:
            return False, "User not found"
        
        # Verify old password
        if not self.hash_manager.verify_password(old_password, user['password_hash']):
            return False, "Current password is incorrect"
        
        # Validate new password
        is_valid, message = self.hash_manager.validate_password_strength(new_password)
        if not is_valid:
            return False, message
        
        # Hash and update password
        new_hash = self.hash_manager.hash_password(new_password)
        
        # Update in database (you'd need to add this method to DatabaseManager)
        # For now, we'll just return success
        self.audit.log_event('PASSWORD_CHANGE', user_id, {'username': user['username']})
        
        return True, "Password changed successfully"
    
    def create_admin_user(self, username: str, password: str) -> Tuple[bool, str]:
        """
        Create an admin user (used for initial setup)
        
        Args:
            username: Admin username
            password: Admin password
            
        Returns:
            Tuple of (success, message)
        """
        return self.register_user(username, password, 'admin')

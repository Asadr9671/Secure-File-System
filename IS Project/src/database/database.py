"""
Database Manager - Handles all database operations using SQLite
"""
import sqlite3
from typing import Optional, List, Dict
from datetime import datetime
from config import DATABASE_PATH


class DatabaseManager:
    """
    Manages database operations for users, files, and permissions
    """
    
    def __init__(self, db_path: str = DATABASE_PATH):
        """
        Initialize database manager
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.initialize_database()
    
    def get_connection(self):
        """Get a database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        return conn
    
    def initialize_database(self):
        """Create database tables if they don't exist"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                created_at TEXT NOT NULL,
                last_login TEXT,
                failed_login_attempts INTEGER DEFAULT 0,
                locked_until TEXT
            )
        ''')
        
        # Files table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                original_filename TEXT NOT NULL,
                owner_id INTEGER NOT NULL,
                encrypted_path TEXT NOT NULL,
                file_hash TEXT NOT NULL,
                size INTEGER NOT NULL,
                nonce TEXT NOT NULL,
                salt TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (owner_id) REFERENCES users(id)
            )
        ''')
        
        # Permissions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS permissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                permission_level TEXT NOT NULL,
                granted_at TEXT NOT NULL,
                granted_by INTEGER,
                FOREIGN KEY (file_id) REFERENCES files(id),
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (granted_by) REFERENCES users(id)
            )
        ''')
        
        # Sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                session_token TEXT UNIQUE NOT NULL,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    # User management methods
    def create_user(self, username: str, password_hash: str, role: str = 'user') -> Optional[int]:
        """
        Create a new user
        
        Args:
            username: Username
            password_hash: Hashed password
            role: User role (default: 'user')
            
        Returns:
            User ID if successful, None otherwise
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO users (username, password_hash, role, created_at)
                VALUES (?, ?, ?, ?)
            ''', (username, password_hash, role, datetime.now().isoformat()))
            
            user_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return user_id
        except sqlite3.IntegrityError:
            print(f"User {username} already exists")
            return None
        except Exception as e:
            print(f"Failed to create user: {e}")
            return None
    
    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """Get user by username"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    
    def update_last_login(self, user_id: int):
        """Update user's last login time"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE users SET last_login = ?, failed_login_attempts = 0
            WHERE id = ?
        ''', (datetime.now().isoformat(), user_id))
        
        conn.commit()
        conn.close()
    
    def increment_failed_login(self, username: str):
        """Increment failed login attempts"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE users SET failed_login_attempts = failed_login_attempts + 1
            WHERE username = ?
        ''', (username,))
        
        conn.commit()
        conn.close()
    
    def lock_user_account(self, username: str, lock_until: str):
        """Lock user account until specified time"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE users SET locked_until = ?
            WHERE username = ?
        ''', (lock_until, username))
        
        conn.commit()
        conn.close()
    
    def get_all_users(self) -> List[Dict]:
        """Get all users"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, username, role, created_at, last_login FROM users')
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def has_any_users(self) -> bool:
        """
        Check if any users exist in the database (fast COUNT query)
        
        Returns:
            True if at least one user exists, False otherwise
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) as count FROM users')
        result = cursor.fetchone()
        conn.close()
        
        return result['count'] > 0
    
    # File management methods
    def add_file(self, filename: str, original_filename: str, owner_id: int, 
                 encrypted_path: str, file_hash: str, size: int, nonce: str, salt: str) -> Optional[int]:
        """
        Add a file to the database
        
        Returns:
            File ID if successful, None otherwise
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO files (filename, original_filename, owner_id, encrypted_path, 
                                 file_hash, size, nonce, salt, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (filename, original_filename, owner_id, encrypted_path, 
                  file_hash, size, nonce, salt, datetime.now().isoformat()))
            
            file_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return file_id
        except Exception as e:
            print(f"Failed to add file: {e}")
            return None
    
    def get_file_by_id(self, file_id: int) -> Optional[Dict]:
        """Get file by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM files WHERE id = ?', (file_id,))
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    
    def get_files_by_owner(self, owner_id: int) -> List[Dict]:
        """Get all files owned by a user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM files WHERE owner_id = ?', (owner_id,))
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_all_files(self) -> List[Dict]:
        """Get all files (admin only)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM files')
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def delete_file(self, file_id: int) -> bool:
        """Delete a file from database"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Delete associated permissions first
            cursor.execute('DELETE FROM permissions WHERE file_id = ?', (file_id,))
            
            # Delete file
            cursor.execute('DELETE FROM files WHERE id = ?', (file_id,))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Failed to delete file: {e}")
            return False
    
    # Permission management methods
    def add_file_permission(self, file_id: int, user_id: int, permission_level: str, granted_by: int = None) -> bool:
        """Grant permission to a user for a file"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO permissions (file_id, user_id, permission_level, granted_at, granted_by)
                VALUES (?, ?, ?, ?, ?)
            ''', (file_id, user_id, permission_level, datetime.now().isoformat(), granted_by))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Failed to add permission: {e}")
            return False
    
    def remove_file_permission(self, file_id: int, user_id: int, permission_level: str) -> bool:
        """Revoke permission from a user for a file"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                DELETE FROM permissions 
                WHERE file_id = ? AND user_id = ? AND permission_level = ?
            ''', (file_id, user_id, permission_level))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Failed to remove permission: {e}")
            return False
    
    def get_file_permissions(self, file_id: int, user_id: int) -> List[str]:
        """Get user's permissions for a file"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT permission_level FROM permissions
            WHERE file_id = ? AND user_id = ?
        ''', (file_id, user_id))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [row['permission_level'] for row in rows]
    
    def get_shared_files(self, user_id: int) -> List[Dict]:
        """Get files shared with a user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT DISTINCT f.* FROM files f
            JOIN permissions p ON f.id = p.file_id
            WHERE p.user_id = ? AND f.owner_id != ?
        ''', (user_id, user_id))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    # Session management methods
    def create_session(self, user_id: int, session_token: str, expires_at: str) -> bool:
        """Create a new session"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO sessions (user_id, session_token, created_at, expires_at)
                VALUES (?, ?, ?, ?)
            ''', (user_id, session_token, datetime.now().isoformat(), expires_at))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Failed to create session: {e}")
            return False
    
    def get_session(self, session_token: str) -> Optional[Dict]:
        """Get session by token"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM sessions WHERE session_token = ?', (session_token,))
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    
    def delete_session(self, session_token: str) -> bool:
        """Delete a session"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('DELETE FROM sessions WHERE session_token = ?', (session_token,))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Failed to delete session: {e}")
            return False
    
    def delete_user_sessions(self, user_id: int) -> bool:
        """Delete all sessions for a user"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('DELETE FROM sessions WHERE user_id = ?', (user_id,))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Failed to delete user sessions: {e}")
            return False
    
    def delete_guest_users(self) -> int:
        """
        Delete all users with 'guest' role
        
        Returns:
            Number of guest users deleted
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Get guest user IDs first
            cursor.execute('SELECT id FROM users WHERE role = ?', ('guest',))
            guest_ids = [row['id'] for row in cursor.fetchall()]
            
            if not guest_ids:
                conn.close()
                return 0
            
            # Delete sessions for guest users
            for guest_id in guest_ids:
                cursor.execute('DELETE FROM sessions WHERE user_id = ?', (guest_id,))
            
            # Delete permissions for guest users
            for guest_id in guest_ids:
                cursor.execute('DELETE FROM permissions WHERE user_id = ?', (guest_id,))
            
            # Delete guest users
            cursor.execute('DELETE FROM users WHERE role = ?', ('guest',))
            count = cursor.rowcount
            
            conn.commit()
            conn.close()
            
            print(f"Deleted {count} guest user(s) from database")
            return count
        except Exception as e:
            print(f"Failed to delete guest users: {e}")
            return 0
    
    def remove_all_file_permissions(self, file_id: int, user_id: int) -> bool:
        """
        Remove all permissions for a user on a specific file
        
        Args:
            file_id: ID of the file
            user_id: ID of the user
            
        Returns:
            True if successful, False otherwise
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                DELETE FROM permissions 
                WHERE file_id = ? AND user_id = ?
            ''', (file_id, user_id))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Failed to remove permissions: {e}")
            return False

"""
Hash Manager - Handles hashing operations for file integrity and password security
"""
import hashlib
import bcrypt
from typing import Tuple


class HashManager:
    """
    Manages hashing operations for files and passwords
    """
    
    @staticmethod
    def hash_file(file_path: str) -> str:
        """
        Calculate SHA-256 hash of a file for integrity verification
        
        Args:
            file_path: Path to the file to hash
            
        Returns:
            Hexadecimal string representation of the hash
        """
        sha256_hash = hashlib.sha256()
        
        try:
            with open(file_path, 'rb') as f:
                # Read file in chunks to handle large files
                for byte_block in iter(lambda: f.read(4096), b''):
                    sha256_hash.update(byte_block)
            
            return sha256_hash.hexdigest()
        except Exception as e:
            print(f"File hashing failed: {e}")
            return ""
    
    @staticmethod
    def hash_data(data: bytes) -> str:
        """
        Calculate SHA-256 hash of raw data
        
        Args:
            data: Binary data to hash
            
        Returns:
            Hexadecimal string representation of the hash
        """
        return hashlib.sha256(data).hexdigest()
    
    @staticmethod
    def hash_password(password: str) -> str:
        """
        Hash a password using bcrypt for secure storage
        
        Args:
            password: Plain text password
            
        Returns:
            Bcrypt hashed password as string
        """
        # Generate salt and hash password
        salt = bcrypt.gensalt(rounds=12)
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, hashed_password: str) -> bool:
        """
        Verify a password against a bcrypt hash
        
        Args:
            password: Plain text password to verify
            hashed_password: Bcrypt hash to check against
            
        Returns:
            True if password matches, False otherwise
        """
        try:
            return bcrypt.checkpw(
                password.encode('utf-8'),
                hashed_password.encode('utf-8')
            )
        except Exception as e:
            print(f"Password verification failed: {e}")
            return False
    
    @staticmethod
    def verify_file_integrity(file_path: str, expected_hash: str) -> bool:
        """
        Verify file integrity by comparing hashes
        
        Args:
            file_path: Path to the file to verify
            expected_hash: Expected hash value
            
        Returns:
            True if hashes match, False otherwise
        """
        actual_hash = HashManager.hash_file(file_path)
        return actual_hash == expected_hash
    
    @staticmethod
    def validate_password_strength(password: str) -> Tuple[bool, str]:
        """
        Validate password against security policy
        
        Args:
            password: Password to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if len(password) < 8:
            return False, "Password must be at least 8 characters long"
        
        if not any(c.isupper() for c in password):
            return False, "Password must contain at least one uppercase letter"
        
        if not any(c.islower() for c in password):
            return False, "Password must contain at least one lowercase letter"
        
        if not any(c.isdigit() for c in password):
            return False, "Password must contain at least one digit"
        
        if not any(c in '!@#$%^&*()_+-=[]{}|;:,.<>?' for c in password):
            return False, "Password must contain at least one special character"
        
        return True, "Password is strong"


# Weak hashing for demonstration (vulnerability testing)
class WeakHashManager:
    """
    Intentionally weak hashing for demonstration purposes in test cases
    DO NOT USE IN PRODUCTION
    """
    
    @staticmethod
    def weak_hash_password(password: str) -> str:
        """
        Weak password hashing using MD5 (for testing only)
        """
        return hashlib.md5(password.encode('utf-8')).hexdigest()
    
    @staticmethod
    def verify_weak_password(password: str, hashed: str) -> bool:
        """
        Verify password against weak MD5 hash
        """
        return WeakHashManager.weak_hash_password(password) == hashed

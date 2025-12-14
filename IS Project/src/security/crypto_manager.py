"""
Cryptographic Manager - Handles encryption and decryption operations
Uses AES-256-GCM for authenticated encryption
"""
import os
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
from typing import Tuple, Optional
import secrets


class CryptoManager:
    """
    Manages encryption and decryption operations using AES-256-GCM
    """
    
    def __init__(self, iterations: int = 100000):
        """
        Initialize the crypto manager
        
        Args:
            iterations: Number of iterations for key derivation (default: 100,000)
        """
        self.iterations = iterations
        self.key_length = 32  # 256 bits
    
    def generate_key(self) -> bytes:
        """
        Generate a random 256-bit encryption key
        
        Returns:
            32 bytes of random data suitable for use as an AES-256 key
        """
        return secrets.token_bytes(self.key_length)
    
    def generate_salt(self) -> bytes:
        """
        Generate a random salt for key derivation
        
        Returns:
            16 bytes of random data for use as salt
        """
        return secrets.token_bytes(16)
    
    def derive_key(self, password: str, salt: bytes) -> bytes:
        """
        Derive an encryption key from a password using PBKDF2
        
        Args:
            password: User's password
            salt: Random salt for key derivation
            
        Returns:
            Derived 256-bit key
        """
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=self.key_length,
            salt=salt,
            iterations=self.iterations,
            backend=default_backend()
        )
        key = kdf.derive(password.encode())
        return key
    
    def encrypt_data(self, data: bytes, key: bytes) -> Tuple[bytes, bytes]:
        """
        Encrypt data using AES-256-GCM
        
        Args:
            data: Plain data to encrypt
            key: 256-bit encryption key
            
        Returns:
            Tuple of (encrypted_data, nonce)
        """
        # Generate a random nonce (96 bits for GCM)
        nonce = secrets.token_bytes(12)
        
        # Create AESGCM cipher
        aesgcm = AESGCM(key)
        
        # Encrypt the data (GCM provides authentication automatically)
        encrypted_data = aesgcm.encrypt(nonce, data, None)
        
        return encrypted_data, nonce
    
    def decrypt_data(self, encrypted_data: bytes, key: bytes, nonce: bytes) -> Optional[bytes]:
        """
        Decrypt data using AES-256-GCM
        
        Args:
            encrypted_data: Encrypted data
            key: 256-bit encryption key
            nonce: Nonce used during encryption
            
        Returns:
            Decrypted data or None if authentication fails
        """
        try:
            # Create AESGCM cipher
            aesgcm = AESGCM(key)
            
            # Decrypt and verify the data
            decrypted_data = aesgcm.decrypt(nonce, encrypted_data, None)
            
            return decrypted_data
        except Exception as e:
            print(f"Decryption failed: {e}")
            return None
    
    def encrypt_file(self, file_path: str, output_path: str, key: bytes) -> Tuple[bool, Optional[bytes]]:
        """
        Encrypt a file and save it to output path
        
        Args:
            file_path: Path to the file to encrypt
            output_path: Path where encrypted file will be saved
            key: Encryption key
            
        Returns:
            Tuple of (success, nonce) - nonce needed for decryption
        """
        try:
            # Read the file
            with open(file_path, 'rb') as f:
                file_data = f.read()
            
            # Encrypt the data
            encrypted_data, nonce = self.encrypt_data(file_data, key)
            
            # Write encrypted data to output file
            with open(output_path, 'wb') as f:
                f.write(encrypted_data)
            
            return True, nonce
        except Exception as e:
            print(f"File encryption failed: {e}")
            return False, None
    
    def decrypt_file(self, encrypted_path: str, output_path: str, key: bytes, nonce: bytes) -> bool:
        """
        Decrypt a file and save it to output path
        
        Args:
            encrypted_path: Path to the encrypted file
            output_path: Path where decrypted file will be saved
            key: Decryption key
            nonce: Nonce used during encryption
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Read the encrypted file
            with open(encrypted_path, 'rb') as f:
                encrypted_data = f.read()
            
            # Decrypt the data
            decrypted_data = self.decrypt_data(encrypted_data, key, nonce)
            
            if decrypted_data is None:
                return False
            
            # Write decrypted data to output file
            with open(output_path, 'wb') as f:
                f.write(decrypted_data)
            
            return True
        except Exception as e:
            print(f"File decryption failed: {e}")
            return False
    
    def encode_for_storage(self, data: bytes) -> str:
        """
        Encode binary data to base64 string for database storage
        
        Args:
            data: Binary data
            
        Returns:
            Base64 encoded string
        """
        return base64.b64encode(data).decode('utf-8')
    
    def decode_from_storage(self, encoded: str) -> bytes:
        """
        Decode base64 string from database to binary data
        
        Args:
            encoded: Base64 encoded string
            
        Returns:
            Binary data
        """
        return base64.b64decode(encoded.encode('utf-8'))


# Demonstration of weak encryption (for vulnerability testing)
class WeakCryptoManager:
    """
    Intentionally weak encryption for demonstration purposes in test cases
    DO NOT USE IN PRODUCTION
    """
    
    @staticmethod
    def weak_encrypt(data: bytes, key: bytes) -> bytes:
        """
        Simple XOR encryption (very weak, for testing only)
        """
        return bytes([b ^ key[i % len(key)] for i, b in enumerate(data)])
    
    @staticmethod
    def weak_decrypt(data: bytes, key: bytes) -> bytes:
        """
        Simple XOR decryption (very weak, for testing only)
        """
        return WeakCryptoManager.weak_encrypt(data, key)  # XOR is symmetric

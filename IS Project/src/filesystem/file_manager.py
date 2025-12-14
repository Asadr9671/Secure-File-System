"""
File Manager - Handles file operations with encryption
"""
import os
import uuid
import shutil
import tempfile
from typing import Optional, Tuple, List, Dict
from src.security.crypto_manager import CryptoManager
from src.security.hash_manager import HashManager
from src.security.access_control import AccessControl, Permission
from src.database.database import DatabaseManager
from src.security.audit_logger import AuditLogger
from config import ENCRYPTED_FILES_DIR, MAX_FILE_SIZE_MB


class FileManager:
    """
    Manages file operations with encryption and access control
    """
    
    def __init__(self, db_manager: DatabaseManager, audit_logger: AuditLogger):
        """
        Initialize file manager
        
        Args:
            db_manager: Database manager instance
            audit_logger: Audit logger instance
        """
        self.db = db_manager
        self.audit = audit_logger
        self.crypto = CryptoManager()
        self.hash_manager = HashManager()
        self.access_control = AccessControl(db_manager)
        # Use a consistent master key for all file operations
        # In production, this should be loaded from secure storage (HSM, key vault, etc.)
        # For now, use a fixed key so all users can decrypt shared files
        SYSTEM_MASTER_KEY = b'secure_file_system_master_key_v1' * 2  # 64 bytes
        self.master_key = SYSTEM_MASTER_KEY[:32]  # Use first 32 bytes
    
    def sanitize_filename(self, filename: str) -> str:
        """
        Sanitize filename to prevent path traversal attacks
        
        Args:
            filename: Original filename
            
        Returns:
            Sanitized filename
        """
        # Remove any path separators
        filename = os.path.basename(filename)
        
        # Remove potentially dangerous characters
        dangerous_chars = ['..', '/', '\\', '\0']
        for char in dangerous_chars:
            filename = filename.replace(char, '')
        
        return filename
    
    def validate_file_size(self, file_path: str) -> Tuple[bool, str]:
        """
        Validate file size
        
        Args:
            file_path: Path to file
            
        Returns:
            Tuple of (is_valid, message)
        """
        size = os.path.getsize(file_path)
        max_size = MAX_FILE_SIZE_MB * 1024 * 1024  # Convert to bytes
        
        if size > max_size:
            return False, f"File size exceeds maximum of {MAX_FILE_SIZE_MB}MB"
        
        return True, "File size OK"
    
    def upload_file(self, user_id: int, file_path: str, original_filename: str) -> Tuple[bool, str, Optional[int]]:
        """
        Upload and encrypt a file
        
        Args:
            user_id: ID of user uploading the file
            file_path: Path to the file to upload
            original_filename: Original filename
            
        Returns:
            Tuple of (success, message, file_id)
        """
        # Sanitize filename
        safe_filename = self.sanitize_filename(original_filename)
        
        # Validate file exists
        if not os.path.exists(file_path):
            return False, "File not found", None
        
        # Validate file size
        is_valid, message = self.validate_file_size(file_path)
        if not is_valid:
            return False, message, None
        
        try:
            # Generate unique filename for encrypted storage
            unique_filename = f"{uuid.uuid4().hex}_{safe_filename}.enc"
            encrypted_path = os.path.join(ENCRYPTED_FILES_DIR, unique_filename)
            
            # Generate key derivation salt
            salt = self.crypto.generate_salt()
            
            # Derive encryption key from master key and salt
            file_key = self.crypto.derive_key(self.master_key.hex(), salt)
            
            # Calculate hash of original file
            original_hash = self.hash_manager.hash_file(file_path)
            
            # Encrypt the file
            success, nonce = self.crypto.encrypt_file(file_path, encrypted_path, file_key)
            
            if not success:
                return False, "Encryption failed", None
            
            # Get file size
            file_size = os.path.getsize(file_path)
            
            # Store in database
            file_id = self.db.add_file(
                filename=unique_filename,
                original_filename=safe_filename,
                owner_id=user_id,
                encrypted_path=encrypted_path,
                file_hash=original_hash,
                size=file_size,
                nonce=self.crypto.encode_for_storage(nonce),
                salt=self.crypto.encode_for_storage(salt)
            )
            
            if file_id:
                self.audit.log_file_upload(user_id, safe_filename, file_size)
                return True, "File uploaded successfully", file_id
            else:
                # Clean up encrypted file if database insert failed
                if os.path.exists(encrypted_path):
                    os.remove(encrypted_path)
                return False, "Failed to save file metadata", None
        
        except Exception as e:
            return False, f"Upload failed: {str(e)}", None
    
    def download_file(self, user_id: int, file_id: int, output_path: str) -> Tuple[bool, str]:
        """
        Download and decrypt a file
        
        Args:
            user_id: ID of user downloading the file
            file_id: ID of file to download
            output_path: Where to save the decrypted file
            
        Returns:
            Tuple of (success, message)
        """
        # Check if user has read permission
        if not self.access_control.check_permission(user_id, file_id, Permission.READ):
            self.audit.log_security_violation(
                user_id,
                'UNAUTHORIZED_ACCESS',
                {'file_id': file_id, 'action': 'download'}
            )
            return False, "Access denied"
        
        # Get file information
        file_info = self.db.get_file_by_id(file_id)
        if not file_info:
            return False, "File not found"
        
        try:
            # Decode nonce and salt
            nonce = self.crypto.decode_from_storage(file_info['nonce'])
            salt = self.crypto.decode_from_storage(file_info['salt'])
            
            # Derive decryption key
            file_key = self.crypto.derive_key(self.master_key.hex(), salt)
            
            # Decrypt the file
            success = self.crypto.decrypt_file(
                file_info['encrypted_path'],
                output_path,
                file_key,
                nonce
            )
            
            if not success:
                return False, "Decryption failed"
            
            # Verify file integrity
            decrypted_hash = self.hash_manager.hash_file(output_path)
            if decrypted_hash != file_info['file_hash']:
                # Remove corrupted file
                os.remove(output_path)
                self.audit.log_security_violation(
                    user_id,
                    'FILE_INTEGRITY_FAILURE',
                    {'file_id': file_id, 'expected_hash': file_info['file_hash'], 'actual_hash': decrypted_hash}
                )
                return False, "File integrity check failed"
            
            self.audit.log_file_download(user_id, file_id, file_info['original_filename'])
            return True, "File downloaded successfully"
        
        except Exception as e:
            return False, f"Download failed: {str(e)}"
    
    def delete_file(self, user_id: int, file_id: int) -> Tuple[bool, str]:
        """
        Delete a file (owner) or remove access (shared user)
        
        Args:
            user_id: ID of user deleting the file
            file_id: ID of file to delete
            
        Returns:
            Tuple of (success, message)
        """
        # Get file information
        file_info = self.db.get_file_by_id(file_id)
        if not file_info:
            return False, "File not found"
        
        # Check if user is the owner
        is_owner = (file_info['owner_id'] == user_id)
        
        if is_owner:
            # Owner deletes: permanent deletion
            # Check if user has delete permission
            if not self.access_control.check_permission(user_id, file_id, Permission.DELETE):
                self.audit.log_security_violation(
                    user_id,
                    'UNAUTHORIZED_ACCESS',
                    {'file_id': file_id, 'action': 'delete'}
                )
                return False, "Access denied"
            
            try:
                # Securely delete the encrypted file
                if os.path.exists(file_info['encrypted_path']):
                    # Overwrite with random data before deletion
                    file_size = os.path.getsize(file_info['encrypted_path'])
                    with open(file_info['encrypted_path'], 'wb') as f:
                        f.write(os.urandom(file_size))
                    
                    # Delete the file
                    os.remove(file_info['encrypted_path'])
                
                # Remove from database (also removes all permissions)
                success = self.db.delete_file(file_id)
                
                if success:
                    self.audit.log_file_delete(user_id, file_id, file_info['original_filename'])
                    return True, "File deleted successfully"
                else:
                    return False, "Failed to delete file metadata"
            
            except Exception as e:
                return False, f"Deletion failed: {str(e)}"
        else:
            # Shared user removes access only
            try:
                success = self.db.remove_all_file_permissions(file_id, user_id)
                
                if success:
                    self.audit.log_event(
                        'PERMISSION_REMOVED',
                        user_id,
                        {
                            'file_id': file_id,
                            'filename': file_info['original_filename'],
                            'action': 'removed_own_access'
                        }
                    )
                    return True, "Access removed successfully"
                else:
                    return False, "Failed to remove access"
            
            except Exception as e:
                return False, f"Access removal failed: {str(e)}"
    
    def list_user_files(self, user_id: int) -> List[Dict]:
        """
        List all files accessible by a user
        
        Args:
            user_id: User's ID
            
        Returns:
            List of file information
        """
        files = self.access_control.get_user_files(user_id)
        
        # Add additional information
        for file in files:
            file['size_mb'] = round(file['size'] / (1024 * 1024), 2)
            
            # Determine if user is owner
            file['is_owner'] = (file['owner_id'] == user_id)
            
            # Get owner username
            owner = self.db.get_user_by_id(file['owner_id'])
            file['owner_username'] = owner['username'] if owner else 'Unknown'
        
        return files
    
    def share_file(self, user_id: int, file_id: int, target_user_id: int) -> Tuple[bool, str]:
        """
        Share a file with another user (auto-grants read + download + delete permissions)
        
        Args:
            user_id: ID of user sharing the file
            file_id: ID of file to share
            target_user_id: ID of user to share with
            
        Returns:
            Tuple of (success, message)
        """
        try:
            # Validate inputs
            if user_id == target_user_id:
                return False, "Cannot share file with yourself"
            
            # Check if file exists
            file_info = self.db.get_file_by_id(file_id)
            if not file_info:
                return False, "File not found"
            
            # Check if user is the owner (only owners can share)
            if file_info['owner_id'] != user_id:
                return False, "Only the file owner can share files"
            
            # Check if target user exists
            target_user = self.db.get_user_by_id(target_user_id)
            if not target_user:
                return False, "Target user not found"
            
            # Grant permissions with error tracking
            permissions_granted = []
            
            # Grant read permission (for preview)
            success_read = self.access_control.grant_permission(
                user_id,
                target_user_id,
                file_id,
                Permission.READ
            )
            if success_read:
                permissions_granted.append('read')
            
            # Grant write permission (for download/modify)
            success_write = self.access_control.grant_permission(
                user_id,
                target_user_id,
                file_id,
                Permission.WRITE
            )
            if success_write:
                permissions_granted.append('write')
            
            # Grant delete permission
            success_delete = self.access_control.grant_permission(
                user_id,
                target_user_id,
                file_id,
                Permission.DELETE
            )
            if success_delete:
                permissions_granted.append('delete')
            
            # Check if all permissions were granted
            if success_read and success_write and success_delete:
                self.audit.log_permission_change(
                    user_id,
                    target_user_id,
                    file_id,
                    'read+write+delete',
                    'grant'
                )
                return True, "File shared successfully (full access)"
            else:
                # Return detailed error
                failed = []
                if not success_read: failed.append('read')
                if not success_write: failed.append('write')
                if not success_delete: failed.append('delete')
                return False, f"Failed to grant permissions: {', '.join(failed)}"
        
        except Exception as e:
            return False, f"Sharing failed: {str(e)}"
    
    def get_file_info(self, user_id: int, file_id: int) -> Optional[Dict]:
        """
        Get detailed file information
        
        Args:
            user_id: User's ID
            file_id: File's ID
            
        Returns:
            File information or None if no access
        """
        # Check if user has access
        if not self.access_control.can_access_file(user_id, file_id):
            return None
        
        file_info = self.db.get_file_by_id(file_id)
        
        if file_info:
            # Add owner information
            owner = self.db.get_user_by_id(file_info['owner_id'])
            file_info['owner_username'] = owner['username'] if owner else 'Unknown'
            file_info['size_mb'] = round(file_info['size'] / (1024 * 1024), 2)
        
        return file_info
    
    def preview_file_content(self, user_id: int, file_id: int) -> Tuple[bool, Optional[str], str, str]:
        """
        Decrypt file to temporary location for preview
        
        Args:
            user_id: ID of user previewing the file
            file_id: ID of file to preview
            
        Returns:
            Tuple of (success, temp_file_path, file_extension, message)
        """
        # Check if user has read permission
        if not self.access_control.check_permission(user_id, file_id, Permission.READ):
            self.audit.log_security_violation(
                user_id,
                'UNAUTHORIZED_ACCESS',
                {'file_id': file_id, 'action': 'preview'}
            )
            return False, None, '', "Access denied"
        
        # Get file information
        file_info = self.db.get_file_by_id(file_id)
        if not file_info:
            return False, None, '', "File not found"
        
        try:
            # Decode nonce and salt
            nonce = self.crypto.decode_from_storage(file_info['nonce'])
            salt = self.crypto.decode_from_storage(file_info['salt'])
            
            # Derive decryption key
            file_key = self.crypto.derive_key(self.master_key.hex(), salt)
            
            # Get file extension
            _, ext = os.path.splitext(file_info['original_filename'])
            
            # Create temporary file with same extension
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=ext)
            temp_path = temp_file.name
            temp_file.close()
            
            # Decrypt the file to temp location
            success = self.crypto.decrypt_file(
                file_info['encrypted_path'],
                temp_path,
                file_key,
                nonce
            )
            
            if not success:
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                return False, None, '', "Decryption failed"
            
            # Verify file integrity
            decrypted_hash = self.hash_manager.hash_file(temp_path)
            if decrypted_hash != file_info['file_hash']:
                # Remove corrupted file
                os.remove(temp_path)
                self.audit.log_security_violation(
                    user_id,
                    'FILE_INTEGRITY_FAILURE',
                    {'file_id': file_id, 'expected_hash': file_info['file_hash'], 'actual_hash': decrypted_hash}
                )
                return False, None, '', "File integrity check failed"
            
            # Log preview action
            self.audit.log_event(
                'FILE_PREVIEW',
                user_id,
                {'file_id': file_id, 'filename': file_info['original_filename']}
            )
            
            return True, temp_path, ext.lower(), "File ready for preview"
        
        except Exception as e:
            return False, None, '', f"Preview failed: {str(e)}"

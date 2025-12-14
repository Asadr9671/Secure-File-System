"""
Access Control Manager - Implements Role-Based Access Control (RBAC)
"""
from typing import List, Dict, Optional
from enum import Enum


class Permission(Enum):
    """File permissions enumeration"""
    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    SHARE = "share"
    ADMIN = "admin"


class Role(Enum):
    """User roles enumeration"""
    ADMIN = "admin"
    USER = "user"


# Role-permission mapping (for reference only - actual permissions checked per file)
ROLE_PERMISSIONS = {
    Role.ADMIN: [Permission.READ, Permission.WRITE, Permission.DELETE, Permission.SHARE, Permission.ADMIN],
    Role.USER: [Permission.READ, Permission.WRITE, Permission.DELETE, Permission.SHARE]
}


class AccessControl:
    """
    Manages access control and permissions for the file system
    """
    
    def __init__(self, db_manager):
        """
        Initialize access control manager
        
        Args:
            db_manager: Database manager instance
        """
        self.db = db_manager
    
    def check_permission(self, user_id: int, file_id: int, required_permission: Permission) -> bool:
        """
        Check if a user has specific permission for a file
        Implements least privilege model: Admin only has access to owned/shared files
        
        Args:
            user_id: User's ID
            file_id: File's ID
            required_permission: Permission to check
            
        Returns:
            True if user has permission, False otherwise
        """
        # Get user role
        user = self.db.get_user_by_id(user_id)
        if not user:
            return False
        
        user_role = Role(user['role'])
        
        # Get file information
        file_info = self.db.get_file_by_id(file_id)
        if not file_info:
            return False
        
        # Check if user is the owner (works for both Admin and User)
        if file_info['owner_id'] == user_id:
            # Owners have all permissions except ADMIN system permission
            if required_permission != Permission.ADMIN:
                return True
        
        # Check specific file permissions (shared files)
        file_permissions = self.db.get_file_permissions(file_id, user_id)
        if file_permissions and required_permission.value in file_permissions:
            return True
        
        # Admin retains ADMIN system permission for user management
        if user_role == Role.ADMIN and required_permission == Permission.ADMIN:
            return True
        
        # No access granted
        return False
    
    def grant_permission(self, granter_id: int, user_id: int, file_id: int, permission: Permission) -> bool:
        """
        Grant a permission to a user for a specific file
        
        Args:
            granter_id: ID of user granting permission (must be owner or admin)
            user_id: ID of user receiving permission
            file_id: File ID
            permission: Permission to grant
            
        Returns:
            True if successful, False otherwise
        """
        # Check if granter has permission to share
        if not self.check_permission(granter_id, file_id, Permission.SHARE):
            print(f"User {granter_id} does not have permission to share file {file_id}")
            return False
        
        # Grant the permission
        return self.db.add_file_permission(file_id, user_id, permission.value)
    
    def revoke_permission(self, revoker_id: int, user_id: int, file_id: int, permission: Permission) -> bool:
        """
        Revoke a permission from a user for a specific file
        
        Args:
            revoker_id: ID of user revoking permission (must be owner or admin)
            user_id: ID of user losing permission
            file_id: File ID
            permission: Permission to revoke
            
        Returns:
            True if successful, False otherwise
        """
        # Check if revoker has permission to share (needed to revoke)
        if not self.check_permission(revoker_id, file_id, Permission.SHARE):
            print(f"User {revoker_id} does not have permission to modify access to file {file_id}")
            return False
        
        # Revoke the permission
        return self.db.remove_file_permission(file_id, user_id, permission.value)
    
    def get_user_files(self, user_id: int) -> List[Dict]:
        """
        Get all files accessible by a user
        Admin sees all files for monitoring but with restricted access flags
        
        Args:
            user_id: User's ID
            
        Returns:
            List of file information dictionaries with can_interact flag
        """
        user = self.db.get_user_by_id(user_id)
        if not user:
            return []
        
        user_role = Role(user['role'])
        
        # Admins can see all files for monitoring
        if user_role == Role.ADMIN:
            all_files = self.db.get_all_files()
            
            # Mark which files Admin can actually interact with
            for file in all_files:
                # Admin can interact with own files or files shared with them
                is_owner = file['owner_id'] == user_id
                is_shared = len(self.db.get_file_permissions(file['id'], user_id) or []) > 0
                file['can_interact'] = is_owner or is_shared
                file['admin_view_only'] = not file['can_interact']
            
            return all_files
        
        # Regular users: Get files owned by user
        owned_files = self.db.get_files_by_owner(user_id)
        
        # Get files shared with user
        shared_files = self.db.get_shared_files(user_id)
        
        # Combine and deduplicate
        all_files = {f['id']: f for f in owned_files + shared_files}
        
        # Mark all files as interactable for regular users
        for file in all_files.values():
            file['can_interact'] = True
            file['admin_view_only'] = False
        
        return list(all_files.values())
    
    def can_access_file(self, user_id: int, file_id: int) -> bool:
        """
        Check if user has any access to a file
        
        Args:
            user_id: User's ID
            file_id: File's ID
            
        Returns:
            True if user can access the file, False otherwise
        """
        return self.check_permission(user_id, file_id, Permission.READ)
    
    def validate_role(self, role_string: str) -> bool:
        """
        Validate if a role string is valid
        
        Args:
            role_string: Role to validate
            
        Returns:
            True if valid, False otherwise
        """
        try:
            Role(role_string)
            return True
        except ValueError:
            return False
    
    def get_user_role(self, user_id: int) -> Optional[Role]:
        """
        Get a user's role
        
        Args:
            user_id: User's ID
            
        Returns:
            Role enum or None if user not found
        """
        user = self.db.get_user_by_id(user_id)
        if user:
            return Role(user['role'])
        return None


# Vulnerable access control (for testing)
class VulnerableAccessControl:
    """
    Intentionally vulnerable access control for demonstration purposes
    DO NOT USE IN PRODUCTION
    """
    
    @staticmethod
    def weak_check_permission(user_id: int, file_path: str) -> bool:
        """
        Weak permission check that only checks if user_id > 0
        Vulnerable to simple bypass
        """
        return user_id > 0
    
    @staticmethod
    def path_traversal_vulnerable(file_path: str) -> str:
        """
        Vulnerable path handling that doesn't sanitize input
        Allows path traversal attacks
        """
        # No sanitization - allows ../
        return file_path

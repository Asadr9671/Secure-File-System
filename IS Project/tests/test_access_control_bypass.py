"""
TEST CASE 2: Access Control Bypass Vulnerability
================================================

OBJECTIVE:
Demonstrate vulnerabilities in access control systems and the importance of
proper authorization checks.

VULNERABILITY DESCRIPTION:
Access control bypass occurs when:
1. Authorization checks are missing or incomplete
2. Direct object references can be manipulated
3. Parameter tampering allows unauthorized access
4. Vertical/horizontal privilege escalation is possible

ATTACK SCENARIO:
An attacker can:
- Access files by directly using file IDs without permission checks
- Bypass role checks by manipulating request parameters
- Perform actions they shouldn't have access to
- Escalate privileges to admin level

MITIGATION:
Implement multi-layered access control:
- Role-Based Access Control (RBAC)
- Permission checks at every operation
- Validate user identity and authorization
- Principle of least privilege
- Separation of duties
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database.database import DatabaseManager
from src.security.access_control import AccessControl, Permission, VulnerableAccessControl
from src.security.hash_manager import HashManager
from src.security.audit_logger import AuditLogger


def demonstrate_vulnerable_access_control():
    """Demonstrate access control bypass vulnerability"""
    print("="*70)
    print("TEST CASE 2: ACCESS CONTROL BYPASS VULNERABILITY")
    print("="*70)
    print()
    
    print("[!] VULNERABLE CODE - No Proper Authorization")
    print("-" * 70)
    print()
    
    # Simulate vulnerable access control
    print("Scenario: User tries to access admin file")
    print()
    
    user_id = 2  # Regular user
    admin_file_path = "/admin/sensitive_data.txt"
    
    print(f"User ID: {user_id} (Regular User)")
    print(f"Attempting to access: {admin_file_path}")
    print()
    
    # Vulnerable check - only checks if user_id > 0
    has_access = VulnerableAccessControl.weak_check_permission(user_id, admin_file_path)
    
    if has_access:
        print("[OK] Access GRANTED (VULNERABILITY!)")
        print("[!] Regular user accessed admin file without proper checks!")
        print()
        print("VULNERABILITY DETAILS:")
        print("- No role verification")
        print("- No ownership validation")
        print("- Simple user_id > 0 check is insufficient")
        print("- Any logged-in user can access any file!")
    
    print("=" * 70)
    print()
    
    # Show secure implementation
    print("[+] SECURE CODE - Proper RBAC Implementation")
    print("-" * 70)
    print()
    
    # Setup database and access control
    import tempfile
    temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
    db = DatabaseManager(temp_db.name)  # Temporary file database for testing
    audit = AuditLogger()
    access_control = AccessControl(db)
    hash_manager = HashManager()
    
    # Create users
    admin_password = hash_manager.hash_password("Admin@123")
    user_password = hash_manager.hash_password("User@123")
    
    admin_id = db.create_user("admin", admin_password, "admin")
    user_id = db.create_user("john", user_password, "user")
    guest_id = db.create_user("guest", user_password, "user")  # Using 'user' role
    
    print(f"Created users:")
    print(f"  - Admin (ID: {admin_id}, Role: admin)")
    print(f"  - John (ID: {user_id}, Role: user)")
    print(f"  - Guest (ID: {guest_id}, Role: user)")
    print()
    
    # Create a file owned by admin
    file_id = db.add_file(
        filename="sensitive.enc",
        original_filename="sensitive_data.txt",
        owner_id=admin_id,
        encrypted_path="/data/sensitive.enc",
        file_hash="abc123",
        size=1024,
        nonce="nonce123",
        salt="salt123"
    )
    
    print(f"Created file: 'sensitive_data.txt' (ID: {file_id})")
    print(f"Owner: Admin (ID: {admin_id})")
    print()
    
    # Test different access scenarios
    print("ACCESS CONTROL TESTS:")
    print("-" * 70)
    
    # Test 1: Admin accessing own file
    print("\n1. Admin accessing own file:")
    can_read = access_control.check_permission(admin_id, file_id, Permission.READ)
    can_delete = access_control.check_permission(admin_id, file_id, Permission.DELETE)
    print(f"   - Read permission: {'[OK] GRANTED' if can_read else '[X] DENIED'}")
    print(f"   - Delete permission: {'[OK] GRANTED' if can_delete else '[X] DENIED'}")
    
    # Test 2: Regular user trying to access admin's file
    print("\n2. Regular user trying to access admin's file:")
    can_read = access_control.check_permission(user_id, file_id, Permission.READ)
    can_delete = access_control.check_permission(user_id, file_id, Permission.DELETE)
    print(f"   - Read permission: {'[OK] GRANTED' if can_read else '[X] DENIED (Secure!)'}")
    print(f"   - Delete permission: {'[OK] GRANTED' if can_delete else '[X] DENIED (Secure!)'}")
    
    # Test 3: Admin grants read permission to user
    print("\n3. Admin grants read permission to user:")
    success = access_control.grant_permission(admin_id, user_id, file_id, Permission.READ)
    print(f"   - Grant operation: {'[OK] SUCCESS' if success else '[X] FAILED'}")
    
    can_read = access_control.check_permission(user_id, file_id, Permission.READ)
    can_delete = access_control.check_permission(user_id, file_id, Permission.DELETE)
    print(f"   - User can now read: {'[OK] YES' if can_read else '[X] NO'}")
    print(f"   - User can delete: {'[OK] YES' if can_delete else '[X] NO (Still protected!)'}")
    
    # Test 4: Guest trying to access file
    print("\n4. Guest trying to access file:")
    can_read = access_control.check_permission(guest_id, file_id, Permission.READ)
    can_write = access_control.check_permission(guest_id, file_id, Permission.WRITE)
    print(f"   - Read permission: {'[OK] GRANTED' if can_read else '[X] DENIED (Secure!)'}")
    print(f"   - Write permission: {'[OK] GRANTED' if can_write else '[X] DENIED (Secure!)'}")
    
    # Test 5: Non-owner trying to share file
    print("\n5. Regular user trying to share admin's file:")
    success = access_control.grant_permission(user_id, guest_id, file_id, Permission.READ)
    print(f"   - Share operation: {'[OK] SUCCESS' if success else '[X] DENIED (Secure!)'}")
    
    print("\n" + "=" * 70)
    print()


def demonstrate_path_traversal():
    """Demonstrate path traversal vulnerability"""
    print("="*70)
    print("BONUS: PATH TRAVERSAL VULNERABILITY")
    print("="*70)
    print()
    
    print("[!] VULNERABLE CODE - No Input Sanitization")
    print("-" * 70)
    print()
    
    malicious_filename = "../../etc/passwd"
    print(f"User uploads file named: '{malicious_filename}'")
    
    # Vulnerable path handling
    vulnerable_path = VulnerableAccessControl.path_traversal_vulnerable(malicious_filename)
    print(f"Stored at: {vulnerable_path}")
    print("[!] VULNERABILITY: Path traversal characters not sanitized!")
    print("   Attacker could access files outside secure directory!")
    print()
    
    print("[+] SECURE CODE - Proper Input Sanitization")
    print("-" * 70)
    print()
    
    # Import file manager for secure sanitization
    from src.filesystem.file_manager import FileManager
    
    # Create file manager (with dummy dependencies for testing)
    class DummyAudit:
        def log_file_upload(self, *args): pass
    
    fm = FileManager(DatabaseManager(":memory:"), DummyAudit())
    
    sanitized = fm.sanitize_filename(malicious_filename)
    print(f"User uploads file named: '{malicious_filename}'")
    print(f"Sanitized to: '{sanitized}'")
    print("[OK] Path traversal characters removed!")
    print("   File stored safely in designated directory only")
    
    print("=" * 70)
    print()


def show_mitigation_summary():
    """Show mitigation strategies"""
    print("="*70)
    print("MITIGATION STRATEGIES")
    print("="*70)
    print()
    print("[+] IMPLEMENTED MITIGATIONS:")
    print()
    print("1. Role-Based Access Control (RBAC):")
    print("   - Three roles: Admin, User, Guest")
    print("   - Each role has specific permissions")
    print("   - Admins have full access")
    print("   - Users can manage their own files")
    print("   - Guests have read-only access")
    print()
    print("2. Multi-Layer Permission Checks:")
    print("   - Check user authentication")
    print("   - Verify user role")
    print("   - Validate file ownership")
    print("   - Check specific permissions")
    print("   - All checks must pass")
    print()
    print("3. Principle of Least Privilege:")
    print("   - Users only get minimum required permissions")
    print("   - Explicit permission grants needed")
    print("   - Default deny policy")
    print()
    print("4. Input Sanitization:")
    print("   - File paths sanitized to prevent traversal")
    print("   - Remove dangerous characters (../, \\, etc.)")
    print("   - Use basenames only")
    print()
    print("5. Audit Logging:")
    print("   - All access attempts logged")
    print("   - Security violations recorded")
    print("   - Forensic analysis capability")
    print()
    print("="*70)
    print()


def main():
    """Run the test"""
    print("\n" + "="*70)
    print("VULNERABILITY TEST CASE 2: ACCESS CONTROL BYPASS")
    print("Information Security Course Project")
    print("="*70)
    print()
    
    demonstrate_vulnerable_access_control()
    demonstrate_path_traversal()
    show_mitigation_summary()
    
    print("TEST COMPLETED SUCCESSFULLY")
    print("="*70)
    print()
    print("FINDINGS:")
    print("- Weak access control allows unauthorized access")
    print("- Proper RBAC prevents privilege escalation")
    print("- Multi-layer checks provide defense in depth")
    print("- Input sanitization prevents path traversal")
    print()


if __name__ == "__main__":
    main()

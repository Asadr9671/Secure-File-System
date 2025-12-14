"""
TEST CASE 3: Path Traversal & Insecure File Handling
====================================================

OBJECTIVE:
Demonstrate path traversal vulnerabilities and insecure direct object reference
attacks in file systems.

VULNERABILITY DESCRIPTION:
Path traversal (directory traversal) occurs when:
1. User input is used directly in file paths without validation
2. Special characters like ../ are not filtered
3. File operations don't verify paths are within allowed directories
4. Filename validation is missing or inadequate

ATTACK SCENARIO:
An attacker can:
- Use ../ sequences to access parent directories
- Access sensitive system files (/etc/passwd, config files)
- Overwrite critical application files
- Bypass file upload restrictions
- Access other users' files

MITIGATION:
Implement secure file handling:
- Input validation and sanitization
- Whitelist allowed characters
- Use absolute paths and normalize them
- Verify files are within allowed directories
- Never trust user input for file paths
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.security.access_control import VulnerableAccessControl
from src.filesystem.file_manager import FileManager
from src.database.database import DatabaseManager


def demonstrate_path_traversal():
    """Demonstrate path traversal vulnerability"""
    print("="*70)
    print("TEST CASE 3: PATH TRAVERSAL VULNERABILITY")
    print("="*70)
    print()
    
    print("[!] VULNERABLE CODE - No Path Validation")
    print("-" * 70)
    print()
    
    # Various path traversal attack patterns
    attack_patterns = [
        "../../../etc/passwd",
        "..\\..\\..\\windows\\system32\\config\\sam",
        "....//....//....//etc/passwd",
        "../../config/database.yml",
        "../../../root/.ssh/id_rsa",
        "..%2F..%2F..%2Fetc%2Fpasswd",  # URL encoded
        "..;/..;/..;/etc/passwd",  # With semicolons
    ]
    
    print("ATTACK PATTERNS:")
    print()
    
    for i, pattern in enumerate(attack_patterns, 1):
        print(f"{i}. Filename: '{pattern}'")
        
        # Vulnerable code - no sanitization
        vulnerable_path = VulnerableAccessControl.path_traversal_vulnerable(pattern)
        
        print(f"   Vulnerable handling: '{vulnerable_path}'")
        print(f"   [!] DANGER: Could access: {os.path.normpath(vulnerable_path)}")
        print()
    
    print("IMPACT:")
    print("- Attacker can access ANY file on the system")
    print("- Can read sensitive configuration files")
    print("- Can read other users' encrypted files")
    print("- Can access system files (passwords, keys)")
    print("=" * 70)
    print()


def demonstrate_secure_handling():
    """Demonstrate secure file handling"""
    print("[+] SECURE CODE - Proper Path Sanitization")
    print("-" * 70)
    print()
    
    # Create file manager for secure handling
    class DummyAudit:
        def log_file_upload(self, *args): pass
        def log_security_violation(self, *args, **kwargs): pass
    
    db = DatabaseManager(":memory:")
    fm = FileManager(db, DummyAudit())
    
    # Test same attack patterns
    attack_patterns = [
        "../../../etc/passwd",
        "..\\..\\..\\windows\\system32\\config\\sam",
        "....//....//....//etc/passwd",
        "../../config/database.yml",
        "../../../root/.ssh/id_rsa",
        "document.pdf",  # Legitimate file
    ]
    
    print("SECURE SANITIZATION:")
    print()
    
    for i, pattern in enumerate(attack_patterns, 1):
        print(f"{i}. Original: '{pattern}'")
        
        # Secure sanitization
        sanitized = fm.sanitize_filename(pattern)
        
        print(f"   Sanitized: '{sanitized}'")
        
        if pattern != sanitized:
            print(f"   [OK] Attack prevented! Dangerous characters removed")
        else:
            print(f"   [OK] Legitimate filename preserved")
        print()
    
    print("SECURITY FEATURES:")
    print("- Removes ../ and ..\\sequences")
    print("- Strips path separators")
    print("- Uses basename only")
    print("- Removes null bytes")
    print("- Prevents directory traversal")
    print("=" * 70)
    print()


def demonstrate_insecure_direct_object_reference():
    """Demonstrate IDOR vulnerability"""
    print("="*70)
    print("BONUS: INSECURE DIRECT OBJECT REFERENCE (IDOR)")
    print("="*70)
    print()
    
    print("[!] VULNERABLE CODE - No Authorization on File Access")
    print("-" * 70)
    print()
    
    print("Scenario: User tries to access files by guessing IDs")
    print()
    print("User 123 uploads file -> File ID: 456")
    print("User 789 tries to access file 456 directly")
    print()
    
    print("VULNERABLE CODE:")
    print("```python")
    print("def download_file(file_id):")
    print("    file = database.get_file(file_id)")
    print("    return send_file(file.path)  # No permission check!")
    print("```")
    print()
    print("[!] User 789 can access User 123's file by knowing/guessing ID!")
    print()
    
    print("[+] SECURE CODE - Authorization Before Access")
    print("-" * 70)
    print()
    
    print("SECURE CODE:")
    print("```python")
    print("def download_file(user_id, file_id):")
    print("    # Check permission BEFORE accessing")
    print("    if not access_control.check_permission(user_id, file_id, Permission.READ):")
    print("        log_security_violation(user_id, 'UNAUTHORIZED_ACCESS', file_id)")
    print("        return error('Access Denied')")
    print("    ")
    print("    file = database.get_file(file_id)")
    print("    return send_file(file.path)")
    print("```")
    print()
    print("[OK] Permission checked before every access")
    print("[OK] Unauthorized attempts are logged")
    print("[OK] Files are protected from IDOR attacks")
    
    print("=" * 70)
    print()


def demonstrate_file_upload_bypass():
    """Demonstrate file upload bypass"""
    print("="*70)
    print("BONUS: FILE UPLOAD BYPASS")
    print("="*70)
    print()
    
    print("[!] VULNERABLE CODE - Inadequate File Validation")
    print("-" * 70)
    print()
    
    malicious_files = [
        "virus.exe",
        "shell.php",
        "script.js",
        "hack.html",
        "backdoor.jsp",
    ]
    
    print("Attacker uploads malicious files:")
    print()
    
    for file in malicious_files:
        print(f"[X] UPLOADED: {file}")
        print(f"   Could execute malicious code!")
        print()
    
    print("[+] SECURE CODE - File Type Validation")
    print("-" * 70)
    print()
    
    from config import ALLOWED_FILE_EXTENSIONS
    
    print(f"Allowed extensions: {', '.join(ALLOWED_FILE_EXTENSIONS)}")
    print()
    
    print("Attempting to upload malicious files:")
    print()
    
    for file in malicious_files:
        ext = os.path.splitext(file)[1]
        allowed = ext in ALLOWED_FILE_EXTENSIONS
        
        if allowed:
            print(f"[OK] {file} - Allowed")
        else:
            print(f"[X] {file} - BLOCKED (extension {ext} not allowed)")
    
    print()
    print("Note: In production, also validate:")
    print("- File content (not just extension)")
    print("- Magic bytes / file signatures")
    print("- Virus scanning")
    print("- File size limits")
    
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
    print("1. Path Sanitization:")
    print("   - Remove ../ and ..\\ sequences")
    print("   - Strip all path separators")
    print("   - Use basename only (no directory paths)")
    print("   - Remove null bytes and special characters")
    print()
    print("2. Access Control Integration:")
    print("   - Check permissions before file operations")
    print("   - Validate user owns file or has permission")
    print("   - Log all access attempts")
    print("   - Deny by default")
    print()
    print("3. File Upload Validation:")
    print("   - Whitelist allowed file extensions")
    print("   - Enforce file size limits")
    print("   - Sanitize uploaded filenames")
    print("   - Store files in isolated directory")
    print()
    print("4. Secure File Storage:")
    print("   - Use random unique filenames")
    print("   - Store files outside web root")
    print("   - Encrypt all stored files")
    print("   - Separate metadata from file content")
    print()
    print("5. Defense in Depth:")
    print("   - Multiple layers of validation")
    print("   - Sanitization at input AND output")
    print("   - Audit logging for forensics")
    print("   - Regular security testing")
    print()
    print("="*70)
    print()


def main():
    """Run the test"""
    print("\n" + "="*70)
    print("VULNERABILITY TEST CASE 3: PATH TRAVERSAL & FILE SECURITY")
    print("Information Security Course Project")
    print("="*70)
    print()
    
    demonstrate_path_traversal()
    demonstrate_secure_handling()
    demonstrate_insecure_direct_object_reference()
    demonstrate_file_upload_bypass()
    show_mitigation_summary()
    
    print("TEST COMPLETED SUCCESSFULLY")
    print("="*70)
    print()
    print("FINDINGS:")
    print("- Path traversal can expose entire filesystem")
    print("- IDOR allows unauthorized file access")
    print("- Proper sanitization prevents directory traversal")
    print("- Access control prevents IDOR attacks")
    print("- File validation prevents malicious uploads")
    print()


if __name__ == "__main__":
    main()

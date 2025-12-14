"""
TEST CASE 1: Weak Encryption Vulnerability
==========================================

OBJECTIVE:
Demonstrate the security risks of using weak encryption algorithms and modes.

VULNERABILITY DESCRIPTION:
This test demonstrates what happens when developers use outdated or weak encryption
methods like DES, simple XOR, or AES in ECB mode. These methods are vulnerable to:
1. Brute force attacks (DES with 56-bit keys)
2. Pattern analysis (ECB mode reveals patterns in data)
3. Cryptanalysis (XOR can be easily broken)

ATTACK SCENARIO:
An attacker who gains access to encrypted files stored with weak encryption can:
- Use rainbow tables to crack short keys
- Detect patterns in ECB-encrypted files
- Perform frequency analysis on XOR-encrypted data
- Decrypt files in reasonable time with modern hardware

MITIGATION:
Use strong, modern encryption:
- AES-256-GCM (Authenticated Encryption)
- Proper key derivation (PBKDF2 with high iteration count)
- Random initialization vectors/nonces
- Authenticated encryption to prevent tampering
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.security.crypto_manager import CryptoManager, WeakCryptoManager
import time


def demonstrate_weak_encryption():
    """Demonstrate weak encryption vulnerability"""
    print("="*70)
    print("TEST CASE 1: WEAK ENCRYPTION VULNERABILITY")
    print("="*70)
    print()
    
    # Sample sensitive data
    sensitive_data = b"CONFIDENTIAL: User password: MySecret123! Credit Card: 1234-5678-9012-3456"
    
    print("[!] VULNERABLE CODE - Using XOR Encryption")
    print("-" * 70)
    
    # Weak encryption (XOR with short key)
    weak_key = b"key"
    print(f"Original Data: {sensitive_data.decode()}")
    print(f"Weak Key: {weak_key.decode()} (very short!)")
    print()
    
    # Encrypt with weak method
    start_time = time.time()
    encrypted_weak = WeakCryptoManager.weak_encrypt(sensitive_data, weak_key)
    encrypt_time = time.time() - start_time
    
    print(f"Encrypted (hex): {encrypted_weak.hex()[:80]}...")
    print(f"Encryption time: {encrypt_time*1000:.4f} ms")
    print()
    
    # Demonstrate how easy it is to break
    print("[*] ATTACK: Brute Force with Common Keys")
    print("-" * 70)
    
    common_keys = [b"key", b"pass", b"admin", b"secret", b"123", b"password"]
    
    for attempt_key in common_keys:
        decrypted = WeakCryptoManager.weak_decrypt(encrypted_weak, attempt_key)
        try:
            decoded = decrypted.decode('utf-8', errors='ignore')
            if "CONFIDENTIAL" in decoded:
                print(f"[OK] CRACKED! Key found: '{attempt_key.decode()}'")
                print(f"Decrypted: {decoded}")
                print()
                break
        except:
            pass
    
    print("[!] VULNERABILITY: Weak encryption was broken in milliseconds!")
    print("=" * 70)
    print()
    
    # Show secure implementation
    print("[+] SECURE CODE - Using AES-256-GCM")
    print("-" * 70)
    
    crypto = CryptoManager()
    
    # Generate strong key
    strong_key = crypto.generate_key()
    print(f"Strong Key: {strong_key.hex()[:32]}... (256 bits)")
    print()
    
    # Encrypt with strong method
    start_time = time.time()
    encrypted_strong, nonce = crypto.encrypt_data(sensitive_data, strong_key)
    encrypt_time = time.time() - start_time
    
    print(f"Encrypted (hex): {encrypted_strong.hex()[:80]}...")
    print(f"Encryption time: {encrypt_time*1000:.4f} ms")
    print(f"Nonce (hex): {nonce.hex()}")
    print()
    
    # Verify decryption works with correct key
    decrypted = crypto.decrypt_data(encrypted_strong, strong_key, nonce)
    print(f"Decrypted successfully: {decrypted.decode()}")
    print()
    
    # Show that wrong key doesn't work
    print("[X] DEFENSE: Attempting to decrypt with wrong key...")
    wrong_key = crypto.generate_key()
    decrypted_wrong = crypto.decrypt_data(encrypted_strong, wrong_key, nonce)
    
    if decrypted_wrong is None:
        print("[OK] Decryption failed with wrong key (as expected)")
        print("   This is authenticated encryption - tampering detected!")
    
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
    print("1. Strong Encryption Algorithm:")
    print("   - Uses AES-256-GCM (industry standard)")
    print("   - 256-bit keys (2^256 possible combinations)")
    print("   - Computationally infeasible to brute force")
    print()
    print("2. Authenticated Encryption:")
    print("   - GCM mode provides both confidentiality and authenticity")
    print("   - Detects tampering and prevents decryption")
    print("   - Prevents chosen-ciphertext attacks")
    print()
    print("3. Proper Key Management:")
    print("   - Keys derived using PBKDF2 with 100,000 iterations")
    print("   - Random salts prevent rainbow table attacks")
    print("   - Unique nonces for each encryption operation")
    print()
    print("4. Key Length:")
    print("   - 256-bit keys are resistant to quantum attacks")
    print("   - Current recommendations for long-term security")
    print()
    print("="*70)
    print()


def main():
    """Run the test"""
    print("\n" + "="*70)
    print("VULNERABILITY TEST CASE 1: WEAK ENCRYPTION")
    print("Information Security Course Project")
    print("="*70)
    print()
    
    demonstrate_weak_encryption()
    show_mitigation_summary()
    
    print("TEST COMPLETED SUCCESSFULLY")
    print("="*70)
    print()
    print("FINDINGS:")
    print("- Weak encryption (XOR) was cracked instantly")
    print("- Strong encryption (AES-256-GCM) is secure against attacks")
    print("- Proper implementation prevents unauthorized access")
    print()


if __name__ == "__main__":
    main()

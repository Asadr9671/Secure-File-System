"""
Secure File System - Main Entry Point
Information Security Course Project

This application demonstrates a secure file system with:
- AES-256-GCM encryption for all files
- Role-Based Access Control (RBAC)
- Secure authentication with bcrypt
- Comprehensive audit logging
- File integrity verification
- Modern GUI with CustomTkinter

Author: Asad Asghar
Date: Dec 2025
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.gui.main_window import main

if __name__ == "__main__":
    print("="*60)
    print("SECURE FILE SYSTEM")
    print("="*60)
    print("Information Security Course Project")
    print("Starting application...")
    print("="*60)
    print("\nDefault Admin Credentials (if no users exist):")
    print("Username: admin")
    print("Password: Admin@123")
    print("\nWARNING: PLEASE CHANGE DEFAULT PASSWORD AFTER FIRST LOGIN!")
    print("="*60)
    print()
    
    try:
        main()
    except Exception as e:
        print(f"\nERROR: Error starting application: {e}")
        input("Press Enter to exit...")

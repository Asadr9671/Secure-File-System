# Secure File System - User Manual

**Version 1.0**  
**Information Security Course Project**

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [Installation](#2-installation)
3. [Getting Started](#3-getting-started)
4. [User Guide](#4-user-guide)
5. [Admin Guide](#5-admin-guide)
6. [Troubleshooting](#6-troubleshooting)
7. [FAQ](#7-faq)

---

## 1. Introduction

Welcome to **Secure File System**, a secure file storage application with built-in encryption and access control. This application keeps your files safe using military-grade AES-256 encryption and provides granular access control to share files securely.

### Key Features

- 🔒 **Encrypted Storage** - All files encrypted with AES-256
- 👥 **User Roles** - Admin, User, and Guest roles
- 🔐 **Secure Login** - Protected with strong password hashing
- 📊 **Audit Logs** - Track all system activities
- 🎨 **Modern Interface** - Clean, intuitive design

---

## 2. Installation

### System Requirements

- **Operating System:** Windows 10/11, macOS 10.14+, or Linux
- **Python:** Version 3.8 or higher
- **RAM:** Minimum 2GB
- **Disk Space:** 100MB for application + space for your files

### Installation Steps

1. **Extract the project files** to a folder of your choice

2. **Open terminal/command prompt** in the project directory

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**

   ```bash
   python main.py
   ```

5. The application window will open automatically

---

## 3. Getting Started

### First Launch

When you first launch the application:

1. The system creates a default **admin** account

   - Username: `admin`
   - Password: `Admin@123`

2. **⚠️ IMPORTANT:** Change the default password immediately!

### Creating Your Account

1. Click the **"Register"** tab
2. Enter your desired username (minimum 3 characters)
3. Create a strong password with:
   - At least 8 characters
   - Uppercase and lowercase letters
   - At least one digit
   - At least one special character (!@#$%^&\*)
4. Confirm your password
5. Click **"Register"**

![Registration Screen](screenshots/register.png)

### Logging In

1. Enter your username
2. Enter your password
3. Click **"Login"**

> **Note:** After 5 failed login attempts, your account will be locked for 15 minutes.

---

## 4. User Guide

### Dashboard Overview

After logging in, you'll see the main dashboard:

![Dashboard](screenshots/dashboard.png)

**Left Sidebar:**

- 📊 Statistics (file count, storage used)
- ⚡ Quick Actions (Upload, Refresh)

**Main Area:**

- 📂 File browser with search
- File list with actions (Download, Delete, Share)

### Uploading Files

1. Click the **"📤 Upload File"** button in the sidebar
2. Select a file from your computer
3. Wait for encryption and upload to complete
4. File appears in your file list

**Supported File Types:**

- Documents: .txt, .pdf, .doc, .docx, .xls, .xlsx
- Images: .jpg, .jpeg, .png, .gif
- Archives: .zip, .rar
- Code: .py, .java, .cpp, .js, .html, .css

**File Size Limit:** 100 MB per file

### Downloading Files

1. Find your file in the file list
2. Click the **"📥"** (download) button
3. Choose where to save the file
4. The file will be decrypted and saved

> **Note:** Downloaded files are automatically verified for integrity.

### Deleting Files

1. Find the file you want to delete
2. Click the **"🗑️"** (delete) button
3. Confirm the deletion
4. File is securely wiped and removed

> **Warning:** Deletion is permanent and cannot be undone!

### Sharing Files

#### ShareFile with Other Users

1. Click the **"🔗"** (share) button on your file
2. Select a user from the dropdown
3. Choose permission level:
   - **Read:** User can download the file
   - **Write:** User can modify file metadata
   - **Delete:** User can delete the file
4. Click **"Share"**

![Share Dialog](screenshots/share.png)

#### Accessing Shared Files

Files shared with you appear in your file list with a special icon (📄) indicating they're shared.

### Searching Files

Use the search box in the top right to filter files by name:

![Search](screenshots/search.png)

### Viewing Statistics

The sidebar shows:

- **Total Files:** Number of files you can access
- **Storage Used:** Total size of your files

---

## 5. Admin Guide

### Admin Panel Access

If you're an admin, you'll see an **"⚙️ Admin Panel"** button in the sidebar.

### User Management Tab

![User Management](screenshots/admin_users.png)

View all registered users:

- Username
- Role (Admin/User/Guest)
- Creation date
- Last login

### Audit Logs Tab

![Audit Logs](screenshots/admin_audit.png)

Monitor all system activities:

- Login/logout events
- File operations
- Permission changes
- Security violations

### Statistics Tab

![Admin Statistics](screenshots/admin_stats.png)

System-wide statistics:

- Total events logged
- Login attempts (successful/failed)
- File operations (upload/download/delete)
- Security violations

### Security Violations

Common violations logged:

- **UNAUTHORIZED_ACCESS:** User tried to access forbidden file
- **ACCOUNT_LOCKOUT:** Too many failed login attempts
- **FILE_INTEGRITY_FAILURE:** File tampering detected

---

## 6. Troubleshooting

### Common Issues

#### "Login Failed" Error

**Problem:** Cannot log in with correct credentials

**Solutions:**

1. Check Caps Lock is off
2. Verify username is correct
3. Reset password if forgotten
4. Wait if account is locked (15 minutes)

#### "Upload Failed" Error

**Problem:** File upload doesn't work

**Solutions:**

1. Check file size (must be < 100 MB)
2. Verify file type is allowed
3. Ensure sufficient disk space
4. Try a different file

#### "Decryption Failed" Error

**Problem:** Cannot download file

**Solutions:**

1. File may be corrupted
2. Database integrity issue
3. Contact administrator

#### Application Won't Start

**Problem:** Error when running main.py

**Solutions:**

1. Install dependencies: `pip install -r requirements.txt`
2. Check Python version: `python --version` (need 3.8+)
3. Check for error messages in console

### Data Locations

- **Database:** `data/secure_fs.db`
- **Encrypted Files:** `data/encrypted_files/`
- **Audit Logs:** `data/logs/audit.log`

> **Backup Tip:** Regularly backup the `data/` directory!

---

## 7. FAQ

### Qgeneral Questions

**Q: How secure is the encryption?**  
A: We use AES-256-GCM, the same encryption used by governments and military. It's virtually unbreakable with current technology.

**Q: Can I recover deleted files?**  
A: No, deleted files are securely wiped and cannot be recovered. This is intentional for security.

**Q: What happens if I forget my password?**  
A: Contact your administrator to reset it. For the admin account, you'll need to reset the database.

**Q: Can files be accessed without the application?**  
A: No, files are encrypted and can only be accessed through the application with proper authentication.

**Q: How many files can I store?**  
A: Limited only by available disk space. Each file can be up to 100 MB.

### Security Questions

**Q: Is my password stored securely?**  
A: Yes, passwords are hashed using bcrypt with a strong salt. We never store plain text passwords.

**Q: Can the admin see my files?**  
A: Admins can see file metadata (name, size, owner) but files remain encrypted. They would need the encryption key to decrypt them.

**Q: What if someone gains access to my computer?**  
A: They still need your username and password to access files. Always log out when finished!

**Q: Are audit logs tamper-proof?**  
A: Yes, each log entry is cryptographically signed and linked to the previous entry, making tampering detectable.

### Technical Questions

**Q: What happens during file upload?**  
A: The system:

1. Validates the file
2. Calculates SHA-256 hash
3. Encrypts with AES-256-GCM
4. Generates unique storage filename
5. Stores encrypted file and metadata

**Q: How does file sharing work?**  
A: File owners can grant specific permissions to other users. The system checks permissions before every access.

**Q: Can I use this over a network?**  
A: The current version is designed for local use. Network deployment would require additional security measures.

---

## Support

For technical support or to report bugs, please contact:

- **Email:** [f223390@cfd.nu.edu.pk]
- **Documentation:** See `docs/FINAL_REPORT.md`

---

## License & Credits

**Developed by:** Asad Asghar  
**Course:** Information Security  
**Date:** December 2025

This is an educational project demonstrating security concepts.

---

**Thank you for using Secure File System!** 🔒

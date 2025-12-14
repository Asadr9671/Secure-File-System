"""
Configuration settings for the Secure File System
"""
import os

# Base directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
ENCRYPTED_FILES_DIR = os.path.join(DATA_DIR, 'encrypted_files')
DATABASE_PATH = os.path.join(DATA_DIR, 'secure_fs.db')
LOGS_DIR = os.path.join(DATA_DIR, 'logs')
AUDIT_LOG_PATH = os.path.join(LOGS_DIR, 'audit.log')

# Create directories if they don't exist
for directory in [DATA_DIR, ENCRYPTED_FILES_DIR, LOGS_DIR]:
    os.makedirs(directory, exist_ok=True)

# Encryption settings
ENCRYPTION_ALGORITHM = 'AES-256-GCM'
KEY_DERIVATION_ITERATIONS = 100000
KEY_LENGTH = 32  # 256 bits
SALT_LENGTH = 16

# Password policy
MIN_PASSWORD_LENGTH = 8
REQUIRE_UPPERCASE = True
REQUIRE_LOWERCASE = True
REQUIRE_DIGITS = True
REQUIRE_SPECIAL_CHARS = True

# Session settings
SESSION_TIMEOUT_MINUTES = 30
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION_MINUTES = 15

# File settings
MAX_FILE_SIZE_MB = 100
ALLOWED_FILE_EXTENSIONS = [
    '.txt', '.pdf', '.doc', '.docx', '.xls', '.xlsx',
    '.jpg', '.jpeg', '.png', '.gif', '.zip', '.rar',
    '.py', '.java', '.cpp', '.c', '.js', '.html', '.css'
]

# User roles and permissions
ROLES = {
    'admin': ['read', 'write', 'delete', 'share', 'admin'],
    'user': ['read', 'write', 'delete', 'share']
}

# GUI settings
WINDOW_TITLE = "Secure File System"
WINDOW_SIZE = "1200x700"
THEME_MODE = "dark"  # "light" or "dark"
COLOR_THEME = "blue"  # "blue", "green", "dark-blue"

# Animation settings
ANIMATION_DURATION = 300  # milliseconds
FADE_STEPS = 20

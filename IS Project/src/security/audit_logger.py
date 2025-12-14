"""
Audit Logger - Tracks all security-relevant events in the system
"""
import os
import json
import hashlib
from datetime import datetime
from typing import Dict, List, Optional
from config import AUDIT_LOG_PATH


class AuditLogger:
    """
    Manages audit logging with tamper detection
    """
    
    def __init__(self, log_path: str = AUDIT_LOG_PATH):
        """
        Initialize audit logger
        
        Args:
            log_path: Path to the audit log file
        """
        self.log_path = log_path
        self.previous_hash = None
        self._load_previous_hash()
    
    def _load_previous_hash(self):
        """Load the hash of the last log entry for chain verification (optimized)"""
        if not os.path.exists(self.log_path):
            return
        
        try:
            with open(self.log_path, 'rb') as f:
                # Seek to end of file for better performance
                f.seek(0, 2)  # Move to end
                file_size = f.tell()
                
                if file_size == 0:
                    return
                
                # Read last ~2KB (should contain several log entries)
                read_size = min(2048, file_size)
                f.seek(file_size - read_size)
                
                # Read and find the last complete line
                tail_data = f.read().decode('utf-8', errors='ignore')
                lines = tail_data.strip().split('\n')
                
                # Get the last valid JSON line
                for line in reversed(lines):
                    try:
                        last_entry = json.loads(line)
                        self.previous_hash = last_entry.get('entry_hash', '')
                        return
                    except:
                        continue
        except Exception as e:
            # If optimization fails, fallback to None
            self.previous_hash = None
    
    def _calculate_entry_hash(self, entry: Dict) -> str:
        """
        Calculate hash of a log entry for tamper detection
        
        Args:
            entry: Log entry dictionary
            
        Returns:
            SHA-256 hash of the entry
        """
        # Create a string representation of the entry (excluding the hash itself)
        entry_data = {k: v for k, v in entry.items() if k != 'entry_hash'}
        entry_string = json.dumps(entry_data, sort_keys=True)
        
        # Include previous hash for chain verification
        chain_string = f"{self.previous_hash}{entry_string}"
        
        return hashlib.sha256(chain_string.encode()).hexdigest()
    
    def log_event(self, event_type: str, user_id: Optional[int], details: Dict) -> bool:
        """
        Log a security event
        
        Args:
            event_type: Type of event (LOGIN, LOGOUT, FILE_UPLOAD, FILE_DOWNLOAD, etc.)
            user_id: ID of the user performing the action (None for system events)
            details: Additional details about the event
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create log entry
            entry = {
                'timestamp': datetime.now().isoformat(),
                'event_type': event_type,
                'user_id': user_id,
                'details': details
            }
            
            # Calculate hash for tamper detection
            entry['entry_hash'] = self._calculate_entry_hash(entry)
            
            # Write to log file
            with open(self.log_path, 'a') as f:
                f.write(json.dumps(entry) + '\n')
            
            # Update previous hash
            self.previous_hash = entry['entry_hash']
            
            return True
        except Exception as e:
            print(f"Audit logging failed: {e}")
            return False
    
    def log_login(self, user_id: int, username: str, success: bool, ip_address: str = 'localhost'):
        """Log a login attempt"""
        self.log_event(
            'LOGIN',
            user_id if success else None,
            {
                'username': username,
                'success': success,
                'ip_address': ip_address
            }
        )
    
    def log_logout(self, user_id: int, username: str):
        """Log a logout"""
        self.log_event(
            'LOGOUT',
            user_id,
            {'username': username}
        )
    
    def log_file_upload(self, user_id: int, filename: str, file_size: int):
        """Log a file upload"""
        self.log_event(
            'FILE_UPLOAD',
            user_id,
            {
                'filename': filename,
                'file_size': file_size
            }
        )
    
    def log_file_download(self, user_id: int, file_id: int, filename: str):
        """Log a file download"""
        self.log_event(
            'FILE_DOWNLOAD',
            user_id,
            {
                'file_id': file_id,
                'filename': filename
            }
        )
    
    def log_file_delete(self, user_id: int, file_id: int, filename: str):
        """Log a file deletion"""
        self.log_event(
            'FILE_DELETE',
            user_id,
            {
                'file_id': file_id,
                'filename': filename
            }
        )
    
    def log_permission_change(self, user_id: int, target_user_id: int, file_id: int, permission: str, action: str):
        """Log a permission change"""
        self.log_event(
            'PERMISSION_CHANGE',
            user_id,
            {
                'target_user_id': target_user_id,
                'file_id': file_id,
                'permission': permission,
                'action': action  # 'grant' or 'revoke'
            }
        )
    
    def log_user_creation(self, creator_id: Optional[int], new_user_id: int, username: str, role: str):
        """Log user account creation"""
        self.log_event(
            'USER_CREATE',
            creator_id,
            {
                'new_user_id': new_user_id,
                'username': username,
                'role': role
            }
        )
    
    def log_security_violation(self, user_id: Optional[int], violation_type: str, details: Dict):
        """Log a security violation attempt"""
        self.log_event(
            'SECURITY_VIOLATION',
            user_id,
            {
                'violation_type': violation_type,
                **details
            }
        )
    
    def get_logs(self, limit: int = 100, event_type: Optional[str] = None, user_id: Optional[int] = None) -> List[Dict]:
        """
        Retrieve audit logs with optional filtering
        
        Args:
            limit: Maximum number of logs to retrieve
            event_type: Filter by event type
            user_id: Filter by user ID
            
        Returns:
            List of log entries
        """
        logs = []
        
        if not os.path.exists(self.log_path):
            return logs
        
        try:
            with open(self.log_path, 'r') as f:
                for line in f:
                    try:
                        entry = json.loads(line.strip())
                        
                        # Apply filters
                        if event_type and entry.get('event_type') != event_type:
                            continue
                        
                        if user_id is not None and entry.get('user_id') != user_id:
                            continue
                        
                        logs.append(entry)
                        
                        if len(logs) >= limit:
                            break
                    except:
                        continue
            
            # Return most recent logs first
            return list(reversed(logs[-limit:]))
        except Exception as e:
            print(f"Failed to read audit logs: {e}")
            return []
    
    def verify_log_integrity(self) -> bool:
        """
        Verify the integrity of the audit log chain
        
        Returns:
            True if integrity is intact, False if tampering is detected
        """
        if not os.path.exists(self.log_path):
            return True
        
        try:
            previous_hash = None
            
            with open(self.log_path, 'r') as f:
                for line in f:
                    entry = json.loads(line.strip())
                    
                    # Recalculate hash
                    stored_hash = entry.get('entry_hash', '')
                    entry_data = {k: v for k, v in entry.items() if k != 'entry_hash'}
                    entry_string = json.dumps(entry_data, sort_keys=True)
                    chain_string = f"{previous_hash}{entry_string}"
                    calculated_hash = hashlib.sha256(chain_string.encode()).hexdigest()
                    
                    # Compare hashes
                    if calculated_hash != stored_hash:
                        print(f"Log tampering detected at entry: {entry.get('timestamp')}")
                        return False
                    
                    previous_hash = stored_hash
            
            return True
        except Exception as e:
            print(f"Log verification failed: {e}")
            return False
    
    def get_statistics(self) -> Dict:
        """
        Get statistics about system usage from logs
        
        Returns:
            Dictionary with statistics
        """
        stats = {
            'total_events': 0,
            'login_attempts': 0,
            'successful_logins': 0,
            'failed_logins': 0,
            'files_uploaded': 0,
            'files_downloaded': 0,
            'files_deleted': 0,
            'security_violations': 0
        }
        
        logs = self.get_logs(limit=10000)
        
        for log in logs:
            stats['total_events'] += 1
            
            event_type = log.get('event_type')
            
            if event_type == 'LOGIN':
                stats['login_attempts'] += 1
                if log.get('details', {}).get('success'):
                    stats['successful_logins'] += 1
                else:
                    stats['failed_logins'] += 1
            elif event_type == 'FILE_UPLOAD':
                stats['files_uploaded'] += 1
            elif event_type == 'FILE_DOWNLOAD':
                stats['files_downloaded'] += 1
            elif event_type == 'FILE_DELETE':
                stats['files_deleted'] += 1
            elif event_type == 'SECURITY_VIOLATION':
                stats['security_violations'] += 1
        
        return stats

"""
Main Application Window - Entry point for the GUI
"""
import customtkinter as ctk
from src.database.database import DatabaseManager
from src.auth.auth_manager import AuthManager
from src.auth.session_manager import SessionManager
from src.security.audit_logger import AuditLogger
from src.filesystem.file_manager import FileManager
from src.gui.login_screen import LoginScreen
from src.gui.dashboard import Dashboard
from config import WINDOW_TITLE, WINDOW_SIZE, THEME_MODE, COLOR_THEME


class SecureFileSystemApp(ctk.CTk):
    """
    Main application window
    """
    
    def __init__(self):
        super().__init__()
        
        # Window configuration
        self.title(WINDOW_TITLE)
        self.geometry(WINDOW_SIZE)
        
        # Set theme
        ctk.set_appearance_mode(THEME_MODE)
        ctk.set_default_color_theme(COLOR_THEME)
        
        # Initialize backend components
        self.db_manager = DatabaseManager()
        self.audit_logger = AuditLogger()
        self.auth_manager = AuthManager(self.db_manager, self.audit_logger)
        self.session_manager = SessionManager(self.db_manager)
        self.file_manager = FileManager(self.db_manager, self.audit_logger)
        
        # Current user and session
        self.current_user_id = None
        self.current_session_token = None
        self.current_screen = None
        
        # Create initial admin user if no users exist
        self._setup_initial_admin()
        
        # Show login screen
        self.show_login_screen()
    
    def _setup_initial_admin(self):
        """Create initial admin user if database is empty"""
        if not self.db_manager.has_any_users():
            # Create default admin
            success, message = self.auth_manager.create_admin_user("admin", "Admin@123")
            if success:
                print("Default admin user created: admin / Admin@123")
                print("PLEASE CHANGE THE DEFAULT PASSWORD IMMEDIATELY!")
    
    def show_login_screen(self):
        """Display the login screen"""
        # Clear current screen
        if self.current_screen:
            self.current_screen.destroy()
        
        # Create and show login screen
        self.current_screen = LoginScreen(self, self.on_login_success)
        self.current_screen.pack(fill="both", expand=True)
    
    def show_dashboard(self):
        """Display the main dashboard"""
        # Clear current screen
        if self.current_screen:
            self.current_screen.destroy()
        
        # Create and show dashboard
        self.current_screen = Dashboard(
            self,
            self.current_user_id,
            self.db_manager,
            self.file_manager,
            self.audit_logger,
            self.on_logout
        )
        self.current_screen.pack(fill="both", expand=True)
    
    def on_login_success(self, user_id: int):
        """
        Callback when user logs in successfully
        
        Args:
            user_id: ID of the logged-in user
        """
        self.current_user_id = user_id
        self.current_session_token = self.session_manager.create_session(user_id)
        self.show_dashboard()
    
    def on_logout(self):
        """Callback when user logs out"""
        if self.current_session_token:
            self.auth_manager.logout(self.current_user_id, self.current_session_token)
            self.session_manager.invalidate_session(self.current_session_token)
        
        self.current_user_id = None
        self.current_session_token = None
        self.show_login_screen()
    
    def run(self):
        """Start the application"""
        self.mainloop()


def main():
    """Main entry point"""
    app = SecureFileSystemApp()
    app.run()


if __name__ == "__main__":
    main()

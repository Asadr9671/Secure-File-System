"""
Login Screen - Modern animated login/registration interface
"""
import customtkinter as ctk
from tkinter import messagebox
import re


class LoginScreen(ctk.CTkFrame):
    """
    Login and registration screen with animations
    """
    
    def __init__(self, parent, on_login_success):
        super().__init__(parent, fg_color="transparent")
        
        self.parent = parent
        self.on_login_success = on_login_success
        self.auth_manager = parent.auth_manager
        
        # Animation state
        self.alpha = 0.0
        
        # Create UI
        self.create_widgets()
        
        # Fade in animation
        self.fade_in()
    
    def create_widgets(self):
        """Create UI widgets"""
        # Main container with centered content
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.place(relx=0.5, rely=0.5, anchor="center")
        
        # Title
        self.title_label = ctk.CTkLabel(
            self.main_container,
            text="🔒 Secure File System",
            font=("Segoe UI", 36, "bold"),
            text_color=("#1f538d", "#3a7ebf")
        )
        self.title_label.pack(pady=(0, 10))
        
        # Subtitle
        self.subtitle_label = ctk.CTkLabel(
            self.main_container,
            text="Encrypted Storage with Advanced Security",
            font=("Segoe UI", 14),
            text_color="gray"
        )
        self.subtitle_label.pack(pady=(0, 40))
        
        # Login/Register card
        self.card = ctk.CTkFrame(
            self.main_container,
            width=400,
            height=500,
            corner_radius=20,
            fg_color=("#ffffff", "#2b2b2b"),
            border_width=2,
            border_color=("#e0e0e0", "#3a3a3a")
        )
        self.card.pack(pady=20)
        self.card.pack_propagate(False)
        
        # Tabview for Login/Register
        self.tabview = ctk.CTkTabview(self.card, width=360, height=420)
        self.tabview.pack(padx=20, pady=20, fill="both", expand=True)
        
        # Add tabs
        self.tabview.add("Login")
        self.tabview.add("Register")
        
        # Setup login tab
        self.setup_login_tab()
        
        # Setup register tab
        self.setup_register_tab()
    
    def setup_login_tab(self):
        """Setup login tab widgets"""
        login_tab = self.tabview.tab("Login")
        
        # Username
        ctk.CTkLabel(
            login_tab,
            text="Username",
            font=("Segoe UI", 12, "bold")
        ).pack(pady=(20, 5), anchor="w", padx=20)
        
        self.login_username = ctk.CTkEntry(
            login_tab,
            placeholder_text="Enter your username",
            width=320,
            height=40,
            font=("Segoe UI", 12)
        )
        self.login_username.pack(padx=20)
        
        # Password
        ctk.CTkLabel(
            login_tab,
            text="Password",
            font=("Segoe UI", 12, "bold")
        ).pack(pady=(20, 5), anchor="w", padx=20)
        
        self.login_password = ctk.CTkEntry(
            login_tab,
            placeholder_text="Enter your password",
            width=320,
            height=40,
            font=("Segoe UI", 12),
            show="●"
        )
        self.login_password.pack(padx=20)
        
        # Bind Enter key to login
        self.login_password.bind("<Return>", lambda e: self.handle_login())
        
        # Login button
        self.login_button = ctk.CTkButton(
            login_tab,
            text="Login",
            width=320,
            height=45,
            font=("Segoe UI", 14, "bold"),
            command=self.handle_login,
            corner_radius=10,
            fg_color=("#1f538d", "#3a7ebf"),
            hover_color=("#174270", "#2d5f99")
        )
        self.login_button.pack(pady=30)
        
        # Info label
        self.login_info = ctk.CTkLabel(
            login_tab,
            text="",
            font=("Segoe UI", 10),
            text_color="gray"
        )
        self.login_info.pack()
    
    def setup_register_tab(self):
        """Setup register tab widgets"""
        register_tab = self.tabview.tab("Register")
        
        # Username
        ctk.CTkLabel(
            register_tab,
            text="Username",
            font=("Segoe UI", 12, "bold")
        ).pack(pady=(10, 5), anchor="w", padx=20)
        
        self.register_username = ctk.CTkEntry(
            register_tab,
            placeholder_text="Choose a username",
            width=320,
            height=40,
            font=("Segoe UI", 12)
        )
        self.register_username.pack(padx=20)
        
        # Password
        ctk.CTkLabel(
            register_tab,
            text="Password",
            font=("Segoe UI", 12, "bold")
        ).pack(pady=(15, 5), anchor="w", padx=20)
        
        self.register_password = ctk.CTkEntry(
            register_tab,
            placeholder_text="Choose a strong password",
            width=320,
            height=40,
            font=("Segoe UI", 12),
            show="●"
        )
        self.register_password.pack(padx=20)
        
        # Password strength indicator
        self.password_strength = ctk.CTkLabel(
            register_tab,
            text="",
            font=("Segoe UI", 9),
            text_color="gray"
        )
        self.password_strength.pack(pady=(5, 0))
        
        # Bind password field to show strength
        self.register_password.bind("<KeyRelease>", self.update_password_strength)
        
        # Confirm Password
        ctk.CTkLabel(
            register_tab,
            text="Confirm Password",
            font=("Segoe UI", 12, "bold")
        ).pack(pady=(10, 5), anchor="w", padx=20)
        
        self.register_confirm = ctk.CTkEntry(
            register_tab,
            placeholder_text="Re-enter password",
            width=320,
            height=40,
            font=("Segoe UI", 12),
            show="●"
        )
        self.register_confirm.pack(padx=20)
        
        # Register button
        self.register_button = ctk.CTkButton(
            register_tab,
            text="Register",
            width=320,
            height=45,
            font=("Segoe UI", 14, "bold"),
            command=self.handle_register,
            corner_radius=10,
            fg_color=("#2d7a3e", "#3d9a4e"),
            hover_color=("#245c31", "#2d7a3e")
        )
        self.register_button.pack(pady=20)
        
        # Info label
        self.register_info = ctk.CTkLabel(
            register_tab,
            text="Password must be 8+ chars with upper, lower, digit, special char",
            font=("Segoe UI", 9),
            text_color="gray"
        )
        self.register_info.pack()
    
    def update_password_strength(self, event=None):
        """Update password strength indicator"""
        password = self.register_password.get()
        
        if not password:
            self.password_strength.configure(text="")
            return
        
        strength = 0
        feedback = []
        
        if len(password) >= 8:
            strength += 1
        else:
            feedback.append("8+ chars")
        
        if re.search(r'[A-Z]', password):
            strength += 1
        else:
            feedback.append("uppercase")
        
        if re.search(r'[a-z]', password):
            strength += 1
        else:
            feedback.append("lowercase")
        
        if re.search(r'\d', password):
            strength += 1
        else:
            feedback.append("digit")
        
        if re.search(r'[!@#$%^&*()_+\-=\[\]{}|;:,.<>?]', password):
            strength += 1
        else:
            feedback.append("special char")
        
        # Update indicator
        if strength < 2:
            self.password_strength.configure(text="❌ Weak - Need: " + ", ".join(feedback), text_color="red")
        elif strength < 4:
            self.password_strength.configure(text="⚠️ Medium - Need: " + ", ".join(feedback), text_color="orange")
        else:
            self.password_strength.configure(text="✅ Strong password", text_color="green")
    
    def handle_login(self):
        """Handle login button click"""
        username = self.login_username.get().strip()
        password = self.login_password.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter username and password")
            return
        
        # Disable button during login
        self.login_button.configure(state="disabled", text="Logging in...")
        self.update()
        
        # Attempt login
        success, user_id, message = self.auth_manager.login(username, password)
        
        if success:
            self.login_info.configure(text="✅ Login successful!", text_color="green")
            self.update()
            self.after(500, lambda: self.on_login_success(user_id))
        else:
            self.login_button.configure(state="normal", text="Login")
            messagebox.showerror("Login Failed", message)
            self.login_password.delete(0, 'end')
    
    def handle_register(self):
        """Handle register button click"""
        username = self.register_username.get().strip()
        password = self.register_password.get()
        confirm = self.register_confirm.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Please fill in all fields")
            return
        
        if password != confirm:
            messagebox.showerror("Error", "Passwords do not match")
            return
        
        # Disable button during registration
        self.register_button.configure(state="disabled", text="Registering...")
        self.update()
        
        # Attempt registration
        success, message = self.auth_manager.register_user(username, password)
        
        if success:
            self.register_button.configure(state="normal", text="Register")
            messagebox.showinfo("Success", message)
            
            # Switch to login tab
            self.tabview.set("Login")
            self.login_username.delete(0, 'end')
            self.login_username.insert(0, username)
        else:
            self.register_button.configure(state="normal", text="Register")
            messagebox.showerror("Registration Failed", message)
    
    def fade_in(self):
        """Fade in animation"""
        if self.alpha < 1.0:
            self.alpha += 0.1
            # Note: CTk doesn't support alpha directly, but we can simulate with other effects
            self.after(30, self.fade_in)

"""
Dashboard - Main application interface after login
"""
import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
from datetime import datetime
from PIL import Image, ImageTk


class Dashboard(ctk.CTkFrame):
    """
    Main dashboard with file management
    """
    
    def __init__(self, parent, user_id, db_manager, file_manager, audit_logger, on_logout):
        super().__init__(parent, fg_color="transparent")
        
        self.parent = parent
        self.user_id = user_id
        self.db = db_manager
        self.file_manager = file_manager
        self.audit = audit_logger
        self.on_logout = on_logout
        
        # Get user info
        self.user = self.db.get_user_by_id(user_id)
        
        # Create UI
        self.create_widgets()
        
        # Load initial data
        self.refresh_files()
        self.refresh_stats()
    
    def create_widgets(self):
        """Create dashboard widgets"""
        # Top bar
        self.top_bar = ctk.CTkFrame(self, height=70, fg_color=("#1f538d", "#1a4470"))
        self.top_bar.pack(fill="x", padx=0, pady=0)
        self.top_bar.pack_propagate(False)
        
        # Logo and title
        title_frame = ctk.CTkFrame(self.top_bar, fg_color="transparent")
        title_frame.pack(side="left", padx=20)
        
        ctk.CTkLabel(
            title_frame,
            text="🔒 Secure File System",
            font=("Segoe UI", 20, "bold"),
            text_color="white"
        ).pack(side="left")
        
        # User info and logout
        user_frame = ctk.CTkFrame(self.top_bar, fg_color="transparent")
        user_frame.pack(side="right", padx=20)
        
        ctk.CTkLabel(
            user_frame,
            text=f"👤 {self.user['username']} ({self.user['role'].upper()})",
            font=("Segoe UI", 14),
            text_color="white"
        ).pack(side="left", padx=(0, 15))
        
        ctk.CTkButton(
            user_frame,
            text="Logout",
            width=100,
            height=35,
            command=self.on_logout,
            fg_color=("#d32f2f", "#c62828"),
            hover_color=("#b71c1c", "#a11616")
        ).pack(side="left")
        
        # Main content area
        self.main_content = ctk.CTkFrame(self, fg_color="transparent")
        self.main_content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Left sidebar - Stats and actions
        self.sidebar = ctk.CTkFrame(
            self.main_content,
            width=280,
            fg_color=("#ffffff", "#2b2b2b"),
            corner_radius=15
        )
        self.sidebar.pack(side="left", fill="y", padx=(0, 20))
        self.sidebar.pack_propagate(False)
        
        # Stats section
        stats_label = ctk.CTkLabel(
            self.sidebar,
            text="📊 Statistics",
            font=("Segoe UI", 18, "bold")
        )
        stats_label.pack(pady=(20, 15), padx=20, anchor="w")
        
        # Stats cards
        self.stats_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.stats_frame.pack(fill="x", padx=20)
        
        self.total_files_label = self.create_stat_card("📁 Total Files", "0")
        self.storage_used_label = self.create_stat_card("💾 Storage Used", "0 MB")
        
        # Separator
        ctk.CTkFrame(self.sidebar, height=2, fg_color="gray").pack(fill="x", padx=20, pady=20)
        
        # Actions section
        actions_label = ctk.CTkLabel(
            self.sidebar,
            text="⚡ Quick Actions",
            font=("Segoe UI", 18, "bold")
        )
        actions_label.pack(pady=(0, 15), padx=20, anchor="w")
        
        # Upload button
        self.upload_btn = ctk.CTkButton(
            self.sidebar,
            text="📤 Upload File",
            width=240,
            height=45,
            font=("Segoe UI", 13, "bold"),
            command=self.upload_file,
            corner_radius=10,
            fg_color=("#2d7a3e", "#3d9a4e"),
            hover_color=("#245c31", "#2d7a3e")
        )
        self.upload_btn.pack(pady=5, padx=20)
        
        # Refresh button
        self.refresh_btn = ctk.CTkButton(
            self.sidebar,
            text="🔄 Refresh",
            width=240,
            height=40,
            font=("Segoe UI", 12),
            command=self.refresh_all,
            corner_radius=10
        )
        self.refresh_btn.pack(pady=5, padx=20)
        
        # Admin panel button (only for admins)
        if self.user['role'] == 'admin':
            self.admin_btn = ctk.CTkButton(
                self.sidebar,
                text="⚙️ Admin Panel",
                width=240,
                height=40,
                font=("Segoe UI", 12),
                command=self.show_admin_panel,
                corner_radius=10,
                fg_color=("#6a1b9a", "#7b1fa2"),
                hover_color=("#4a148c", "#6a1b9a")
            )
            self.admin_btn.pack(pady=5, padx=20)
        
        # Right side - File browser
        self.file_area = ctk.CTkFrame(
            self.main_content,
            fg_color=("#ffffff", "#2b2b2b"),
            corner_radius=15
        )
        self.file_area.pack(side="left", fill="both", expand=True)
        
        # File browser header
        header_frame = ctk.CTkFrame(self.file_area, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(
            header_frame,
            text="📂 My Files",
            font=("Segoe UI", 20, "bold")
        ).pack(side="left")
        
        # Search box
        self.search_entry = ctk.CTkEntry(
            header_frame,
            placeholder_text="🔍 Search files...",
            width=250,
            height=35,
            font=("Segoe UI", 12)
        )
        self.search_entry.pack(side="right")
        self.search_entry.bind("<KeyRelease>", self.filter_files)
        
        # Files scrollable frame
        self.files_container = ctk.CTkScrollableFrame(
            self.file_area,
            fg_color="transparent"
        )
        self.files_container.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Table header
        self.create_file_header()
    
    def create_stat_card(self, title, value):
        """Create a statistics card"""
        card = ctk.CTkFrame(
            self.stats_frame,
            fg_color=("#f5f5f5", "#3a3a3a"),
            corner_radius=10,
            height=80
        )
        card.pack(fill="x", pady=5)
        card.pack_propagate(False)
        
        ctk.CTkLabel(
            card,
            text=title,
            font=("Segoe UI", 11),
            text_color="gray"
        ).pack(pady=(10, 0))
        
        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=("Segoe UI", 18, "bold")
        )
        value_label.pack(pady=(0, 10))
        
        return value_label
    
    def create_file_header(self):
        """Create file list header"""
        header = ctk.CTkFrame(self.files_container, fg_color=("#e0e0e0", "#3a3a3a"), height=40)
        header.pack(fill="x", pady=(0, 10))
        header.pack_propagate(False)
        
        # Columns
        ctk.CTkLabel(header, text="File Name", font=("Segoe UI", 12, "bold"), width=200, anchor="w").pack(side="left", padx=10)
        ctk.CTkLabel(header, text="Size", font=("Segoe UI", 12, "bold"), width=80).pack(side="left", padx=5)
        ctk.CTkLabel(header, text="Owner", font=("Segoe UI", 12, "bold"), width=120).pack(side="left", padx=5)
        ctk.CTkLabel(header, text="Uploaded", font=("Segoe UI", 12, "bold"), width=150).pack(side="left", padx=5)
        ctk.CTkLabel(header, text="Actions", font=("Segoe UI", 12, "bold"), width=250).pack(side="left", padx=5)
    
    def refresh_files(self):
        """Refresh file list"""
        # Clear current files
        for widget in self.files_container.winfo_children():
            if isinstance(widget, ctk.CTkFrame) and widget != self.files_container.winfo_children()[0]:
                widget.destroy()
        
        # Get files
        self.files = self.file_manager.list_user_files(self.user_id)
        
        # Display files
        for file in self.files:
            self.create_file_row(file)
        
        # Show message if no files
        if not self.files:
            no_files_label = ctk.CTkLabel(
                self.files_container,
                text="📭 No files yet. Upload your first file!",
                font=("Segoe UI", 14),
                text_color="gray"
            )
            no_files_label.pack(pady=40)
    
    def create_file_row(self, file):
        """Create a file list row"""
        # Check if this is an Admin view-only file
        is_view_only = file.get('admin_view_only', False)
        can_interact = file.get('can_interact', True)
        
        row = ctk.CTkFrame(
            self.files_container,
            fg_color=("#f9f9f9", "#363636") if can_interact else ("#e0e0e0", "#2a2a2a"),
            corner_radius=8,
            height=50
        )
        row.pack(fill="x", pady=3)
        row.pack_propagate(False)
        
        # File icon and name
        name_frame = ctk.CTkFrame(row, fg_color="transparent", width=200)
        name_frame.pack(side="left", padx=10)
        name_frame.pack_propagate(False)
        
        # Add lock icon for view-only files
        if is_view_only:
            icon = "🔒"
        else:
            icon = "📄" if not file['is_owner'] else "📁"
        
        ctk.CTkLabel(
            name_frame,
            text=f"{icon} {file['original_filename']}",
            font=("Segoe UI", 11),
            anchor="w",
            text_color="gray" if is_view_only else None
        ).pack(side="left", fill="x", expand=True)
        
        # Size
        ctk.CTkLabel(
            row,
            text=f"{file['size_mb']} MB",
            font=("Segoe UI", 10),
            width=80,
            text_color="gray" if is_view_only else None
        ).pack(side="left", padx=5)
        
        # Owner
        owner_text = "You" if file['is_owner'] else file['owner_username']
        ctk.CTkLabel(
            row,
            text=owner_text,
            font=("Segoe UI", 10),
            width=120,
            text_color="gray" if is_view_only else None
        ).pack(side="left", padx=5)
        
        # Upload date
        upload_date = datetime.fromisoformat(file['created_at']).strftime("%Y-%m-%d %H:%M")
        ctk.CTkLabel(
            row,
            text=upload_date,
            font=("Segoe UI", 10),
            width=150,
            text_color="gray" if is_view_only else None
        ).pack(side="left", padx=5)
        
        # Actions
        actions_frame = ctk.CTkFrame(row, fg_color="transparent", width=250)
        actions_frame.pack(side="left", padx=5)
        
        if can_interact:
            # Preview button (for all files with READ permission)
            ctk.CTkButton(
                actions_frame,
                text="👁️",
                width=40,
                height=30,
                command=lambda f=file: self.preview_file(f),
                fg_color=("#7b1fa2", "#9c27b0"),
                hover_color=("#6a1b9a", "#8e24aa")
            ).pack(side="left", padx=2)
            
            # Download button
            ctk.CTkButton(
                actions_frame,
                text="📥",
                width=40,
                height=30,
                command=lambda f=file: self.download_file(f),
                fg_color=("#1f538d", "#3a7ebf"),
                hover_color=("#174270", "#2d5f99")
            ).pack(side="left", padx=2)
            
            # Delete button - show for all users (backend handles owner vs shared user deletion)
            ctk.CTkButton(
                actions_frame,
                text="🗑️",
                width=40,
                height=30,
                command=lambda f=file: self.delete_file(f),
                fg_color=("#d32f2f", "#c62828"),
                hover_color=("#b71c1c", "#a11616")
            ).pack(side="left", padx=2)
            
            # Share button (only for owner)
            if file['is_owner']:
                ctk.CTkButton(
                    actions_frame,
                    text="🔗",
                    width=40,
                    height=30,
                    command=lambda f=file: self.share_file(f),
                    fg_color=("#2d7a3e", "#3d9a4e"),
                    hover_color=("#245c31", "#2d7a3e")
                ).pack(side="left", padx=2)
        else:
            # View-only indicator for Admin
            ctk.CTkLabel(
                actions_frame,
                text="🔒 View Only",
                font=("Segoe UI", 10),
                text_color="gray"
            ).pack(side="left", padx=5)
    
    def refresh_stats(self):
        """Refresh statistics"""
        files = self.file_manager.list_user_files(self.user_id)
        
        total_files = len(files)
        total_size = sum(f['size'] for f in files) / (1024 * 1024)  # Convert to MB
        
        self.total_files_label.configure(text=str(total_files))
        self.storage_used_label.configure(text=f"{total_size:.2f} MB")
    
    def refresh_all(self):
        """Refresh all data"""
        self.refresh_files()
        self.refresh_stats()
        messagebox.showinfo("Success", "Data refreshed!")
    
    def upload_file(self):
        """Upload a file"""
        file_path = filedialog.askopenfilename(title="Select file to upload")
        
        if not file_path:
            return
        
        filename = os.path.basename(file_path)
        
        # Show progress
        progress_window = ctk.CTkToplevel(self)
        progress_window.title("Uploading...")
        progress_window.geometry("300x100")
        progress_window.transient(self)
        
        ctk.CTkLabel(progress_window, text="Encrypting and uploading file...").pack(pady=20)
        progress_window.update()
        
        # Upload file
        success, message, file_id = self.file_manager.upload_file(self.user_id, file_path, filename)
        
        progress_window.destroy()
        
        if success:
            messagebox.showinfo("Success", f"File '{filename}' uploaded successfully!")
            self.refresh_all()
        else:
            messagebox.showerror("Error", f"Upload failed: {message}")
    
    def download_file(self, file):
        """Download a file"""
        output_path = filedialog.asksaveasfilename(
            defaultextension="",
            initialfile=file['original_filename'],
            title="Save file as"
        )
        
        if not output_path:
            return
        
        # Show progress
        progress_window = ctk.CTkToplevel(self)
        progress_window.title("Downloading...")
        progress_window.geometry("300x100")
        progress_window.transient(self)
        
        ctk.CTkLabel(progress_window, text="Decrypting and downloading file...").pack(pady=20)
        progress_window.update()
        
        # Download file
        success, message = self.file_manager.download_file(self.user_id, file['id'], output_path)
        
        progress_window.destroy()
        
        if success:
            messagebox.showinfo("Success", f"File downloaded to:\n{output_path}")
        else:
            messagebox.showerror("Error", f"Download failed: {message}")
    
    def preview_file(self, file):
        """Preview a file in a popup window"""
        # Get file preview content
        success, temp_path, file_ext, message = self.file_manager.preview_file_content(
            self.user_id, 
            file['id']
        )
        
        if not success:
            messagebox.showerror("Preview Error", f"Cannot preview file:\n{message}")
            return
        
        # Create preview window
        preview_window = ctk.CTkToplevel(self)
        preview_window.title(f"Preview: {file['original_filename']}")
        preview_window.geometry("900x700")
        preview_window.transient(self)
        
        # Store temp path for cleanup
        preview_window.temp_file_path = temp_path
        
        # Header with file info
        header_frame = ctk.CTkFrame(preview_window, fg_color=("#1f538d", "#1a4470"), height=60)
        header_frame.pack(fill="x", padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        ctk.CTkLabel(
            header_frame,
            text=f"📄 {file['original_filename']}",
            font=("Segoe UI", 16, "bold"),
            text_color="white"
        ).pack(side="left", padx=20, pady=15)
        
        ctk.CTkLabel(
            header_frame,
            text=f"Size: {file['size_mb']} MB",
            font=("Segoe UI", 12),
            text_color="white"
        ).pack(side="right", padx=20)
        
        # Content area
        content_frame = ctk.CTkFrame(preview_window, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Determine file type and display accordingly
        text_extensions = ['.txt', '.py', '.java', '.cpp', '.c', '.js', '.html', '.css', 
                          '.md', '.json', '.xml', '.log', '.csv', '.sql', '.sh']
        image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp']
        pdf_extensions = ['.pdf']
        pptx_extensions = ['.pptx']
        
        try:
            if file_ext in text_extensions:
                # Text file preview
                text_widget = ctk.CTkTextbox(
                    content_frame,
                    font=("Courier New", 11),
                    wrap="none"
                )
                text_widget.pack(fill="both", expand=True)
                
                # Read and display file content
                try:
                    with open(temp_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    text_widget.insert("1.0", content)
                except UnicodeDecodeError:
                    # Try with different encoding
                    try:
                        with open(temp_path, 'r', encoding='latin-1') as f:
                            content = f.read()
                        text_widget.insert("1.0", content)
                    except:
                        text_widget.insert("1.0", "Cannot decode file content. File may be binary.")
                
                text_widget.configure(state="disabled")
            
            elif file_ext in image_extensions:
                # Image preview
                try:
                    # Load and display image
                    image = Image.open(temp_path)
                    
                    # Resize if too large
                    max_width, max_height = 850, 600
                    image.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
                    
                    photo = ImageTk.PhotoImage(image)
                    
                    # Create label to display image
                    image_label = ctk.CTkLabel(content_frame, text="", image=photo)
                    image_label.image = photo  # Keep a reference
                    image_label.pack(pady=20)
                    
                    # Image info
                    info_text = f"Dimensions: {image.size[0]} x {image.size[1]} pixels"
                    ctk.CTkLabel(
                        content_frame,
                        text=info_text,
                        font=("Segoe UI", 11),
                        text_color="gray"
                    ).pack(pady=5)
                except Exception as e:
                    ctk.CTkLabel(
                        content_frame,
                        text=f"Error loading image: {str(e)}",
                        font=("Segoe UI", 12),
                        text_color="red"
                    ).pack(pady=20)
            
            elif file_ext in pdf_extensions:
                # PDF preview
                try:
                    import fitz  # PyMuPDF
                    
                    # Open PDF
                    pdf_doc = fitz.open(temp_path)
                    
                    # PDF info
                    info_frame = ctk.CTkFrame(content_frame, fg_color=("#f5f5f5", "#3a3a3a"))
                    info_frame.pack(fill="x", pady=(0, 10))
                    
                    info_text = f"📑 PDF Document - {pdf_doc.page_count} page(s)"
                    ctk.CTkLabel(
                        info_frame,
                        text=info_text,
                        font=("Segoe UI", 13, "bold")
                    ).pack(pady=10)
                    
                    # Scrollable frame for pages
                    pages_frame = ctk.CTkScrollableFrame(content_frame)
                    pages_frame.pack(fill="both", expand=True)
                    
                    # Render first 3 pages as preview
                    max_preview_pages = min(3, pdf_doc.page_count)
                    for page_num in range(max_preview_pages):
                        page = pdf_doc[page_num]
                        
                        # Render page to image
                        pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5))
                        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                        
                        # Resize if needed
                        max_width = 800
                        if img.width > max_width:
                            ratio = max_width / img.width
                            new_height = int(img.height * ratio)
                            img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
                        
                        photo = ImageTk.PhotoImage(img)
                        
                        # Page label
                        ctk.CTkLabel(
                            pages_frame,
                            text=f"Page {page_num + 1}",
                            font=("Segoe UI", 11, "bold")
                        ).pack(pady=(10, 5))
                        
                        # Page image
                        page_label = ctk.CTkLabel(pages_frame, text="", image=photo)
                        page_label.image = photo
                        page_label.pack(pady=5)
                    
                    if pdf_doc.page_count > max_preview_pages:
                        ctk.CTkLabel(
                            pages_frame,
                            text=f"... and {pdf_doc.page_count - max_preview_pages} more page(s)",
                            font=("Segoe UI", 11),
                            text_color="gray"
                        ).pack(pady=10)
                    
                    pdf_doc.close()
                
                except ImportError:
                    # PyMuPDF not installed, show basic info
                    ctk.CTkLabel(
                        content_frame,
                        text="📄 PDF File",
                        font=("Segoe UI", 16, "bold")
                    ).pack(pady=20)
                    
                    ctk.CTkLabel(
                        content_frame,
                        text="PDF preview requires PyMuPDF library.\nInstall with: pip install PyMuPDF",
                        font=("Segoe UI", 12),
                        text_color="gray"
                    ).pack(pady=10)
                    
                    ctk.CTkLabel(
                        content_frame,
                        text="Use the Download button to view the full PDF.",
                        font=("Segoe UI", 11),
                        text_color="gray"
                    ).pack(pady=5)
                except Exception as e:
                    ctk.CTkLabel(
                        content_frame,
                        text=f"Error previewing PDF: {str(e)}",
                        font=("Segoe UI", 12),
                        text_color="red"
                    ).pack(pady=20)
            
            elif file_ext in pptx_extensions:
                # PowerPoint preview
                try:
                    from pptx import Presentation
                    from io import BytesIO
                    
                    # Open PowerPoint presentation
                    prs = Presentation(temp_path)
                    
                    # PPTX info
                    info_frame = ctk.CTkFrame(content_frame, fg_color=("#f5f5f5", "#3a3a3a"))
                    info_frame.pack(fill="x", pady=(0, 10))
                    
                    slide_count = len(prs.slides)
                    info_text = f"📊 PowerPoint Presentation - {slide_count} slide(s)"
                    ctk.CTkLabel(
                        info_frame,
                        text=info_text,
                        font=("Segoe UI", 13, "bold")
                    ).pack(pady=10)
                    
                    # Scrollable frame for slides
                    slides_frame = ctk.CTkScrollableFrame(content_frame)
                    slides_frame.pack(fill="both", expand=True)
                    
                    # Preview first 3 slides
                    max_preview_slides = min(3, slide_count)
                    
                    for slide_num, slide in enumerate(prs.slides):
                        if slide_num >= max_preview_slides:
                            break
                        
                        # Slide number label
                        ctk.CTkLabel(
                            slides_frame,
                            text=f"Slide {slide_num + 1}",
                            font=("Segoe UI", 11, "bold")
                        ).pack(pady=(10, 5))
                        
                        # Create a simple representation of the slide
                        # Extract text content from the slide
                        slide_text = []
                        for shape in slide.shapes:
                            if hasattr(shape, "text") and shape.text:
                                slide_text.append(shape.text)
                        
                        # Display slide content in a text box
                        if slide_text:
                            slide_content_frame = ctk.CTkFrame(
                                slides_frame,
                                fg_color=("#ffffff", "#2b2b2b"),
                                corner_radius=10
                            )
                            slide_content_frame.pack(fill="x", padx=10, pady=5)
                            
                            content_text = "\n\n".join(slide_text)
                            ctk.CTkTextbox(
                                slide_content_frame,
                                height=150,
                                font=("Segoe UI", 11),
                                wrap="word"
                            ).pack(fill="both", expand=True, padx=10, pady=10)
                            
                            text_widget = slide_content_frame.winfo_children()[0]
                            text_widget.insert("1.0", content_text)
                            text_widget.configure(state="disabled")
                        else:
                            ctk.CTkLabel(
                                slides_frame,
                                text="(No text content)",
                                font=("Segoe UI", 10),
                                text_color="gray"
                            ).pack(pady=5)
                    
                    if slide_count > max_preview_slides:
                        ctk.CTkLabel(
                            slides_frame,
                            text=f"... and {slide_count - max_preview_slides} more slide(s)",
                            font=("Segoe UI", 11),
                            text_color="gray"
                        ).pack(pady=10)
                
                except ImportError:
                    # python-pptx not installed
                    ctk.CTkLabel(
                        content_frame,
                        text="📊 PowerPoint File",
                        font=("Segoe UI", 16, "bold")
                    ).pack(pady=20)
                    
                    ctk.CTkLabel(
                        content_frame,
                        text="PowerPoint preview requires python-pptx library.\nInstall with: pip install python-pptx",
                        font=("Segoe UI", 12),
                        text_color="gray"
                    ).pack(pady=10)
                    
                    ctk.CTkLabel(
                        content_frame,
                        text="Use the Download button to view the full presentation.",
                        font=("Segoe UI", 11),
                        text_color="gray"
                    ).pack(pady=5)
                except Exception as e:
                    ctk.CTkLabel(
                        content_frame,
                        text=f"Error previewing PowerPoint: {str(e)}",
                        font=("Segoe UI", 12),
                        text_color="red"
                    ).pack(pady=20)
            
            else:
                # Unsupported file type - show file info
                ctk.CTkLabel(
                    content_frame,
                    text="📎 File Preview Not Available",
                    font=("Segoe UI", 16, "bold")
                ).pack(pady=30)
                
                info_text = f"""
File Type: {file_ext if file_ext else 'Unknown'}
File Name: {file['original_filename']}
Size: {file['size_mb']} MB
Owner: {file['owner_username']}

This file type cannot be previewed.
Use the Download button to view the file.
                """
                
                ctk.CTkLabel(
                    content_frame,
                    text=info_text,
                    font=("Segoe UI", 12),
                    justify="left"
                ).pack(pady=10)
        
        except Exception as e:
            ctk.CTkLabel(
                content_frame,
                text=f"Error displaying preview:\n{str(e)}",
                font=("Segoe UI", 12),
                text_color="red"
            ).pack(pady=20)
        
        # Close button
        button_frame = ctk.CTkFrame(preview_window, fg_color="transparent")
        button_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        def close_preview():
            # Clean up temp file
            if hasattr(preview_window, 'temp_file_path'):
                try:
                    if os.path.exists(preview_window.temp_file_path):
                        os.remove(preview_window.temp_file_path)
                except:
                    pass
            preview_window.destroy()
        
        ctk.CTkButton(
            button_frame,
            text="Close",
            width=150,
            height=40,
            command=close_preview,
            font=("Segoe UI", 13, "bold")
        ).pack(side="right")
        
        # Handle window close event
        preview_window.protocol("WM_DELETE_WINDOW", close_preview)
    
    def delete_file(self, file):
        """Delete a file or remove access"""
        # Different confirmation based on ownership
        if file['is_owner']:
            title = "Confirm Delete"
            message = f"Are you sure you want to PERMANENTLY DELETE '{file['original_filename']}'?\n\nThis action cannot be undone!"
        else:
            title = "Confirm Remove Access"
            message = f"Remove your access to '{file['original_filename']}'?\n\nThe file will remain for the owner."
        
        confirm = messagebox.askyesno(title, message)
        
        if not confirm:
            return
        
        success, message = self.file_manager.delete_file(self.user_id, file['id'])
        
        if success:
            if file['is_owner']:
                messagebox.showinfo("Success", f"File '{file['original_filename']}' deleted successfully!")
            else:
                messagebox.showinfo("Success", f"Access to '{file['original_filename']}' removed!")
            self.refresh_all()
        else:
            messagebox.showerror("Error", f"Operation failed: {message}")
    
    def share_file(self, file):
        """Share a file with another user"""
        # Create share dialog
        dialog = ctk.CTkToplevel(self)
        dialog.title("Share File")
        dialog.geometry("400x250")  # Reduced height (no permission dropdown)
        dialog.transient(self)
        dialog.grab_set()
        
        ctk.CTkLabel(
            dialog,
            text=f"Share: {file['original_filename']}",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=20)
        
        # Get all users except current user
        all_users = self.db.get_all_users()
        usernames = [u['username'] for u in all_users if u['id'] != self.user_id]
        
        ctk.CTkLabel(dialog, text="Select User:", font=("Segoe UI", 11)).pack(pady=5)
        user_dropdown = ctk.CTkComboBox(
            dialog,
            values=usernames,
            width=300,
            height=35
        )
        user_dropdown.set(usernames[0] if usernames else "")
        user_dropdown.pack(pady=5)
        
        # Info label about permissions
        ctk.CTkLabel(
            dialog,
            text="File will be shared with full access (preview + download + delete)",
            font=("Segoe UI", 10),
            text_color="gray"
        ).pack(pady=10)
        
        def do_share():
            selected_username = user_dropdown.get()
            
            if not selected_username:
                messagebox.showerror("Error", "Please select a user")
                return
            
            # Get user ID
            target_user = self.db.get_user_by_username(selected_username)
            if not target_user:
                messagebox.showerror("Error", "User not found")
                return
            
            # Validate not sharing with self
            if target_user['id'] == self.user_id:
                messagebox.showerror("Error", "Cannot share file with yourself")
                return
            
            # Share file without permission parameter
            success, message = self.file_manager.share_file(
                self.user_id,
                file['id'],
                target_user['id']
            )
            
            if success:
                messagebox.showinfo("Success", f"✅ File shared with {selected_username}!\n{message}")
                dialog.destroy()
                self.refresh_files()  # Refresh to update file list
            else:
                messagebox.showerror("Sharing Error", f"Could not share file:\n{message}")
        
        # Share button with better styling at the bottom
        ctk.CTkButton(
            dialog,
            text="Share File",
            command=do_share,
            width=300,
            height=45,
            font=("Segoe UI", 13, "bold"),
            fg_color=("#2d7a3e", "#3d9a4e"),
            hover_color=("#245c31", "#2d7a3e"),
            corner_radius=10
        ).pack(pady=20)
    
    def show_admin_panel(self):
        """Show admin panel"""
        # Create admin dialog
        dialog = ctk.CTkToplevel(self)
        dialog.title("Admin Panel")
        dialog.geometry("600x500")
        dialog.transient(self)
        
        ctk.CTkLabel(
            dialog,
            text="⚙️ Admin Panel",
            font=("Segoe UI", 20, "bold")
        ).pack(pady=20)
        
        # Tabs
        tabview = ctk.CTkTabview(dialog, width=560, height=400)
        tabview.pack(padx=20, pady=10)
        
        tabview.add("Users")
        tabview.add("Audit Logs")
        tabview.add("Statistics")
        
        # Users tab
        users_tab = tabview.tab("Users")
        
        # Create User button at the top
        create_user_btn = ctk.CTkButton(
            users_tab,
            text="➕ Create New User",
            width=200,
            height=35,
            font=("Segoe UI", 12, "bold"),
            command=lambda: self.create_user_dialog(dialog),
            fg_color=("#2d7a3e", "#3d9a4e"),
            hover_color=("#245c31", "#2d7a3e")
        )
        create_user_btn.pack(pady=10)
        
        users_frame = ctk.CTkScrollableFrame(users_tab)
        users_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        users = self.db.get_all_users()
        for user in users:
            user_card = ctk.CTkFrame(users_frame, fg_color=("#f5f5f5", "#3a3a3a"))
            user_card.pack(fill="x", pady=5, padx=5)
            
            info = f"👤 {user['username']} ({user['role']}) - Created: {user['created_at'][:10]}"
            ctk.CTkLabel(user_card, text=info, font=("Segoe UI", 11)).pack(pady=10, padx=10)
        
        # Audit logs tab
        logs_frame = ctk.CTkScrollableFrame(tabview.tab("Audit Logs"))
        logs_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        logs = self.audit.get_logs(limit=50)
        for log in logs:
            log_card = ctk.CTkFrame(logs_frame, fg_color=("#f5f5f5", "#3a3a3a"))
            log_card.pack(fill="x", pady=3, padx=5)
            
            log_text = f"{log['timestamp'][:19]} | {log['event_type']} | User ID: {log.get('user_id', 'N/A')}"
            ctk.CTkLabel(log_card, text=log_text, font=("Segoe UI", 9)).pack(pady=5, padx=10, anchor="w")
        
        # Statistics tab
        stats_frame = tabview.tab("Statistics")
        
        stats = self.audit.get_statistics()
        stats_text = f"""
        Total Events: {stats['total_events']}
        Login Attempts: {stats['login_attempts']}
        Successful Logins: {stats['successful_logins']}
        Failed Logins: {stats['failed_logins']}
        Files Uploaded: {stats['files_uploaded']}
        Files Downloaded: {stats['files_downloaded']}
        Files Deleted: {stats['files_deleted']}
        Security Violations: {stats['security_violations']}
        """
        
        ctk.CTkLabel(
            stats_frame,
            text=stats_text,
            font=("Courier", 12),
            justify="left"
        ).pack(pady=20, padx=20)
    
    def create_user_dialog(self, parent_dialog):
        """Show dialog to create a new user with specific role"""
        # Create user creation dialog
        dialog = ctk.CTkToplevel(parent_dialog)
        dialog.title("Create New User")
        dialog.geometry("400x350")
        dialog.transient(parent_dialog)
        dialog.grab_set()
        
        ctk.CTkLabel(
            dialog,
            text="Create New User",
            font=("Segoe UI", 16, "bold")
        ).pack(pady=20)
        
        # Username
        ctk.CTkLabel(dialog, text="Username:", font=("Segoe UI", 11)).pack(pady=5)
        username_entry = ctk.CTkEntry(
            dialog,
            placeholder_text="Enter username",
            width=300,
            height=35
        )
        username_entry.pack(pady=5)
        
        # Password
        ctk.CTkLabel(dialog, text="Password:", font=("Segoe UI", 11)).pack(pady=5)
        password_entry = ctk.CTkEntry(
            dialog,
            placeholder_text="Enter password",
            width=300,
            height=35,
            show="●"
        )
        password_entry.pack(pady=5)
        
        # Role selection
        ctk.CTkLabel(dialog, text="Role:", font=("Segoe UI", 11)).pack(pady=5)
        role_dropdown = ctk.CTkComboBox(
            dialog,
            values=["user", "admin"],
            width=300,
            height=35
        )
        role_dropdown.set("user")
        role_dropdown.pack(pady=5)
        
        def do_create():
            username = username_entry.get().strip()
            password = password_entry.get()
            role = role_dropdown.get()
            
            if not username or not password:
                messagebox.showerror("Error", "Please enter both username and password")
                return
            
            # Use auth manager to create user with selected role
            success, message = self.parent.auth_manager.register_user(username, password, role)
            
            if success:
                messagebox.showinfo("Success", f"User '{username}' created successfully with role '{role}'!")
                dialog.destroy()
                # Refresh the admin panel to show new user
                parent_dialog.destroy()
                self.show_admin_panel()
            else:
                messagebox.showerror("Error", message)
        
        # Create button
        ctk.CTkButton(
            dialog,
            text="Create User",
            command=do_create,
            width=300,
            height=45,
            font=("Segoe UI", 13, "bold"),
            fg_color=("#2d7a3e", "#3d9a4e"),
            hover_color=("#245c31", "#2d7a3e"),
            corner_radius=10
        ).pack(pady=20)
    
    def filter_files(self, event=None):
        """Filter files based on search"""
        search_term = self.search_entry.get().lower()
        
        # Clear current files (except header)
        for widget in self.files_container.winfo_children()[1:]:
            widget.destroy()
        
        # Display filtered files
        filtered_files = [f for f in self.files if search_term in f['original_filename'].lower()]
        
        for file in filtered_files:
            self.create_file_row(file)
        
        if not filtered_files:
            ctk.CTkLabel(
                self.files_container,
                text=f"No files matching '{search_term}'",
                font=("Segoe UI", 14),
                text_color="gray"
            ).pack(pady=40)

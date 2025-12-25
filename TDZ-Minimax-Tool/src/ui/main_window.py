import customtkinter as ctk
from core.config import ColorScheme, Config, FontScheme, Spacing, BorderRadius
from ui.pages.tts_page import TTSPage
from ui.pages.clone_page import ClonePage
from ui.pages.multi_page import MultiPage
from ui.pages.settings_page import SettingsPage

class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title(Config.WINDOW_TITLE)
        self.geometry(f"{Config.WINDOW_WIDTH}x{Config.WINDOW_HEIGHT}")
        self.minsize(1200, 700)
        
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Configure window
        self.protocol("WM_DELETE_WINDOW", self._on_closing)
        
        # Configure grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Create sidebar
        self._create_sidebar()
        
        # Main content area
        self.main_container = ctk.CTkFrame(self, fg_color=ColorScheme.COLOR_BG_DARK)
        self.main_container.grid(row=0, column=1, sticky="nsew")
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(0, weight=1)
        
        # Create pages
        self.pages = {
            "tts": TTSPage(self.main_container),
            "clone": ClonePage(self.main_container),
            "multi": MultiPage(self.main_container),
            "settings": SettingsPage(self.main_container)
        }
        
        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")
        
        self.current_page = None
        self.show_page("tts")
    
    def _create_sidebar(self):
        """Create modern sidebar"""
        sidebar = ctk.CTkFrame(
            self, 
            fg_color=ColorScheme.COLOR_BG_LIGHT, 
            corner_radius=0, 
            width=Config.SIDEBAR_WIDTH
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_rowconfigure(5, weight=1)
        
        # Logo section
        logo_frame = ctk.CTkFrame(
            sidebar, 
            fg_color=ColorScheme.COLOR_PRIMARY, 
            corner_radius=0
        )
        logo_frame.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        
        ctk.CTkLabel(
            logo_frame, 
            text="🎙️",
            font=ctk.CTkFont(size=32)
        ).pack(pady=(15, 5))
        
        ctk.CTkLabel(
            logo_frame, 
            text="Voice Studio",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="white"
        ).pack(pady=(0, 2))
        
        ctk.CTkLabel(
            logo_frame, 
            text="AI Voice Generation",
            font=ctk.CTkFont(size=9),
            text_color="#CCCCCC"
        ).pack(pady=(0, 15))
        
        # Divider
        divider = ctk.CTkFrame(sidebar, fg_color=ColorScheme.BORDER_COLOR, height=1)
        divider.grid(row=1, column=0, sticky="ew", padx=Spacing.MD, pady=Spacing.MD)
        
        # Navigation menu
        nav_items = [
            ("🎵", "Text to Speech", "tts"),
            ("🎙️", "Voice Clone", "clone"),
            ("🎭", "Multi-Character", "multi"),
            ("⚙️", "Settings", "settings")
        ]
        
        self.nav_buttons = {}
        for i, (icon, label, page_id) in enumerate(nav_items, start=2):
            btn_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
            btn_frame.grid(row=i, column=0, sticky="ew", padx=Spacing.MD, pady=Spacing.SM)
            
            btn = ctk.CTkButton(
                btn_frame, 
                text=f"{icon}  {label}", 
                height=45,
                fg_color="transparent",
                hover_color=ColorScheme.COLOR_BG_HOVER,
                text_color=ColorScheme.TEXT_COLOR,
                font=ctk.CTkFont(size=12, weight="bold"),
                anchor="w",
                command=lambda p=page_id: self.show_page(p)
            )
            btn.pack(fill="both", expand=True)
            self.nav_buttons[page_id] = btn
        
        # Footer
        footer = ctk.CTkFrame(sidebar, fg_color="transparent")
        footer.grid(row=6, column=0, sticky="ew", padx=Spacing.MD, pady=Spacing.LG)
        
        ctk.CTkLabel(
            footer, 
            text="v2.0.0",
            font=ctk.CTkFont(size=9, weight="bold"),
            text_color=ColorScheme.TEXT_SECONDARY
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            footer, 
            text="© 2025 TDZ Studio",
            font=ctk.CTkFont(size=8),
            text_color=ColorScheme.TEXT_TERTIARY
        ).pack(anchor="w", pady=(3, 0))
    
    def show_page(self, page_id):
        """Show selected page"""
        # Hide all pages
        for page in self.pages.values():
            page.grid_remove()
        
        # Show selected page
        self.pages[page_id].grid()
        self.current_page = page_id
        
        # Update navigation buttons
        for btn_id, btn in self.nav_buttons.items():
            if btn_id == page_id:
                btn.configure(
                    fg_color=ColorScheme.COLOR_PRIMARY,
                    text_color="white"
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=ColorScheme.TEXT_COLOR
                )
    
    def _on_closing(self):
        """Handle window closing"""
        self.destroy()

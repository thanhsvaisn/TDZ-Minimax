import customtkinter as ctk
from core.config import ColorScheme, Config, Spacing, FontScheme # Thêm Config vào import

class Sidebar(ctk.CTkFrame):
    def __init__(self, parent, navigation_callback):
        # SỬA: Dùng Config.SIDEBAR_WIDTH thay vì ColorScheme
        super().__init__(parent, width=Config.SIDEBAR_WIDTH, corner_radius=0, fg_color=ColorScheme.COLOR_BG_LIGHT)
        
        self.navigation_callback = navigation_callback
        self.buttons = {}
        self.active_btn_id = None

        # Grid Layout
        self.grid_rowconfigure(6, weight=1) 
        self.grid_columnconfigure(0, weight=1)

        # 1. LOGO AREA
        self.logo_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.logo_frame.grid(row=0, column=0, padx=Spacing.LG, pady=(Spacing.XL, Spacing.LG), sticky="ew")
        
        ctk.CTkLabel(
            self.logo_frame, 
            text="🎙️ TDZ Studio", 
            font=ctk.CTkFont(family=FontScheme.FONT_PRIMARY, size=22, weight="bold"), 
            text_color=ColorScheme.COLOR_PRIMARY
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            self.logo_frame, 
            text="AI Voice Suite 2025", 
            font=ctk.CTkFont(size=11), 
            text_color=ColorScheme.TEXT_SECONDARY
        ).pack(anchor="w")

        # 2. MENU ITEMS
        self._create_menu_item("🔊 Text-to-Speech", "tts", 1, is_active=True)
        self._create_menu_item("🧬 Clone Voice", "clone", 2)
        self._create_menu_item("👥 Multi-Character", "multi", 3)
        self._create_menu_item("⚙️ Settings", "settings", 4)

        # 3. FOOTER
        self.footer_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.footer_frame.grid(row=7, column=0, padx=Spacing.LG, pady=Spacing.LG, sticky="ew")
        
        ctk.CTkButton(
            self.footer_frame, 
            text="🚪 Logout", 
            fg_color="transparent", 
            text_color=ColorScheme.TEXT_SECONDARY,
            hover_color=ColorScheme.COLOR_BG_HOVER,
            anchor="w",
            height=30,
            command=lambda: print("Logout clicked")
        ).pack(fill="x")

    def _create_menu_item(self, text, page_id, row, is_active=False):
        btn = ctk.CTkButton(
            self, 
            text=text, 
            height=45,
            fg_color=ColorScheme.COLOR_PRIMARY if is_active else "transparent",
            text_color="white" if is_active else ColorScheme.TEXT_COLOR,
            hover_color=ColorScheme.COLOR_PRIMARY_DARK if is_active else ColorScheme.COLOR_BG_HOVER,
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w",
            corner_radius=8,
            command=lambda: self._on_button_click(page_id)
        )
        btn.grid(row=row, column=0, padx=Spacing.MD, pady=4, sticky="ew")
        self.buttons[page_id] = btn
        
        if is_active:
            self.active_btn_id = page_id

    def _on_button_click(self, page_id):
        if self.active_btn_id and self.active_btn_id in self.buttons:
            self.buttons[self.active_btn_id].configure(
                fg_color="transparent",
                text_color=ColorScheme.TEXT_COLOR,
                hover_color=ColorScheme.COLOR_BG_HOVER
            )
        
        if page_id in self.buttons:
            self.buttons[page_id].configure(
                fg_color=ColorScheme.COLOR_PRIMARY,
                text_color="white",
                hover_color=ColorScheme.COLOR_PRIMARY_DARK
            )
            self.active_btn_id = page_id
            
        if self.navigation_callback:
            self.navigation_callback(page_id)
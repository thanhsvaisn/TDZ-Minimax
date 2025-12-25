import customtkinter as ctk
from core.config import ColorScheme, Config

class ModernCard(ctk.CTkFrame):
    """Modern card with optional title"""
    def __init__(self, parent, title="", icon="", **kwargs):
        super().__init__(
            parent, 
            fg_color=ColorScheme.COLOR_BG_LIGHT,
            corner_radius=Config.CORNER_RADIUS,
            **kwargs
        )
        
        if title or icon:
            header = ctk.CTkFrame(self, fg_color="transparent")
            header.pack(fill="x", padx=15, pady=(15, 10))
            
            ctk.CTkLabel(
                header, 
                text=f"{icon} {title}" if icon else title,
                font=ctk.CTkFont(size=Config.FONT_SIZE_HEADING, weight="bold"),
                text_color=ColorScheme.TEXT_COLOR
            ).pack(anchor="w")
            
            ctk.CTkFrame(
                header, 
                fg_color=ColorScheme.BORDER_COLOR, 
                height=2
            ).pack(fill="x", pady=(8, 0))

class GradientButton(ctk.CTkButton):
    """Styled button with multiple types"""
    def __init__(self, parent, text, button_type="primary", icon="", **kwargs):
        colors = {
            "primary": (ColorScheme.COLOR_PRIMARY, ColorScheme.COLOR_PRIMARY_DARK, "white"),
            "success": (ColorScheme.COLOR_SUCCESS, ColorScheme.COLOR_ACCENT_3, "white"),
            "danger": (ColorScheme.COLOR_ERROR, "#DC2626", "white"),
            "secondary": (ColorScheme.COLOR_BG_LIGHTER, ColorScheme.COLOR_BG_HOVER, ColorScheme.TEXT_COLOR)
        }
        
        fg, hover, txt = colors.get(button_type, colors["primary"])
        
        super().__init__(
            parent,
            text=f"{icon} {text}" if icon else text,
            fg_color=fg,
            hover_color=hover,
            text_color=txt,
            font=ctk.CTkFont(size=Config.FONT_SIZE_NORMAL, weight="bold"),
            corner_radius=10,
            height=Config.BUTTON_HEIGHT,
            **kwargs
        )

class StyledInput(ctk.CTkEntry):
    """Styled input field"""
    def __init__(self, parent, placeholder="", **kwargs):
        super().__init__(
            parent,
            placeholder_text=placeholder,
            fg_color=ColorScheme.COLOR_BG_DARK,
            border_color=ColorScheme.BORDER_COLOR,
            border_width=2,
            text_color=ColorScheme.TEXT_COLOR,
            placeholder_text_color=ColorScheme.TEXT_TERTIARY,
            corner_radius=8,
            height=Config.INPUT_HEIGHT,
            **kwargs
        )

class SectionHeader(ctk.CTkFrame):
    """Section header with divider"""
    def __init__(self, parent, title, icon=""):
        super().__init__(parent, fg_color="transparent")
        
        ctk.CTkLabel(
            self, 
            text=f"{icon} {title}" if icon else title,
            font=ctk.CTkFont(size=Config.FONT_SIZE_HEADING, weight="bold"),
            text_color=ColorScheme.COLOR_PRIMARY
        ).pack(anchor="w")
        
        ctk.CTkFrame(
            self, 
            fg_color=ColorScheme.BORDER_COLOR, 
            height=2
        ).pack(fill="x", pady=(6, 0))

class Toast:
    """Enhanced toast notification"""
    def __init__(self, parent, message, toast_type="info", duration=3500):
        self.window = ctk.CTkToplevel(parent)
        self.window.geometry("450x85+100+50")
        self.window.attributes("-topmost", True)
        self.window.overrideredirect(True)
        
        icons = {"success": "✅", "error": "❌", "warning": "⚠️", "info": "ℹ️"}
        colors = {
            "success": ColorScheme.COLOR_SUCCESS,
            "error": ColorScheme.COLOR_ERROR,
            "warning": ColorScheme.COLOR_WARNING,
            "info": ColorScheme.COLOR_INFO
        }
        
        # Shadow effect
        shadow = ctk.CTkFrame(self.window, fg_color="#000000", corner_radius=12)
        shadow.place(x=4, y=4, relwidth=1, relheight=1)
        
        # Main frame
        frame = ctk.CTkFrame(
            self.window, 
            fg_color=colors.get(toast_type, colors["info"]),
            corner_radius=10
        )
        frame.place(x=0, y=0, relwidth=1, relheight=1)
        
        content = ctk.CTkFrame(frame, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=18)
        
        ctk.CTkLabel(
            content, 
            text=icons.get(toast_type, "ℹ️"),
            font=ctk.CTkFont(size=22)
        ).pack(side="left", padx=(0, 12))
        
        ctk.CTkLabel(
            content, 
            text=message,
            text_color="white",
            font=ctk.CTkFont(size=13, weight="bold"),
            wraplength=350,
            justify="left"
        ).pack(side="left", fill="x", expand=True)
        
        self.window.after(duration, self.destroy)
    
    def destroy(self):
        if self.window:
            self.window.destroy()
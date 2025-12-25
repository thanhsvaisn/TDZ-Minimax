import customtkinter as ctk
from tkinter import filedialog
from core.config import ColorScheme, Config, FontScheme, Spacing, BorderRadius
from core.theme import ThemeManager
from core.settings_manager import SettingsManager

class SettingsPage(ctk.CTkFrame):
    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, fg_color="transparent", *args, **kwargs)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Settings manager
        self.settings_manager = SettingsManager()

        # Main scrollable frame
        main_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        main_frame.grid(row=0, column=0, sticky="nsew")
        main_frame.grid_columnconfigure(0, weight=1)

        # Common styles
        option_menu_style = ThemeManager.get_input_style().copy()
        option_menu_style.pop("border_color", None)  # CTkOptionMenu does not support border args
        option_menu_style.pop("border_width", None)

        # Title
        ctk.CTkLabel(
            main_frame,
            text="⚙️ Cài Đặt",
            font=ctk.CTkFont(size=FontScheme.SIZE_3XL, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        ).pack(anchor="w", padx=Spacing.LG, pady=(Spacing.LG, Spacing.XL))

        # API Configuration
        self._create_section(main_frame, "🔐 Cấu Hình API")
        
        # API Key
        ctk.CTkLabel(
            main_frame,
            text="API Key:",
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        ).pack(anchor="w", padx=Spacing.LG, pady=(Spacing.MD, Spacing.SM))
        
        self.api_key_entry = ctk.CTkEntry(
            main_frame,
            placeholder_text="Nhập API Key...",
            show="•",
            **ThemeManager.get_input_style()
        )
        self.api_key_entry.insert(0, self.settings_manager.get("api_key", ""))
        self.api_key_entry.pack(fill="x", padx=Spacing.LG, pady=(0, Spacing.MD))
        
        # Group ID
        ctk.CTkLabel(
            main_frame,
            text="Group ID:",
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        ).pack(anchor="w", padx=Spacing.LG, pady=(0, Spacing.SM))
        
        self.group_id_entry = ctk.CTkEntry(
            main_frame,
            placeholder_text="Nhập Group ID (tùy chọn)...",
            **ThemeManager.get_input_style()
        )
        self.group_id_entry.insert(0, self.settings_manager.get("group_id", ""))
        self.group_id_entry.pack(fill="x", padx=Spacing.LG, pady=(0, Spacing.LG))
        
        # Provider
        ctk.CTkLabel(
            main_frame,
            text="Nhà cung cấp API:",
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        ).pack(anchor="w", padx=Spacing.LG, pady=(Spacing.MD, Spacing.SM))
        
        self.provider_var = ctk.StringVar(value=self.settings_manager.get("api_provider", "minimax"))
        
        provider_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        provider_frame.pack(anchor="w", padx=Spacing.LG, pady=(0, Spacing.LG))
        
        ctk.CTkRadioButton(
            provider_frame,
            text="Minimax AI",
            variable=self.provider_var,
            value="minimax",
            text_color=ColorScheme.TEXT_COLOR,
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            command=self._on_provider_changed
        ).pack(side="left", padx=(0, Spacing.LG))
        
        ctk.CTkRadioButton(
            provider_frame,
            text="OpenAI",
            variable=self.provider_var,
            value="openai",
            text_color=ColorScheme.TEXT_COLOR,
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            command=self._on_provider_changed
        ).pack(side="left")

        # Output Settings
        self._create_section(main_frame, "📁 Cài Đặt Đầu Ra")
        
        ctk.CTkLabel(
            main_frame,
            text="Thư mục lưu file:",
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        ).pack(anchor="w", padx=Spacing.LG, pady=(Spacing.MD, Spacing.SM))
        
        output_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        output_frame.pack(fill="x", padx=Spacing.LG, pady=(0, Spacing.LG))
        output_frame.grid_columnconfigure(0, weight=1)
        
        self.output_entry = ctk.CTkEntry(
            output_frame,
            placeholder_text=Config.OUTPUT_FOLDER,
            **ThemeManager.get_input_style()
        )
        self.output_entry.insert(0, self.settings_manager.get("output_folder", Config.OUTPUT_FOLDER))
        self.output_entry.grid(row=0, column=0, sticky="ew", padx=(0, Spacing.MD))
        
        browse_btn = ctk.CTkButton(
            output_frame,
            text="Duyệt",
            width=80,
            height=36,
            **ThemeManager.get_button_style("secondary"),
            command=self._browse_output_folder
        )
        browse_btn.grid(row=0, column=1)

        # Audio Settings
        self._create_section(main_frame, "🎵 Cài Đặt Âm Thanh")
        
        ctk.CTkLabel(
            main_frame,
            text="Tần số mẫu:",
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        ).pack(anchor="w", padx=Spacing.LG, pady=(Spacing.MD, Spacing.SM))
        
        self.sample_rate_var = ctk.StringVar(value=str(self.settings_manager.get("sample_rate", 32000)))
        self.sample_rate_menu = ctk.CTkOptionMenu(
            main_frame,
            values=["16000", "22050", "32000", "44100", "48000"],
            variable=self.sample_rate_var,
            **option_menu_style
        )
        self.sample_rate_menu.pack(fill="x", padx=Spacing.LG, pady=(0, Spacing.MD))
        
        ctk.CTkLabel(
            main_frame,
            text="Định dạng mặc định:",
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        ).pack(anchor="w", padx=Spacing.LG, pady=(0, Spacing.SM))
        
        self.format_var = ctk.StringVar(value=self.settings_manager.get("audio_format", "mp3"))
        self.format_menu = ctk.CTkOptionMenu(
            main_frame,
            values=["mp3", "wav", "m4a"],
            variable=self.format_var,
            **option_menu_style
        )
        self.format_menu.pack(fill="x", padx=Spacing.LG, pady=(0, Spacing.LG))

        # Appearance
        self._create_section(main_frame, "🎨 Giao Diện")
        
        ctk.CTkLabel(
            main_frame,
            text="Chủ đề:",
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        ).pack(anchor="w", padx=Spacing.LG, pady=(Spacing.MD, Spacing.SM))
        
        self.theme_var = ctk.StringVar(value=self.settings_manager.get("theme", "dark"))
        
        theme_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        theme_frame.pack(anchor="w", padx=Spacing.LG, pady=(0, Spacing.LG))
        
        ctk.CTkRadioButton(
            theme_frame,
            text="Tối",
            variable=self.theme_var,
            value="dark",
            text_color=ColorScheme.TEXT_COLOR,
            font=ctk.CTkFont(size=FontScheme.SIZE_SM)
        ).pack(side="left", padx=(0, Spacing.LG))
        
        ctk.CTkRadioButton(
            theme_frame,
            text="Sáng",
            variable=self.theme_var,
            value="light",
            text_color=ColorScheme.TEXT_COLOR,
            font=ctk.CTkFont(size=FontScheme.SIZE_SM)
        ).pack(side="left")

        # Advanced
        self._create_section(main_frame, "🔧 Nâng Cao")
        
        ctk.CTkLabel(
            main_frame,
            text="Số lần thử lại tối đa:",
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        ).pack(anchor="w", padx=Spacing.LG, pady=(Spacing.MD, Spacing.SM))
        
        self.retry_var = ctk.StringVar(value=str(self.settings_manager.get("max_retries", 3)))
        self.retry_menu = ctk.CTkOptionMenu(
            main_frame,
            values=["1", "2", "3", "5"],
            variable=self.retry_var,
            **option_menu_style
        )
        self.retry_menu.pack(fill="x", padx=Spacing.LG, pady=(0, Spacing.MD))
        
        ctk.CTkLabel(
            main_frame,
            text="Thời gian chờ (giây):",
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        ).pack(anchor="w", padx=Spacing.LG, pady=(0, Spacing.SM))
        
        self.timeout_entry = ctk.CTkEntry(
            main_frame,
            placeholder_text="30",
            **ThemeManager.get_input_style()
        )
        self.timeout_entry.insert(0, str(self.settings_manager.get("timeout", 30)))
        self.timeout_entry.pack(fill="x", padx=Spacing.LG, pady=(0, Spacing.MD))
        
        self.logging_var = ctk.BooleanVar(value=self.settings_manager.get("debug_logging", True))
        ctk.CTkCheckBox(
            main_frame,
            text="Bật ghi nhật ký debug",
            variable=self.logging_var,
            text_color=ColorScheme.TEXT_COLOR,
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            command=self._on_logging_changed
        ).pack(anchor="w", padx=Spacing.LG, pady=(0, Spacing.LG))

        # Buttons
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack(fill="x", padx=Spacing.LG, pady=(Spacing.LG, Spacing.XXL))
        button_frame.grid_columnconfigure(1, weight=1)
        
        save_btn = ctk.CTkButton(
            button_frame,
            text="💾 Lưu Cài Đặt",
            height=45,
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            **ThemeManager.get_button_style("success"),
            command=self._save_settings
        )
        save_btn.grid(row=0, column=0, sticky="ew", padx=(0, Spacing.MD))
        
        reset_btn = ctk.CTkButton(
            button_frame,
            text="🔄 Đặt Lại Mặc Định",
            height=45,
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            **ThemeManager.get_button_style("warning"),
            command=self._reset_settings
        )
        reset_btn.grid(row=0, column=2, sticky="ew", padx=(Spacing.MD, 0))

    def _create_section(self, parent, title):
        """Tạo section divider"""
        divider = ctk.CTkFrame(
            parent,
            fg_color=ColorScheme.COLOR_PRIMARY,
            height=2
        )
        divider.pack(fill="x", padx=Spacing.LG, pady=(Spacing.LG, Spacing.MD))
        
        ctk.CTkLabel(
            parent,
            text=title,
            font=ctk.CTkFont(size=FontScheme.SIZE_LG, weight="bold"),
            text_color=ColorScheme.COLOR_PRIMARY
        ).pack(anchor="w", padx=Spacing.LG, pady=(0, Spacing.SM))

    def _browse_output_folder(self):
        """Chọn thư mục đầu ra"""
        folder = filedialog.askdirectory(title="Chọn thư m��c lưu file")
        if folder:
            self.output_entry.delete(0, "end")
            self.output_entry.insert(0, folder)

    def _on_provider_changed(self):
        """Khi thay đổi nhà cung cấp API"""
        print(f"API Provider changed to: {self.provider_var.get()}")

    def _on_logging_changed(self):
        """Khi thay đổi debug logging"""
        print(f"Debug logging: {self.logging_var.get()}")

    def _save_settings(self):
        """Lưu cài đặt"""
        try:
            self.settings_manager.update({
                "api_key": self.api_key_entry.get().strip(),
                "group_id": self.group_id_entry.get().strip(),
                "api_provider": self.provider_var.get(),
                "output_folder": self.output_entry.get(),
                "sample_rate": int(self.sample_rate_var.get()),
                "audio_format": self.format_var.get(),
                "theme": self.theme_var.get(),
                "max_retries": int(self.retry_var.get()),
                "timeout": int(self.timeout_entry.get()),
                "debug_logging": self.logging_var.get()
            })
            self.settings_manager.save()
            
            # Show success message
            print("✅ Cài đặt đã được lưu")
        except Exception as e:
            print(f"❌ Lỗi lưu cài đặt: {e}")

    def _reset_settings(self):
        """Đặt lại mặc định"""
        self.settings_manager.reset()
        
        # Update UI
        self.provider_var.set("minimax")
        self.output_entry.delete(0, "end")
        self.output_entry.insert(0, Config.OUTPUT_FOLDER)
        self.sample_rate_var.set("32000")
        self.format_var.set("mp3")
        self.theme_var.set("dark")
        self.retry_var.set("3")
        self.timeout_entry.delete(0, "end")
        self.timeout_entry.insert(0, "30")
        self.logging_var.set(True)
        
        print("✅ Đã đặt lại cài đặt mặc định")

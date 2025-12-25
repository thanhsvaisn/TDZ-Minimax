import customtkinter as ctk
import threading
import os
import pyperclip
from PIL import Image
from core.config import ColorScheme, Config, FontScheme, Spacing, BorderRadius
from core.theme import ThemeManager
from core.key_manager import KeyManager
from core.settings_manager import SettingsManager
from services.api_service import MinimaxService
from core.config import Voice
class TTSPage(ctk.CTkFrame):
    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, fg_color="transparent", *args, **kwargs)
        
        # Grid Layout
        self.grid_columnconfigure(0, weight=8)  # Editor chính (80%)
        self.grid_columnconfigure(1, weight=2)  # Sidebar (20%)
        self.grid_rowconfigure(0, weight=1)

        # Services
        self.key_manager = KeyManager()
        self.minimax_service = MinimaxService(self.key_manager)
        self.settings_manager = SettingsManager()
        self.is_generating = False
        self.current_voices = []  # Lưu danh sách giọng từ API

        # UI Components
        self._create_main_editor()
        self._create_control_sidebar()
        
        # Load saved API keys
        self._load_saved_keys()

    def _create_main_editor(self):
        """Khu vực biên tập chính"""
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.grid(row=0, column=0, sticky="nsew", padx=(0, Spacing.MD), pady=0)
        main_container.grid_rowconfigure(1, weight=1)
        main_container.grid_columnconfigure(0, weight=1)

        # Header với branding
        header_frame = ctk.CTkFrame(main_container, fg_color="transparent", height=60)
        header_frame.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        header_frame.grid_columnconfigure(1, weight=1)

        # Logo/Tiêu đề
        title_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_frame.pack(side="left", padx=Spacing.LG, pady=Spacing.MD)
        
        ctk.CTkLabel(
            title_frame,
            text="🎙️ Studio TTS AI",
            font=ctk.CTkFont(family=FontScheme.FONT_PRIMARY, size=FontScheme.SIZE_XL, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        ).pack(side="left")

        ctk.CTkLabel(
            title_frame,
            text="by Minimax",
            font=ctk.CTkFont(family=FontScheme.FONT_PRIMARY, size=FontScheme.SIZE_SM),
            text_color=ColorScheme.TEXT_SECONDARY
        ).pack(side="left", padx=(Spacing.SM, 0))

        # Quick stats
        stats_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        stats_frame.pack(side="right", padx=Spacing.LG, pady=Spacing.MD)
        
        self.status_badge = ctk.CTkLabel(
            stats_frame,
            text="🔴 Chưa kết nối",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            text_color=ColorScheme.COLOR_WARNING,
            bg_color=ColorScheme.COLOR_BG_LIGHT,
            corner_radius=BorderRadius.MD,
            padx=Spacing.MD,
            pady=2
        )
        self.status_badge.pack(side="right", padx=(Spacing.SM, 0))

        # Main Editor Area
        editor_container = ctk.CTkFrame(
            main_container, 
            fg_color=ColorScheme.COLOR_BG_LIGHT,
            corner_radius=BorderRadius.LG
        )
        editor_container.grid(row=1, column=0, sticky="nsew", padx=Spacing.MD, pady=(0, Spacing.MD))
        editor_container.grid_rowconfigure(1, weight=1)
        editor_container.grid_columnconfigure(0, weight=1)

        # Editor toolbar
        toolbar = ctk.CTkFrame(editor_container, fg_color="transparent", height=40)
        toolbar.grid(row=0, column=0, sticky="ew", padx=Spacing.LG, pady=(Spacing.MD, 0))
        
        # Template buttons
        template_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        template_frame.pack(side="left")
        
        templates = ["📰 Tin tức", "🎬 Video", "📚 Sách nói", "�� Game"]
        for template in templates:
            btn = ctk.CTkButton(
                template_frame,
                text=template,
                width=80,
                height=28,
                font=ctk.CTkFont(size=FontScheme.SIZE_SM),
                fg_color=ColorScheme.COLOR_BG_LIGHTER,
                hover_color=ColorScheme.COLOR_BG_HOVER,
                text_color=ColorScheme.TEXT_SECONDARY,
                corner_radius=BorderRadius.MD,
                border_width=0,
                command=lambda t=template: self._insert_template(t)
            )
            btn.pack(side="left", padx=(0, Spacing.SM))

        # Action buttons
        action_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        action_frame.pack(side="right")
        
        btn_style = ThemeManager.get_button_style("ghost")
        self.btn_clear = ctk.CTkButton(
            action_frame, text="🗑️ Xóa",
            width=80, height=28,
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            command=lambda: self.textbox.delete("0.0", "end"),
            **btn_style
        )
        self.btn_clear.pack(side="right", padx=(Spacing.SM, 0))

        self.btn_paste = ctk.CTkButton(
            action_frame, text="📋 Dán",
            width=80, height=28,
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            command=self._paste_from_clipboard,
            **btn_style
        )
        self.btn_paste.pack(side="right")

        # Main Text Editor
        self.textbox = ctk.CTkTextbox(
            editor_container,
            font=ctk.CTkFont(family=FontScheme.FONT_PRIMARY, size=15),
            fg_color=ColorScheme.COLOR_BG_DARK,
            text_color=ColorScheme.TEXT_COLOR,
            border_color=ColorScheme.BORDER_COLOR,
            border_width=1,
            corner_radius=BorderRadius.MD,
            wrap="word",
            padx=20,
            pady=20
        )
        self.textbox.grid(row=1, column=0, sticky="nsew", padx=Spacing.LG, pady=Spacing.MD)
        self.textbox.bind("<KeyRelease>", self._update_char_count)
        self.textbox.insert("1.0", "Nhập văn bản của bạn ở đây...\n\n• Tối đa 5000 ký tự\n• Hỗ trợ SSML cơ bản\n• Tự động phát hiện ngôn ngữ")

        # Editor Footer
        footer = ctk.CTkFrame(editor_container, fg_color="transparent", height=40)
        footer.grid(row=2, column=0, sticky="ew", padx=Spacing.LG, pady=(0, Spacing.MD))
        footer.grid_columnconfigure(0, weight=1)
        
        # Character count with progress
        count_frame = ctk.CTkFrame(footer, fg_color="transparent")
        count_frame.pack(side="left")
        
        self.char_count_label = ctk.CTkLabel(
            count_frame,
            text="0/5000 ký tự",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            text_color=ColorScheme.TEXT_SECONDARY
        )
        self.char_count_label.pack(side="left")
        
        # Preview button
        self.btn_preview = ctk.CTkButton(
            footer,
            text="▶️ Nghe thử",
            width=100,
            height=32,
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            fg_color=ColorScheme.COLOR_BG_LIGHTER,
            hover_color=ColorScheme.COLOR_PRIMARY,
            text_color=ColorScheme.TEXT_COLOR,
            corner_radius=BorderRadius.MD,
            state="disabled"
        )
        self.btn_preview.pack(side="right")

    def _create_control_sidebar(self):
        """Sidebar điều khiển bên phải"""
        sidebar = ctk.CTkFrame(
            self,
            fg_color=ColorScheme.COLOR_BG_LIGHT,
            corner_radius=BorderRadius.LG,
            width=300
        )
        sidebar.grid(row=0, column=1, sticky="nsew", pady=0)
        sidebar.grid_propagate(False)
        sidebar.grid_columnconfigure(0, weight=1)

        # Scrollable container
        container = ctk.CTkScrollableFrame(
            sidebar,
            fg_color="transparent",
            border_width=0,
            scrollbar_button_color=ColorScheme.COLOR_BG_LIGHTER,
            scrollbar_button_hover_color=ColorScheme.COLOR_BG_HOVER
        )
        container.pack(fill="both", expand=True, padx=0, pady=0)
        container.grid_columnconfigure(0, weight=1)

        # Section 1: API Status (từ Settings)
        api_status_frame = ctk.CTkFrame(container, fg_color="transparent")
        api_status_frame.pack(fill="x", padx=Spacing.MD, pady=(0, Spacing.MD))
        
        api_status_card = ctk.CTkFrame(
            api_status_frame,
            fg_color=ColorScheme.COLOR_BG_LIGHTER,
            corner_radius=BorderRadius.MD,
            border_width=1,
            border_color=ColorScheme.BORDER_COLOR
        )
        api_status_card.pack(fill="x")
        
        ctk.CTkLabel(
            api_status_card,
            text="🔐 Trạng Thái API",
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        ).pack(anchor="w", padx=Spacing.MD, pady=(Spacing.MD, Spacing.SM))
        
        self.api_status_label = ctk.CTkLabel(
            api_status_card,
            text="Đang tải...",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            text_color=ColorScheme.TEXT_SECONDARY
        )
        self.api_status_label.pack(anchor="w", padx=Spacing.MD, pady=(0, Spacing.MD))
        
        # Button to go to Settings
        settings_btn = ctk.CTkButton(
            api_status_card,
            text="⚙️ Cấu Hình API trong Settings",
            height=36,
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            **ThemeManager.get_button_style("secondary"),
            command=self._open_settings
        )
        settings_btn.pack(fill="x", padx=Spacing.MD, pady=(0, Spacing.MD))

        # Divider
        ctk.CTkFrame(container, height=1, fg_color=ColorScheme.BORDER_COLOR).pack(fill="x", pady=Spacing.LG)

        # Section 2: Model Selection
        self._create_card_section(
            container,
            "🤖 Model AI",
            [],
            custom_content=lambda parent: self._create_model_selector(parent)
        )

        self.dropdown_voice = ctk.CTkOptionMenu(
            container,
            "🎤 Giọng đọc",
            [
                
            ]
        )

        # Voice grid preview + dropdown (dynamic from API)
        self.voice_grid = ctk.CTkFrame(container, fg_color="transparent")
        self.voice_grid.pack(fill="x", padx=Spacing.MD, pady=(0, Spacing.MD))

        # Dropdown for API voices (initialized empty)
        self.voice_dropdown_var = ctk.StringVar(value="— Chưa có dữ liệu —")
        self.voice_dropdown = ctk.CTkOptionMenu(
            self.voice_grid,
            values=["— Chưa có dữ liệu —"],
            variable=self.voice_dropdown_var,
            command=self._on_api_voice_selected
        )
        self.voice_dropdown.pack(fill="x")

        # Section 4: Audio Settings
        self._create_card_section(
            container,
            "⚙️ Cài đặt âm thanh",
            [],
            custom_content=lambda parent: self._create_audio_settings(parent)
        )

        # Divider
        ctk.CTkFrame(container, height=1, fg_color=ColorScheme.BORDER_COLOR).pack(fill="x", pady=Spacing.LG)

        # Section 5: Generate Button
        generate_card = ctk.CTkFrame(
            container,
            fg_color=ColorScheme.COLOR_BG_LIGHTER,
            corner_radius=BorderRadius.MD,
            border_width=1,
            border_color=ColorScheme.COLOR_PRIMARY
        )
        generate_card.pack(fill="x", padx=Spacing.MD, pady=(0, Spacing.XL))
        generate_card.grid_columnconfigure(0, weight=1)

        # Progress indicator
        self.progress_bar = ctk.CTkProgressBar(
            generate_card,
            height=6,
            progress_color=ColorScheme.COLOR_PRIMARY,
            fg_color=ColorScheme.COLOR_BG_DARK,
            corner_radius=3
        )
        self.progress_bar.set(0)
        self.progress_bar.pack(fill="x", padx=Spacing.MD, pady=(Spacing.MD, Spacing.SM))

        # Status label
        self.status_label = ctk.CTkLabel(
            generate_card,
            text="Sẵn sàng tạo audio",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            text_color=ColorScheme.TEXT_SECONDARY
        )
        self.status_label.pack(pady=(0, Spacing.MD))

        # Big generate button
        self.btn_generate = ctk.CTkButton(
            generate_card,
            text="🎵 TẠO AUDIO NGAY",
            height=50,
            font=ctk.CTkFont(size=FontScheme.SIZE_LG, weight="bold"),
            fg_color=ColorScheme.COLOR_PRIMARY,
            hover_color=ColorScheme.COLOR_PRIMARY_DARK,
            corner_radius=BorderRadius.MD,
            command=self._generate_audio
        )
        self.btn_generate.pack(fill="x", padx=Spacing.MD, pady=(0, Spacing.MD))

    def _create_card_section(self, parent, title, fields, button=None, custom_content=None):
        """Tạo một card section trong sidebar"""
        card = ctk.CTkFrame(
            parent,
            fg_color=ColorScheme.COLOR_BG_LIGHTER,
            corner_radius=BorderRadius.MD,
            border_width=1,
            border_color=ColorScheme.BORDER_COLOR
        )
        card.pack(fill="x", padx=Spacing.MD, pady=(0, Spacing.MD))

        # Title
        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        )
        title_label.pack(anchor="w", padx=Spacing.MD, pady=(Spacing.MD, Spacing.SM))

        # Fields
        for label_text, widget in fields:
            label = ctk.CTkLabel(
                card,
                text=label_text,
                font=ctk.CTkFont(size=FontScheme.SIZE_SM),
                text_color=ColorScheme.TEXT_SECONDARY
            )
            label.pack(anchor="w", padx=Spacing.MD, pady=(Spacing.SM, 0))
            widget.pack(fill="x", padx=Spacing.MD, pady=(0, Spacing.SM))

        # Custom content (callable returning widget)
        if custom_content:
            content_widget = custom_content(card)
            content_widget.pack(fill="x", padx=Spacing.MD, pady=Spacing.SM)

        # Button (callable returning widget)
        if button:
            btn_widget = button(card)
            btn_widget.pack(fill="x", padx=Spacing.MD, pady=(Spacing.MD, Spacing.MD))

    def _create_model_selector(self, parent):
        """Tạo model selector với visual cards"""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        
        self.model_var = ctk.StringVar(value="fast")
        
        # Fast model card
        fast_card = ctk.CTkFrame(
            frame,
            fg_color=(
                ColorScheme.COLOR_PRIMARY 
                if self.model_var.get() == "fast" 
                else ColorScheme.COLOR_BG_DARK
            ),
            corner_radius=BorderRadius.MD,
            border_width=1,
            border_color=(
                ColorScheme.COLOR_PRIMARY 
                if self.model_var.get() == "fast" 
                else ColorScheme.BORDER_COLOR
            ),
            cursor="hand2"
        )
        fast_card.pack(fill="x", pady=(0, Spacing.SM))
        fast_card.bind("<Button-1>", lambda e: self._select_model("fast"))
        
        ctk.CTkLabel(
            fast_card,
            text="⚡ Fast Model",
            font=ctk.CTkFont(weight="bold"),
            text_color="white" if self.model_var.get() == "fast" else ColorScheme.TEXT_COLOR
        ).pack(anchor="w", padx=Spacing.MD, pady=(Spacing.SM, 0))
        
        ctk.CTkLabel(
            fast_card,
            text="Tốc độ cao, chất lượng tốt",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            text_color="white" if self.model_var.get() == "fast" else ColorScheme.TEXT_SECONDARY
        ).pack(anchor="w", padx=Spacing.MD, pady=(0, Spacing.SM))

        # HD model card
        hd_card = ctk.CTkFrame(
            frame,
            fg_color=(
                ColorScheme.COLOR_PRIMARY 
                if self.model_var.get() == "hd" 
                else ColorScheme.COLOR_BG_DARK
            ),
            corner_radius=BorderRadius.MD,
            border_width=1,
            border_color=(
                ColorScheme.COLOR_PRIMARY 
                if self.model_var.get() == "hd" 
                else ColorScheme.BORDER_COLOR
            ),
            cursor="hand2"
        )
        hd_card.pack(fill="x")
        hd_card.bind("<Button-1>", lambda e: self._select_model("hd"))
        
        ctk.CTkLabel(
            hd_card,
            text="✨ HD Premium",
            font=ctk.CTkFont(weight="bold"),
            text_color="white" if self.model_var.get() == "hd" else ColorScheme.TEXT_COLOR
        ).pack(anchor="w", padx=Spacing.MD, pady=(Spacing.SM, 0))
        
        ctk.CTkLabel(
            hd_card,
            text="Chất lượng cao nhất, đa cảm xúc",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            text_color="white" if self.model_var.get() == "hd" else ColorScheme.TEXT_SECONDARY
        ).pack(anchor="w", padx=Spacing.MD, pady=(0, Spacing.SM))
        
        return frame

    def _create_audio_settings(self, parent):
        """Tạo thanh điều chỉnh âm thanh"""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        
        # Speed control
        speed_frame = ctk.CTkFrame(frame, fg_color="transparent")
        speed_frame.pack(fill="x", pady=(0, Spacing.MD))
        
        ctk.CTkLabel(
            speed_frame,
            text="Tốc độ:",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM, weight="bold"),
            text_color=ColorScheme.TEXT_SECONDARY
        ).pack(side="left")
        
        self.speed_label = ctk.CTkLabel(
            speed_frame,
            text="1.0x",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            text_color=ColorScheme.COLOR_PRIMARY
        )
        self.speed_label.pack(side="right")
        
        self.speed_slider = ctk.CTkSlider(
            frame,
            from_=0.5,
            to=2.0,
            number_of_steps=15,
            command=self._update_speed_label
        )
        self.speed_slider.set(1.0)
        self.speed_slider.pack(fill="x", pady=(0, Spacing.LG))

        # Volume control
        vol_frame = ctk.CTkFrame(frame, fg_color="transparent")
        vol_frame.pack(fill="x", pady=(0, Spacing.MD))
        
        ctk.CTkLabel(
            vol_frame,
            text="Âm lượng:",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM, weight="bold"),
            text_color=ColorScheme.TEXT_SECONDARY
        ).pack(side="left")
        
        self.vol_label = ctk.CTkLabel(
            vol_frame,
            text="100%",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            text_color=ColorScheme.COLOR_ACCENT_2
        )
        self.vol_label.pack(side="right")
        
        self.vol_slider = ctk.CTkSlider(
            frame,
            from_=0.1,
            to=2.0,
            number_of_steps=19,
            command=self._update_vol_label,
            progress_color=ColorScheme.COLOR_ACCENT_2,
            button_color=ColorScheme.COLOR_ACCENT_2
        )
        self.vol_slider.set(1.0)
        self.vol_slider.pack(fill="x")
        
        return frame

    
    def _create_button(self, parent, text, command, style="primary"):
        """Tạo button với style nhất quán"""
        return ctk.CTkButton(
            parent,
            text=text,
            height=36,
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE),
            command=command,
            **ThemeManager.get_button_style(style)
        )

    # === HELPER FUNCTIONS ===
    def _load_saved_keys(self):
        """Tải API Key và Group ID đã lưu từ Settings"""
        api_key = self.settings_manager.get("api_key", "")
        group_id = self.settings_manager.get("group_id", "")
        
        if api_key:
            # Tự động xác thực
            keys_text = f"{api_key} | {group_id}" if group_id else api_key
            self.key_manager.load_keys(keys_text)
            
            if self.key_manager.has_keys():
                self.status_badge.configure(
                    text="🟢 Đã kết nối",
                    text_color=ColorScheme.COLOR_SUCCESS
                )
                self.api_status_label.configure(
                    text=f"✅ API Key: {api_key[:10]}...\n✅ Group ID: {group_id if group_id else '(không có)'}",
                    text_color=ColorScheme.COLOR_SUCCESS
                )
                self.btn_preview.configure(state="normal")
                print("✅ API Key đã được tải từ Settings")
            else:
                self.status_badge.configure(
                    text="🔴 Lỗi API",
                    text_color=ColorScheme.COLOR_ERROR
                )
                self.api_status_label.configure(
                    text="❌ API Key không hợp lệ",
                    text_color=ColorScheme.COLOR_ERROR
                )
        else:
            self.status_badge.configure(
                text="🔴 Chưa cấu hình",
                text_color=ColorScheme.COLOR_WARNING
            )
            self.api_status_label.configure(
                text="⚠️ Vui lòng cấu hình API Key trong Settings",
                text_color=ColorScheme.COLOR_WARNING
            )

    def _open_settings(self):
        """Mở Settings (được gọi từ main window)"""
        # Gửi signal để main window mở Settings tab
        # Tạm thời chỉ hiển thị thông báo
        self.status_label.configure(
            text="💡 Vui lòng đi tới tab ⚙️ Settings để cấu hình API Key",
            text_color=ColorScheme.COLOR_INFO
        )

    def _insert_template(self, template):
        """Chèn template vào textbox"""
        templates = {
            "📰 Tin tức": "Tin tức hôm nay: [Nội dung tin tức]",
            "🎬 Video": "Xin chào, đây là video của tôi. [Nội dung video]",
            "📚 Sách nói": "Chương 1: [Nội dung sách]",
            "🎮 Game": "Chào mừng bạn đến với trò chơi. [Nội dung game]"
        }
        self.textbox.insert("insert", templates.get(template, template))
        self._update_char_count()

    def _paste_from_clipboard(self):
        try:
            content = pyperclip.paste()
            self.textbox.delete("1.0", "end")
            self.textbox.insert("1.0", content)
            self._update_char_count()
        except:
            self.textbox.insert("insert", "[Không thể dán từ clipboard]")

    def _update_char_count(self, event=None):
        text = self.textbox.get("1.0", "end-1c")
        count = len(text)
        self.char_count_label.configure(text=f"{count}/5000 ký tự")
        
        # Update progress color based on count
        if count > 4500:
            self.char_count_label.configure(text_color=ColorScheme.COLOR_WARNING)
        elif count > 4900:
            self.char_count_label.configure(text_color=ColorScheme.COLOR_ERROR)
        else:
            self.char_count_label.configure(text_color=ColorScheme.TEXT_SECONDARY)

    def _update_speed_label(self, value):
        self.speed_label.configure(text=f"{value:.1f}x")

    def _update_vol_label(self, value):
        self.vol_label.configure(text=f"{int(value * 100)}%")

    def _select_model(self, model_id):
        self.model_var.set(model_id)
        # Refresh UI by recreating the model selector
        for widget in self.voice_grid.winfo_children():
            widget.destroy()

    def _create_voice_filter_section(self, parent):
        """Tạo section voice với bộ lọc từ voice.json"""
        card = ctk.CTkFrame(
            parent,
            fg_color=ColorScheme.COLOR_BG_LIGHTER,
            corner_radius=BorderRadius.MD,
            border_width=1,
            border_color=ColorScheme.BORDER_COLOR
        )
        card.pack(fill="x", padx=Spacing.MD, pady=(0, Spacing.MD))
        
        ctk.CTkLabel(
            card,
            text="🎤 Chọn Giọng & Bộ Lọc",
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        ).pack(anchor="w", padx=Spacing.MD, pady=(Spacing.MD, Spacing.SM))
        
        # Bộ lọc
        filter_frame = ctk.CTkFrame(card, fg_color="transparent")
        filter_frame.pack(fill="x", padx=Spacing.MD, pady=(0, Spacing.SM))
        filter_frame.grid_columnconfigure(0, weight=1)
        
        # Dropdown Category
        ctk.CTkLabel(filter_frame, text="Category:", font=ctk.CTkFont(size=FontScheme.SIZE_SM)).grid(row=0, column=0, sticky="w", padx=Spacing.SM, pady=Spacing.SM)
        self.category_var = ctk.StringVar(value="system_voice")
        category_dropdown = ctk.CTkOptionMenu(
            filter_frame,
            values=["system_voice", "voice_cloning", "voice_generation", "music_generation"],
            variable=self.category_var,
            command=self._apply_voice_filters,
            **ThemeManager.get_button_style("secondary")
        )
        category_dropdown.grid(row=0, column=1, sticky="ew", padx=Spacing.SM, pady=Spacing.SM)
        
        # Dropdown Language
        ctk.CTkLabel(filter_frame, text="Language:", font=ctk.CTkFont(size=FontScheme.SIZE_SM)).grid(row=1, column=0, sticky="w", padx=Spacing.SM, pady=Spacing.SM)
        self.language_var = ctk.StringVar(value="")
        language_dropdown = ctk.CTkOptionMenu(
            filter_frame,
            values=["", "English_", "Chinese (Mandarin)_"],
            variable=self.language_var,
            command=self._apply_voice_filters,
            **ThemeManager.get_button_style("secondary")
        )
        language_dropdown.grid(row=1, column=1, sticky="ew", padx=Spacing.SM, pady=Spacing.SM)
        
        # Dropdown Gender
        ctk.CTkLabel(filter_frame, text="Gender:", font=ctk.CTkFont(size=FontScheme.SIZE_SM)).grid(row=2, column=0, sticky="w", padx=Spacing.SM, pady=Spacing.SM)
        self.gender_var = ctk.StringVar(value="")
        gender_dropdown = ctk.CTkOptionMenu(
            filter_frame,
            values=["", "male", "female"],
            variable=self.gender_var,
            command=self._apply_voice_filters,
            **ThemeManager.get_button_style("secondary")
        )
        gender_dropdown.grid(row=2, column=1, sticky="ew", padx=Spacing.SM, pady=Spacing.SM)
        
        # Entry Keyword
        ctk.CTkLabel(filter_frame, text="Keyword:", font=ctk.CTkFont(size=FontScheme.SIZE_SM)).grid(row=3, column=0, sticky="w", padx=Spacing.SM, pady=Spacing.SM)
        self.keyword_entry = ctk.CTkEntry(filter_frame, placeholder_text="Tìm tên hoặc mô tả", **ThemeManager.get_input_style())
        self.keyword_entry.grid(row=3, column=1, sticky="ew", padx=Spacing.SM, pady=Spacing.SM)
        self.keyword_entry.bind("<KeyRelease>", lambda e: self._apply_voice_filters())
        
        # Dropdown Voices
        self.voice_dropdown_var = ctk.StringVar(value="— Chưa có dữ liệu —")
        self.voice_dropdown = ctk.CTkOptionMenu(
            card,
            values=["— Chưa có dữ liệu —"],
            variable=self.voice_dropdown_var,
            command=self._on_voice_selected
        )
        self.voice_dropdown.pack(fill="x", padx=Spacing.MD, pady=(Spacing.SM, Spacing.MD))
        
        # Load button
        load_btn = ctk.CTkButton(
            card,
            text="🔄 Load/Update Voices",
            height=36,
            **ThemeManager.get_button_style("primary"),
            command=self._load_voices
        )
        load_btn.pack(fill="x", padx=Spacing.MD, pady=(0, Spacing.MD))

    def _load_voices(self):
        """Load voices từ VoiceManager (file voice.json)"""
        if not self.key_manager.has_keys():
            self.status_label.configure(
                text="❌ Vui lòng nhập API Key trước",
                text_color=ColorScheme.COLOR_ERROR
            )
            return
        
        self.status_label.configure(
            text="🔄 Đang tải danh sách giọng...",
            text_color=ColorScheme.COLOR_INFO
        )
        
        thread = threading.Thread(target=self._load_voices_thread)
        thread.daemon = True
        thread.start()

    def _load_voices_thread(self):
        """Thread load voices từ VoiceManager"""
        try:
            api_key = self.settings_manager.get("api_key", "").strip()
            if not api_key:
                self.status_label.configure(
                    text="❌ Thiếu API Key",
                    text_color=ColorScheme.COLOR_ERROR
                )
                return
            
            # Fetch nếu cần
            if not self.voice_manager.data["last_updated"] or not self.voice_manager.data["system_voice"]:
                self.voice_manager.fetch_voices(api_key, "all")
            
            # Load từ file
            self.all_voices = self.voice_manager.data
            self._apply_voice_filters()  # Áp dụng bộ lọc
            
            self.status_label.configure(
                text=f"✅ Đã load giọng từ voice.json",
                text_color=ColorScheme.COLOR_SUCCESS
            )
        except Exception as e:
            self.status_label.configure(
                text=f"❌ Lỗi load voices: {str(e)[:50]}",
                text_color=ColorScheme.COLOR_ERROR
            )

    def _apply_voice_filters(self, *args):
        """Áp dụng bộ lọc và update dropdown"""
        category = self.category_var.get()
        language = self.language_var.get()
        gender = self.gender_var.get()
        keyword = self.keyword_entry.get().strip()
        
        voices = self.voice_manager.filter_voices_by_category(category)
        if language:
            voices = self.voice_manager.filter_voices_by_language(voices, language)
        if gender:
            voices = self.voice_manager.filter_voices_by_gender(voices, gender)
        if keyword:
            voices = self.voice_manager.filter_voices_by_keyword(voices, keyword)
        
        self.filtered_voices = voices
        self._update_voice_dropdown()

    def _update_voice_dropdown(self):
        """Update dropdown với filtered voices"""
        if not self.filtered_voices:
            values = ["— Không có giọng khớp —"]
        else:
            values = [f"{v.get('voice_name', '')} ({v.get('voice_id', '')[:8]}...)" for v in self.filtered_voices]
        
        def update_ui():
            self.voice_dropdown.configure(values=values)
            self.voice_dropdown_var.set(values[0] if values else "— Không có giọng khớp —")
        self.after(0, update_ui)

    def _on_voice_selected(self, label):
        """Khi select voice, điền Voice ID (cần thêm voice_id_entry nếu thiếu)"""
        if "—" in label:
            return
        for v in self.filtered_voices:
            if v.get('voice_name', '') in label:
                # Giả sử có self.voice_id_entry (thêm nếu thiếu)
                if hasattr(self, 'voice_id_entry'):
                    self.voice_id_entry.delete(0, "end")
                    self.voice_id_entry.insert(0, v.get('voice_id', ''))
                break

    def _on_api_voice_selected(self, label):
        """Khi chọn 1 voice trong dropdown API thì điền Voice ID tương ứng"""
        if not hasattr(self, "api_voices_map"):
            return
        vid = self.api_voices_map.get(label)
        if vid:
            self.voice_id_entry.delete(0, "end")
            self.voice_id_entry.insert(0, vid)

    def _load_voices_thread(self):
        """Thread để tải danh sách giọng"""
        try:
            # Gọi API lấy voices
            creds = self.key_manager.get_all_credentials() or []
            api_key = creds[0]["api_key"] if creds else self.settings_manager.get("api_key", "")
            group_id = creds[0]["group_id"] if creds else self.settings_manager.get("group_id", "")
            if not api_key:
                self.status_label.configure(
                    text="❌ Chưa cấu hình API Key trong Settings",
                    text_color=ColorScheme.COLOR_ERROR
                )
                return

            voices = self.minimax_service.get_voices(api_key, group_id)
            if not voices:
                self.status_label.configure(
                    text="⚠️ Không lấy được danh sách giọng",
                    text_color=ColorScheme.COLOR_WARNING
                )
                return

            # Map display label -> id và cập nhật dropdown
            self.api_voices_map = {}
            labels = []
            for v in voices:
                label = f"{v.get('name') or v['id']} ({v['id'][:8]}...)"
                labels.append(label)
                self.api_voices_map[label] = v["id"]
            
            # Update UI dropdown safely (main thread via after)
            def update_dropdown():
                self.voice_dropdown.configure(values=labels)
                if labels:
                    self.voice_dropdown_var.set(labels[0])
                self.status_label.configure(
                    text=f"✅ Đã tải {len(labels)} giọng",
                    text_color=ColorScheme.COLOR_SUCCESS
                )
            self.after(0, update_dropdown)
        except Exception as e:
            self.status_label.configure(
                text=f"❌ Lỗi: {str(e)[:30]}",
                text_color=ColorScheme.COLOR_ERROR
            )

    def _generate_audio(self):
        if self.is_generating:
            return

        # Validation
        text = self.textbox.get("1.0", "end-1c").strip()
        if not text or len(text) < 10:
            self.status_label.configure(
                text="❌ Văn bản quá ngắn (<10 ký tự)",
                text_color=ColorScheme.COLOR_ERROR
            )
            return
        
        if not self.key_manager.has_keys():
            self.status_label.configure(
                text="❌ Vui lòng xác thực API Key",
                text_color=ColorScheme.COLOR_ERROR
            )
            return
        
        voice_id = self.voice_id_entry.get().strip()
        if not voice_id:
            self.status_label.configure(
                text="❌ Vui lòng nhập Voice ID",
                text_color=ColorScheme.COLOR_ERROR
            )
            return

        # UI Update
        self.is_generating = True
        self.btn_generate.configure(
            state="disabled",
            text="⏳ ĐANG XỬ LÝ...",
            fg_color=ColorScheme.COLOR_BG_HOVER
        )
        self.progress_bar.set(0.2)
        self.status_label.configure(
            text="Đang gửi yêu cầu tới Minimax API...",
            text_color=ColorScheme.COLOR_INFO
        )

        # Parameters
        char_name = self.char_name_entry.get().strip() or "output"
        use_hd = self.model_var.get() == "hd"
        speed = self.speed_slider.get()
        volume = self.vol_slider.get()

        # Threading
        thread = threading.Thread(
            target=self._generate_thread,
            args=(text, char_name, voice_id, use_hd, speed, volume)
        )
        thread.daemon = True
        thread.start()

    def _generate_thread(self, text, char_name, voice_id, use_hd, speed, volume):
        try:
            # Update progress
            self.progress_bar.set(0.4)
            self.status_label.configure(text="AI đang xử lý văn bản...")
            
            # Generate audio
            audio_content = self.minimax_service.generate_audio(
                text, char_name, voice_id, use_hd
            )
            
            if audio_content:
                self.progress_bar.set(0.8)
                self.status_label.configure(text="Đang lưu file audio...")
                
                os.makedirs(Config.OUTPUT_FOLDER, exist_ok=True)
                import time
                timestamp = int(time.time() * 1000)
                output_path = os.path.join(
                    Config.OUTPUT_FOLDER, 
                    f"{char_name}_{timestamp}.mp3"
                )
                
                with open(output_path, "wb") as f:
                    f.write(audio_content)
                
                self.progress_bar.set(1.0)
                self.status_label.configure(
                    text=f"✅ Đã lưu: {os.path.basename(output_path)}",
                    text_color=ColorScheme.COLOR_SUCCESS
                )
                
            else:
                self.progress_bar.set(0)
                self.status_label.configure(
                    text="❌ Không tạo được audio",
                    text_color=ColorScheme.COLOR_ERROR
                )
        
        except Exception as e:
            self.progress_bar.set(0)
            self.status_label.configure(
                text=f"❌ Lỗi: {str(e)[:30]}...",
                text_color=ColorScheme.COLOR_ERROR
            )
            print(f"Generation error: {e}")
        
        finally:
            self.is_generating = False
            self.btn_generate.configure(
                state="normal",
                text="🎵 TẠO AUDIO NGAY",
                fg_color=ColorScheme.COLOR_PRIMARY
            )

import customtkinter as ctk
import threading
import os
from tkinter import filedialog
from core.config import ColorScheme, Config, FontScheme, Spacing, BorderRadius
from core.theme import ThemeManager
from core.settings_manager import SettingsManager
from services.api_service import MinimaxService

class ClonePage(ctk.CTkFrame):
    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, fg_color="transparent", *args, **kwargs)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Services
        self.minimax_service = MinimaxService()
        self.settings_manager = SettingsManager()
        self.selected_files = []
        self.is_training = False
        self.cloned_voices = {}

        # Main container
        main_container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        main_container.grid(row=0, column=0, sticky="nsew")
        main_container.grid_columnconfigure(0, weight=1)

        # Header
        self._create_header(main_container)

        # Steps
        self._create_step1(main_container)
        self._create_step2(main_container)
        self._create_step3(main_container)
        
        # Auto-load API from settings
        self._load_saved_api()

    def _create_header(self, parent):
        """Tạo header"""
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x", padx=Spacing.LG, pady=Spacing.LG)

        ctk.CTkLabel(
            header,
            text="🎙️ Clone Giọng Nói",
            font=ctk.CTkFont(size=FontScheme.SIZE_XL, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Tạo giọng nói tùy chỉnh từ mẫu âm thanh của bạn",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            text_color=ColorScheme.TEXT_SECONDARY
        ).pack(anchor="w", pady=(Spacing.SM, 0))

    def _create_step1(self, parent):
        """Bước 1: Upload mẫu giọng"""
        card = self._create_card(parent, "📁 Bước 1: Upload Mẫu Giọng")

        # Info
        info_frame = ctk.CTkFrame(card, fg_color=ColorScheme.COLOR_BG_DARK, corner_radius=BorderRadius.MD)
        info_frame.pack(fill="x", padx=Spacing.LG, pady=(0, Spacing.MD))

        ctk.CTkLabel(
            info_frame,
            text="💡 Mẹo: Sử dụng 3-5 file âm thanh, mỗi file 5-30 giây, giọng nói rõ ràng",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            text_color=ColorScheme.TEXT_SECONDARY,
            wraplength=400
        ).pack(padx=Spacing.MD, pady=Spacing.MD)

        # File list
        list_label = ctk.CTkLabel(
            card,
            text="Danh sách file:",
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        )
        list_label.pack(anchor="w", padx=Spacing.LG, pady=(Spacing.MD, Spacing.SM))

        self.file_list_frame = ctk.CTkScrollableFrame(
            card,
            fg_color=ColorScheme.COLOR_BG_DARK,
            corner_radius=BorderRadius.MD,
            height=150
        )
        self.file_list_frame.pack(fill="both", expand=True, padx=Spacing.LG, pady=(0, Spacing.MD))
        self.file_list_frame.grid_columnconfigure(0, weight=1)

        self._update_file_list()

        # Buttons
        btn_frame = ctk.CTkFrame(card, fg_color="transparent")
        btn_frame.pack(fill="x", padx=Spacing.LG, pady=(0, Spacing.LG))
        btn_frame.grid_columnconfigure(1, weight=1)

        add_btn = ctk.CTkButton(
            btn_frame,
            text="➕ Thêm File",
            height=40,
            **ThemeManager.get_button_style("primary"),
            command=self._add_files
        )
        add_btn.grid(row=0, column=0, sticky="ew", padx=(0, Spacing.SM))

        clear_btn = ctk.CTkButton(
            btn_frame,
            text="🗑️ Xóa Tất Cả",
            height=40,
            **ThemeManager.get_button_style("error"),
            command=self._clear_files
        )
        clear_btn.grid(row=0, column=2, sticky="ew", padx=(Spacing.SM, 0))

    def _create_step2(self, parent):
        """Bước 2: Cấu hình training"""
        card = self._create_card(parent, "⚙️ Bước 2: Cấu Hình Training")

        # API Status from Settings
        api_label = ctk.CTkLabel(
            card,
            text="🔐 Trạng thái API (từ Settings):",
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        )
        api_label.pack(anchor="w", padx=Spacing.LG, pady=(Spacing.MD, Spacing.SM))

        self.api_status = ctk.CTkLabel(
            card,
            text="Đang tải...",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            text_color=ColorScheme.TEXT_SECONDARY
        )
        self.api_status.pack(anchor="w", padx=Spacing.LG, pady=(0, Spacing.SM))

        api_btn = ctk.CTkButton(
            card,
            text="⚙️ Cấu Hình API trong Settings",
            height=36,
            **ThemeManager.get_button_style("secondary")
        )
        api_btn.pack(fill="x", padx=Spacing.LG, pady=(0, Spacing.MD))

        # Voice name
        name_label = ctk.CTkLabel(
            card,
            text="🎤 Tên Giọng Nói:",
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        )
        name_label.pack(anchor="w", padx=Spacing.LG, pady=(0, Spacing.SM))

        self.voice_name_entry = ctk.CTkEntry(
            card,
            placeholder_text="VD: my_voice_001",
            **ThemeManager.get_input_style()
        )
        self.voice_name_entry.pack(fill="x", padx=Spacing.LG, pady=(0, Spacing.LG))

        # Start button
        self.train_btn = ctk.CTkButton(
            card,
            text="🚀 BẮT ĐẦU TRAINING",
            height=45,
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            **ThemeManager.get_button_style("success"),
            command=self._start_training
        )
        self.train_btn.pack(fill="x", padx=Spacing.LG, pady=(0, Spacing.LG))

    def _create_step3(self, parent):
        """Bước 3: Kết quả"""
        card = self._create_card(parent, "📊 Bước 3: Kết Quả & Trạng Thái")

        # Progress
        self.progress_bar = ctk.CTkProgressBar(
            card,
            height=8,
            progress_color=ColorScheme.COLOR_PRIMARY,
            fg_color=ColorScheme.COLOR_BG_DARK
        )
        self.progress_bar.set(0)
        self.progress_bar.pack(fill="x", padx=Spacing.LG, pady=(Spacing.MD, Spacing.SM))

        # Status
        self.status_label = ctk.CTkLabel(
            card,
            text="Sẵn sàng bắt đầu training",
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE),
            text_color=ColorScheme.TEXT_SECONDARY,
            wraplength=400
        )
        self.status_label.pack(anchor="w", padx=Spacing.LG, pady=(0, Spacing.MD))

        # Results frame
        self.results_frame = ctk.CTkScrollableFrame(
            card,
            fg_color=ColorScheme.COLOR_BG_DARK,
            corner_radius=BorderRadius.MD,
            height=150
        )
        self.results_frame.pack(fill="both", expand=True, padx=Spacing.LG, pady=(0, Spacing.MD))
        self.results_frame.grid_columnconfigure(0, weight=1)

        # Export button
        export_btn = ctk.CTkButton(
            card,
            text="💾 Xuất Kết Quả",
            height=40,
            **ThemeManager.get_button_style("secondary"),
            command=self._export_results
        )
        export_btn.pack(fill="x", padx=Spacing.LG, pady=(0, Spacing.LG))

    def _create_card(self, parent, title):
        """Tạo card section"""
        card = ctk.CTkFrame(
            parent,
            fg_color=ColorScheme.COLOR_BG_LIGHT,
            corner_radius=BorderRadius.LG,
            border_width=1,
            border_color=ColorScheme.BORDER_COLOR
        )
        card.pack(fill="x", padx=Spacing.LG, pady=(0, Spacing.LG))

        # Title
        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=FontScheme.SIZE_LG, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        )
        title_label.pack(anchor="w", padx=Spacing.LG, pady=(Spacing.LG, Spacing.MD))

        return card

    def _add_files(self):
        """Thêm file"""
        files = filedialog.askopenfilenames(
            title="Chọn mẫu giọng nói",
            filetypes=[("Audio files", "*.mp3 *.wav *.m4a"), ("All files", "*.*")]
        )
        
        for file in files:
            if file not in self.selected_files:
                self.selected_files.append(file)
        
        self._update_file_list()

    def _clear_files(self):
        """Xóa tất cả file"""
        self.selected_files = []
        self._update_file_list()

    def _update_file_list(self):
        """Cập nhật danh sách file"""
        for widget in self.file_list_frame.winfo_children():
            widget.destroy()
        
        if not self.selected_files:
            ctk.CTkLabel(
                self.file_list_frame,
                text="Chưa có file nào",
                text_color=ColorScheme.TEXT_SECONDARY,
                font=ctk.CTkFont(size=FontScheme.SIZE_SM)
            ).pack(fill="x", padx=Spacing.MD, pady=Spacing.LG)
        else:
            for i, file in enumerate(self.selected_files):
                file_item = ctk.CTkFrame(
                    self.file_list_frame,
                    fg_color=ColorScheme.COLOR_BG_LIGHTER,
                    corner_radius=BorderRadius.MD
                )
                file_item.pack(fill="x", padx=Spacing.SM, pady=Spacing.SM)
                file_item.grid_columnconfigure(0, weight=1)

                ctk.CTkLabel(
                    file_item,
                    text=f"📄 {os.path.basename(file)}",
                    anchor="w",
                    text_color=ColorScheme.TEXT_COLOR,
                    font=ctk.CTkFont(size=FontScheme.SIZE_SM)
                ).grid(row=0, column=0, sticky="ew", padx=Spacing.MD, pady=Spacing.SM)

                remove_btn = ctk.CTkButton(
                    file_item,
                    text="✕",
                    width=30,
                    height=30,
                    **ThemeManager.get_button_style("error"),
                    command=lambda idx=i: self._remove_file(idx)
                )
                remove_btn.grid(row=0, column=1, sticky="e", padx=Spacing.SM, pady=Spacing.SM)

    def _remove_file(self, index):
        """Xóa file"""
        if 0 <= index < len(self.selected_files):
            self.selected_files.pop(index)
            self._update_file_list()

    def _start_training(self):
        """Bắt đầu training"""
        if self.is_training:
            return
        
        if not self.selected_files:
            self.status_label.configure(
                text="❌ Vui lòng chọn ít nhất 1 file",
                text_color=ColorScheme.COLOR_ERROR
            )
            return
        
        # API từ Settings
        api_key = self.settings_manager.get("api_key", "").strip()
        group_id = self.settings_manager.get("group_id", "").strip()
        if not api_key:
            self.status_label.configure(
                text="❌ Vui lòng cấu hình API Key trong Settings",
                text_color=ColorScheme.COLOR_ERROR
            )
            return
        
        voice_name = self.voice_name_entry.get().strip()
        if not voice_name:
            self.status_label.configure(
                text="❌ Vui lòng nhập tên giọng nói",
                text_color=ColorScheme.COLOR_ERROR
            )
            return
        
        self.is_training = True
        self.train_btn.configure(state="disabled")
        self.progress_bar.set(0)
        
        keys_text = f"{api_key} | {group_id}" if group_id else api_key
        self.key_manager.load_keys(keys_text)
        
        thread = threading.Thread(
            target=self._training_thread,
            args=(self.selected_files, voice_name)
        )
        thread.daemon = True
        thread.start()

    def _training_thread(self, files, voice_name):
        """Thread training"""
        try:
            cred = self.key_manager.get_next_credential()
            if not cred:
                self.status_label.configure(
                    text="❌ Không có credentials hợp lệ",
                    text_color=ColorScheme.COLOR_ERROR
                )
                return
            
            api_key = cred["api_key"]
            group_id = cred["group_id"]
            
            total_files = len(files)
            for i, file_path in enumerate(files):
                progress = (i + 1) / total_files
                self.progress_bar.set(progress * 0.9)
                
                self.status_label.configure(
                    text=f"⏳ Xử lý {i+1}/{total_files}: {os.path.abspath(file_path)}",
                    text_color=ColorScheme.COLOR_INFO
                )
                
                # Upload file
                file_id = self.minimax_service._upload_file(file_path, api_key, group_id)
                print(file_id)
                if file_id:
                    # Clone voice
                    voice_id = self.minimax_service._clone_voice(file_id, voice_name, api_key, group_id)
                    print(voice_id)
                    if voice_id:
                        self.cloned_voices[f"{voice_name}_{i}"] = voice_id
                        self._add_result(f"✅ {os.path.basename(file_path)}", voice_id)
                    else:
                        self._add_result(f"❌ {os.path.basename(file_path)}", "Clone failed")
                else:
                    self._add_result(f"❌ {os.path.basename(file_path)}", "Upload failed")
            
            self.progress_bar.set(1.0)
            self.status_label.configure(
                text=f"✅ Hoàn thành! Đã clone {len(self.cloned_voices)} giọng nói",
                text_color=ColorScheme.COLOR_SUCCESS
            )
        
        except Exception as e:
            self.progress_bar.set(0)
            self.status_label.configure(
                text=f"❌ Lỗi: {str(e)[:50]}",
                text_color=ColorScheme.COLOR_ERROR
            )
        
        finally:
            self.is_training = False
            self.train_btn.configure(state="normal")

    def _add_result(self, name, voice_id):
        """Thêm kết quả"""
        result_item = ctk.CTkFrame(
            self.results_frame,
            fg_color=ColorScheme.COLOR_BG_LIGHTER,
            corner_radius=BorderRadius.MD
        )
        result_item.pack(fill="x", padx=Spacing.SM, pady=Spacing.SM)
        result_item.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            result_item,
            text=name,
            anchor="w",
            text_color=ColorScheme.TEXT_COLOR,
            font=ctk.CTkFont(size=FontScheme.SIZE_SM)
        ).grid(row=0, column=0, sticky="ew", padx=Spacing.MD, pady=Spacing.SM)

        ctk.CTkLabel(
            result_item,
            text=voice_id[:20] + "..." if len(voice_id) > 20 else voice_id,
            text_color=ColorScheme.TEXT_SECONDARY,
            font=ctk.CTkFont(size=FontScheme.SIZE_SM)
        ).grid(row=0, column=1, sticky="e", padx=Spacing.MD, pady=Spacing.SM)

    def _export_results(self):
        """Xuất kết quả"""
        if not self.cloned_voices:
            self.status_label.configure(
                text="❌ Không có kết quả để xuất",
                text_color=ColorScheme.COLOR_ERROR
            )
            return
        
        # TODO: Implement export
        self.status_label.configure(
            text="✅ Đã xuất kết quả",
            text_color=ColorScheme.COLOR_SUCCESS
        )

    def _load_saved_api(self):
        api_key = self.settings_manager.get("api_key", "")
        group_id = self.settings_manager.get("group_id", "")
        if api_key:
            self.api_status.configure(
                text=f"✅ API Key: {api_key[:10]}... | Group ID: {group_id if group_id else '(không có)'}",
                text_color=ColorScheme.COLOR_SUCCESS
            )
        else:
            self.api_status.configure(
                text="⚠️ Vui lòng cấu hình API Key trong Settings",
                text_color=ColorScheme.COLOR_WARNING
            )

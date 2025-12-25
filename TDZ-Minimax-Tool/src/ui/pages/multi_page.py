import customtkinter as ctk
import threading
import os
from core.config import ColorScheme, Config, FontScheme, Spacing, BorderRadius
from core.theme import ThemeManager
from core.key_manager import KeyManager
from core.settings_manager import SettingsManager
from services.api_service import MinimaxService

class MultiPage(ctk.CTkFrame):
    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, fg_color="transparent", *args, **kwargs)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Services
        self.key_manager = KeyManager()
        self.minimax_service = MinimaxService(self.key_manager)
        self.settings_manager = SettingsManager()
        self.characters = {}
        self.is_generating = False
        self.selected_character = None

        # Left panel: Character management
        self._create_character_panel()
        
        # Right panel: Script editor
        self._create_script_panel()

    def _create_character_panel(self):
        """Panel quản lý nhân vật"""
        left_panel = ctk.CTkFrame(self, fg_color="transparent")
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, Spacing.MD))
        left_panel.grid_rowconfigure(2, weight=1)

        # Header
        header = ctk.CTkFrame(left_panel, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=Spacing.LG, pady=Spacing.LG)

        ctk.CTkLabel(
            header,
            text="🎭 Nhân Vật",
            font=ctk.CTkFont(size=FontScheme.SIZE_LG, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        ).pack(anchor="w")

        # Character list
        list_label = ctk.CTkLabel(
            left_panel,
            text="Danh sách nhân vật:",
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        )
        list_label.grid(row=1, column=0, sticky="ew", padx=Spacing.LG, pady=(Spacing.MD, Spacing.SM))

        self.char_list_frame = ctk.CTkScrollableFrame(
            left_panel,
            fg_color=ColorScheme.COLOR_BG_LIGHT,
            corner_radius=BorderRadius.LG,
            border_width=1,
            border_color=ColorScheme.BORDER_COLOR
        )
        self.char_list_frame.grid(row=2, column=0, sticky="nsew", padx=Spacing.LG, pady=(0, Spacing.MD))
        self.char_list_frame.grid_columnconfigure(0, weight=1)

        # Add button
        add_btn = ctk.CTkButton(
            left_panel,
            text="➕ Thêm Nhân Vật",
            height=40,
            **ThemeManager.get_button_style("primary"),
            command=self._add_character
        )
        add_btn.grid(row=3, column=0, sticky="ew", padx=Spacing.LG, pady=(0, Spacing.LG))

        # Character editor
        editor_label = ctk.CTkLabel(
            left_panel,
            text="Chỉnh sửa nhân vật:",
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        )
        editor_label.grid(row=4, column=0, sticky="ew", padx=Spacing.LG, pady=(Spacing.LG, Spacing.SM))

        # Name input
        name_label = ctk.CTkLabel(
            left_panel,
            text="Tên nhân vật:",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            text_color=ColorScheme.TEXT_SECONDARY
        )
        name_label.grid(row=5, column=0, sticky="ew", padx=Spacing.LG, pady=(0, Spacing.SM))

        self.char_name_entry = ctk.CTkEntry(
            left_panel,
            placeholder_text="VD: Nhân vật chính",
            **ThemeManager.get_input_style()
        )
        self.char_name_entry.grid(row=6, column=0, sticky="ew", padx=Spacing.LG, pady=(0, Spacing.MD))

        # Voice ID input
        voice_label = ctk.CTkLabel(
            left_panel,
            text="Voice ID:",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            text_color=ColorScheme.TEXT_SECONDARY
        )
        voice_label.grid(row=7, column=0, sticky="ew", padx=Spacing.LG, pady=(0, Spacing.SM))

        self.char_voice_entry = ctk.CTkEntry(
            left_panel,
            placeholder_text="Nhập Voice ID...",
            **ThemeManager.get_input_style()
        )
        self.char_voice_entry.grid(row=8, column=0, sticky="ew", padx=Spacing.LG, pady=(0, Spacing.MD))

        # Save button
        save_btn = ctk.CTkButton(
            left_panel,
            text="💾 Lưu Nhân Vật",
            height=40,
            **ThemeManager.get_button_style("success"),
            command=self._save_character
        )
        save_btn.grid(row=9, column=0, sticky="ew", padx=Spacing.LG, pady=(0, Spacing.LG))

    def _create_script_panel(self):
        """Panel biên tập script"""
        right_panel = ctk.CTkFrame(self, fg_color="transparent")
        right_panel.grid(row=0, column=1, sticky="nsew")
        right_panel.grid_rowconfigure(1, weight=1)

        # Header
        header = ctk.CTkFrame(right_panel, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=Spacing.LG, pady=Spacing.LG)
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            header,
            text="📜 Script Hội Thoại",
            font=ctk.CTkFont(size=FontScheme.SIZE_LG, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        ).grid(row=0, column=0, sticky="w")

        # Info
        info_label = ctk.CTkLabel(
            header,
            text="Định dạng: [Tên nhân vật]: Lời thoại",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            text_color=ColorScheme.TEXT_SECONDARY
        )
        info_label.grid(row=0, column=1, sticky="e")

        # Script editor
        script_frame = ctk.CTkFrame(
            right_panel,
            fg_color=ColorScheme.COLOR_BG_LIGHT,
            corner_radius=BorderRadius.LG,
            border_width=1,
            border_color=ColorScheme.BORDER_COLOR
        )
        script_frame.grid(row=1, column=0, sticky="nsew", padx=Spacing.LG, pady=(0, Spacing.MD))
        script_frame.grid_rowconfigure(0, weight=1)
        script_frame.grid_columnconfigure(0, weight=1)

        self.script_textbox = ctk.CTkTextbox(
            script_frame,
            font=ctk.CTkFont(family=FontScheme.FONT_PRIMARY, size=13),
            fg_color=ColorScheme.COLOR_BG_DARK,
            text_color=ColorScheme.TEXT_COLOR,
            border_color=ColorScheme.BORDER_COLOR,
            border_width=0,
            corner_radius=BorderRadius.MD,
            wrap="word",
            padx=20,
            pady=20
        )
        self.script_textbox.grid(row=0, column=0, sticky="nsew", padx=Spacing.MD, pady=Spacing.MD)
        self.script_textbox.insert("1.0", "[Nhân vật 1]: Xin chào!\n[Nhân vật 2]: Chào bạn!\n[Nhân vật 1]: Bạn khỏe không?")

        # Footer
        footer = ctk.CTkFrame(right_panel, fg_color="transparent")
        footer.grid(row=2, column=0, sticky="ew", padx=Spacing.LG, pady=(0, Spacing.LG))
        footer.grid_columnconfigure(1, weight=1)

        # API status
        api_label = ctk.CTkLabel(
            footer,
            text="🔐 Trạng thái API (từ Settings):",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM, weight="bold"),
            text_color=ColorScheme.TEXT_COLOR
        )
        api_label.grid(row=0, column=0, sticky="w", pady=(0, Spacing.SM))

        self.multi_api_status = ctk.CTkLabel(
            footer,
            text="Đang tải...",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            text_color=ColorScheme.TEXT_SECONDARY
        )
        self.multi_api_status.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, Spacing.MD))

        # Generate button
        self.multi_gen_btn = ctk.CTkButton(
            footer,
            text="⚡ TẠO HỘI THOẠI",
            height=45,
            font=ctk.CTkFont(size=FontScheme.SIZE_BASE, weight="bold"),
            **ThemeManager.get_button_style("primary"),
            command=self._generate_dialogue
        )
        self.multi_gen_btn.grid(row=2, column=0, columnspan=2, sticky="ew")

        # Status
        self.multi_status = ctk.CTkLabel(
            footer,
            text="Sẵn sàng tạo hội thoại",
            font=ctk.CTkFont(size=FontScheme.SIZE_SM),
            text_color=ColorScheme.TEXT_SECONDARY
        )
        self.multi_status.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(Spacing.MD, 0))

    def _add_character(self):
        """Thêm nhân vật"""
        char_id = f"char_{len(self.characters) + 1}"
        self.characters[char_id] = {
            "name": f"Nhân vật {len(self.characters) + 1}",
            "voice_id": ""
        }
        self._update_char_list()

    def _update_char_list(self):
        """Cập nhật danh s��ch nhân vật"""
        for widget in self.char_list_frame.winfo_children():
            widget.destroy()
        
        if not self.characters:
            ctk.CTkLabel(
                self.char_list_frame,
                text="Chưa có nhân vật nào",
                text_color=ColorScheme.TEXT_SECONDARY,
                font=ctk.CTkFont(size=FontScheme.SIZE_SM)
            ).pack(fill="x", padx=Spacing.MD, pady=Spacing.LG)
        else:
            for char_id, char_data in self.characters.items():
                char_btn = ctk.CTkButton(
                    self.char_list_frame,
                    text=f"🎭 {char_data['name']}",
                    height=40,
                    fg_color=(
                        ColorScheme.COLOR_PRIMARY 
                        if self.selected_character == char_id 
                        else ColorScheme.COLOR_BG_LIGHTER
                    ),
                    hover_color=ColorScheme.COLOR_BG_HOVER,
                    text_color="white" if self.selected_character == char_id else ColorScheme.TEXT_COLOR,
                    anchor="w",
                    font=ctk.CTkFont(size=FontScheme.SIZE_SM),
                    command=lambda cid=char_id: self._select_character(cid)
                )
                char_btn.pack(fill="x", padx=Spacing.SM, pady=Spacing.SM)

    def _select_character(self, char_id):
        """Chọn nhân vật"""
        self.selected_character = char_id
        char_data = self.characters[char_id]
        
        self.char_name_entry.delete(0, "end")
        self.char_name_entry.insert(0, char_data["name"])
        
        self.char_voice_entry.delete(0, "end")
        self.char_voice_entry.insert(0, char_data["voice_id"])
        
        self._update_char_list()

    def _save_character(self):
        """Lưu nhân vật"""
        if not self.selected_character:
            return
        
        name = self.char_name_entry.get().strip()
        voice_id = self.char_voice_entry.get().strip()
        
        if not name:
            return
        
        self.characters[self.selected_character]["name"] = name
        self.characters[self.selected_character]["voice_id"] = voice_id
        
        self._update_char_list()

    def _generate_dialogue(self):
        """Tạo hội thoại"""
        if self.is_generating:
            return
        
        script = self.script_textbox.get("1.0", "end-1c").strip()
        if not script:
            self.multi_status.configure(
                text="❌ Vui lòng nhập script",
                text_color=ColorScheme.COLOR_ERROR
            )
            return
        
        if not self.characters:
            self.multi_status.configure(
                text="❌ Vui lòng thêm ít nhất 1 nhân vật",
                text_color=ColorScheme.COLOR_ERROR
            )
            return
        
        # Check if all characters have voice IDs
        for char_id, char_data in self.characters.items():
            if not char_data["voice_id"]:
                self.multi_status.configure(
                    text=f"❌ Nhân v��t '{char_data['name']}' chưa có Voice ID",
                    text_color=ColorScheme.COLOR_ERROR
                )
                return
        
        # Load API from settings
        api_key = self.settings_manager.get("api_key", "").strip()
        group_id = self.settings_manager.get("group_id", "").strip()
        if not api_key:
            self.multi_status.configure(
                text="❌ Vui lòng cấu hình API Key trong Settings",
                text_color=ColorScheme.COLOR_ERROR
            )
            return
        
        self.is_generating = True
        self.key_manager.load_keys(f"{api_key} | {group_id}" if group_id else api_key)
        self.multi_gen_btn.configure(state="disabled", text="⏳ ĐANG XỬ LÝ...")
        self.multi_status.configure(
            text="⏳ Đang tạo hội thoại...",
            text_color=ColorScheme.COLOR_INFO
        )
        
        self.key_manager.load_keys(api_key)
        
        thread = threading.Thread(
            target=self._generate_thread,
            args=(script,)
        )
        thread.daemon = True
        thread.start()

    def _generate_thread(self, script):
        """Thread tạo hội thoại"""
        try:
            lines = script.split("\n")
            os.makedirs(Config.OUTPUT_FOLDER, exist_ok=True)
            
            generated_count = 0
            for i, line in enumerate(lines):
                if ":" in line:
                    # Parse: [Character]: Dialogue
                    char_part = line.split(":")[0].strip()
                    char_name = char_part.replace("[", "").replace("]", "")
                    dialogue = ":".join(line.split(":")[1:]).strip()
                    
                    # Find character
                    found_char = None
                    for char_id, char_data in self.characters.items():
                        if char_data["name"].lower() == char_name.lower():
                            found_char = char_data
                            break
                    
                    if found_char and found_char["voice_id"] and dialogue:
                        self.multi_status.configure(
                            text=f"⏳ Tạo: {char_name} - {dialogue[:30]}...",
                            text_color=ColorScheme.COLOR_INFO
                        )
                        
                        audio = self.minimax_service.generate_audio(
                            dialogue,
                            char_name,
                            found_char["voice_id"],
                            use_hd=False
                        )
                        
                        if audio:
                            output_path = os.path.join(
                                Config.OUTPUT_FOLDER,
                                f"dialogue_{i:02d}_{char_name}.mp3"
                            )
                            with open(output_path, "wb") as f:
                                f.write(audio)
                            generated_count += 1
            
            self.multi_status.configure(
                text=f"✅ Hoàn thành! Đã tạo {generated_count} file audio",
                text_color=ColorScheme.COLOR_SUCCESS
            )
        
            finally_status = self.settings_manager.get("api_key", "")
            self.multi_api_status.configure(
                text=f"✅ API Key: {finally_status[:10]}... | Group: {self.settings_manager.get('group_id','') or '(không có)'}",
                text_color=ColorScheme.COLOR_SUCCESS
            )
        except Exception as e:
            self.multi_status.configure(
                text=f"❌ Lỗi: {str(e)[:40]}",
                text_color=ColorScheme.COLOR_ERROR
            )
        
        finally:
            self.is_generating = False
            self.multi_gen_btn.configure(state="normal")

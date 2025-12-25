"""Settings Manager - Quản lý cài đặt ứng dụng"""
import json
import os
from core.config import Config

class SettingsManager:
    """Quản lý cài đặt ứng dụng"""
    
    SETTINGS_FILE = os.path.join(Config.CACHE_FOLDER, "settings.json")
    
    DEFAULT_SETTINGS = {
        "api_provider": "minimax",
        "api_key": "",
        "group_id": "",
        "output_folder": Config.OUTPUT_FOLDER,
        "sample_rate": 32000,
        "audio_format": "mp3",
        "theme": "dark",
        "max_retries": 3,
        "timeout": 30,
        "debug_logging": True,
        "auto_save": True,
        "last_used_voice": "",
        "recent_texts": []
    }
    
    def __init__(self):
        self.settings = self.load()
    
    def load(self):
        """Tải cài đặt từ file"""
        try:
            if os.path.exists(self.SETTINGS_FILE):
                with open(self.SETTINGS_FILE, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # Merge với default settings
                    return {**self.DEFAULT_SETTINGS, **loaded}
        except Exception as e:
            print(f"⚠️ Lỗi tải settings: {e}")
        
        return self.DEFAULT_SETTINGS.copy()
    
    def save(self):
        """Lưu cài đặt vào file"""
        try:
            os.makedirs(Config.CACHE_FOLDER, exist_ok=True)
            with open(self.SETTINGS_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
            print(f"✅ Đã lưu cài đặt")
            return True
        except Exception as e:
            print(f"❌ Lỗi lưu settings: {e}")
            return False
    
    def get(self, key, default=None):
        """Lấy giá trị cài đặt"""
        return self.settings.get(key, default)
    
    def set(self, key, value):
        """Đặt giá trị cài đặt"""
        self.settings[key] = value
    
    def update(self, data):
        """Cập nhật nhiều cài đặt"""
        self.settings.update(data)
    
    def reset(self):
        """Đặt lại mặc định"""
        self.settings = self.DEFAULT_SETTINGS.copy()
        self.save()


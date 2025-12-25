import json
import os
import requests
from datetime import datetime
from config import Config

class VoiceManager:
    def __init__(self):
        # Đảm bảo thư mục cache tồn tại (sửa lại để tạo subfolder "cache")
        self.config_dir = os.path.basename(Config.CACHE_FOLDER)
        os.makedirs(self.config_dir, exist_ok=True)
        
        self.file_path = os.path.join(Config.CACHE_FOLDER, "voices.json")
        self.data = self._load_data()

    def _load_data(self):
        """Load database giọng từ file JSON"""
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️ Lỗi đọc voices.json: {e}")
        
        # Cấu trúc mặc định
        return {
            "last_updated": "",
            "system_voice": [],
            "voice_cloning": [],
            "voice_generation": [],
            "music_generation": [],
            "cloned_voices": {}
        }

    def save_data(self):
        """Lưu database xuống đĩa"""
        try:
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"❌ Lỗi lưu voices.json: {e}")

    def fetch_voices(self, api_key, voice_type="all"):
        url = Config.URL_GET_VOICES
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        payload = {"voice_type": voice_type}
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            print(f"Debug - Status: {response.status_code}")
            print(response.text)
            response.raise_for_status()
            data = response.json()
            
            if data.get("base_resp", {}).get("status_code") == 0:
                self.data["system_voice"] = data.get("system_voice", [])
                self.data["voice_cloning"] = data.get("voice_cloning", [])
                self.data["voice_generation"] = data.get("voice_generation", [])
                self.data["music_generation"] = data.get("music_generation", [])
                
                # Thêm trường "language" cho mỗi voice dựa trên prefix voice_id
                self._add_language_to_voices()
                self._add_gender_to_voices()
                self.data["last_updated"] = datetime.now().isoformat()
                self.save_data()
                print(f"✅ Đã cập nhật: system_voice ({len(self.data['system_voice'])}), etc. với language.")
                return data
            else:
                print(f"❌ Lỗi API: {data.get('base_resp', {}).get('status_msg')}")
                return None
        except requests.RequestException as e:
            print(f"❌ Lỗi network/API: {e}")
            return None
        except ValueError as e:
            print(f"❌ Lỗi parse JSON: {e}, Raw: {response.text}")
            return None

    def _add_gender_to_voices(self):
        """Thêm trường 'gender' vào mỗi voice dựa trên keywords trong description và voice_name"""
        gender_keywords = {
            "male": ["male", "man", "boy", "gentleman"],
            "female": ["female", "woman", "girl", "lady"]
        }
        
        categories = ["system_voice", "voice_cloning", "voice_generation", "music_generation"]
        for cat in categories:
            for voice in self.data.get(cat, []):
                # Tạo string để check: voice_name + " " + join(description)
                text_to_check = voice.get("voice_name", "").lower() + " " + " ".join(voice.get("description", [])).lower()
                gender = "unknown"
                for gen, keywords in gender_keywords.items():
                    if any(keyword in text_to_check for keyword in keywords):
                        gender = gen
                        break
                voice["gender"] = gender
    def _add_language_to_voices(self):
        """Thêm trường 'language' vào mỗi voice dựa trên prefix voice_id"""
        # Map prefix -> language (có thể mở rộng)
        language_map = {
            "English_": "English",
            "Chinese (Mandarin)_": "Chinese (Mandarin)",
            "Japanese_": "Japanese",
            "Korean_": "Korean",
            "Spanish_": "Spanish",
            "French_": "French",
            "German_": "German",
            # Thêm các prefix khác nếu API có
        }
        
        categories = ["system_voice", "voice_cloning", "voice_generation", "music_generation"]
        for cat in categories:
            for voice in self.data.get(cat, []):
                voice_id = voice.get("voice_id", "")
                language = "Unknown"  # Default nếu không match
                for prefix, lang in language_map.items():
                    if voice_id.startswith(prefix):
                        language = lang
                        break
                voice["language"] = language  # Thêm field mới

    def filter_voices_by_category(self, category):
        """Lấy list giọng từ category cụ thể"""
        return self.data.get(category, [])

    def filter_voices_by_language(self, voices, prefix):
        """Lọc giọng theo ngôn ngữ"""
        return [v for v in voices if v.get("voice_id", "").startswith(prefix)]

    def filter_voices_by_gender(self, voices, gender):
        """Lọc theo giới tính"""
        keywords = {"male": ["male", "man", "boy", "gentleman"], "female": ["female", "woman", "girl", "lady"]}
        if gender.lower() not in keywords:
            return []
        search_terms = keywords[gender.lower()]
        return [
            v for v in voices
            if any(term in v.get("voice_name", "").lower() or any(term in desc.lower() for desc in v.get("description", [])) for term in search_terms)
        ]

    def filter_voices_by_keyword(self, voices, keyword):
        """Lọc theo từ khóa"""
        keyword = keyword.lower()
        return [
            v for v in voices
            if keyword in v.get("voice_name", "").lower() or any(keyword in desc.lower() for desc in v.get("description", []))
        ]

    def filter_voices_by_type(self, voices, voice_type):
        """Lọc theo loại giọng"""
        keywords = {"youth": ["youth", "young", "teen"], "adult": ["adult", "middle-aged"], "senior": ["senior", "elder"]}
        if voice_type.lower() not in keywords:
            return []
        search_terms = keywords[voice_type.lower()]
        return [
            v for v in voices
            if any(term in " ".join(v.get("description", [])).lower() for term in search_terms)
        ]

if __name__ == "__main__":
    voice_manager = VoiceManager()
    # Lấy API key từ env
    api_key = os.getenv("MINIMAX_API_KEY", "")
    if not api_key:
        print("❌ Thiếu MINIMAX_API_KEY trong env. Set env và chạy lại.")
        exit(1)
    
    # Auto-fetch nếu chưa có data
    if not voice_manager.data["last_updated"] or not voice_manager.data["system_voice"]:
        print("🔄 Fetching voices từ API...")
        voice_manager.fetch_voices(api_key, "all")
    
    # Ví dụ lọc
    system_voices = voice_manager.filter_voices_by_category("system_voice")
    cloning_voices = voice_manager.filter_voices_by_category("voice_cloning")
    english_system = voice_manager.filter_voices_by_language(system_voices, "English_")
    male_system = voice_manager.filter_voices_by_gender(system_voices, "male")
    calm_system = voice_manager.filter_voices_by_keyword(system_voices, "calm")
    adult_system = voice_manager.filter_voices_by_type(system_voices, "adult")
    
    print(f"System voices: {len(system_voices)}")
    print(f"English system voices: {len(english_system)}")
    print(f"Male system voices: {len(male_system)}")
    print(f"Calm system voices: {len(calm_system)}")
    print(f"Adult system voices: {len(adult_system)}")
    print(f"Cloning voices: {len(cloning_voices)}")
    if english_system:
        print("Ví dụ English system:", english_system[0].get("voice_name"))

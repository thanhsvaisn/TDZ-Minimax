import os
import time
import requests
import json
import secrets
from core.config import Config, Model, AudioConfig
from typing import Optional

class MinimaxService:
    def __init__(self):
        self.voice_cache = {}
        self.api_key = Config.API_KEY
        self.group_id = Config.GROUP_ID
        self.url_upload_file = Config.URL_UPLOAD
        self.url_clone = Config.URL_CLONE
        self.url_tts = Config.URL_TTS
    def upload_file(
        self,
        file_path: str,
        purpose: str = "voice_clone"
    ) -> Optional[str]:
        if not os.path.exists(file_path):
            print(f"❌ File không tồn tại: {file_path}")
            return None

        if not self.api_key:
            print("❌ API key trống!")
            return None

        headers = {"Authorization": f"Bearer {self.api_key}"}
        data = {"purpose": purpose}

        try:
            with open(file_path, "rb") as f:
                files = {"file": (os.path.basename(file_path), f)}
                print(f"⬆️ Đang upload '{os.path.basename(file_path)}' (purpose={purpose})...")
                
                resp = requests.post(
                    self.url_upload_file,
                    headers=headers,
                    data=data,
                    files=files
                )

            if resp.status_code == 200:
                try:
                    data_json = resp.json()
                    file_id = (
                        data_json.get("file", {}).get("file_id") or
                        data_json.get("file_id")
                    )
                    if file_id:
                        print(f"✅ Upload thành công! File ID: {file_id}")
                        return file_id
                    else:
                        print("⚠️ Upload OK nhưng không tìm thấy file_id trong response:")
                        print(resp.text[:500])
                except ValueError:
                    print("⚠️ Response không phải JSON hợp lệ:", resp.text[:200])
            else:
                print(f"❌ Upload thất bại [{resp.status_code}]: {resp.text[:500]}")

        except requests.Timeout:
            print("⏰ Timeout khi upload file")
        except Exception as e:
            print(f"❌ Lỗi khi upload: {e}")

        return None


    def clone_voice(
        self,
        file_id: str,
        char_name: str,
        preview_text: Optional[str] = None,
        model: str = "speech-2.6-hd"
    ) -> Optional[str]:
        """
        Đăng ký cloned voice với MiniMax.
        Voice ID do client tự tạo và gửi lên → server chỉ xác nhận success.
        """
        if not self.api_key:
            print("❌ API key trống!")
            return None

        # Tạo voice_id UNIQUE toàn account
        timestamp = int(time.time())
        random_hex = secrets.token_hex(4)  # 8 ký tự ngẫu nhiên
        voice_id = f"{char_name}_{timestamp}_{random_hex}"

        print(f"🔄 Đang đăng ký clone voice → Voice ID: {voice_id}")

        payload = {
            "file_id": file_id,
            "voice_id": voice_id,
            "model": model,
            "need_noise_reduction": False,
            "need_volumn_normalization": False
        }

        if preview_text and preview_text.strip():
            payload["text"] = preview_text.strip()

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        try:
            resp = requests.post(self.url_clone, headers=headers, json=payload)

            print(f"📩 Clone response [{resp.status_code}]: {resp.text[:500]}")

            if resp.status_code == 200:
                try:
                    data = resp.json()
                    status_code = data.get("base_resp", {}).get("status_code", -1)
                    if status_code == 0:
                        print(f"✅ Clone thành công! Voice ID: {voice_id}")
                        if preview_text and data.get("audio_download_url"):
                            print(f"🎧 Preview sẵn có: {data['audio_download_url']}")
                        return voice_id
                    else:
                        msg = data.get("base_resp", {}).get("status_msg", "Unknown error")
                        print(f"⚠️ Clone thất bại theo server: {msg}")
                except ValueError:
                    print("⚠️ Response không parse được JSON")
            else:
                print(f"❌ HTTP error {resp.status_code}")

        except requests.Timeout:
            print("⏰ Timeout khi clone")
        except Exception as e:
            print(f"❌ Exception khi clone: {e}")

        return None


    def _resolve_voice_id(
        self,
        voice_target: str,
        char_name: str,
    ) -> Optional[str]:
        """
        Thông minh xác định voice_id:
        - Nếu là voice_id có sẵn → trả về ngay
        - Nếu là file → auto upload + clone + cache
        """
        # Case 1: Đây là voice_id đã có (không phải file thực tế)
        if not (
            os.path.isfile(voice_target) and
            voice_target.lower().endswith(('.mp3', '.wav', '.m4a', '.ogg', '.flac'))
        ):
            print(f"🔑 Dùng voice_id có sẵn: {voice_target}")
            return voice_target

        # Case 2: Là file → cần auto clone
        print(f"🎤 Phát hiện file giọng mẫu: {os.path.basename(voice_target)} → Auto-clone cho '{char_name}'")

        # Khởi tạo cache nếu chưa có
        if not hasattr(self, "voice_cache"):
            self.voice_cache = {}

        if self.api_key not in self.voice_cache:
            self.voice_cache[self.api_key] = {}

        # Cache hit → dùng lại
        if char_name in self.voice_cache[self.api_key]:
            cached_id = self.voice_cache[self.api_key][char_name]
            print(f"🎯 Cache hit! Dùng lại voice_id: {cached_id}")
            return cached_id

        # Auto clone flow
        file_id = self.upload_file(voice_target, self.api_key, purpose="voice_clone")
        if not file_id:
            print("❌ Không upload được file → hủy clone")
            return None

        voice_id = self.clone_voice(
            file_id=file_id,
            char_name=char_name,
            preview_text=None,  # Có thể bật để nghe preview ngay
            model="speech-2.6-hd"
        )
        if not voice_id:
            print("❌ Clone thất bại → không có voice_id")
            return None

        # Cache cho lần sau
        self.voice_cache[self.api_key][char_name] = voice_id
        print(f"✅ [Auto-Clone] Hoàn tất! Voice ID mới đã được cache: {voice_id}")

        return voice_id

    # ==========================================================
    # PHẦN 2: LOGIC TTS (Sync & Async)
    # ==========================================================
    def _poll_async_task(self, task_id, max_retries=30):
        """Vòng lặp chờ kết quả cho model HD"""
        url_query = f"{Config.URL_ASYNC_TTS}/query?task_id={task_id}&group_id={self.group_id}"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        
        for attempt in range(max_retries):
            time.sleep(2)
            try:
                resp = requests.get(url_query, headers=headers)
                data = resp.json()
                status = data.get("status")
                
                if status == "Success":
                    dl_url = data.get("audio_download_url")
                    if dl_url:
                        audio_resp = requests.get(dl_url)
                        if audio_resp.status_code == 200:
                            return audio_resp.content
                elif status == "Failed":
                    error_msg = data.get("error_msg", "Unknown error")
                    print(f"❌ Async Task Failed: {error_msg}")
                    return None
                else:
                    print(f"⏳ Task status: {status} ({attempt+1}/{max_retries})")
            except requests.Timeout:
                print(f"⚠️ Timeout waiting for task result (attempt {attempt+1}/{max_retries})")
            except Exception as e:
                print(f"⚠️ Error polling task: {e}")
        
        print(f"❌ Task polling timeout after {max_retries} attempts")
        return None

    def generate_audio(
        self,
        text: str,
        char_name: str,
        voice_target: str,
        *,
        use_hd: bool = False,
        model: str = None,
        speed: float = 1.0,
        volume: float = 1.0,
        audio_format: str = "mp3",
    ) -> Optional[bytes]:
        if not text or not text.strip():
            return None

        

        voice_id = self._resolve_voice_id(voice_target, char_name)
        if not voice_id:
            print("❌ Không có voice_id hợp lệ")
            return None

        if model is None:
            model = Model.MiniMax.SPEECH_26_HD if use_hd else Model.MiniMax.SPEECH_26_TURBO

        payload = {
            "model": model,
            "text": text,
            "voice_setting": {
                "voice_id": voice_id,
                "speed": speed,
                "vol": volume
            },
            "audio_setting": {
                "format": audio_format,
                "sample_rate": 32000
            }
        }

        print(f"🚀 Gửi TTS request ({'HD' if use_hd else 'Turbo'} - {model})...")
        try:
            resp = requests.post(
                self.url_tts,
                headers={"Authorization": f"Bearer {self.api_key}"},
                json=payload
            )

            if resp.status_code != 200:
                print(f"❌ Submit thất bại [{resp.status_code}]: {resp.text[:300]}")
                return None

            # API mới luôn trả JSON, có thể có audio base64 ngay (đặc biệt Turbo)
            try:
                data = resp.json()
            except:
                print("⚠️ Response không parse được JSON")
                return None

            # Trường hợp Turbo: có thể có audio base64 ngay trong response
            if "data" in data and "audio" in data["data"]:
                import base64
                audio_b64 = data["data"]["audio"]
                try:
                    audio_bytes = base64.b64decode(audio_b64)
                    print("✅ TTS Turbo hoàn tất ngay (audio base64 trực tiếp)!")
                    return audio_bytes
                except Exception as e:
                    print(f"⚠️ Decode base64 thất bại: {e}")

            # Trường hợp chung: có task_id → cần poll
            task_id = data.get("task_id")
            if not task_id:
                print("⚠️ Không có task_id và không có audio trực tiếp")
                print(resp.text[:500])
                return None

            print(f"⏳ Có task_id: {task_id} → Bắt đầu polling kết quả...")
            return self._poll_tts_task(task_id, self.api_key, self.group_id)

        except Exception as e:
            print(f"❌ Exception khi submit TTS: {e}")
            return None


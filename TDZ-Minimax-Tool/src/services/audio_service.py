import os
import subprocess
from core.config import Config
from pydub import AudioSegment

class AudioService:
    def __init__(self):
        os.makedirs(Config.TEMP_FOLDER, exist_ok=True)
        os.makedirs(Config.OUTPUT_FOLDER, exist_ok=True)
        os.makedirs(Config.ASSETS_FOLDER, exist_ok=True)
        self._check_assets()

    def _check_assets(self):
        """Tạo file im lặng 0.5s nếu chưa có"""
        self.silence_path = os.path.join(Config.ASSETS_FOLDER, "silence.mp3")
        if not os.path.exists(self.silence_path):
            try:
                silence = AudioSegment.silent(duration=500) # 500ms
                silence.export(self.silence_path, format="mp3")
            except:
                print("⚠️ Cảnh báo: Chưa cài pydub/ffmpeg để tạo silence. Tool sẽ bỏ qua bước chèn silence.")

    def clear_temp(self):
        """Dọn dẹp thư mục temp"""
        for f in os.listdir(Config.TEMP_FOLDER):
            try:
                os.remove(os.path.join(Config.TEMP_FOLDER, f))
            except: pass

    def save_chunk(self, audio_bytes, line_index, chunk_index):
        """
        Lưu file với tên định dạng để dễ sort: line_chunk.mp3
        Ví dụ: 0001_00.mp3, 0001_01.mp3
        """
        filename = f"{line_index:04d}_{chunk_index:02d}.mp3"
        path = os.path.join(Config.TEMP_FOLDER, filename)
        with open(path, "wb") as f:
            f.write(audio_bytes)
        return path

    def merge_files_ffmpeg(self, file_paths, output_filename="Result.mp3"):
        """
        Ghép file dùng FFmpeg Concat Demuxer.
        Tự động chèn silence giữa các Line khác nhau.
        """
        if not file_paths: return None

        list_txt = os.path.join(Config.TEMP_FOLDER, "files.txt")
        output_path = os.path.join(Config.OUTPUT_FOLDER, output_filename)
        
        # 1. Tạo file list cho FFmpeg
        with open(list_txt, "w", encoding="utf-8") as f:
            last_line_idx = None
            
            for path in file_paths:
                # Parse tên file để biết nó thuộc dòng nào
                # path/to/0001_00.mp3 -> filename = 0001_00.mp3
                filename = os.path.basename(path)
                
                try:
                    current_line_idx = filename.split("_")[0] # Lấy "0001"
                except:
                    current_line_idx = "0"

                # Logic chèn Silence:
                # Nếu dòng hiện tại KHÁC dòng trước đó -> Chèn silence
                # (Tức là hết câu A, sang câu B mới chèn. Còn A1 sang A2 thì ko chèn)
                if last_line_idx is not None and current_line_idx != last_line_idx:
                    if os.path.exists(self.silence_path):
                        # Fix đường dẫn cho Windows (thay \ thành /)
                        safe_silence = self.silence_path.replace("\\", "/")
                        f.write(f"file '{safe_silence}'\n")

                # Ghi file audio chính
                safe_path = path.replace("\\", "/")
                f.write(f"file '{safe_path}'\n")
                
                last_line_idx = current_line_idx

        # 2. Chạy lệnh FFmpeg
        # -safe 0: Cho phép đường dẫn tuyệt đối
        # -c copy: Copy stream không encode lại (Siêu nhanh)
        cmd = [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0",
            "-i", list_txt, "-c", "copy", output_path
        ]
        
        try:
            # Ẩn cửa sổ CMD trên Windows
            startupinfo = None
            if os.name == 'nt':
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                
            subprocess.run(cmd, check=True, startupinfo=startupinfo, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
            return output_path
        except Exception as e:
            print(f"❌ Lỗi FFmpeg Merge: {e}")
            return None
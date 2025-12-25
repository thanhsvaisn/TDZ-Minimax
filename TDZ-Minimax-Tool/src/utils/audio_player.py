"""Audio Player Utility - Hỗ trợ phát âm thanh"""
import os
import platform
import subprocess

class AudioPlayer:
    """Phát âm thanh từ file"""
    
    @staticmethod
    def play(file_path):
        """Phát file âm thanh"""
        if not os.path.exists(file_path):
            print(f"❌ File không tồn tại: {file_path}")
            return False
        
        try:
            system = platform.system()
            
            if system == "Windows":
                os.startfile(file_path)
            elif system == "Darwin":  # macOS
                subprocess.run(["open", file_path])
            else:  # Linux
                subprocess.run(["xdg-open", file_path])
            
            print(f"▶️ Đang phát: {os.path.basename(file_path)}")
            return True
        
        except Exception as e:
            print(f"❌ Lỗi phát âm thanh: {e}")
            return False
    
    @staticmethod
    def get_duration(file_path):
        """Lấy thời lượng file âm thanh (giây)"""
        try:
            from pydub import AudioSegment
            audio = AudioSegment.from_file(file_path)
            return len(audio) / 1000.0  # Convert to seconds
        except:
            return None

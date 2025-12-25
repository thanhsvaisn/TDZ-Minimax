# main_test.py
import os
import time
from pathlib import Path
import secrets
from core.config import Config, Model, AudioConfig
from services.api_service import MinimaxService  # Điều chỉnh đường dẫn nếu cần

# ===================================================================
# CẤU HÌNH TEST - Thay đổi theo máy bạn
# ===================================================================
TEST_TEXT_SHORT = "Xin chào, đây là test giọng nói từ MiniMax AI."
TEST_TEXT_LONG = (
    "Chào mừng bạn đến với hệ thống Text-to-Speech sử dụng MiniMax. "
    "Đây là bản test chất lượng cao với model HD và voice cloning tự động. "
    "Hy vọng bạn thích giọng nói này!"
)

# File giọng mẫu (đảm bảo tồn tại, ít nhất 15-30 giây, giọng rõ ràng, không nhạc nền)
VOICE_SAMPLE_PATH = fr"E:\1120.mp3"  # Thay bằng file thực của bạn

# Tên nhân vật để cache
CHAR_NAME_1 = "viet_girl_hd"
CHAR_NAME_2 = "viet_girl_turbo"

# Thư mục lưu output
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

def print_header(title: str):
    print("\n" + "=" * 80)
    print(f"🧪 {title}")
    print("=" * 80)

def check_config():
    print_header("KIỂM TRA CẤU HÌNH")
    if not Config.API_KEY:
        print("❌ MINIMAX_API_KEY chưa được set trong .env!")
        return False
    if not Config.GROUP_ID:
        print("❌ MINIMAX_GROUP_ID chưa được set trong .env!")
        return False

    print(f"✅ API Key: ...{Config.API_KEY[-8:]}")
    print(f"✅ Group ID: {Config.GROUP_ID}")
    print(f"✅ File mẫu tồn tại: {os.path.exists(VOICE_SAMPLE_PATH)}")
    if not os.path.exists(VOICE_SAMPLE_PATH):
        print(f"   → Vui lòng đặt file giọng mẫu tại: {VOICE_SAMPLE_PATH}")
        return False
    return True

def test_auto_clone_and_cache(service: MinimaxService):
    print_header("TEST 1: Auto Clone + Cache (lần đầu)")

    start = time.time()
    voice_id = service._resolve_voice_id(
        voice_target=VOICE_SAMPLE_PATH,
        char_name=CHAR_NAME_1,
        api_key=Config.API_KEY,
        group_id=Config.GROUP_ID
    )
    duration = time.time() - start

    if voice_id:
        print(f"✅ Auto clone thành công trong {duration:.2f}s!")
        print(f"   Voice ID mới: {voice_id}")
    else:
        print("❌ Auto clone thất bại!")
        return None

    # Test cache hit
    print("\n🔄 Test lại cùng char_name → phải cache hit (nhanh hơn nhiều)")
    start = time.time()
    voice_id_cached = service._resolve_voice_id(
        voice_target=VOICE_SAMPLE_PATH,
        char_name=CHAR_NAME_1
    )
    duration_cached = time.time() - start

    if voice_id_cached == voice_id:
        print(f"🎯 Cache hit! Chỉ mất {duration_cached:.3f}s (so với {duration:.2f}s lần đầu)")
    else:
        print("❌ Cache không hoạt động!")

    return voice_id

def test_direct_voice_id(service: MinimaxService, known_voice_id: str):
    print_header("TEST 2: Dùng trực tiếp Voice ID (không clone)")

    voice_id = service._resolve_voice_id(
        voice_target=known_voice_id,  # Truyền thẳng ID
        char_name="any_name"
    )

    if voice_id == known_voice_id:
        print(f"✅ Dùng thành công voice_id có sẵn: {voice_id}")
    else:
        print("❌ Không nhận diện được voice_id trực tiếp!")
    return voice_id

def test_tts_turbo(service: MinimaxService, voice_id: str):
    print_header("TEST 3: TTS Turbo (Sync - speech-2.6-turbo)")

    audio = service.generate_audio(
        text=TEST_TEXT_SHORT,
        char_name=CHAR_NAME_2,
        voice_target=voice_id,
        use_hd=False,           # Turbo nhanh
        model=Model.MiniMax.SPEECH_26_TURBO,
        speed=1.0,
        volume=1.0,
        audio_format="mp3"
    )

    if audio:
        path = OUTPUT_DIR / "test_turbo.mp3"
        path.write_bytes(audio)
        print(f"✅ TTS Turbo thành công! Đã lưu: {path}")
        print(f"   Kích thước: {len(audio)/1024:.1f} KB")
    else:
        print("❌ TTS Turbo thất bại!")

def test_tts_hd(service: MinimaxService, voice_id: str):
    print_header("TEST 4: TTS HD (Async - speech-2.6-hd)")

    audio = service.generate_audio(
        text=TEST_TEXT_LONG,
        char_name=CHAR_NAME_1,
        voice_target=voice_id,
        use_hd=True,            # HD chất lượng cao
        model=Model.MiniMax.SPEECH_26_HD,
        speed=1.05,
        volume=1.1,
        audio_format="mp3"
    )

    if audio:
        path = OUTPUT_DIR / "test_hd.mp3"
        path.write_bytes(audio)
        print(f"✅ TTS HD thành công! Đã lưu: {path}")
        print(f"   Kích thước: {len(audio)/1024:.1f} KB")
    else:
        print("❌ TTS HD thất bại (có thể do quota hoặc task timeout)")

def main():
    print("🚀 BẮT ĐẦU TEST HỆ THỐNG MINIMAX TTS + VOICE CLONING")
    
    if not check_config():
        return

    service = MinimaxService()

    # Test auto clone + cac

    # Test dùng trực tiếp voice_id
    test_direct_voice_id(service, "viet_girl_hd_1766637172_b3a4a6e6")

    # Test TTS Turbo
    test_tts_turbo(service, "viet_girl_hd_1766637172_b3a4a6e6")

    # Test TTS HD
    test_tts_hd(service, "viet_girl_hd_1766637172_b3a4a6e6")

    print_header("HOÀN TẤT TẤT CẢ CÁC TEST!")
    print(f"🎉 Các file âm thanh đã được lưu trong thư mục: {OUTPUT_DIR.resolve()}")
    print("   Hãy nghe thử test_turbo.mp3 và test_hd.mp3 để so sánh chất lượng nhé!")

if __name__ == "__main__":
    main()
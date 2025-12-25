import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent.parent
class Config:
    # --- API URLS ---
    URL_TTS = "https://api.minimax.io/v1/t2a_v2"
    URL_ASYNC_TTS = "https://api.minimax.io/v1/t2a_async_v2" 
    URL_CLONE = "https://api.minimax.io/v1/voice_clone"
    URL_UPLOAD = "https://api.minimax.io/v1/files/upload"
    URL_GET_VOICES = "https://api.minimax.io/v1/get_voice"

    # --- SYSTEM ---
    USER_LIMIT = int(os.getenv("USER_LIMIT", 10000))
    API_KEY = os.getenv("MINIMAX_API_KEY", "")
    GROUP_ID = os.getenv("MINIMAX_GROUP_ID", "")

    # --- PATHS ---
    OUTPUT_FOLDER = os.path.join(BASE_DIR, "output")
    TEMP_FOLDER = os.path.join(BASE_DIR, "temp")
    ASSETS_FOLDER = os.path.join(BASE_DIR, "assets")
    CACHE_FOLDER = os.path.join(BASE_DIR, "cache")
class Model:
    class MiniMax:
        SPEECH_26_HD = "speech-2.6-hd"
        SPEECH_26_TURBO = "speech-2.6-turbo"
        SPEECH_02_HD = "speech-02-hd"
        SPEECH_02_TURBO = "speech-02-turbo"

        DESCRIPTIONS = {
            SPEECH_26_HD: "Latest HD model with outstanding prosody and excellent cloning similarity.",
            SPEECH_26_TURBO: "Latest Turbo model with support for 40 languages.",
            SPEECH_02_HD: "Superior rhythm and stability, with outstanding performance in replication similarity and sound quality.",
            SPEECH_02_TURBO: "Superior rhythm and stability, with enhanced multilingual capabilities and excellent performance."
        }

class AudioConfig:
    DEFAULT_SAMPLE_RATE = 32000
    DEFAULT_SPEED = 1.0
    DEFAULT_FORMAT = "mp3"
    DEFAULT_VOLUME = 1.0
    SUPPORTED_FORMATS = ["mp3", "wav", "pcm"]
    SUPPORTED_SAMPLE_RATES = [24000, 32000, 44100, 48000]

class Voice:
    VOICE_ID = "voice_id"
    VOICE_NAME = "voice_name"
    VOICE_LANGUAGE = "voice_language"
    VOICE_DESCRIPTION = "voice_description"
    VOICE_CREATED_AT = "voice_created_at"
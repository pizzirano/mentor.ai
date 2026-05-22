import os
from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    telegram_token: str
    ollama_url: str
    ollama_model: str
    piper_model_dir: str
    piper_voice: str
    audio_tmp_dir: str

def load_settings() -> Settings:
    return Settings(
        telegram_token  = os.environ["TELEGRAM_TOKEN"],
        ollama_url      = os.getenv("OLLAMA_URL", "http://localhost:11434"),
        ollama_model    = os.getenv("OLLAMA_MODEL", "llama3.2:1b"),
        piper_model_dir = os.getenv("PIPER_MODEL_DIR", "/models/piper"),
        piper_voice     = os.getenv("PIPER_VOICE", "en_US-amy-medium"),
        audio_tmp_dir   = os.getenv("AUDIO_TMP_DIR", "/tmp/audio"),
    )
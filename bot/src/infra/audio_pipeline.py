"""
Pipeline de áudio isolado:
  .ogg (Telegram) → .wav → Faster-Whisper → texto
  texto → Piper TTS → .wav → .ogg (Telegram)

Por que Faster-Whisper em vez de Whisper padrão?
  • CTranslate2 backend: 2–4× mais rápido em CPU
  • Quantização INT8: ~40% menos RAM
  • tiny.en vs tiny: treinado só em inglês → 15% mais preciso para EN
    e não confunde sotaque BR com espanhol/outros idiomas

Por que Piper em vez de gTTS?
  • 100% offline (sem latência de rede)
  • Qualidade neural real (~0.5s para frases curtas em CPU)
  • en_US-amy-medium: dicção clara, ideal para aprendizado
"""

import os
import subprocess
import tempfile
import logging
from pathlib import Path

from faster_whisper import WhisperModel

from ..config import Settings

logger = logging.getLogger(__name__)


class AudioPipeline:

    def __init__(self, cfg: Settings) -> None:
        os.makedirs(cfg.audio_tmp_dir, exist_ok=True)
        self._tmp      = cfg.audio_tmp_dir
        self._piper_model = Path(cfg.piper_model_dir) / f"{cfg.piper_voice}.onnx"

        # Carrega modelo uma vez; mantido em memória durante o runtime
        # tiny.en: ~150 MB RAM, ~3–5s para 30s de áudio em CPU i5
        self._stt = WhisperModel("tiny.en", device="cpu", compute_type="int8")

    # ── STT ────────────────────────────────────────────────────────────────

    def transcribe(self, ogg_bytes: bytes) -> str:
        """Recebe bytes do .ogg do Telegram, devolve texto transcrito."""
        ogg_path = self._tmp_file(".ogg")
        wav_path = self._tmp_file(".wav")
        try:
            Path(ogg_path).write_bytes(ogg_bytes)
            self._ogg_to_wav(ogg_path, wav_path)
            segments, _ = self._stt.transcribe(
                wav_path,
                beam_size=1,          # beam_size=1 = greedy, mais rápido em CPU
                language="en",
                vad_filter=True,      # remove silêncio, reduz tempo de processamento
            )
            return " ".join(s.text for s in segments).strip()
        finally:
            for p in (ogg_path, wav_path):
                Path(p).unlink(missing_ok=True)

    # ── TTS ────────────────────────────────────────────────────────────────

    def synthesize(self, text: str) -> bytes:
        """Recebe texto, devolve bytes do .ogg pronto para o Telegram."""
        wav_path = self._tmp_file(".wav")
        ogg_path = self._tmp_file(".ogg")
        try:
            result = subprocess.run(
                ["piper", "--model", str(self._piper_model), "--output_file", wav_path],
                input=text.encode(),
                capture_output=True,
            )
            if result.returncode != 0:
                logger.error("Piper stderr: %s", result.stderr.decode())
                result.check_returncode()
            self._wav_to_ogg(wav_path, ogg_path)
            return Path(ogg_path).read_bytes()
        finally:
            for p in (wav_path, ogg_path):
                Path(p).unlink(missing_ok=True)

    # ── Helpers ────────────────────────────────────────────────────────────

    def _tmp_file(self, suffix: str) -> str:
        fd, path = tempfile.mkstemp(suffix=suffix, dir=self._tmp)
        os.close(fd)
        return path

    @staticmethod
    def _ogg_to_wav(src: str, dst: str) -> None:
        subprocess.run(
            ["ffmpeg", "-y", "-i", src, "-ar", "16000", "-ac", "1", dst],
            capture_output=True, check=True,
        )

    @staticmethod
    def _wav_to_ogg(src: str, dst: str) -> None:
        # Telegram exige opus codec para voice messages
        subprocess.run(
            ["ffmpeg", "-y", "-i", src,
             "-c:a", "libopus", "-b:a", "24k", dst],
            capture_output=True, check=True,
        )
#!/usr/bin/env python3
"""Script de teste end-to-end para o pipeline de áudio.

Gera um .wav sintético, converte para .ogg, testa `transcribe` e `synthesize`.

Uso: `python test_audio_pipeline.py`
"""
import sys
import traceback
from pathlib import Path
import subprocess

import numpy as np
from scipy.io.wavfile import write as wavwrite

# Adiciona o pacote local `bot` para poder importar o pacote `src`
sys.path.insert(0, str(Path("bot").resolve()))

from src.infra.audio_pipeline import AudioPipeline


class Cfg:
    audio_tmp_dir = str(Path("bot/tmp_audio"))
    piper_model_dir = str(Path("bot/models/piper"))
    piper_voice = "en_US-amy-medium"


def make_sine_wav(path: Path, duration_s=3, sr=16000, freq=440):
    t = np.linspace(0, duration_s, int(sr * duration_s), endpoint=False)
    data = 0.5 * np.sin(2 * np.pi * freq * t)
    pcm = (data * 32767).astype('int16')
    wavwrite(path, sr, pcm)


def to_ogg(wav_path: Path, ogg_path: Path):
    subprocess.run(["ffmpeg", "-y", "-i", str(wav_path), "-c:a", "libopus", "-b:a", "24k", str(ogg_path)], check=True)


def main():
    tmp = Path(Cfg.audio_tmp_dir)
    tmp.mkdir(parents=True, exist_ok=True)

    wav = tmp / "test_tone.wav"
    ogg = tmp / "test_tone.ogg"

    try:
        print("Generating synthetic wav...")
        make_sine_wav(wav)
        print("Converting to .ogg (ffmpeg)...")
        to_ogg(wav, ogg)

        ogg_bytes = ogg.read_bytes()

        print("Initializing AudioPipeline (this may load models)...")
        pipeline = AudioPipeline(Cfg)

        print("Calling transcribe()...")
        try:
            text = pipeline.transcribe(ogg_bytes)
            print("STT result:", text)
            print("✅ STT OK")
        except Exception:
            print("❌ STT ERROR")
            traceback.print_exc()

        print('Calling synthesize()...')
        try:
            out_bytes = pipeline.synthesize('Good morning, this is a test.')
            out_path = Path('test_output.ogg')
            out_path.write_bytes(out_bytes)
            print(f"Wrote {out_path} — {out_path.stat().st_size/1024:.1f} KB")
            print("✅ TTS OK")
        except Exception:
            print("❌ TTS ERROR — fallback to text response")
            traceback.print_exc()

    finally:
        for p in (wav, ogg):
            try:
                p.unlink()
            except Exception:
                pass


if __name__ == '__main__':
    main()

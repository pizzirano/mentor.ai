"""
BotInfra: responsável APENAS por:
  1. Receber eventos do Telegram
  2. Extrair dados relevantes (texto, bytes de áudio)
  3. Chamar MentorEngine + OllamaClient
  4. Devolver a resposta ao usuário

Nenhuma regra pedagógica aqui. Zero.
"""
# src/infra/telegram_handlers.py

import io
import logging
from telegram import Update, Message
from telegram.ext import ContextTypes

from ..domain.mentor_engine import MentorEngine
from .ollama_client import OllamaClient
from .audio_pipeline import AudioPipeline

logger = logging.getLogger(__name__)


class TelegramHandlers:

    def __init__(self, engine: MentorEngine, ollama: OllamaClient, audio: AudioPipeline) -> None:
        self._engine = engine
        self._ollama = ollama
        self._audio  = audio

    async def on_start(self, update: Update, _: ContextTypes.DEFAULT_TYPE) -> None:
        await update.message.reply_text(
            self._engine.welcome_message(),
            parse_mode="Markdown",
        )

    async def on_text(self, update: Update, _: ContextTypes.DEFAULT_TYPE) -> None:
        await self._process(
            message        = update.message,
            user_id        = update.effective_user.id,
            user_text      = update.message.text,
            reply_as_voice = False,
        )

    async def on_voice(self, update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
        msg = update.message
        thinking = await msg.reply_text("🎙️ Transcribing your audio...")

        try:
            voice_file = await ctx.bot.get_file(msg.voice.file_id)
            buf = io.BytesIO()
            await voice_file.download_to_memory(buf)

            transcribed = self._audio.transcribe(buf.getvalue())
            await thinking.edit_text(
                f"📝 I heard: _{transcribed}_\n\n🤔 Thinking...",
                parse_mode="Markdown",
            )
        except Exception as exc:
            logger.error("STT failed: %s", exc)
            await thinking.edit_text("⚠️ Couldn't transcribe the audio. Please try again.")
            return

        await self._process(
            message        = msg,
            user_id        = update.effective_user.id,
            user_text      = transcribed,
            reply_as_voice = True,
            thinking_msg   = thinking,
        )

    async def _process(
        self,
        message: Message,
        user_id: int,
        user_text: str,
        reply_as_voice: bool,
        thinking_msg=None,
    ) -> None:
        if not thinking_msg:
            thinking_msg = await message.reply_text("🤔 Thinking...")

        try:
            system   = self._engine.build_system_prompt()
            enriched = self._engine.build_user_turn(user_id, user_text)
            response = await self._ollama.chat(system, enriched)

            # Apaga o "Thinking..." antes de responder
            try:
                await thinking_msg.delete()
            except Exception:
                pass  # mensagem pode ter sumido — não é erro crítico

            if reply_as_voice:
                try:
                    voice_bytes = self._audio.synthesize(response)
                    await message.reply_voice(
                        voice      = voice_bytes,
                        caption    = response[:900],
                        parse_mode = "Markdown",
                    )
                except Exception as tts_exc:
                    # TTS falhou: cai graciosamente para texto
                    logger.error("TTS failed, falling back to text: %s", tts_exc)
                    await message.reply_text(
                        f"⚠️ _(Audio unavailable — Piper error)_\n\n{response}",
                        parse_mode="Markdown",
                    )
            else:
                await message.reply_text(response, parse_mode="Markdown")

        except Exception as exc:
            logger.error("_process failed: %s", exc)
            # Tenta editar; se falhar, envia nova mensagem
            try:
                await thinking_msg.edit_text(f"⚠️ Error: `{type(exc).__name__}`. Try again!")
            except Exception:
                await message.reply_text(f"⚠️ Error: `{type(exc).__name__}`. Try again!")
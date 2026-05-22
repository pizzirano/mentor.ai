"""
Ponto de entrada.
Responsabilidade única: instanciar dependências e iniciar o polling.
Nenhuma lógica de domínio ou infra aqui — apenas montagem (Composition Root).
"""

from telegram.ext import Application, CommandHandler, MessageHandler, filters

from .config import load_settings
from .domain.student_profile import StudentProfile
from .domain.mentor_engine import MentorEngine
from .infra.ollama_client import OllamaClient
from .infra.audio_pipeline import AudioPipeline
from .infra.telegram_handlers import TelegramHandlers


def main() -> None:
    cfg = load_settings()

    # ── Instanciar dependências (Dependency Injection manual) ─────────────
    profile  = StudentProfile()
    engine   = MentorEngine(profile)
    ollama   = OllamaClient(cfg)
    audio    = AudioPipeline(cfg)
    handlers = TelegramHandlers(engine, ollama, audio)

    # ── Montar o Application do Telegram ──────────────────────────────────
    app = (
        Application.builder()
        .token(cfg.telegram_token)
        # Long polling: sem servidor web, sem Webhooks, sem Cloudflare
        # Telegram mantém uma conexão HTTP aberta aguardando updates
        # Ideal para redes domésticas / mini PC sem IP público fixo
        .build()
    )

    app.add_handler(CommandHandler("start", handlers.on_start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handlers.on_text))
    app.add_handler(MessageHandler(filters.VOICE, handlers.on_voice))

    print("🤖 English Mentor Bot — Long Polling active")
    print(f"   Model : {cfg.ollama_model}")
    print(f"   Student: {profile.name} ({profile.level})")

    # run_polling() bloqueia aqui e processa updates em loop
    # drop_pending_updates=True: ignora mensagens enviadas enquanto o bot estava offline
    app.run_polling(
        allowed_updates=["message"],
        drop_pending_updates=True,
    )


if __name__ == "__main__":
    main()
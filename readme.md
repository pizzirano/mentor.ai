##Estrutura

english-mentor-bot/
├── docker-compose.yml
├── .env
└── bot/
    ├── Dockerfile
    ├── requirements.txt
    └── src/
        ├── main.py                    # Entry point + wiring
        ├── config.py                  # Settings centralizadas
        ├── domain/
        │   ├── student_profile.py     # Entidade do aluno (puro Python)
        │   └── mentor_engine.py       # Regras pedagógicas (puro Python)
        └── infra/
            ├── ollama_client.py       # Adapter LLM
            ├── audio_pipeline.py      # STT (Faster-Whisper) + TTS (Piper)
            └── telegram_handlers.py   # Handlers do Telegram


##┌─────────────────────────────────────────────────────────────┐
│                    run_polling() loop                       │
│                                                             │
│  [Voice message chega]                                      │
│       │                                                     │
│       ▼                                                     │
│  on_voice()  ──► download .ogg bytes                       │
│       │                                                     │
│       ▼                                                     │
│  AudioPipeline.transcribe()                                 │
│    .ogg ──ffmpeg──► .wav (16kHz mono)                      │
│    .wav ──Faster-Whisper tiny.en──► "I go to store today"  │
│       │                             ▲                       │
│       │                        ~3–5s em CPU i5              │
│       ▼                                                     │
│  MentorEngine.build_user_turn()                             │
│    → enriquece com contexto de sessão + tense flag         │
│       │                                                     │
│       ▼                                                     │
│  OllamaClient.chat()  [llama3.2:1b]                        │
│    → "✅ Good try! 📝 We say 'I went to the store'..."    │
│       │                         ▲                           │
│       │                    ~15–25s em CPU                   │
│       ▼                                                     │
│  AudioPipeline.synthesize()                                 │
│    texto ──Piper amy-medium──► .wav                        │
│    .wav ──ffmpeg opus──► .ogg                              │
│       │                   ▲                                 │
│       │              ~0.5–1s em CPU                         │
│       ▼                                                     │
│  reply_voice() → Telegram envia áudio ao Luis              │
└─────────────────────────────────────────────────────────────┘

Latência total estimada (CPU i5, llama3.2:1b):
  STT  : 3–5s  │ TTS  : ~1s  │ LLM  : 15–25s  │ TOTAL: ~20–30s

##Comandos de Setup

### 1. Baixar modelo Ollama
docker compose up -d ollama
docker exec mentor_ollama ollama pull llama3.2:1b

# 2. Baixar voz do Piper (execute UMA vez, fora do container)
mkdir -p bot/models/piper
cd bot/models/piper
wget https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/medium/en_US-amy-medium.onnx
wget https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/medium/en_US-amy-medium.onnx.json

# 3. Subir o bot
cd ../../..
docker compose up -d bot

# 4. Logs em tempo real
docker compose logs -f bot

##Baixar modelos de voz comando win

mkdir bot\models\piper -Force; curl.exe -L -o bot\models\piper\en_US-amy-medium.onnx https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/medium/en_US-amy-medium.onnx; curl.exe -L -o bot\models\piper\en_US-amy-medium.onnx.json https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/medium/en_US-amy-medium.onnx.json

## 5. Comandos uteis, fazer uma makefile deles 

docker exec -it mentor_ollama ollama list

docker exec -it mentor_ollama ollama pull llama3.2:1b

docker logs -f mentor_bot

docker logs mentor_ollama

ollama list

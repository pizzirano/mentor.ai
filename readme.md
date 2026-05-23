# 🤖 English Mentor Bot

<p align="center">
  <strong>AI English Tutor for Telegram with fully local processing</strong><br/>
  Conversação em inglês com IA, STT e TTS executando 100% local via Docker.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-blue.svg">
  <img src="https://img.shields.io/badge/Docker-Compose-blue">
  <img src="https://img.shields.io/badge/Ollama-Local%20LLM-green">
  <img src="https://img.shields.io/badge/Telegram-Bot-26A5E4">
  <img src="https://img.shields.io/badge/License-MIT-yellow">
</p>

---

## 📖 Sobre o Projeto

O **English Mentor Bot** é um assistente conversacional para Telegram criado para ajudar estudantes a praticarem inglês por voz de forma **natural, assíncrona e interativa**.

O diferencial do projeto é sua arquitetura **100% On-Premise**, priorizando **privacidade**, **baixo custo operacional** e **processamento local**.

Todo o pipeline executa diretamente no hardware do usuário:

- 🧠 **LLM Local** via Ollama
- 🎙️ **Speech-to-Text** com Faster-Whisper
- 🔊 **Text-to-Speech** usando Piper
- 🐳 Infraestrutura totalmente containerizada com Docker

Nenhuma API paga ou serviço externo é necessário.

---

# ✨ Funcionalidades

### 🗣️ Conversação por Voz

O usuário envia mensagens de áudio (`.ogg`) no Telegram e recebe respostas faladas automaticamente.

### 🧠 Mentor Pedagógico Inteligente

O bot não apenas responde:

- Corrige tempos verbais
- Sugere melhorias
- Explica erros
- Mantém contexto do estudante
- Adapta feedback pedagógico

Modelo utilizado:

- `llama3.2:1b`
- Execução local via Ollama

### 🎙️ Speech-to-Text (STT)

Conversão de voz → texto usando:

- Faster-Whisper (`tiny.en`)
- Execução otimizada para CPU

### 🔊 Síntese de Voz (Tiper TTS)

Geração de áudio natural utilizando:

- Piper TTS
- Voz: `en_US-amy-medium`

### 📈 Perfil do Estudante

Arquitetura preparada para:

- Histórico de conversação
- Nível do aluno
- Contexto pedagógico
- Evolução futura

---

# 🏗️ Arquitetura

```text
Telegram
    ↓
Telegram Bot
    ↓
Audio Pipeline
(STT / TTS)
    ↓
Mentor Engine
(Regras pedagógicas)
    ↓
Ollama Client
(llama3.2:1b)
```

---

# 📊 Fluxo de Processamento

```mermaid
sequenceDiagram
    autonumber

    actor User as Usuário
    participant TG as Telegram Bot
    participant AP as AudioPipeline
    participant ME as MentorEngine
    participant OC as OllamaClient

    User->>TG: Envia áudio (.ogg)

    TG->>AP: Transcrição STT
    AP-->>TG: Texto processado

    TG->>ME: Contexto pedagógico
    ME-->>TG: Prompt estruturado

    TG->>OC: Consulta LLM
    OC-->>TG: Resposta pedagógica

    TG->>AP: Gerar TTS
    AP-->>TG: Áudio .ogg

    TG->>User: Resposta falada
```

**Latência estimada (CPU):**

| Etapa | Tempo |
|---|---|
| STT | 3–5s |
| LLM | 15–25s |
| TTS | 0.5–1s |
| Total | ~20–30s |

---

# 📁 Estrutura do Projeto

```text
english-mentor-bot/
│
├── docker-compose.yml
├── .env
│
└── bot/
    ├── Dockerfile
    ├── requirements.txt
    │
    └── src/
        │
        ├── main.py
        ├── config.py
        │
        ├── domain/
        │   ├── student_profile.py
        │   └── mentor_engine.py
        │
        └── infra/
            ├── ollama_client.py
            ├── audio_pipeline.py
            └── telegram_handlers.py
```

---

# ⚙️ Tecnologias

| Categoria | Stack |
|---|---|
| Linguagem | Python 3.11+ |
| Bot | python-telegram-bot |
| LLM | Ollama |
| Modelo | llama3.2:1b |
| STT | Faster-Whisper |
| TTS | Piper |
| Áudio | FFmpeg |
| Infra | Docker Compose |

---

# 🚀 Instalação

## 1. Clonar projeto

```bash
git clone https://github.com/SEU_USUARIO/english-mentor-bot.git

cd english-mentor-bot
```

---

## 2. Subir Ollama

```bash
docker compose up -d ollama
```

Baixar modelo:

```bash
docker exec mentor_ollama ollama pull llama3.2:1b
```

---

## 3. Baixar voz Piper

Linux:

```bash
mkdir -p bot/models/piper

cd bot/models/piper

wget https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/medium/en_US-amy-medium.onnx

wget https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/medium/en_US-amy-medium.onnx.json
```

Windows PowerShell:

```powershell
mkdir bot\models\piper -Force

curl.exe -L `
-o bot\models\piper\en_US-amy-medium.onnx `
https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/medium/en_US-amy-medium.onnx

curl.exe -L `
-o bot\models\piper\en_US-amy-medium.onnx.json `
https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/medium/en_US-amy-medium.onnx.json
```

---

## 4. Executar Bot

```bash
docker compose up -d bot
```

Logs:

```bash
docker compose logs -f bot
```

---

# 🛠️ Comandos Úteis

Listar modelos instalados:

```bash
docker exec -it mentor_ollama ollama list
```

Baixar novamente o modelo:

```bash
docker exec -it mentor_ollama ollama pull llama3.2:1b
```

Logs do bot:

```bash
docker logs -f mentor_bot
```

Logs Ollama:

```bash
docker logs -f mentor_ollama
```

---

# 🔗 Documentação de Apoio

- Ollama → https://ollama.com
- Piper → https://github.com/rhasspy/piper
- Faster Whisper → https://github.com/SYSTRAN/faster-whisper
- Anki → https://docs.ankiweb.net/intro.html

---

# 🗺️ Roadmap

## 🟨 Fase 2 — Integração com Anki

- [ ] Integração AnkiConnect
- [ ] Geração automática de flashcards
- [ ] Exportação `.apkg`
- [ ] Comando `/anki`

---

## 🟧 Fase 3 — Recursos Avançados

- [ ] Métricas de pronúncia
- [ ] Ajuste dinâmico de temperatura
- [ ] Dashboard `/stats`
- [ ] Histórico de aprendizado
- [ ] Métricas de evolução

---

# 🔒 Privacidade

O projeto foi projetado seguindo abordagem **Local First**:

✅ Sem APIs pagas  
✅ Sem serviços externos  
✅ Sem envio de voz para nuvem  
✅ Processamento local  
✅ Execução totalmente offline

---

# 📄 Licença

Distribuído sob licença MIT.

```
MIT License
Copyright (c) 2026
```

---

<p align="center">
Feito com ❤️ para aprendizado de inglês usando IA local
</p>
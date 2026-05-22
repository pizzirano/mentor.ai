FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .

# Instala tudo ANTES de tentar importar o WhisperModel
RUN pip install --no-cache-dir -r requirements.txt

# Agora o 'requests' já existe, o download funciona
RUN python -c "from faster_whisper import WhisperModel; WhisperModel('tiny.en', device='cpu', compute_type='int8')"

COPY src/ ./src/
CMD ["python", "-m", "src.main"]
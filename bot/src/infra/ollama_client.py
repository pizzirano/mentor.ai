import asyncio
import logging
import httpx
from ..config import Settings

logger = logging.getLogger(__name__)


class OllamaClient:
    """Adapter for Ollama with simple retry/backoff and detailed logging.

    Keeps the same interface: `async def chat(system, user) -> str`.
    """

    def __init__(self, cfg: Settings) -> None:
        self._url = f"{cfg.ollama_url}/api/chat"
        self._model = cfg.ollama_model
        self._max_retries = 5
        self._base_backoff = 1.0

    async def chat(self, system: str, user: str) -> str:
        attempt = 0
        payload = {
            "model": self._model,
            "stream": False,
            "options": {
                "num_ctx": 2048,
                "temperature": 0.72,
                "repeat_penalty": 1.1,
            },
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }

        async with httpx.AsyncClient(timeout=180.0) as client:
            while True:
                attempt += 1
                try:
                    logger.debug("POST %s (attempt %d) payload=%s", self._url, attempt, payload)
                    r = await client.post(self._url, json=payload)
                except httpx.RequestError as exc:
                    logger.warning("Request error to %s: %s (attempt %d)", self._url, exc, attempt)
                    if attempt >= self._max_retries:
                        raise
                    await asyncio.sleep(self._base_backoff * (2 ** (attempt - 1)))
                    continue

                # Log status and body for diagnostics
                if r.status_code >= 400:
                    logger.error("Ollama error URL=%s status=%s body=%s", self._url, r.status_code, r.text)

                # Retry on server-side errors
                if r.status_code >= 500:
                    if attempt >= self._max_retries:
                        r.raise_for_status()
                    await asyncio.sleep(self._base_backoff * (2 ** (attempt - 1)))
                    continue

                # Non-successful client error: raise with body for easier debugging
                if not r.is_success:
                    r.raise_for_status()

                try:
                    return r.json()["message"]["content"]
                except Exception:
                    logger.exception("Failed to parse Ollama response JSON: %s", r.text)
                    raise
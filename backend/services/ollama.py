import httpx
from config import settings

FALLBACK_URLS = [
    settings.ollama_url,
    "http://tower.local:8083",
]


class OllamaClient:
    def __init__(self):
        self.default_model = settings.ollama_model

    async def generate(self, prompt: str, system: str | None = None,
                       model: str | None = None) -> str | None:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        return await self._chat(messages, model)

    async def chat(self, messages: list[dict], system: str | None = None,
                   model: str | None = None) -> str | None:
        full = []
        if system:
            full.append({"role": "system", "content": system})
        full.extend(messages)
        return await self._chat(full, model)

    async def _chat(self, messages: list[dict], model: str | None = None) -> str | None:
        payload = {
            "model": model or self.default_model,
            "messages": messages,
            "stream": False,
        }
        urls = list(dict.fromkeys(FALLBACK_URLS))  # deduplicate while preserving order
        for url in urls:
            try:
                async with httpx.AsyncClient(timeout=120.0) as client:
                    r = await client.post(f"{url}/v1/chat/completions", json=payload)
                    r.raise_for_status()
                    return r.json()["choices"][0]["message"]["content"]
            except Exception:
                continue
        return None  # all endpoints failed — callers treat None as no AI

    async def list_models(self) -> list[str]:
        for url in list(dict.fromkeys(FALLBACK_URLS)):
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    r = await client.get(f"{url}/v1/models")
                    r.raise_for_status()
                    return [m["id"] for m in r.json().get("data", [])]
            except Exception:
                continue
        return []


ollama = OllamaClient()

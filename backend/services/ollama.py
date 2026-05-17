import httpx
from config import settings


class OllamaClient:
    def __init__(self):
        self.base_url = settings.ollama_url
        self.default_model = settings.ollama_model

    async def generate(self, prompt: str, system: str | None = None,
                       model: str | None = None) -> str:
        payload: dict = {
            "model": model or self.default_model,
            "prompt": prompt,
            "stream": False,
        }
        if system:
            payload["system"] = system

        async with httpx.AsyncClient(timeout=120.0) as client:
            r = await client.post(f"{self.base_url}/api/generate", json=payload)
            r.raise_for_status()
            return r.json()["response"]

    async def chat(self, messages: list[dict], system: str | None = None,
                   model: str | None = None) -> str:
        payload: dict = {
            "model": model or self.default_model,
            "messages": messages,
            "stream": False,
        }
        if system:
            payload["system"] = system

        async with httpx.AsyncClient(timeout=120.0) as client:
            r = await client.post(f"{self.base_url}/api/chat", json=payload)
            r.raise_for_status()
            return r.json()["message"]["content"]

    async def list_models(self) -> list[str]:
        async with httpx.AsyncClient(timeout=10.0) as client:
            r = await client.get(f"{self.base_url}/api/tags")
            r.raise_for_status()
            return [m["name"] for m in r.json().get("models", [])]


ollama = OllamaClient()

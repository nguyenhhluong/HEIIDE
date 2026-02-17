import httpx
import logging
from typing import Optional
from app.core.config import settings

logger = logging.getLogger(__name__)


class AIClient:
    """Client for forwarding AI API requests."""

    PROVIDERS = {
        "openai": "https://api.openai.com/v1",
        "anthropic": "https://api.anthropic.com/v1",
        "google": "https://generativelanguage.googleapis.com/v1",
        "deepseek": "https://api.deepseek.com/v1",
    }

    def __init__(self):
        self.clients = {}

    def _get_client(self, provider: str) -> httpx.AsyncClient:
        """Get or create HTTP client for provider."""
        if provider not in self.clients:
            base_url = self.PROVIDERS.get(provider)
            if not base_url:
                raise ValueError(f"Unknown provider: {provider}")

            headers = {}
            if provider == "openai":
                headers["Authorization"] = f"Bearer {settings.OPENAI_API_KEY}"
            elif provider == "anthropic":
                headers["x-api-key"] = settings.ANTHROPIC_API_KEY
            elif provider == "deepseek":
                headers["Authorization"] = f"Bearer {settings.DEEPSEEK_API_KEY}"

            self.clients[provider] = httpx.AsyncClient(
                base_url=base_url,
                headers=headers,
                timeout=120.0
            )

        return self.clients[provider]

    async def call_openai(
        self,
        endpoint: str,
        method: str = "POST",
        json_data: Optional[dict] = None,
        params: Optional[dict] = None
    ) -> dict:
        """Call OpenAI API."""
        client = self._get_client("openai")

        if method == "POST":
            response = await client.post(endpoint, json=json_data)
        else:
            response = await client.get(endpoint, params=params)

        response.raise_for_status()
        return response.json()

    async def call_anthropic(
        self,
        endpoint: str,
        json_data: Optional[dict] = None
    ) -> dict:
        """Call Anthropic API."""
        client = self._get_client("anthropic")
        response = await client.post(endpoint, json=json_data)
        response.raise_for_status()
        return response.json()

    async def call_deepseek(
        self,
        endpoint: str,
        json_data: Optional[dict] = None
    ) -> dict:
        """Call DeepSeek API."""
        client = self._get_client("deepseek")
        response = await client.post(endpoint, json=json_data)
        response.raise_for_status()
        return response.json()

    async def close(self):
        """Close all HTTP clients."""
        for client in self.clients.values():
            await client.aclose()


ai_client = AIClient()

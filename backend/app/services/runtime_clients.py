from typing import Any, Dict

import httpx

from backend.app.config.model_catalog import ModelProfile
from backend.app.config.settings import Settings
from backend.app.schemas.generation import RuntimeGenerationResult
from backend.app.utils.errors import RuntimeUnavailableError


class BaseRuntimeClient:
    provider_name = "base"

    def __init__(self, settings: Settings):
        self.settings = settings

    async def generate(self, prompt: str, model_profile: ModelProfile, params: Dict[str, Any]) -> RuntimeGenerationResult:
        raise NotImplementedError

    async def healthcheck(self) -> Dict[str, Any]:
        raise NotImplementedError


class LlamaCppRuntimeClient(BaseRuntimeClient):
    provider_name = "llama_cpp"

    async def generate(self, prompt: str, model_profile: ModelProfile, params: Dict[str, Any]) -> RuntimeGenerationResult:
        chat_payload = {
            "model": model_profile.provider_model_name,
            "messages": params["messages"],
            "max_tokens": params["max_tokens"],
            "temperature": params["temperature"],
            "top_p": params["top_p"],
            "stream": False,
        }
        chat_url = f"{self.settings.llama_cpp_base_url.rstrip('/')}/v1/chat/completions"
        completion_payload = {
            "prompt": prompt,
            "n_predict": params["max_tokens"],
            "temperature": params["temperature"],
            "top_p": params["top_p"],
            "stream": False,
        }
        completion_url = f"{self.settings.llama_cpp_base_url.rstrip('/')}/completion"

        try:
            async with httpx.AsyncClient(timeout=self.settings.request_timeout_seconds) as client:
                response = await client.post(chat_url, json=chat_payload)
                response.raise_for_status()
                data = response.json()
                text = self._extract_chat_text(data)
                if text:
                    return RuntimeGenerationResult(text=text, provider=self.provider_name, raw_response=data)

                fallback_response = await client.post(completion_url, json=completion_payload)
                fallback_response.raise_for_status()
        except httpx.HTTPError as exc:
            raise RuntimeUnavailableError(
                "llama.cpp server недоступен. Проверьте URL, запуск server mode и наличие загруженной instruct GGUF-модели."
            ) from exc

        data = fallback_response.json()
        text = data.get("content") or data.get("response") or ""
        if not text:
            raise RuntimeUnavailableError("llama.cpp server вернул пустой ответ.")
        return RuntimeGenerationResult(text=text.strip(), provider=self.provider_name, raw_response=data)

    async def healthcheck(self) -> Dict[str, Any]:
        url = f"{self.settings.llama_cpp_base_url.rstrip('/')}/health"
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url)
                response.raise_for_status()
        except httpx.HTTPError as exc:
            raise RuntimeUnavailableError(
                "llama.cpp server не отвечает. Запустите `llama-server` и убедитесь, что он слушает ожидаемый порт."
            ) from exc
        return response.json() if response.content else {"status": "ok"}

    def _extract_chat_text(self, data: Dict[str, Any]) -> str:
        choices = data.get("choices") or []
        if not choices:
            return ""
        message = choices[0].get("message") or {}
        content = message.get("content") or ""
        return content.strip()


class OllamaRuntimeClient(BaseRuntimeClient):
    provider_name = "ollama"

    async def generate(self, prompt: str, model_profile: ModelProfile, params: Dict[str, Any]) -> RuntimeGenerationResult:
        payload = {
            "model": model_profile.provider_model_name,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": params["temperature"],
                "top_p": params["top_p"],
                "num_predict": params["max_tokens"],
            },
        }
        url = f"{self.settings.ollama_base_url.rstrip('/')}/api/generate"
        try:
            async with httpx.AsyncClient(timeout=self.settings.request_timeout_seconds) as client:
                response = await client.post(url, json=payload)
                response.raise_for_status()
        except httpx.HTTPError as exc:
            raise RuntimeUnavailableError(
                "Ollama недоступен. Проверьте `OLLAMA_BASE_URL` и наличие нужной модели в локальном каталоге Ollama."
            ) from exc

        data = response.json()
        text = data.get("response") or ""
        if not text:
            raise RuntimeUnavailableError("Ollama вернул пустой ответ.")
        return RuntimeGenerationResult(text=text.strip(), provider=self.provider_name, raw_response=data)

    async def healthcheck(self) -> Dict[str, Any]:
        url = f"{self.settings.ollama_base_url.rstrip('/')}/api/tags"
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url)
                response.raise_for_status()
        except httpx.HTTPError as exc:
            raise RuntimeUnavailableError("Ollama не отвечает. Запустите сервис Ollama или переключитесь обратно на llama.cpp.") from exc
        return response.json()



def create_runtime_client(settings: Settings) -> BaseRuntimeClient:
    if settings.runtime_provider == "llama_cpp":
        return LlamaCppRuntimeClient(settings)
    if settings.runtime_provider == "ollama":
        return OllamaRuntimeClient(settings)
    raise RuntimeUnavailableError(f"Unsupported runtime provider: {settings.runtime_provider}")

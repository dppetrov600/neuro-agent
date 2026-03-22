import httpx
import pytest

from backend.app.config.settings import Settings
from backend.app.dependencies import get_generation_service
from backend.app.main import app
from backend.app.schemas.generation import RuntimeGenerationResult
from backend.app.services.generation_service import GenerationService
from backend.app.services.prompt_builder import PromptBuilder
from backend.app.services.runtime_clients import BaseRuntimeClient


class FakeRuntimeClient(BaseRuntimeClient):
    provider_name = "llama_cpp"

    async def generate(self, prompt: str, model_profile, params):
        return RuntimeGenerationResult(
            text=f"Сгенерировано: {model_profile.profile}",
            provider=self.provider_name,
            raw_response={"content": "ok"},
        )

    async def healthcheck(self):
        return {"status": "ok"}


settings = Settings(
    runtime_provider="llama_cpp",
    default_model_profile="qwen3-4b-q4km",
    active_model_profile="qwen3-4b-q4km",
    default_max_tokens=512,
    default_temperature=0.7,
    default_top_p=0.9,
    default_n_ctx=2048,
)
service = GenerationService(settings=settings, runtime_client=FakeRuntimeClient(settings), prompt_builder=PromptBuilder())


async def override_generation_service():
    return service


app.dependency_overrides[get_generation_service] = override_generation_service

@pytest.mark.anyio
async def test_health_endpoint() -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["runtime_ready"] is True


@pytest.mark.anyio
async def test_generate_endpoint_smoke() -> None:
    request_payload = {
        "topic": "Локальная генерация текста",
        "genre": "статья",
        "style": "понятный",
        "tone": "нейтральный",
        "audience": "студенты",
        "language": "ru",
        "length": "medium",
        "keywords": ["CPU", "llama.cpp"],
        "constraints": ["Без списков"],
        "model_profile": "qwen3-4b-q4km",
    }
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/generate", json=request_payload)

    assert response.status_code == 200
    payload = response.json()
    assert payload["provider"] == "llama_cpp"
    assert payload["model_profile"] == "qwen3-4b-q4km"
    assert payload["generated_text"].startswith("Сгенерировано")


@pytest.mark.anyio
async def test_generate_file_endpoint_smoke() -> None:
    request_payload = {
        "topic": "Скачать текст",
        "genre": "заметка",
        "style": "краткий",
        "tone": "нейтральный",
        "audience": "пользователь",
        "language": "ru",
        "length": "short"
    }

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/generate_file", json=request_payload)

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    assert "attachment; filename=" in response.headers["content-disposition"]

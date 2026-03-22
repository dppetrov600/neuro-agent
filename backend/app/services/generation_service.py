from typing import Any, Dict, List

from backend.app.config.model_catalog import get_model_profile, list_model_profiles
from backend.app.config.settings import Settings
from backend.app.schemas.generation import GenerationRequest, GenerationResponse
from backend.app.schemas.health import HealthResponse
from backend.app.schemas.models import ModelProfileResponse, ModelsListResponse
from backend.app.services.prompt_builder import PromptBuilder
from backend.app.services.runtime_clients import BaseRuntimeClient
from backend.app.utils.errors import ModelSelectionError


class GenerationService:
    def __init__(self, settings: Settings, runtime_client: BaseRuntimeClient, prompt_builder: PromptBuilder | None = None):
        self.settings = settings
        self.runtime_client = runtime_client
        self.prompt_builder = prompt_builder or PromptBuilder()

    async def health(self) -> HealthResponse:
        warnings: List[str] = []
        try:
            await self.runtime_client.healthcheck()
            runtime_ready = True
            detail = None
            status = "ok"
        except Exception as exc:
            runtime_ready = False
            detail = str(exc)
            status = "degraded"
            warnings.append(
                "Model runtime недоступен. Backend работает, но генерация текста начнет отвечать ошибкой до запуска llama.cpp/Ollama."
            )

        runtime_url = (
            self.settings.llama_cpp_base_url
            if self.settings.runtime_provider == "llama_cpp"
            else self.settings.ollama_base_url
        )
        return HealthResponse(
            status=status,
            app_name=self.settings.app_name,
            runtime_provider=self.settings.runtime_provider,
            runtime_ready=runtime_ready,
            runtime_url=runtime_url,
            active_model_profile=self.settings.active_model_profile,
            warnings=warnings,
            detail=detail,
        )

    def list_models(self) -> ModelsListResponse:
        items = []
        for profile in list_model_profiles():
            items.append(
                ModelProfileResponse(
                    profile=profile.profile,
                    label=profile.label,
                    family=profile.family,
                    quantization=profile.quantization,
                    provider_model_name=profile.provider_model_name,
                    recommended_ram=profile.recommended_ram,
                    description=profile.description,
                    default_max_tokens=profile.default_max_tokens,
                    requires_runtime_restart=self.settings.runtime_provider == "llama_cpp",
                    is_default=profile.profile == self.settings.default_model_profile,
                    is_active=profile.profile == self.settings.active_model_profile,
                    is_low_memory=profile.is_low_memory,
                )
            )

        return ModelsListResponse(
            provider=self.settings.runtime_provider,
            active_model_profile=self.settings.active_model_profile,
            default_model_profile=self.settings.default_model_profile,
            items=items,
        )

    async def generate(self, request: GenerationRequest) -> GenerationResponse:
        profile_name = request.model_profile or self.settings.default_model_profile
        profile = get_model_profile(profile_name)

        warnings: List[str] = []
        if self.settings.runtime_provider == "llama_cpp" and profile.profile != self.settings.active_model_profile:
            raise ModelSelectionError(
                "Для llama.cpp выбран профиль, который не совпадает с активным runtime. Перезапустите llama.cpp server с нужной GGUF-моделью и обновите ACTIVE_MODEL_PROFILE в .env."
            )
        if self.settings.runtime_provider == "ollama":
            warnings.append("Ollama используется только как fallback. Для ВКР-демонстрации основной сценарий должен оставаться на llama.cpp.")

        generation_params = self._resolve_generation_params(profile, request)
        final_prompt = self.prompt_builder.build(request)
        generation_params["messages"] = self.prompt_builder.build_messages(request)
        runtime_result = await self.runtime_client.generate(final_prompt, profile, generation_params)

        return GenerationResponse(
            generated_text=runtime_result.text,
            final_prompt=final_prompt,
            model_name=profile.label,
            model_profile=profile.profile,
            provider=runtime_result.provider,
            generation_params=generation_params,
            warnings=warnings,
        )

    def _resolve_generation_params(self, profile: Any, request: GenerationRequest) -> Dict[str, Any]:
        return {
            "max_tokens": request.max_tokens or min(profile.default_max_tokens, self.settings.default_max_tokens),
            "temperature": request.temperature if request.temperature is not None else self.settings.default_temperature,
            "top_p": request.top_p if request.top_p is not None else self.settings.default_top_p,
            "n_ctx": self.settings.default_n_ctx,
        }

from backend.app.config.settings import Settings, get_settings
from backend.app.services.generation_service import GenerationService
from backend.app.services.prompt_builder import PromptBuilder
from backend.app.services.runtime_clients import create_runtime_client


def get_generation_service() -> GenerationService:
    settings: Settings = get_settings()
    return GenerationService(
        settings=settings,
        runtime_client=create_runtime_client(settings),
        prompt_builder=PromptBuilder(),
    )

from backend.app.schemas.generation import GenerationRequest, OutputFormat, PromptTemplate
from backend.app.services.prompt_builder import PromptBuilder


def test_prompt_builder_contains_all_core_fields() -> None:
    builder = PromptBuilder()
    payload = GenerationRequest(
        topic="Локальный ИИ-агент для генерации текста",
        genre="академическая статья",
        style="структурированный",
        tone="деловой",
        audience="преподаватели и студенты",
        language="ru",
        length="1200 слов",
        keywords=["llama.cpp", "FastAPI"],
        constraints=["Не использовать жаргон"],
        prompt_template=PromptTemplate.academic,
        output_format=OutputFormat.markdown,
    )

    prompt = builder.build(payload)

    assert "академично" in prompt
    assert "Тема: Локальный ИИ-агент для генерации текста" in prompt
    assert "Ключевые слова: llama.cpp, FastAPI" in prompt
    assert "Markdown" in prompt

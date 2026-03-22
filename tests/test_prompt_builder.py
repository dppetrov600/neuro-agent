from backend.app.schemas.generation import GenerationRequest, OutputFormat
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
        prompt_template="academic",
        output_format=OutputFormat.markdown,
    )

    prompt = builder.build(payload)

    assert "академично" in prompt
    assert "Тема: Локальный ИИ-агент для генерации текста" in prompt
    assert "Ключевые слова: llama.cpp, FastAPI" in prompt
    assert "Markdown" in prompt


def test_prompt_builder_supports_custom_template_text() -> None:
    builder = PromptBuilder()
    payload = GenerationRequest(
        topic="История с мемами",
        genre="эссе",
        style="разговорный",
        tone="ироничный",
        audience="студенты",
        language="ru",
        length="long",
        keywords=["сигма", "амогус"],
        constraints=["Без служебных тегов"],
        prompt_template="пиши как ироничный рассказчик без XML и псевдо-ошибок",
    )

    prompt = builder.build(payload)

    assert "ироничный рассказчик" in prompt
    assert "не валидируй" in prompt.lower()

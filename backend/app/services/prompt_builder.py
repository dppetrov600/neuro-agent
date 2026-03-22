from textwrap import dedent

from backend.app.schemas.generation import GenerationRequest, OutputFormat, PromptTemplate


_TEMPLATE_INSTRUCTIONS = {
    PromptTemplate.neutral: "Пиши нейтрально, ясно и без лишней экспрессии.",
    PromptTemplate.academic: "Пиши академично: логичная структура, точные формулировки, терминологическая аккуратность.",
    PromptTemplate.marketing: "Пиши убедительно и практично, но без агрессивной рекламы и клише.",
    PromptTemplate.official: "Пиши официально, делово и нормативно, избегая разговорных оборотов.",
    PromptTemplate.creative: "Пиши выразительно и оригинально, сохраняя читаемость и целостность текста.",
}


class PromptBuilder:
    def build(self, request: GenerationRequest) -> str:
        system_prompt = self._build_system_prompt(request)
        user_prompt = self._build_user_prompt(request)
        return f"<SYSTEM>\n{system_prompt}\n</SYSTEM>\n\n<USER>\n{user_prompt}\n</USER>"

    def _build_system_prompt(self, request: GenerationRequest) -> str:
        format_instruction = (
            "Верни только итоговый текст в Markdown без служебных комментариев."
            if request.output_format == OutputFormat.markdown
            else "Верни только итоговый текст в plain text без служебных комментариев."
        )
        return dedent(
            f"""
            Ты локальный ИИ-агент для генерации текста.
            {_TEMPLATE_INSTRUCTIONS[request.prompt_template]}
            Учитывай стиль, тон, целевую аудиторию и язык запроса.
            Естественно вплетай ключевые слова, не превращая текст в список.
            Соблюдай заявленный объем и ограничения пользователя.
            {format_instruction}
            """
        ).strip()

    def _build_user_prompt(self, request: GenerationRequest) -> str:
        keywords = ", ".join(request.keywords) if request.keywords else "не заданы"
        constraints = "; ".join(request.constraints) if request.constraints else "нет дополнительных ограничений"
        return dedent(
            f"""
            Подготовь текст по следующим параметрам:
            - Тема: {request.topic}
            - Жанр / тип текста: {request.genre}
            - Стиль: {request.style}
            - Тон: {request.tone}
            - Целевая аудитория: {request.audience}
            - Язык: {request.language}
            - Объем: {request.length}
            - Ключевые слова: {keywords}
            - Дополнительные ограничения: {constraints}
            """
        ).strip()

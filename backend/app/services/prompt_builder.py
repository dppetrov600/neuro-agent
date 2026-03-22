from textwrap import dedent

from backend.app.schemas.generation import GenerationRequest, OutputFormat


_TEMPLATE_INSTRUCTIONS = {
    "neutral": "Пиши нейтрально, ясно и без лишней экспрессии.",
    "academic": "Пиши академично: логичная структура, точные формулировки, терминологическая аккуратность.",
    "marketing": "Пиши убедительно и практично, но без агрессивной рекламы и клише.",
    "official": "Пиши официально, делово и нормативно, избегая разговорных оборотов.",
    "creative": "Пиши выразительно и оригинально, сохраняя читаемость и целостность текста.",
}


class PromptBuilder:
    def build(self, request: GenerationRequest) -> str:
        system_prompt = self._build_system_prompt(request)
        user_prompt = self._build_user_prompt(request)
        return f"<SYSTEM>\n{system_prompt}\n</SYSTEM>\n\n<USER>\n{user_prompt}\n</USER>"

    def build_messages(self, request: GenerationRequest) -> list[dict[str, str]]:
        return [
            {"role": "system", "content": self._build_system_prompt(request)},
            {"role": "user", "content": self._build_user_prompt(request)},
        ]

    def _build_system_prompt(self, request: GenerationRequest) -> str:
        template_instruction = self._resolve_template_instruction(request.prompt_template)
        format_instruction = (
            "Верни только итоговый текст в Markdown без служебных комментариев."
            if request.output_format == OutputFormat.markdown
            else "Верни только итоговый текст в plain text без служебных комментариев."
        )
        return dedent(
            f"""
            Ты локальный ИИ-агент для генерации текста.
            {template_instruction}
            Учитывай стиль, тон, целевую аудиторию и язык запроса.
            Естественно вплетай ключевые слова, не превращая текст в список.
            Соблюдай заявленный объем и ограничения пользователя.
            Если пользователь указывает необычные слова, мемы, имена, сленг или неологизмы, воспринимай их как допустимую часть текста и не проверяй по словарям.
            Никогда не возвращай XML, HTML, псевдо-ошибки, теги вроде <ERROR>, сообщения о валидации или служебную разметку.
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
            - Шаблон prompt / творческая установка: {request.prompt_template}
            - Стиль: {request.style}
            - Тон: {request.tone}
            - Целевая аудитория: {request.audience}
            - Язык: {request.language}
            - Объем: {request.length}
            - Ключевые слова: {keywords}
            - Дополнительные ограничения: {constraints}
            Все ключевые слова считай допустимыми словами внутри текста. Не валидируй их и не отвечай сообщениями об ошибках.
            """
        ).strip()

    def _resolve_template_instruction(self, template_name: str) -> str:
        template_key = template_name.strip().lower()
        if template_key in _TEMPLATE_INSTRUCTIONS:
            return _TEMPLATE_INSTRUCTIONS[template_key]
        return f"Следуй этой пользовательской установке для текста: {template_name.strip()}."

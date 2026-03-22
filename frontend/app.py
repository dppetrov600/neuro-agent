from __future__ import annotations

import json
import os
from typing import Any, Dict, List

import httpx
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

BACKEND_BASE_URL = os.getenv("BACKEND_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
DEFAULT_MODEL_PROFILE = os.getenv("DEFAULT_MODEL_PROFILE", "qwen3-4b-q4km")
REQUEST_TIMEOUT = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "120"))

st.set_page_config(page_title="Neuro Agent", page_icon="N", layout="wide")

st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at top left, #f6f4eb 0%, #ece7d5 36%, #e7dcc2 100%);
    }
    h1, h2, h3 {
        font-family: Georgia, 'Times New Roman', serif;
        color: #1d2b24;
    }
    .card {
        padding: 1rem 1.25rem;
        border-radius: 16px;
        background: rgba(255, 251, 242, 0.75);
        border: 1px solid rgba(53, 68, 59, 0.12);
        box-shadow: 0 10px 30px rgba(55, 49, 33, 0.07);
        margin-bottom: 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def fetch_json(path: str) -> Dict[str, Any]:
    with httpx.Client(timeout=10.0) as client:
        response = client.get(f"{BACKEND_BASE_URL}{path}")
        response.raise_for_status()
        return response.json()


@st.cache_data(ttl=10)
def load_health() -> Dict[str, Any]:
    return fetch_json("/health")


@st.cache_data(ttl=30)
def load_models() -> Dict[str, Any]:
    return fetch_json("/models")


st.title("Neuro Agent")
st.caption("Локальный ИИ-агент для генерации текста по параметрам через FastAPI и llama.cpp")

left, right = st.columns([1.2, 2.0], gap="large")

with left:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Статус системы")
    try:
        health = load_health()
        status_text = "Готов к генерации" if health["runtime_ready"] else "Рантайм недоступен"
        st.metric("Состояние backend и рантайма", status_text, health["runtime_provider"])
        st.write(f"Активный профиль: `{health['active_model_profile']}`")
        st.write(f"Адрес рантайма: `{health['runtime_url']}`")
        if health.get("warnings"):
            for warning in health["warnings"]:
                st.warning(warning)
        if health.get("detail"):
            st.caption(health["detail"])
    except Exception as exc:
        st.error(f"Backend недоступен: {exc}")
        health = None
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Параметры")
    models_payload: Dict[str, Any] = {"items": []}
    try:
        models_payload = load_models()
        profile_options = {item["profile"]: item for item in models_payload["items"]}
    except Exception as exc:
        st.warning(f"Не удалось загрузить модели: {exc}")
        profile_options = {}

    with st.form("generation_form"):
        topic = st.text_input("Тема", value="Разработка локального ИИ-агента для генерации текста")
        genre = st.text_input("Жанр / тип текста", value="статья")
        prompt_template = st.text_input(
            "Шаблон промпта",
            value="academic",
            help="Можно указать стандартный шаблон вроде academic или написать собственную установку свободным текстом.",
        )
        style = st.text_input("Стиль", value="структурированный и понятный")
        tone = st.text_input("Тон", value="деловой")
        audience = st.text_input("Целевая аудитория", value="студенты и преподаватели")
        language = st.selectbox("Язык", ["ru", "en", "de"], index=0)
        length = st.text_input("Объем", value="medium")
        keywords = st.text_area("Ключевые слова", value="локальный ИИ, генерация текста, llama.cpp, FastAPI, Streamlit")
        constraints = st.text_area("Дополнительные ограничения", value="Не использовать разговорный стиль\nСохранять логичную структуру")
        output_format = st.selectbox(
            "Формат ответа",
            ["plain", "markdown"],
            index=0,
            format_func=lambda value: "Обычный текст" if value == "plain" else "Markdown",
        )
        catalog_default = models_payload.get("default_model_profile", DEFAULT_MODEL_PROFILE)
        available_profiles = list(profile_options) or [catalog_default]
        default_index = available_profiles.index(catalog_default) if catalog_default in available_profiles else 0
        model_profile = st.selectbox("Профиль модели", available_profiles, index=default_index)
        temperature = st.slider("Температура генерации", min_value=0.0, max_value=1.5, value=0.7, step=0.1)
        top_p = st.slider("Параметр top-p", min_value=0.1, max_value=1.0, value=0.9, step=0.05)
        max_tokens = st.slider("Максимум токенов", min_value=128, max_value=1024, value=512, step=64)
        submitted = st.form_submit_button("Сгенерировать текст", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with right:
    result_box = st.container()
    prompt_box = st.container()
    if submitted:
        payload = {
            "topic": topic,
            "genre": genre,
            "style": style,
            "tone": tone,
            "audience": audience,
            "language": language,
            "length": length,
            "keywords": [item.strip() for item in keywords.split(",") if item.strip()],
            "constraints": [line.strip() for line in constraints.splitlines() if line.strip()],
            "prompt_template": prompt_template,
            "output_format": output_format,
            "model_profile": model_profile,
            "temperature": temperature,
            "top_p": top_p,
            "max_tokens": max_tokens,
        }
        try:
            with st.spinner("Генерация выполняется..."):
                with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
                    response = client.post(f"{BACKEND_BASE_URL}/generate", json=payload)
                    response.raise_for_status()
                result = response.json()
            with result_box:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.subheader("Результат")
                st.write(f"Модель: `{result['model_name']}`")
                st.write(f"Провайдер: `{result['provider']}`")
                for warning in result.get("warnings", []):
                    st.warning(warning)
                st.code(result["generated_text"], language="markdown" if output_format == "markdown" else None)
                st.download_button(
                    "Скачать .txt",
                    data=result["generated_text"].encode("utf-8"),
                    file_name="generated_text.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
                st.caption("Результат показан в блоке кода Streamlit со встроенной кнопкой копирования.")
                st.markdown('</div>', unsafe_allow_html=True)
            with prompt_box:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.subheader("Итоговый промпт")
                st.code(result["final_prompt"], language="text")
                st.markdown("**Параметры генерации**")
                st.json(result["generation_params"], expanded=False)
                st.markdown('</div>', unsafe_allow_html=True)
        except httpx.HTTPStatusError as exc:
            detail = exc.response.text
            try:
                detail = exc.response.json().get("detail", detail)
            except json.JSONDecodeError:
                pass
            st.error(f"Ошибка backend: {detail}")
        except Exception as exc:
            st.error(f"Не удалось выполнить генерацию: {exc}")
    else:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Как использовать")
        st.write("1. Убедитесь, что backend запущен и видит рантайм.")
        st.write("2. Выберите профиль модели. Для llama.cpp смена профиля требует перезапуска рантайма.")
        st.write("3. Заполните параметры и отправьте запрос.")
        if models_payload.get("items"):
            st.markdown("**Доступные профили**")
            for item in models_payload["items"]:
                badge = "активный" if item["is_active"] else "доступен"
                st.write(f"- `{item['profile']}` [{badge}] - {item['description']}")
        st.markdown('</div>', unsafe_allow_html=True)

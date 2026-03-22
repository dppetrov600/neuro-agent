# Neuro Agent

Локальный ИИ-агент для генерации текста по заданным параметрам. Проект предназначен для ВКР и демонстрирует CPU-first запуск языковой модели на обычном ПК через связку `Streamlit -> FastAPI -> llama.cpp`.

## Цель проекта

Сделать понятный и воспроизводимый локальный сервис, который:

- принимает параметры генерации через веб-интерфейс и API;
- собирает итоговый промпт на основе шаблона и пользовательских ограничений;
- отправляет запрос в локально запущенный `llama.cpp server`;
- возвращает сгенерированный текст, итоговый промпт и метаданные генерации;
- позволяет скачать результат как `.txt` файл.

## Возможности системы

- backend на `FastAPI` с endpoint'ами `GET /health`, `GET /models`, `POST /generate`, `POST /generate_file`
- frontend на `Streamlit` с формой генерации и статусом рантайма
- отдельный модуль prompt engineering
- встроенный каталог профилей моделей
- работа через `llama.cpp` как основной runtime
- опциональный fallback на `Ollama`
- проверка готовности backend и model runtime
- smoke tests, не зависящие от реально поднятой модели

## Стек технологий

- Python 3.11+
- FastAPI
- Pydantic / pydantic-settings
- Streamlit
- httpx
- uvicorn
- llama.cpp
- pytest

## Архитектура проекта

Основной поток:

```text
Streamlit UI -> FastAPI backend -> llama.cpp server -> FastAPI backend -> Streamlit UI
```

Backend валидирует входные параметры, собирает промпт, вызывает рантайм и возвращает результат в UI или внешнему API-клиенту.

Подробнее архитектура описана в [ARCHITECTURE.md](/home/denis/neuro-agent/ARCHITECTURE.md).

## Структура репозитория

```text
.
├── backend/                  # FastAPI backend
├── frontend/                 # Streamlit UI
├── scripts/                  # Скрипты запуска и проверки окружения
├── examples/                 # Примеры API-запросов и ответов
├── docs/                     # Дополнительные материалы
├── tests/                    # Smoke tests
├── models/                   # Локальный каталог для GGUF-моделей
├── README.md
├── INSTALL_AND_RUN.md
├── PROJECT_STRUCTURE.md
├── REPOSITORY_REVIEW.md
├── ARCHITECTURE.md
├── .env.example
└── requirements.txt
```

Подробное описание назначения файлов находится в [PROJECT_STRUCTURE.md](/home/denis/neuro-agent/PROJECT_STRUCTURE.md).

## Системные требования

Рекомендуемая конфигурация:

- Linux, macOS или WSL2
- Python 3.11+
- около 8 ГБ RAM
- локально установленный или собранный `llama-server`
- GGUF-модель, скачанная пользователем отдельно

## Пошаговая установка

### 1. Клонирование и виртуальное окружение

```bash
git clone <repo-url>
cd neuro-agent
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Настройка переменных окружения

```bash
cp .env.example .env
```

Файл `.env.example` уже содержит минимальные значения для локального запуска backend и frontend.

### 3. Установка и запуск `llama.cpp`

Если `llama-server` уже установлен, достаточно проверить команду:

```bash
llama-server --help
```

Если нет, собери `llama.cpp` вручную:

```bash
git clone https://github.com/ggml-org/llama.cpp.git
cd llama.cpp
cmake -B build
cmake --build build -j
```

После этого бинарник обычно доступен по пути `build/bin/llama-server`.

## Как скачать или подключить модель

В репозиторий модели не включаются. Их нужно положить в каталог `models/` или использовать любой другой путь при запуске `llama-server`.

Проектовые профили в коде ориентированы на CPU-friendly Instruct-варианты:

- `qwen3-4b-q4km` - основной профиль
- `qwen2.5-3b-q4km` - low-memory fallback

При этом текущий runtime запускается не из каталога профилей backend, а из реального GGUF-файла, который укажет пользователь в команде `llama-server`.

Пример запуска с локальным GGUF-файлом:

```bash
llama-server \
  -m models/qwen3-4b-q4_k_m.gguf \
  --host 127.0.0.1 \
  --port 8080 \
  -c 2048 \
  -ngl 0
```

Если используешь другую модель, backend-код переписывать не нужно. Достаточно:

- запустить `llama-server` с нужным файлом;
- при необходимости обновить `ACTIVE_MODEL_PROFILE` в `.env`, если хочешь сохранить согласованность каталога профилей.

## Как запустить backend

```bash
source .venv/bin/activate
bash scripts/start_backend.sh
```

После запуска backend доступен по адресу:

```text
http://127.0.0.1:8000
```

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## Как запустить frontend / UI

```bash
source .venv/bin/activate
bash scripts/start_frontend.sh
```

Интерфейс будет доступен по адресу:

```text
http://127.0.0.1:8501
```

## Как запустить весь проект

```bash
bash scripts/check_env.sh
bash scripts/start_all.sh
```

Важно: `start_all.sh` не поднимает `llama.cpp` автоматически. Рантайм должен быть запущен отдельно и прозрачно для пользователя.

## Как пользоваться интерфейсом

1. Открой UI в браузере.
2. Убедись, что в блоке статуса backend и рантайм доступны.
3. Заполни поля темы, жанра, шаблона промпта, стиля, тона, аудитории и объёма.
4. При необходимости выбери профиль модели.
5. Нажми `Сгенерировать текст`.
6. Посмотри итоговый текст, использованный промпт и параметры генерации.
7. При необходимости скачай результат как `.txt`.

## Как пользоваться API

### `GET /health`

Проверяет доступность backend и model runtime.

```bash
curl http://127.0.0.1:8000/health
```

### `GET /models`

Возвращает каталог профилей моделей.

```bash
curl http://127.0.0.1:8000/models
```

### `POST /generate`

Основной endpoint генерации.

```bash
curl -X POST http://127.0.0.1:8000/generate \
  -H 'Content-Type: application/json' \
  -d @examples/example_request.json
```

### `POST /generate_file`

Возвращает сгенерированный текст как `.txt` файл.

```bash
curl -X POST http://127.0.0.1:8000/generate_file \
  -H 'Content-Type: application/json' \
  -d @examples/example_request.json \
  --output generated_text.txt
```

## Примеры сценариев использования

- генерация академического текста для ВКР;
- создание официального письма;
- генерация креативного текста по свободному шаблону промпта;
- запуск low-memory сценария на более слабой машине;
- тестирование prompt engineering через API без UI.

Готовые JSON-примеры находятся в каталоге `examples/`.

## Типичные ошибки и способы решения

### `llama-server: command not found`

`llama.cpp` не установлен или не добавлен в `PATH`.

Решение:

- собрать `llama.cpp` вручную;
- запускать бинарник по абсолютному пути, например `./llama.cpp/build/bin/llama-server`.

### `failed to open GGUF file`

Путь к модели указан неверно или файла нет.

Решение:

- проверить путь в аргументе `-m`;
- убедиться, что GGUF-файл реально скачан;
- использовать абсолютный путь.

### backend отвечает, а генерация не работает

Обычно это значит, что backend поднят, а рантайм не отвечает.

Проверь:

```bash
curl http://127.0.0.1:8080/health
```

### Не хватает памяти

Что можно сделать без изменения архитектуры:

- уменьшить `DEFAULT_N_CTX` в `.env`;
- уменьшить `DEFAULT_MAX_TOKENS`;
- использовать более компактный профиль `qwen2.5-3b-q4km`;
- закрыть лишние приложения.

### Генерация выглядит нестабильно

Проверь:

- не запущена ли слишком маленькая или non-instruct модель;
- не конфликтуют ли стиль и ограничения в запросе;
- совпадает ли активный runtime с ожидаемым профилем.

## Ограничения проекта

- `llama.cpp` предполагается как рантайм одной активной модели на запуск;
- смена профиля модели требует перезапуска runtime;
- скорость генерации зависит от CPU и размера модели;
- качество текста ограничено выбранной локальной моделью;
- fallback на `Ollama` есть, но основной путь проекта остаётся на `llama.cpp`.

## Возможные направления развития

- расширить каталог шаблонов prompt engineering;
- добавить историю генераций;
- добавить более подробные метрики runtime;
- усилить smoke tests для сценариев ошибок;
- добавить отдельный документ с рекомендованными промпт-пресетами.

Практический сценарий запуска подробно описан в [INSTALL_AND_RUN.md](/home/denis/neuro-agent/INSTALL_AND_RUN.md), а обзор репозитория находится в [REPOSITORY_REVIEW.md](/home/denis/neuro-agent/REPOSITORY_REVIEW.md).

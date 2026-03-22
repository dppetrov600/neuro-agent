# Neuro Agent

Локальный AI-агент для генерации текста по заданным параметрам. Проект выполнен как CPU-first демонстрационный прототип для ВКР и рассчитан на запуск на обычном ПК без обязательного GPU, CUDA и VRAM.

## Цель проекта

Разработать понятный и воспроизводимый локальный сервис, который:

- принимает структурированные параметры генерации текста через web UI и REST API;
- формирует итоговый prompt по набору правил и шаблонов;
- вызывает локально запущенную языковую модель через `llama.cpp`;
- возвращает сгенерированный текст, использованный prompt и метаданные генерации;
- позволяет скачать результат как `.txt` файл.

## Возможности

- FastAPI backend с endpoint'ами `GET /health`, `GET /models`, `POST /generate`, `POST /generate_file`
- Streamlit frontend для локальной демонстрации
- отдельный модуль prompt engineering с шаблонами `neutral`, `academic`, `marketing`, `official`, `creative`
- каталог поддерживаемых модельных профилей для CPU-first сценария
- основной runtime: `llama.cpp server`
- опциональный fallback runtime: `Ollama`
- проверка состояния runtime и понятные ошибки, если модель не загружена или сервер не поднят
- smoke tests, не зависящие от реального model server

## Технологический стек

- Backend: `FastAPI`, `Pydantic`, `httpx`, `uvicorn`
- Frontend: `Streamlit`
- Runtime: `llama.cpp`
- Fallback runtime: `Ollama`
- Тесты: `pytest`
- Конфигурация: `.env`

## Почему выбран `llama.cpp`

`llama.cpp` выбран как основной runtime по практическим причинам:

- он реалистично работает на CPU без обязательной GPU-инфраструктуры;
- поддерживает GGUF-модели и квантизации, удобные для машин с 8 ГБ RAM;
- не требует CUDA/NVIDIA как обязательной части архитектуры;
- легко объясняется в рамках ВКР как локальный и воспроизводимый инструмент;
- позволяет сохранить простую схему `UI -> FastAPI -> local runtime`.

`vLLM` намеренно не используется, потому что он чаще ориентирован на более тяжёлые inference-сценарии и не соответствует CPU-first ограничениям проекта.

## Почему выбран `Qwen3-4B-Instruct GGUF Q4_K_M`

Профиль `Qwen3-4B-Instruct GGUF Q4_K_M` выбран по умолчанию, потому что он даёт разумный баланс между качеством текста и требованиями к памяти. Для дипломного демо это более надёжный выбор, чем крупные модели, которые на 8 ГБ RAM работают нестабильно или слишком медленно.

Low-memory альтернативой является `Qwen2.5-3B-Instruct GGUF Q4_K_M`, если на машине не хватает памяти или требуется более предсказуемый запуск на CPU.

## Системные требования

Минимально рекомендуемая конфигурация:

- Python 3.11+
- около 8 ГБ RAM
- Linux/macOS/WSL2
- локально собранный или установленный `llama.cpp server`
- GGUF-модель, скачанная отдельно в каталог `models/` или в другой путь, указанный пользователем

## Структура репозитория

```text
.
├── backend/                 # FastAPI backend
├── frontend/                # Streamlit UI
├── docs/                    # Дополнительные материалы по профилям моделей
├── examples/                # Примеры JSON-запросов и ответов
├── models/                  # Локальный каталог под GGUF-модели (без хранения крупных файлов в git)
├── scripts/                 # Скрипты проверки окружения и запуска
├── tests/                   # Smoke tests
├── .env.example
├── AGENTS.md
├── ARCHITECTURE.md
├── INSTALL_AND_RUN.md
├── README.md
└── requirements.txt
```

## Быстрый старт

1. Создать виртуальное окружение:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

2. Подготовить конфигурацию:

```bash
cp .env.example .env
```

3. Запустить `llama.cpp server` с нужной GGUF-моделью.

Пример для основного профиля:

```bash
llama-server \
  -m models/Qwen3-4B-Instruct-Q4_K_M.gguf \
  --host 127.0.0.1 \
  --port 8080 \
  -c 2048 \
  -ngl 0
```

4. Проверить окружение:

```bash
bash scripts/check_env.sh
```

5. Запустить backend и frontend:

```bash
bash scripts/start_all.sh
```

6. Открыть UI:

```text
http://127.0.0.1:8501
```

## Примеры использования

### API: генерация текста

```bash
curl -X POST http://127.0.0.1:8000/generate \
  -H 'Content-Type: application/json' \
  -d @examples/example_request.json
```

### API: скачать результат как файл

```bash
curl -X POST http://127.0.0.1:8000/generate_file \
  -H 'Content-Type: application/json' \
  -d @examples/example_request.json \
  --output generated_text.txt
```

### API: healthcheck

```bash
curl http://127.0.0.1:8000/health
```

### API: список профилей моделей

```bash
curl http://127.0.0.1:8000/models
```

## Описание API

### `GET /health`

Возвращает состояние backend и runtime.

### `GET /models`

Возвращает каталог профилей моделей, включая активный профиль, low-memory варианты и признак того, что для `llama.cpp` смена профиля требует перезапуска runtime.

### `POST /generate`

Принимает параметры генерации:

- `topic`
- `genre`
- `style`
- `tone`
- `audience`
- `language`
- `length`
- `keywords`
- `constraints`
- `prompt_template`
- `output_format`
- `model_profile`
- `max_tokens`
- `temperature`
- `top_p`

Возвращает:

- `generated_text`
- `final_prompt`
- `model_name`
- `model_profile`
- `provider`
- `generation_params`
- `warnings`

### `POST /generate_file`

Генерирует текст и возвращает `.txt` файл для скачивания.

## Почему выбран Streamlit

Для локального дипломного проекта Streamlit практичнее тяжёлого frontend-стека, потому что:

- он устанавливается одной зависимостью внутри `.venv`;
- не требует отдельного сборщика, `node_modules` и фронтенд-пайплайна;
- позволяет быстро собрать аккуратный интерфейс без выноса бизнес-логики из backend;
- хорошо подходит для демонстрации API и статуса локального runtime.

## Ограничения проекта

- `llama.cpp` обычно обслуживает одну загруженную модель за запуск, поэтому смена профиля модели требует перезапуска runtime;
- на 8 ГБ RAM генерация может быть медленной, особенно при большом `n_ctx` и длинных ответах;
- качество текста ограничено выбранной локальной моделью и CPU-бюджетом;
- проект не маскирует отсутствие model server: backend честно сообщает, когда runtime недоступен;
- fallback на `Ollama` сделан только как опциональный режим, а не как основной путь.

## Направления дальнейшего развития

- расширить каталог шаблонов prompt engineering;
- добавить сохранение истории генераций в локальный файл или SQLite;
- вынести presets для разных академических жанров;
- добавить оценку времени генерации и более подробные метрики runtime;
- реализовать дополнительные smoke tests для ошибок выбора модели и недоступного runtime.

Подробные инструкции по установке и запуску находятся в [INSTALL_AND_RUN.md](/home/denis/neuro-agent/INSTALL_AND_RUN.md), а архитектура описана в [ARCHITECTURE.md](/home/denis/neuro-agent/ARCHITECTURE.md).

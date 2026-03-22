# PROJECT_STRUCTURE

## Корневые файлы

### `README.md`

Главный обзорный документ проекта. Используется как основная точка входа для чтения, установки и понимания архитектуры.

### `INSTALL_AND_RUN.md`

Практический документ с пошаговым запуском. Используется напрямую при установке и демонстрации проекта.

### `ARCHITECTURE.md`

Документ с описанием архитектурной схемы и ролей компонентов. Не участвует в запуске, но важен для сопровождения и защиты ВКР.

### `REPOSITORY_REVIEW.md`

Итоговый review текущего состояния репозитория. Не участвует в запуске, но полезен для оценки качества проекта и дальнейшего развития.

### `PROJECT_STRUCTURE.md`

Описание структуры проекта и назначения файлов. Не участвует в запуске, но помогает быстро ориентироваться в репозитории.

### `.env.example`

Шаблон переменных окружения. Используется как исходная точка для создания рабочего `.env`.

### `.env`

Локальная рабочая конфигурация. Критичен для запуска, но не должен попадать в git.

### `.gitignore`

Правила игнорирования локальных артефактов, окружения и моделей. В запуске не участвует.

### `requirements.txt`

Список Python-зависимостей. Критичен для развёртывания окружения.

### `pytest.ini`

Конфигурация тестов. Нужен только для `pytest`.

## Backend

### `backend/app/main.py`

Точка входа FastAPI-приложения. Подключает middleware, роуты и обработчик пользовательских ошибок. Критичен для запуска backend.

### `backend/app/dependencies.py`

Создаёт сервис генерации и связывает конфигурацию, prompt builder и runtime client. Используется при каждом запросе backend.

### `backend/app/config/settings.py`

Загружает настройки из `.env`. Критичен для backend и косвенно влияет на frontend через скрипты запуска.

### `backend/app/config/model_catalog.py`

Каталог профилей моделей, который используется API и UI для отображения доступных вариантов. Влияет на backend, UI и согласованность runtime.

### `backend/app/schemas/generation.py`

Pydantic-схемы запроса и ответа генерации. Критичны для API-контракта и валидации входных данных.

### `backend/app/schemas/health.py`

Схема ответа для `GET /health`. Используется backend и UI.

### `backend/app/schemas/models.py`

Схемы для `GET /models`. Используются backend и UI.

### `backend/app/services/prompt_builder.py`

Собирает системную и пользовательскую части промпта. Один из ключевых файлов бизнес-логики.

### `backend/app/services/generation_service.py`

Главный orchestration-слой: выбирает профиль, собирает промпт, вызывает runtime и формирует ответ. Критичен для backend.

### `backend/app/services/runtime_clients.py`

HTTP-клиенты для `llama.cpp` и `Ollama`. Это точка интеграции с внешним model runtime.

### `backend/app/utils/errors.py`

Локальные типы ошибок backend. Используются для предсказуемых HTTP-ответов.

### `backend/app/routers/health.py`

Реализация `GET /health`.

### `backend/app/routers/models.py`

Реализация `GET /models`.

### `backend/app/routers/generate.py`

Реализация `POST /generate` и `POST /generate_file`.

### `backend/__init__.py`, `backend/app/__init__.py` и прочие `__init__.py`

Служебные файлы Python-пакетов. Нужны для корректных импортов, но не содержат бизнес-логики.

## Frontend / UI

### `frontend/app.py`

Главный файл Streamlit-интерфейса. Содержит форму ввода, статус backend/runtime, показ результата и итогового промпта. Критичен для UI.

### `frontend/README.md`

Короткая служебная заметка о frontend. В запуске не участвует и играет второстепенную роль.

## Scripts

### `scripts/check_env.sh`

Проверяет наличие `.venv`, `.env`, Python и базовую доступность `llama.cpp`. Полезен перед запуском, но не является обязательным для самой генерации.

### `scripts/start_backend.sh`

Запускает FastAPI backend через `uvicorn`. Критичен для ручного запуска backend.

### `scripts/start_frontend.sh`

Запускает Streamlit UI. Критичен для ручного запуска frontend.

### `scripts/start_all.sh`

Запускает backend и frontend вместе. Удобный сценарий для локальной демонстрации. Не поднимает `llama.cpp`, поэтому рантайм должен быть уже запущен отдельно.

## Docs

### `docs/model_profiles.md`

Краткая памятка по профилям моделей. В запуске не участвует. Полезна как вторичный справочный файл.

## Tests

### `tests/test_api.py`

Smoke tests для health, generate и generate_file. Используются для проверки backend без реального runtime.

### `tests/test_prompt_builder.py`

Проверяет сборку промпта и поддержку кастомного шаблона. Полезен для контроля логики prompt engineering.

## Config / Env

### `.env.example`

Основной шаблон конфигурации. Нужен при первичной настройке.

### `.env`

Реальная локальная конфигурация. Критична для запуска, но вторична для структуры репозитория как документации.

### `requirements.txt`

Критичен для установки зависимостей Python.

### `pytest.ini`

Влияет только на тестовый контур.

## Models / Runtime integration

### `models/`

Локальный каталог под GGUF-модели. В рабочем репозитории это критичный каталог для фактического запуска `llama.cpp`, но его содержимое не должно считаться частью исходного кода.

### `models/.gitkeep`

Нужен, чтобы каталог оставался в git даже без модели. Не влияет на запуск.

### `models/.cache/`

Локальный кэш загрузок Hugging Face. Служебный и второстепенный. Его не нужно учитывать как часть продукта.

### `examples/example_request.json`

Пример тела запроса для API. Полезен в документации и ручном тестировании.

### `examples/example_response.json`

Пример ответа API. Нужен для понимания контракта и демонстрации.

## Какие файлы критичны для запуска

- `.env`
- `requirements.txt`
- `backend/app/main.py`
- `backend/app/dependencies.py`
- `backend/app/config/settings.py`
- `backend/app/services/generation_service.py`
- `backend/app/services/prompt_builder.py`
- `backend/app/services/runtime_clients.py`
- `frontend/app.py`
- `scripts/start_backend.sh`
- `scripts/start_frontend.sh`
- `scripts/start_all.sh`
- локальный GGUF-файл в `models/`

## Какие файлы второстепенные

- `frontend/README.md`
- `docs/model_profiles.md`
- `examples/example_request.json`
- `examples/example_response.json`
- `ARCHITECTURE.md`
- `REPOSITORY_REVIEW.md`
- `PROJECT_STRUCTURE.md`
- `pytest.ini`
- локальный кэш в `models/.cache/`

## Что стоит иметь в виду

- На данный момент репозиторий не содержит отдельного файла `AGENTS.md`, хотя в предыдущих версиях проекта и документации он упоминался. Если он снова понадобится для работы AI coding agent, его лучше вернуть осознанно и синхронно с текущим состоянием проекта.
- Локальный GGUF-файл и каталог профилей backend могут отличаться по конкретным названиям моделей. Это не ломает запуск автоматически, но требует внимания при поддержке и описании проекта.

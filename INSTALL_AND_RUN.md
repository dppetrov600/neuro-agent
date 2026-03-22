# INSTALL_AND_RUN

Документ описывает практическую установку проекта на локальной машине без облачных API и без обязательного GPU.

## 1. Установка Python-зависимостей

Рекомендуется использовать только локальное виртуальное окружение `.venv`.

```bash
cd /home/denis/neuro-agent
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

Проверка:

```bash
python -V
pytest
```

`pytest` должен проходить даже без запущенного runtime, потому что smoke tests используют мокнутый клиент.

## 2. Установка и запуск `llama.cpp server`

Основной runtime проекта - `llama.cpp`.

### Вариант A: уже установленный `llama-server`

Если бинарник уже есть в системе, убедитесь, что команда доступна:

```bash
llama-server --help
```

### Вариант B: сборка из исходников

Общая последовательность обычно выглядит так:

```bash
git clone https://github.com/ggml-org/llama.cpp.git
cd llama.cpp
cmake -B build
cmake --build build -j
```

После сборки бинарник `llama-server` обычно лежит в `build/bin/`.

Важно: проект не требует CUDA-сборки. CPU-only режим допустим и является основным сценарием.

## 3. Как скачать GGUF-модель

Крупные модели не хранятся в этом репозитории. Пользователь скачивает GGUF отдельно.

Рекомендуемый подход:

- создать каталог `models/` внутри проекта;
- положить туда GGUF-файл;
- запускать `llama-server` с параметром `-m путь_к_модели.gguf`.

Пример структуры:

```text
models/
├── Qwen3-4B-Instruct-Q4_K_M.gguf
└── Qwen2.5-3B-Instruct-Q4_K_M.gguf
```

## 4. Рекомендованные модели для 8 ГБ RAM

Основной профиль:

- `Qwen3-4B-Instruct GGUF Q4_K_M`
- профиль в коде: `qwen3-4b-q4km`
- причина выбора: хороший баланс качества и потребления памяти

Запасной low-memory профиль:

- `Qwen2.5-3B-Instruct GGUF Q4_K_M`
- профиль в коде: `qwen2.5-3b-q4km`
- причина выбора: более предсказуемый запуск на слабой машине

Допустимые альтернативы:

- `qwen3-4b-q5km`
- `qwen2.5-3b-q5km`

Но для 8 ГБ RAM основным рабочим сценарием остаются Q4_K_M-профили.

## 5. Как заполнить `.env`

Скопируйте шаблон:

```bash
cp .env.example .env
```

Минимально важные переменные:

```env
RUNTIME_PROVIDER=llama_cpp
LLAMA_CPP_BASE_URL=http://127.0.0.1:8080
DEFAULT_MODEL_PROFILE=qwen3-4b-q4km
ACTIVE_MODEL_PROFILE=qwen3-4b-q4km
DEFAULT_MAX_TOKENS=512
DEFAULT_N_CTX=2048
```

Пояснение:

- `DEFAULT_MODEL_PROFILE` - профиль, который UI и backend предлагают по умолчанию;
- `ACTIVE_MODEL_PROFILE` - профиль, реально загруженный в текущий `llama.cpp server`;
- если эти значения расходятся, backend честно вернёт ошибку и попросит перезапустить runtime.

## 6. Запуск backend

```bash
source .venv/bin/activate
bash scripts/start_backend.sh
```

После запуска backend будет доступен на:

```text
http://127.0.0.1:8000
```

Swagger:

```text
http://127.0.0.1:8000/docs
```

## 7. Запуск frontend

```bash
source .venv/bin/activate
bash scripts/start_frontend.sh
```

После запуска UI будет доступен на:

```text
http://127.0.0.1:8501
```

## 8. Совместный запуск

```bash
bash scripts/check_env.sh
bash scripts/start_all.sh
```

`start_all.sh` запускает backend и frontend, но не поднимает `llama.cpp` автоматически. Это сделано намеренно: runtime должен запускаться явно и прозрачно для демонстрации ВКР.

## 9. Проверка работоспособности

### Проверка runtime

```bash
curl http://127.0.0.1:8080/health
```

### Проверка backend

```bash
curl http://127.0.0.1:8000/health
```

### Проверка списка моделей

```bash
curl http://127.0.0.1:8000/models
```

### Проверка генерации

```bash
curl -X POST http://127.0.0.1:8000/generate \
  -H 'Content-Type: application/json' \
  -d @examples/example_request.json
```

## 10. Что делать, если возникают проблемы

### Модель не найдена

Признаки:

- `llama-server` не стартует;
- backend отвечает, что runtime недоступен;
- в терминале runtime есть ошибка чтения файла модели.

Что делать:

- проверить путь в аргументе `-m`;
- убедиться, что файл действительно скачан и читается;
- использовать абсолютный путь, если есть сомнения;
- проверить права доступа к файлу.

### `llama.cpp server` не отвечает

Признаки:

- `GET /health` backend возвращает `runtime_ready=false`;
- UI показывает деградированный статус;
- `curl http://127.0.0.1:8080/health` не отвечает.

Что делать:

- убедиться, что `llama-server` запущен;
- проверить `LLAMA_CPP_BASE_URL` в `.env`;
- проверить, не занят ли порт другим процессом.

### Не хватает памяти

Что делать в порядке приоритета:

1. Уменьшить `DEFAULT_N_CTX` до `1024` или `1536`.
2. Уменьшить `DEFAULT_MAX_TOKENS` до `256` или `384`.
3. Использовать `Qwen2.5-3B-Instruct Q4_K_M`.
4. Закрыть лишние приложения, потребляющие RAM.

### Генерация слишком медленная

Что делать:

- снизить `max_tokens`;
- уменьшить `n_ctx`;
- перейти на low-memory профиль `qwen2.5-3b-q4km`;
- не использовать слишком длинные промпты без необходимости.

## 11. Отдельный раздел: запуск с `Qwen3-4B-Instruct Q4_K_M`

Это основной режим проекта.

Пример запуска:

```bash
llama-server \
  -m models/Qwen3-4B-Instruct-Q4_K_M.gguf \
  --host 127.0.0.1 \
  --port 8080 \
  -c 2048 \
  -ngl 0
```

Рекомендуемый `.env`:

```env
RUNTIME_PROVIDER=llama_cpp
LLAMA_CPP_BASE_URL=http://127.0.0.1:8080
DEFAULT_MODEL_PROFILE=qwen3-4b-q4km
ACTIVE_MODEL_PROFILE=qwen3-4b-q4km
DEFAULT_MAX_TOKENS=512
DEFAULT_N_CTX=2048
```

## 12. Отдельный раздел: запуск с `Qwen2.5-3B-Instruct Q4_K_M`

Это запасной low-memory режим.

Пример запуска:

```bash
llama-server \
  -m models/Qwen2.5-3B-Instruct-Q4_K_M.gguf \
  --host 127.0.0.1 \
  --port 8080 \
  -c 1536 \
  -ngl 0
```

Рекомендуемый `.env`:

```env
RUNTIME_PROVIDER=llama_cpp
LLAMA_CPP_BASE_URL=http://127.0.0.1:8080
DEFAULT_MODEL_PROFILE=qwen2.5-3b-q4km
ACTIVE_MODEL_PROFILE=qwen2.5-3b-q4km
DEFAULT_MAX_TOKENS=384
DEFAULT_N_CTX=1536
```

## 13. Ollama fallback

`Ollama` поддерживается только как опциональный fallback.

Когда это может быть полезно:

- если пользователю проще поднимать Ollama, чем отдельный `llama.cpp server`;
- если нужен быстрый резервный режим для демонстрации.

Но основной сценарий проекта и основная документация ориентированы на `llama.cpp`.

Пример `.env` для fallback:

```env
RUNTIME_PROVIDER=ollama
OLLAMA_BASE_URL=http://127.0.0.1:11434
DEFAULT_MODEL_PROFILE=qwen2.5-3b-q4km
ACTIVE_MODEL_PROFILE=qwen2.5-3b-q4km
```

Важно: использование Ollama не отменяет архитектурного приоритета `llama.cpp`.

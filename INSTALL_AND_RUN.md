# INSTALL_AND_RUN

Практическая инструкция по локальному запуску проекта без облачных API и без обязательного GPU.

## 1. Подготовка Python-окружения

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

Тесты должны проходить даже без реально поднятого model runtime.

## 2. Подготовка `.env`

```bash
cp .env.example .env
```

Минимально важные переменные:

```env
BACKEND_HOST=127.0.0.1
BACKEND_PORT=8000
FRONTEND_HOST=127.0.0.1
FRONTEND_PORT=8501
RUNTIME_PROVIDER=llama_cpp
LLAMA_CPP_BASE_URL=http://127.0.0.1:8080
DEFAULT_MODEL_PROFILE=qwen3-4b-q4km
ACTIVE_MODEL_PROFILE=qwen3-4b-q4km
DEFAULT_MAX_TOKENS=512
DEFAULT_N_CTX=2048
```

## 3. Установка `llama.cpp`

Если `llama-server` уже доступен в системе, этот шаг можно пропустить.

Сборка из исходников:

```bash
git clone https://github.com/ggml-org/llama.cpp.git
cd llama.cpp
cmake -B build
cmake --build build -j
```

После сборки бинарник обычно находится по пути:

```text
llama.cpp/build/bin/llama-server
```

## 4. Подключение модели

Проект не хранит модели в git. GGUF-файл нужно скачать отдельно и положить в каталог `models/`.

```bash
mkdir -p /home/denis/neuro-agent/models
```

Пример локального файла, с которым можно запустить проект:

```text
models/qwen3-4b-q4_k_m.gguf
```

Поддерживаемые профили в каталоге backend:

- `qwen3-4b-q4km`
- `qwen3-4b-q5km`
- `qwen2.5-3b-q4km`
- `qwen2.5-3b-q5km`

Важно: каталог профилей и фактически загруженный GGUF-файл должны быть согласованы на уровне `.env`, если ты используешь выбор профиля в UI.

## 5. Запуск `llama.cpp server`

Пример CPU-first запуска:

```bash
llama-server \
  -m models/qwen3-4b-q4_k_m.gguf \
  --host 127.0.0.1 \
  --port 8080 \
  -c 2048 \
  -ngl 0
```

Если бинарник не в `PATH`, используй абсолютный путь:

```bash
/home/denis/llama.cpp/build/bin/llama-server \
  -m /home/denis/neuro-agent/models/qwen3-4b-q4_k_m.gguf \
  --host 127.0.0.1 \
  --port 8080 \
  -c 2048 \
  -ngl 0
```

Проверка health:

```bash
curl http://127.0.0.1:8080/health
```

## 6. Запуск backend

```bash
cd /home/denis/neuro-agent
source .venv/bin/activate
bash scripts/start_backend.sh
```

Backend:

```text
http://127.0.0.1:8000
```

Swagger:

```text
http://127.0.0.1:8000/docs
```

## 7. Запуск frontend

```bash
cd /home/denis/neuro-agent
source .venv/bin/activate
bash scripts/start_frontend.sh
```

UI:

```text
http://127.0.0.1:8501
```

## 8. Совместный запуск

```bash
cd /home/denis/neuro-agent
bash scripts/check_env.sh
bash scripts/start_all.sh
```

`start_all.sh` запускает backend и frontend, но ожидает, что `llama.cpp` уже поднят вручную.

## 9. Быстрая проверка системы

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

## 10. Практический сценарий использования

1. Запусти `llama.cpp server`.
2. Запусти backend.
3. Запусти frontend.
4. Открой UI по адресу `http://127.0.0.1:8501`.
5. Заполни поля генерации и отправь запрос.
6. Проверь результат, итоговый промпт и метаданные.

## 11. Что делать, если возникают проблемы

### `llama-server: command not found`

Решение:

- проверить, где лежит бинарник;
- запускать его по абсолютному пути;
- при необходимости собрать `llama.cpp` вручную.

### `failed to open GGUF file`

Решение:

- проверить путь в `-m`;
- убедиться, что файл реально скачан;
- проверить права доступа.

### `llama.cpp server` не отвечает

Признаки:

- `scripts/check_env.sh` выводит warning;
- `GET /health` показывает `runtime_ready=false`.

Решение:

- проверить адрес из `LLAMA_CPP_BASE_URL`;
- убедиться, что `llama-server` уже запущен;
- проверить, свободен ли порт `8080`.

### Не хватает памяти

Действия по приоритету:

1. Уменьшить `DEFAULT_N_CTX`.
2. Уменьшить `DEFAULT_MAX_TOKENS`.
3. Использовать low-memory профиль `qwen2.5-3b-q4km`.
4. Сократить длину запроса и ответа.

### UI запускается, но генерация выглядит нестабильно

Проверь:

- какая именно GGUF-модель загружена в `llama.cpp`;
- соответствует ли она профилю из `.env`;
- не используются ли слишком конфликтующие ограничения в запросе.

## 12. Текущий рабочий набор команд

```bash
cd /home/denis/neuro-agent
source .venv/bin/activate
bash scripts/check_env.sh
/home/denis/llama.cpp/build/bin/llama-server -m /home/denis/neuro-agent/models/qwen3-4b-q4_k_m.gguf --host 127.0.0.1 --port 8080 -c 2048 -ngl 0
```

В другом терминале:

```bash
cd /home/denis/neuro-agent
source .venv/bin/activate
bash scripts/start_backend.sh
```

В третьем терминале:

```bash
cd /home/denis/neuro-agent
source .venv/bin/activate
bash scripts/start_frontend.sh
```

#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [[ ! -d ".venv" ]]; then
  echo "[WARN] Локальное окружение .venv не найдено. Создайте его: python3 -m venv .venv"
else
  echo "[OK] Найдено виртуальное окружение .venv"
fi

if [[ ! -f ".env" ]]; then
  echo "[WARN] Файл .env не найден. Скопируйте .env.example -> .env"
else
  echo "[OK] Найден файл .env"
fi

if command -v python3 >/dev/null 2>&1; then
  echo "[OK] Python: $(python3 --version)"
else
  echo "[ERROR] python3 не найден"
  exit 1
fi

if [[ -f ".env" ]]; then
  set -a
  source .env
  set +a
fi

LLAMA_URL="${LLAMA_CPP_BASE_URL:-http://127.0.0.1:8080}"
if command -v curl >/dev/null 2>&1; then
  if curl -fsS "$LLAMA_URL/health" >/dev/null 2>&1; then
    echo "[OK] llama.cpp server отвечает по $LLAMA_URL"
  else
    echo "[WARN] llama.cpp server не отвечает по $LLAMA_URL"
  fi
else
  echo "[WARN] curl не найден, пропускаю проверку runtime"
fi

echo "[INFO] Каталог моделей: ${MODEL_STORAGE_DIR:-models}"

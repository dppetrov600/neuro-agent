#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [[ -f ".env" ]]; then
  set -a
  source .env
  set +a
fi

if [[ ! -x ".venv/bin/python" ]]; then
  echo "Локальный интерпретатор .venv/bin/python не найден. Сначала создайте .venv и установите зависимости."
  exit 1
fi

exec .venv/bin/python -m uvicorn backend.app.main:app \
  --host "${BACKEND_HOST:-127.0.0.1}" \
  --port "${BACKEND_PORT:-8000}" \
  --reload

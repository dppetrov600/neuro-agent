#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [[ -f ".env" ]]; then
  set -a
  source .env
  set +a
fi

if [[ ! -x ".venv/bin/streamlit" ]]; then
  echo "Streamlit в .venv не найден. Установите зависимости через pip install -r requirements.txt"
  exit 1
fi

export BACKEND_BASE_URL="http://${BACKEND_HOST:-127.0.0.1}:${BACKEND_PORT:-8000}"

exec .venv/bin/streamlit run frontend/app.py \
  --server.address "${FRONTEND_HOST:-127.0.0.1}" \
  --server.port "${FRONTEND_PORT:-8501}"

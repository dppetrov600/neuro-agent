#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

bash scripts/check_env.sh || true

echo "[INFO] Предполагается, что llama.cpp server уже запущен отдельно."

bash scripts/start_backend.sh &
BACKEND_PID=$!

cleanup() {
  kill "$BACKEND_PID" >/dev/null 2>&1 || true
}
trap cleanup EXIT INT TERM

sleep 3
bash scripts/start_frontend.sh

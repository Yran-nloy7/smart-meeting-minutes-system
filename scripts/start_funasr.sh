#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
VENV_DIR="$ROOT_DIR/backend/.venv"
FUNASR_DIR="$ROOT_DIR/third_party/FunASR"
PYTHON_BIN="$VENV_DIR/bin/python"

if [ ! -d "$VENV_DIR" ]; then
  python3.12 -m venv "$VENV_DIR"
fi

if ! "$PYTHON_BIN" -c "import funasr, torch, torchaudio, scipy, modelscope" >/dev/null 2>&1; then
  "$PYTHON_BIN" -m pip install -r "$ROOT_DIR/backend/requirements-funasr.txt"
fi

if [ ! -d "$FUNASR_DIR/runtime/python/websocket" ]; then
  mkdir -p "$ROOT_DIR/third_party"
  git clone --depth 1 --filter=blob:none --sparse https://github.com/modelscope/FunASR.git "$FUNASR_DIR"
  git -C "$FUNASR_DIR" sparse-checkout set runtime/python/websocket runtime/funasr_api
fi

cd "$FUNASR_DIR"
exec "$PYTHON_BIN" "$ROOT_DIR/scripts/run_funasr_server.py" \
  --host 127.0.0.1 \
  --port 10095 \
  --ngpu 0 \
  --device cpu \
  --ncpu 4 \
  --certfile ""

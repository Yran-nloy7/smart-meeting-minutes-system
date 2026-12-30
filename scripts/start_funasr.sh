#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
VENV_DIR="$ROOT_DIR/backend/.venv"
FUNASR_DIR="$ROOT_DIR/third_party/FunASR"

if [ ! -d "$VENV_DIR" ]; then
  python3.12 -m venv "$VENV_DIR"
fi

source "$VENV_DIR/bin/activate"
python -m pip install -q "funasr" "torch" "torchaudio" "scipy" "websockets>=11"

if [ ! -d "$FUNASR_DIR/runtime/python/websocket" ]; then
  mkdir -p "$ROOT_DIR/third_party"
  git clone --depth 1 --filter=blob:none --sparse https://github.com/modelscope/FunASR.git "$FUNASR_DIR"
  git -C "$FUNASR_DIR" sparse-checkout set runtime/python/websocket runtime/funasr_api
fi

cd "$FUNASR_DIR"
exec python runtime/python/websocket/funasr_wss_server.py \
  --host 127.0.0.1 \
  --port 10095 \
  --ngpu 0 \
  --device cpu \
  --certfile ""

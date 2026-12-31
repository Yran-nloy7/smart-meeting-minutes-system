"""Launch FunASR websocket server with a macOS PyTorch workaround.

PyTorch 2.16 on Apple Silicon can fail LSTM inference with
"could not create a primitive" when MKLDNN/oneDNN is enabled.
"""

from __future__ import annotations

import runpy
import sys
from pathlib import Path

import torch

if sys.platform == "darwin" and hasattr(torch.backends, "mkldnn"):
    torch.backends.mkldnn.enabled = False

ROOT_DIR = Path(__file__).resolve().parents[1]
SERVER = ROOT_DIR / "third_party" / "FunASR" / "runtime" / "python" / "websocket" / "funasr_wss_server.py"

if not SERVER.exists():
    raise SystemExit(f"FunASR server not found: {SERVER}")

sys.argv[0] = str(SERVER)
runpy.run_path(str(SERVER), run_name="__main__")

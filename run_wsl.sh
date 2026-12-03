#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

if [[ -n "${AVIATION_VENV:-}" ]]; then
  VENV="$AVIATION_VENV"
elif [[ -x "$HOME/Aviation-Safety-SMS-AI/.venv/bin/python" ]]; then
  VENV="$HOME/Aviation-Safety-SMS-AI/.venv"
else
  VENV="$ROOT/.venv"
fi

if [[ ! -x "$VENV/bin/python" ]]; then
  python3 -m venv "$VENV"
fi
source "$VENV/bin/activate"
python -m pip install -r "$ROOT/requirements.txt"

export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
export CHROMA_PATH="${CHROMA_PATH:-$ROOT/data/processed/knowledge_rag}"
export OLLAMA_MODEL="${OLLAMA_MODEL:-qwen2.5:1.5b}"
python "$ROOT/scripts/run_all.py"

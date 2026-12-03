from __future__ import annotations
import os
import platform
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env", override=False)
except Exception:
    pass


def _default_ollama_url() -> str:
    explicit = os.getenv("OLLAMA_URL", "").strip()
    if explicit:
        return explicit.rstrip("/")
    if "microsoft" in platform.release().lower() or "WSL" in os.getenv("WSL_DISTRO_NAME", ""):
        try:
            route = subprocess.check_output(["ip", "route", "show", "default"], text=True, timeout=2)
            tokens = route.split()
            for token_i, token in enumerate(tokens):
                if token == "via" and token_i + 1 < len(tokens):
                    return f"http://{tokens[token_i + 1]}:11434"
        except Exception:
            pass
    return "http://127.0.0.1:11434"


_raw_chroma_path = Path(os.getenv("CHROMA_PATH", str(ROOT / "data" / "processed" / "knowledge_rag"))).expanduser()
CHROMA_PATH = (_raw_chroma_path if _raw_chroma_path.is_absolute() else ROOT / _raw_chroma_path).resolve()
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "aviation_safety_bge_m3_v1")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3")
OLLAMA_URL = _default_ollama_url()
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "300"))
OLLAMA_KEEP_ALIVE = os.getenv("OLLAMA_KEEP_ALIVE", "10m")
OLLAMA_NUM_CTX = int(os.getenv("OLLAMA_NUM_CTX", "4096"))
OLLAMA_NUM_PREDICT = int(os.getenv("OLLAMA_NUM_PREDICT", "450"))
TOP_K = int(os.getenv("TOP_K", "5"))
MAX_SOURCE_CHARS = int(os.getenv("MAX_SOURCE_CHARS", "1800"))
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))
FRONTEND_PORT = int(os.getenv("FRONTEND_PORT", "8501"))
CORS_ORIGINS = [x.strip() for x in os.getenv("CORS_ORIGINS", "http://localhost:8501,http://127.0.0.1:8501").split(",") if x.strip()]

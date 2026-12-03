from __future__ import annotations
import os, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
env = os.environ.copy()
env.setdefault("API_BASE_URL", "http://127.0.0.1:8000")
backend = subprocess.Popen([sys.executable, "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"], cwd=ROOT, env=env)
try:
    time.sleep(2)
    if backend.poll() is not None:
        raise RuntimeError("FastAPI backend exited during startup. Review the error above.")
    frontend = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "frontend/app.py", "--server.address", "0.0.0.0", "--server.port", "8501", "--browser.gatherUsageStats", "false"], cwd=ROOT, env=env)
    print("\nAviation Safety AI is starting:")
    print("  Frontend: http://localhost:8501")
    print("  API docs: http://localhost:8000/docs")
    print("  Health:   http://localhost:8000/health")
    print("Press Ctrl+C to stop both services.\n", flush=True)
    while frontend.poll() is None and backend.poll() is None:
        time.sleep(1)
finally:
    for proc in (locals().get("frontend"), backend):
        if proc and proc.poll() is None:
            proc.terminate()
    for proc in (locals().get("frontend"), backend):
        if proc:
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()

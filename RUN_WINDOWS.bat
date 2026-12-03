@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -3 -m venv .venv
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
set CHROMA_PATH=%CD%\data\processed\knowledge_rag
set OLLAMA_URL=http://127.0.0.1:11434
set OLLAMA_MODEL=qwen2.5:1.5b
start "Aviation Safety AI Backend" cmd /k "cd /d %CD% && call .venv\Scripts\activate.bat && python -m uvicorn api.main:app --host 0.0.0.0 --port 8000"
timeout /t 3 /nobreak >nul
start "Aviation Safety AI Frontend" cmd /k "cd /d %CD% && call .venv\Scripts\activate.bat && python -m streamlit run frontend\app.py --server.port 8501"
echo.
echo Frontend: http://localhost:8501
echo API docs: http://localhost:8000/docs
echo.
pause

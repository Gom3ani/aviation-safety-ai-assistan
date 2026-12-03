# Aviation Safety AI Assistant

A Retrieval-Augmented Generation (RAG) assistant for aviation safety and Safety Management Systems (SMS).

## Project structure

- `api/` — FastAPI backend and query endpoints
- `frontend/` — Streamlit user interface
- `src/` — embeddings, retrieval, RAG pipeline, and answer generation
- `data/evaluation/` — evaluation questions
- `data/processed/knowledge_rag/` — local vector-store data (not committed)
- `docs/` — architecture documentation
- `notebooks/` — development and RAG pipeline notebook
- `scripts/` — run utilities
- `tests/` — API tests

## Requirements

- Python 3.10+
- Ollama installed locally
- An Ollama model (default: `qwen2.5:1.5b`)
- The local Chroma knowledge base, generated or supplied separately

## Setup

1. Create and activate a virtual environment.
2. Install dependencies: `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and adjust settings if needed.
4. Start Ollama and pull the configured model.
5. Ensure the Chroma knowledge base is available at the configured path.
6. Start the API and Streamlit frontend using the provided run scripts or the instructions in `README_AR.md`.

## Documentation

See [README_AR.md](README_AR.md) for the detailed Arabic guide, run instructions, project status, database schema, and validation notes.

## Important data note

The local Chroma database and source corpus are intentionally excluded from GitHub. See `data/processed/knowledge_rag/README.txt` for the expected setup. Do not commit secrets, `.env` files, virtual environments, or private source documents.

# Final Submission Checklist

- [ ] Run `./run_wsl.sh` and confirm frontend is reachable.
- [ ] Confirm `/health` reports 1,014 chunks and Ollama model is installed.
- [ ] Ask at least 10 evaluation questions; inspect source filename/page.
- [ ] Mark retrieval relevance and groundedness in `data/evaluation/evaluation_questions.csv`.
- [ ] Run `python -m pytest -q` and save the result.
- [ ] Run `notebooks/rag_pipeline.ipynb` from top to bottom.
- [ ] Capture genuine screenshots of the UI, source panel, API docs, and notebook results.
- [ ] Record the live demo.
- [ ] Keep `.env`, `.venv`, raw corpus, and Chroma DB out of the public GitHub repository.

from __future__ import annotations
from functools import lru_cache
from typing import Sequence


@lru_cache(maxsize=1)
def _load_model(model_name: str):
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise RuntimeError("sentence-transformers is missing. Run: pip install -r requirements.txt") from exc
    return SentenceTransformer(model_name, device="cpu")


def embed_texts(texts: Sequence[str], model_name: str):
    model = _load_model(model_name)
    return model.encode(
        list(texts),
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False,
    )

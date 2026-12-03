from __future__ import annotations
from pathlib import Path
from typing import Any
from src import config
from src.embeddings import embed_texts


class AviationRetriever:
    """Read-only access to the supplied Chroma knowledge collection."""
    def __init__(self, db_path: Path | None = None, collection_name: str | None = None):
        self.db_path = db_path or config.CHROMA_PATH
        self.collection_name = collection_name or config.COLLECTION_NAME
        if not self.db_path.exists():
            raise FileNotFoundError(f"Chroma database folder not found: {self.db_path}")
        try:
            import chromadb
        except ImportError as exc:
            raise RuntimeError("chromadb is missing. Run: pip install -r requirements.txt") from exc
        self.client = chromadb.PersistentClient(path=str(self.db_path))
        self.collection = self.client.get_collection(name=self.collection_name)
        self.count = self.collection.count()
        if self.count <= 0:
            raise RuntimeError(f"Chroma collection is empty: {self.collection_name}")

    def search(self, question: str, top_k: int = config.TOP_K) -> list[dict[str, Any]]:
        if not question or not question.strip():
            return []
        vector = embed_texts([question.strip()], config.EMBEDDING_MODEL).tolist()
        n = max(1, min(int(top_k), self.count, 10))
        result = self.collection.query(
            query_embeddings=vector,
            n_results=n,
            include=["documents", "metadatas", "distances"],
        )
        docs = (result.get("documents") or [[]])[0]
        metas = (result.get("metadatas") or [[]])[0]
        distances = (result.get("distances") or [[]])[0]
        hits: list[dict[str, Any]] = []
        for index, content in enumerate(docs):
            metadata = metas[index] if index < len(metas) and metas[index] else {}
            distance = distances[index] if index < len(distances) else None
            hits.append({
                "content": content or "",
                "filename": metadata.get("filename") or "Unknown source",
                "page": metadata.get("page"),
                "category": metadata.get("category"),
                "document_type": metadata.get("document_type"),
                "language": metadata.get("language"),
                "source_id": metadata.get("source_id"),
                "chunk_index": metadata.get("chunk_index"),
                "distance": float(distance) if distance is not None else None,
            })
        return hits

    def health(self) -> dict[str, Any]:
        return {
            "available": True,
            "path": str(self.db_path),
            "collection": self.collection_name,
            "count": self.count,
            "embedding_model": config.EMBEDDING_MODEL,
        }

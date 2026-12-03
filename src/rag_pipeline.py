from __future__ import annotations
import time
from src.retriever import AviationRetriever
from src.generator import OllamaGenerator
from src import config


class AviationRAGPipeline:
    def __init__(self):
        self.retriever = AviationRetriever()
        self.generator = OllamaGenerator()

    def health(self) -> dict:
        return {"knowledge_base": self.retriever.health(), "llm": self.generator.health()}

    def ask(self, question: str, top_k: int = config.TOP_K) -> dict:
        started = time.perf_counter()
        sources = self.retriever.search(question, top_k=top_k)
        if not sources:
            answer = "لم أجد مقاطع ذات صلة كافية في قاعدة المعرفة للإجابة عن السؤال." if any("\u0600" <= c <= "\u06ff" for c in question) else "No sufficiently relevant passages were found in the knowledge base."
            return {"answer": answer, "sources": [], "generation_status": "skipped_no_sources", "retrieval_status": "ok", "elapsed_seconds": round(time.perf_counter()-started, 3)}
        try:
            answer = self.generator.generate(question, sources)
            generation_status = "ok"
        except Exception as exc:
            is_arabic = any("\u0600" <= c <= "\u06ff" for c in question)
            answer = ("تم استرجاع مصادر من قاعدة المعرفة، لكن تعذّر توليد الإجابة من Ollama. تحقق من تشغيل Ollama ووجود الموديل، ثم أعد المحاولة. لن أقدّم إجابة غير موثقة." if is_arabic else "Relevant sources were retrieved, but Ollama generation is unavailable. Check the Ollama service and model, then retry. No unsupported answer was generated.")
            generation_status = "unavailable"
            generation_error = f"{type(exc).__name__}: {exc}"
        else:
            generation_error = None
        safe_sources = []
        for i, item in enumerate(sources, 1):
            safe_sources.append({
                "label": f"S{i}",
                "filename": item.get("filename"),
                "page": item.get("page"),
                "category": item.get("category"),
                "document_type": item.get("document_type"),
                "distance": item.get("distance"),
                "excerpt": (item.get("content") or "")[:900],
            })
        return {
            "answer": answer,
            "sources": safe_sources,
            "generation_status": generation_status,
            "retrieval_status": "ok",
            "generation_error": generation_error,
            "elapsed_seconds": round(time.perf_counter()-started, 3),
        }

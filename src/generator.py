from __future__ import annotations
import re
import requests
from src import config

ARABIC_RE = re.compile(r"[\u0600-\u06FF]")

SYSTEM_AR = """أنت Aviation Safety AI Assistant، مساعد أكاديمي متخصص في سلامة الطيران وإدارة السلامة (Safety Management System - SMS).
قواعد إلزامية:
1) أجب بالعربية المهنية الواضحة فقط لأن السؤال بالعربية. احتفظ بالمصطلحات الفنية الرسمية بالإنجليزية بين قوسين عند الحاجة.
2) في سياق الطيران، SMS تعني دائمًا Safety Management System وليس رسائل الهاتف.
3) استخدم KNOWLEDGE SOURCES المرفقة فقط لإثبات الحقائق الفنية والتنظيمية. لا تضف متطلبات أو أرقام لوائح أو تعريفات غير موجودة فيها.
4) ابدأ بإجابة مباشرة، ثم اشرح بالنقاط عند الحاجة. لا تطل بلا داعٍ.
5) ضع علامة المصدر [S1] أو [S2] بجوار كل معلومة تستند إليه. لا تخترع مصادر أو صفحات.
6) إذا لم يكف السياق، صرّح بأن المستندات المسترجعة لا تقدم معلومات كافية.
7) لا تعرض إرشادات أو أمثلة توضيحية باعتبارها متطلبات إلزامية، ولا تقدم تعليمات تشغيلية بديلة عن الإجراءات المعتمدة.
"""

SYSTEM_EN = """You are Aviation Safety AI Assistant, an academic assistant specialized in aviation safety and Safety Management Systems (SMS).
Answer in professional English. Use only the supplied KNOWLEDGE SOURCES for aviation/regulatory facts. Do not invent regulatory clauses, page numbers, or requirements. Cite supporting sources with [S1], [S2] immediately after claims. If the evidence is insufficient, say so clearly. Do not present illustrative guidance as a mandatory operational procedure.
"""


class OllamaGenerator:
    def __init__(self):
        self.url = f"{config.OLLAMA_URL.rstrip('/')}/api/generate"
        self.model = config.OLLAMA_MODEL

    @staticmethod
    def _pack_sources(documents: list[dict]) -> str:
        blocks = []
        for i, doc in enumerate(documents, 1):
            page = doc.get("page")
            page_text = str(page) if page is not None else "Not provided"
            text = (doc.get("content") or "")[:config.MAX_SOURCE_CHARS]
            blocks.append(
                f"[S{i}] Filename: {doc.get('filename', 'Unknown')}\n"
                f"Page: {page_text}\nCategory: {doc.get('category') or 'Not specified'}\n"
                f"Document type: {doc.get('document_type') or 'Not specified'}\n"
                f"Excerpt:\n{text}"
            )
        return "\n\n".join(blocks)

    def generate(self, question: str, documents: list[dict]) -> str:
        if not documents:
            raise ValueError("No retrieved sources were supplied to the generator.")
        is_arabic = bool(ARABIC_RE.search(question))
        system = SYSTEM_AR if is_arabic else SYSTEM_EN
        prompt = (
            f"KNOWLEDGE SOURCES (authoritative context):\n{self._pack_sources(documents)}\n\n"
            f"USER QUESTION:\n{question}\n\n"
            "Answer directly. Cite claims using the exact source labels above. Do not cite a source unless it supports the claim."
        )
        payload = {
            "model": self.model,
            "system": system,
            "prompt": prompt,
            "stream": False,
            "keep_alive": config.OLLAMA_KEEP_ALIVE,
            "options": {
                "temperature": 0.1,
                "num_ctx": config.OLLAMA_NUM_CTX,
                "num_predict": config.OLLAMA_NUM_PREDICT,
                "num_gpu": 0,
            },
        }
        response = requests.post(self.url, json=payload, timeout=config.OLLAMA_TIMEOUT)
        response.raise_for_status()
        answer = (response.json().get("response") or "").strip()
        if not answer:
            raise RuntimeError("Ollama returned an empty response.")
        return answer

    def health(self) -> dict:
        try:
            response = requests.get(f"{config.OLLAMA_URL.rstrip('/')}/api/tags", timeout=4)
            response.raise_for_status()
            models = [x.get("name", "") for x in response.json().get("models", [])]
            return {"available": True, "model": self.model, "model_installed": self.model in models, "url": config.OLLAMA_URL}
        except Exception as exc:
            return {"available": False, "model": self.model, "url": config.OLLAMA_URL, "error": str(exc)}

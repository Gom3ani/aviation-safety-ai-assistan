from fastapi.testclient import TestClient
from api.main import create_app


class FakePipeline:
    def health(self):
        return {"knowledge_base": {"available": True, "count": 1014}, "llm": {"available": True}}

    def ask(self, question, top_k=5):
        return {
            "answer": "SMS contains four components. [S1]",
            "sources": [{"label": "S1", "filename": "9859_cons_en.pdf", "page": 156, "category": "ICAO", "document_type": "ICAO SMS Manual", "distance": 0.1, "excerpt": "Safety Management System"}],
            "generation_status": "ok",
            "retrieval_status": "ok",
            "generation_error": None,
            "elapsed_seconds": 0.01,
        }


def test_health_endpoint():
    with TestClient(create_app(pipeline=FakePipeline())) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


def test_query_happy_path():
    with TestClient(create_app(pipeline=FakePipeline())) as client:
        response = client.post("/query", json={"question": "What is SMS?", "top_k": 3})
        assert response.status_code == 200
        body = response.json()
        assert body["answer"]
        assert body["sources"][0]["filename"] == "9859_cons_en.pdf"
        assert body["sources"][0]["page"] == 156


def test_query_validation_422():
    with TestClient(create_app(pipeline=FakePipeline())) as client:
        response = client.post("/query", json={"question": ""})
        assert response.status_code == 422

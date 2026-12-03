# Database Schema — Aviation Safety Knowledge Base

## Chroma collection

| Property | Value |
|---|---|
| Collection | `aviation_safety_bge_m3_v1` |
| Records | 1,014 |
| Vector dimension | 1,024 |
| Embedding model | `BAAI/bge-m3` |
| Storage | Persistent Chroma (SQLite metadata + HNSW vector index) |

## Document metadata fields observed in the supplied database

| Field | Typical meaning |
|---|---|
| `filename` | Source document filename |
| `page` | Source page number |
| `category` | Document/source category (e.g. ICAO, FAA) |
| `document_type` | Document type/description |
| `source_id` | Stable source identifier |
| `chunk_index` | Chunk order/index within a source |
| `domain` | Knowledge domain |
| `language` | Language label |
| `text_origin` | Text extraction origin |
| `quality_status` | Text quality label |
| `review_status` | Review status label |
| `chroma:document` | Stored chunk text field in Chroma metadata store |

The application reads `filename`, `page`, `category`, `document_type`, `language`, `source_id`, and `chunk_index` where present. Missing metadata remains missing; the application never fabricates page numbers.

## Storage safety

The application opens the collection and performs `count()` and `query()` only. It does not call `add()`, `upsert()`, `delete()`, or `reset()`. Treat `data/processed/knowledge_rag` as read-only. The `.gitignore` excludes its contents from public GitHub pushes.

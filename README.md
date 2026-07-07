# Intelligent IT Ticket Auto-Resolution System

An enterprise-grade, high-performance IT ticket classification, entity-extraction, and RAG-based auto-resolution platform. Designed to process support inputs (text, screenshots, logs) and deliver suggestions with a latency of <2 seconds.

## System Components

- **FastAPI Backend Server**: Exposes REST endpoints (`/api/stats`, `/api/tickets`, `/api/tickets/{id}/feedback`) and orchestrates AI pipelines.
- **SQLAlchemy & SQLite DB**: High-performance local storage for tickets, predictions, and resolution logs.
- **AI Processing Pipeline**:
  - **OCR Service**: Parses incoming screenshots to extract error codes and status screens.
  - **Log Parser**: Regex-based analysis for Nginx, Apache, Windows, and custom application stack traces.
  - **NLP Service**: Spell correction (mitigating 30% noisy tickets constraint) and Entity Extraction.
  - **Embedding & RAG Service**: Cosine-similarity indexing of similar tickets and KB articles.
  - **Escalation Rules Engine**: Triggers support engineer routing if AI confidence is below 80%.
- **Responsive Dashboard**: Beautiful light/dark glassmorphic user interface built with HTML5 and custom Vanilla CSS.

---

## Installation & Setup

1. **Clone or navigate to the workspace**:
   ```bash
   cd "c:/Ticket Auto-Resolution System"
   ```

2. **Install dependencies**:
   ```bash
   pip install fastapi uvicorn sqlalchemy pydantic python-multipart
   ```

3. **Run the FastAPI server**:
   ```bash
   python -m uvicorn backend.app.main:app --reload --port 8000
   ```

4. **Access the application**:
   - Web Dashboard: [http://localhost:8000](http://localhost:8000)
   - API Docs (Swagger UI): [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Running the Verification Test Suite

Verify all AI pipeline components (Log parsing, spell check, embeddings similarity matching, and classification) by running:

```bash
python -m unittest backend/tests/test_pipeline.py
```

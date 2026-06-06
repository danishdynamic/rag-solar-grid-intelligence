# Solar Grid Intelligence (RAG Engine)

An asynchronous vector ingestion and semantic search pipeline built with FastAPI and PostgreSQL (`pgvector`), utilizing the Gemini API to analyze solar thermal degradation data.

## 🚀 Key Features

* **Matryoshka Vector Truncation:** Real-time embedding extraction using `gemini-embedding-001`, natively constrained to 768 dimensions at the API boundary.
* **Hybrid Relational Architecture:** High-throughput batch insertions utilizing `asyncpg` connection pools alongside JSONB containment operators (`@>`) for metadata filtering.
* **Idempotency Safeguard:** Upstream SHA-256 document content hashing to eliminate redundant vector compute cost and duplicate row entry collisions.
* **Atomic Transactions:** Fully isolated transaction tracking blocks ensuring zero orphan rows or database corruption.

![alt text](image.png)

---

## 🛠️ Tech Stack

* **Backend Framework:** FastAPI (Python 3.14+)
* **Vector Model API:** Google GenAI SDK (`gemini-embedding-001`)
* **Database Layer:** PostgreSQL with `pgvector` extension
* **Database Driver:** `asyncpg` (Asynchronous Python-PostgreSQL Link)

---

## 📦 Quick Start

### 1. Prerequisites
Ensure you have Docker running (for PostgreSQL/pgvector) and Python 3.14+ installed.

### 2. Environment Setup
Create a `.env` file in the root directory:
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
DATABASE_URL=postgresql://postgres:postgres@localhost:5433/vector_db

-- Optional: Override embedding model (default is `gemini-embedding-001`)
EMBEDDING_MODEL=gemini-embedding-001
```

### 3. Installation & Run

```
# Clone the repository
git clone [https://github.com/danishdynamic/solar-grid-intelligence.git](https://github.com/danishdynamic/solar-grid-intelligence.git)
cd solar-grid-intelligence

# Set up virtual environment
py -m venv .venv
source .venv/Scripts/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the application engine
uvicorn app.main:app --reload
```
---



### 🔍 Core API Endpoints

- `POST /api/v1/ingest` - Ingests text documents, parses chunks, generates embeddings, and saves downstream vectors.

- `POST /api/v1/search` - Executes indexed HNSW cosine distance vector matching combined with native JSONB filtering.

- `GET /health` - System operational diagnostics gate.

- Go to http://127.0.0.1:8000/docs to access the interactive Swagger documentation.
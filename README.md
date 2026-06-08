# Solar Grid Intelligence (RAG Engine)

An enterprise-grade Retrieval-Augmented Generation (RAG) platform built with FastAPI, PostgreSQL (`pgvector`), Gemini Embeddings, and Streamlit.

The system ingests domain-specific solar thermal degradation knowledge, generates vector embeddings, performs hybrid semantic retrieval, and maintains database-backed conversational memory for contextual question answering.

![Solar Grid Intelligence](image.png)
---

## 🚀 Features

### 🔹 Semantic Vector Search

* Real-time embedding generation using Gemini's `gemini-embedding-001`
* Native Matryoshka embedding truncation to **768 dimensions**
* Optimized cosine similarity retrieval using PostgreSQL `pgvector`

### 🔹 Hybrid Retrieval

Combines:

* Dense vector similarity search
* Sparse keyword relevance matching
* Metadata-aware filtering through PostgreSQL JSONB operators

This provides higher retrieval quality than pure vector search alone.

### 🔹 Knowledge Base Ingestion Pipeline

* Automatic text chunking
* Batch embedding generation
* High-throughput asynchronous inserts
* SHA-256 document fingerprinting for idempotent ingestion

### 🔹 Database-Backed Session Memory

Persistent conversation history stored in PostgreSQL:

* Multi-turn contextual conversations
* Session-aware retrieval
* Historical context preservation
* Memory survives application restarts

### 🔹 Atomic Transaction Processing

Fully isolated transactional workflows ensure:

* No orphan vectors
* No partial document ingestion
* Consistent metadata persistence
* Rollback safety on failure

### 🔹 Streamlit Frontend

Interactive web interface for:

* Conversational querying
* Retrieval inspection
* Session management
* Rapid experimentation and demos

---

## 🏗️ Architecture

```text
                 ┌───────────────────┐
                 │   Streamlit UI    │
                 └─────────┬─────────┘
                           │
                           ▼
                 ┌───────────────────┐
                 │ FastAPI Backend   │
                 └─────────┬─────────┘
                           │
        ┌──────────────────┼──────────────────┐
        ▼                  ▼                  ▼

┌──────────────┐  ┌────────────────┐  ┌─────────────────┐
│ Gemini API   │  │ Session Memory │  │ Search Engine   │
│ Embeddings   │  │ PostgreSQL     │  │ Dense + Sparse  │
└──────┬───────┘  └────────┬───────┘  └────────┬────────┘
       │                   │                   │
       └───────────────────┴───────────────────┘
                           │
                           ▼
               ┌────────────────────┐
               │ PostgreSQL +       │
               │ pgvector           │
               └────────────────────┘
```

---

## 🛠️ Technology Stack

| Component    | Technology                      |
| ------------ | ------------------------------- |
| Backend API  | FastAPI                         |
| Frontend     | Streamlit                       |
| Embeddings   | Gemini (`gemini-embedding-001`) |
| Database     | PostgreSQL                      |
| Vector Store | pgvector                        |
| Driver       | asyncpg                         |
| ORM Layer    | SQL-first async architecture    |
| Memory Store | PostgreSQL                      |
| Search       | Hybrid Dense + Sparse Retrieval |

---

## 📂 Project Structure

```text
solar-grid-intelligence/

├── app/
│   ├── routers/
│   │   ├── ingest.py
│   │   ├── search.py
│   │   └── query.py
│   │
│   ├── database.py
│   ├── embedding_client.py
│   ├── retrieval.py
│   ├── memory.py
│   └── main.py
│
├── frontend/
│   └── streamlit_app.py
│
├── scripts/
│   └── seed_knowledge_base.py
│
├── .env
├── requirements.txt
└── README.md
```

---

# ⚙️ Setup

## 1. Prerequisites

Ensure the following are installed:

* Python 3.11+
* Docker Desktop
* PostgreSQL (or Dockerized PostgreSQL)

---

## 2. Environment Variables

Create a `.env` file in the project root.

```env
GEMINI_API_KEY=your_actual_gemini_api_key

DATABASE_URL=postgresql://postgres:postgres@localhost:5433/vector_db

EMBEDDING_MODEL=gemini-embedding-001
```

---

## 3. Clone Repository

```bash
git clone https://github.com/danishdynamic/solar-grid-intelligence.git

cd solar-grid-intelligence
```

---

## 4. Create Virtual Environment

### Windows

```bash
py -m venv .venv

.venv\Scripts\activate
```

### Linux / macOS

```bash
python -m venv .venv

source .venv/bin/activate
```

---

## 5. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 6. Start PostgreSQL + pgvector

```bash
docker compose up -d
```

---

## 7. Seed the Knowledge Base

Populate the vector database with solar degradation knowledge:

```bash
python scripts/seed_knowledge_base.py
```

The script will:

* Load source knowledge documents
* Chunk content
* Generate embeddings
* Insert vectors and metadata
* Skip duplicates automatically

---

## 8. Start the API

```bash
uvicorn app.main:app --reload
```

Backend becomes available at:

```text
http://127.0.0.1:8000
```

Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

---

## 9. Launch Streamlit Frontend

```bash
streamlit run frontend/streamlit_app.py
```

Frontend becomes available at:

```text
http://localhost:8501
```

---

# 🔍 API Endpoints

## Ingest Documents

```http
POST /api/v1/ingest
```

Processes documents through:

1. Chunking
2. Embedding generation
3. Vector persistence
4. Metadata indexing

---

## Search Knowledge Base

```http
POST /api/v1/search
```

Performs:

* Dense vector retrieval
* Sparse keyword matching
* Metadata filtering
* Result ranking

---

## Conversational Query

```http
POST /api/v1/query
```

Provides:

* Context-aware RAG responses
* Session memory integration
* Historical conversation retrieval

---

## Health Check

```http
GET /health
```

Returns service readiness information.

Example:

```json
{
  "status": "healthy"
}
```

---

# 🧠 Retrieval Pipeline

```text
User Question
      │
      ▼
Generate Embedding
      │
      ▼
Hybrid Retrieval
(Dense + Sparse)
      │
      ▼
Retrieve Context
      │
      ▼
Inject Session Memory
      │
      ▼
Generate Response
      │
      ▼
Persist Conversation
```

---

# 📈 Production Characteristics

* Asynchronous I/O throughout the stack
* Connection pooling via asyncpg
* Transaction-safe ingestion
* Duplicate prevention through SHA-256 hashing
* PostgreSQL-native vector indexing
* Memory-aware RAG architecture
* Horizontal scaling friendly
* Container deployment ready

---

# 📄 License

MIT License

---

Built using FastAPI, PostgreSQL, pgvector, Gemini Embeddings, and Streamlit.

# ⚙️ ABC Solutions HR RAG Agent - Backend

FastAPI backend service powering the **ABC Solutions HR RAG Agent**, built with **LangGraph**, **ChatGroq**, **local FAISS vector store**, and **PostgreSQL (NeonDB)**.

---

## 🛠️ Tech Stack & Dependencies

- **FastAPI & Uvicorn**: High-speed REST API server.
- **LangChain & LangGraph**: Agentic graph orchestration, sub-query routing, and state persistence.
- **ChatGroq (`llama-3.3-70b-versatile`)**: High-performance LLM for classification and response synthesis.
- **HuggingFace Embeddings (`sentence-transformers/all-MiniLM-L6-v2`)**: Local, CPU-based embeddings (zero API key needed).
- **FAISS (`faiss-cpu`)**: Local vector database supporting metadata filtering.
- **PostgreSQL (`langgraph-checkpoint-postgres` + `psycopg-pool`)**: Short-term conversation memory, thread listing, and session history retrieval.
- **ReportLab & PyPDF**: PDF document generation and document ingestion.

---

## 🔌 API Endpoints

- `GET /api/departments` - Returns supported departments and policy descriptions.
- `POST /api/chat` - Runs the LangGraph hybrid RAG agent for a query with optional `department` filter and `thread_id`.
- `GET /api/threads` - Lists saved conversation sessions from PostgreSQL checkpoints (with title, message count, and department).
- `GET /api/history/{thread_id}` - Restores full message history, retrieved document chunks, and department metadata for a thread.

---

## 🚀 Running the Backend

1. Ensure your `.env` contains:
   ```env
   GROQ_API_KEY=your_groq_api_key
   POSTGRES_URL=postgresql://user:password@host/neondb?sslmode=require
   ```
2. Build data & index:
   ```bash
   uv run scripts/generate_mock_data.py
   uv run scripts/ingest.py
   ```
3. Run FastAPI server:
   ```bash
   uv run main.py
   ```
   Server will listen on `http://localhost:8000`.

---

## 🧪 Testing Scripts

- `uv run scripts/test_retrieval.py` - Tests department metadata filtering.
- `uv run scripts/test_memory.py` - Tests PostgreSQL multi-turn session persistence.
- `uv run scripts/test_multi_department.py` - Tests sub-query decomposition across multiple manuals.

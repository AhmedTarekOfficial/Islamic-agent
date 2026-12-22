# Noor Al-Ilm (نور العلم) — Islamic Agentic AI Platform

An evidence-grounded Islamic knowledge agent built with **LangChain v1**, **ChatGroq**, **Hybrid RAG (ChromaDB + BM25)**, **persistent two-tier memory (SQLite + LangChain Middleware)**, and a bilingual **FastAPI + Web UI** interface.

---

## Key Features

- **LangChain v1 Agent (`create_agent` + `ChatGroq`):** Plans across multiple steps, asks clarifying questions when queries are ambiguous, chains tools, and verifies retrieved evidence before answering.
- **6 Real-Time Custom Tools:**
  1. `quran_verse_lookup` — Live lookup from AlQuran Cloud API (Uthmani text + Tafsir al-Muyassar).
  2. `quran_semantic_search` — Meaning-based vector search over all **6,236 Qur'anic verses** + Tafsir in ChromaDB.
  3. `knowledge_rag_search` — 5-step **Hybrid RAG** over indexed PDF books (ChromaDB semantic + BM25 lexical + RRF + dynamic re-chunking + cosine/keyword reranking + relevance cutoff + page citations).
  4. `web_search` — Live Tavily search restricted to `islamweb.net`.
  5. `get_learner_profile` & `update_learner_profile` — Persistent cross-session learner memory via LangChain `ToolRuntime`.
- **Two-Tier Memory:**
  - **Long-Term (Cross-Session):** SQLite `learner_profiles` auto-injected on every request via `@dynamic_prompt` (remembers learner level, preferred language/style, interests, and progress across new chats).
  - **Short/Mid-Term (Long Conversations):** LangChain `SummarizationMiddleware` automatically summarizes older turns once a conversation exceeds 8 messages or 2,800 tokens while keeping the latest 6 messages verbatim.
- **Bilingual Web UI (Arabic RTL / English LTR):** Dark/light mode, persistent chat history sidebar, PDF/DOCX/TXT document uploads, and clickable verified source cards.

---

## Project Structure

```text
.
├── app.py                          # FastAPI entry point serving API + Web UI
├── requirements.txt                # Pinned Python dependencies
├── .env.example                    # Environment variable template
├── data/
│   ├── chroma_db/                  # Persistent ChromaDB collections (Quran + Books)
│   ├── quran_index/                # Pre-computed Quran embeddings & metadata
│   └── chat_history.db             # SQLite store for chats & learner profiles (runtime)
├── knowledge/                      # PDF books organized by category subfolder
└── src/
    ├── Agentic_system/
    │   ├── agent.py                # LangChain agent, SummarizationMiddleware & @dynamic_prompt
    │   ├── instructions.py         # Scholarly persona & 4-step reasoning/planning rules
    │   ├── functions.py            # 6 custom tools + AgentContext
    │   ├── memory.py               # Multi-collection ChromaDB manager
    │   ├── quran_search.py         # Quran embedding index builder & semantic search
    │   └── retrival/               # 5-step Hybrid RAG pipeline (loader, hybrid_search, reranker)
    ├── Routes/
    │   ├── user_routes.py          # FastAPI routes (/api/chat, /api/conversations, /api/profile)
    │   └── chat_store.py           # SQLite persistence for conversations & learner profiles
    └── temp/                       # Frontend web UI (HTML, CSS, JS, Three.js scene)
```

---

## Quick Start

### 1. Create & Activate a Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` and add your API keys:
```bash
cp .env.example .env
```
Fill in at minimum:
- `GROQ_API_KEY`
- `TAVILY_API_KEY`
- *(Optional — Full Visual Tracing)* Set `LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY`, and `LANGSMITH_PROJECT=noor-al-ilm` to trace every LLM step, tool call, latency, and token count in [LangSmith](https://smith.langchain.com).

### 3. Build / Update Knowledge Indexes *(if not already present in `data/`)*
```bash
# Index all 6,236 Quran verses + Tafsir al-Muyassar into ChromaDB
python -m src.Agentic_system.quran_search

# Index PDF books placed under knowledge/<category>/
python -m src.Agentic_system.retrival.pipeline --index
```

### 4. Run the Application
```bash
python app.py
```
Then open **http://127.0.0.1:8000** in your browser.

---

## Main API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Serves the Noor Al-Ilm bilingual Web UI |
| `GET` | `/api/health` | Returns active model and registered agent tools |
| `POST` | `/api/chat` | Sends a question (+ optional attachments) to the agent |
| `GET` | `/api/conversations` | Lists saved chat threads |
| `GET` / `DELETE` | `/api/conversations/{id}` | Reads or deletes a conversation |
| `GET` / `PUT` | `/api/profile/{user_id}` | Reads or updates a learner's persistent cross-session profile |

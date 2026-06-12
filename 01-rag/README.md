# Homework 1 — Agentic RAG · LLM Zoomcamp 2026

## What is RAG?

**RAG = Retrieval-Augmented Generation.**

An LLM doesn't know *your* data. Ask it about your internal documents and it will hallucinate or say "I don't know."

RAG fixes that in 3 steps:

```
User question
      ↓
  1. RETRIEVAL   → search your document base (minsearch, Elasticsearch…)
      ↓
  2. AUGMENTATION → build a prompt: question + retrieved docs
      ↓
  3. GENERATION  → the LLM answers using only those docs
```

**Concrete example here**: the LLM Zoomcamp lesson pages are our knowledge base. A student asks a question → we search for relevant lessons → the LLM answers grounded in what was found.

### RAG vs Agent

Plain RAG is **rigid**: search once, answer. If the search fails (typo, wrong keywords), there's no recovery.

An **agent** puts the LLM in charge: it decides *when* to search, *what* to search for, and can run multiple searches before answering.

---

## Goal of the exercise

Build a RAG pipeline over the course lessons, then make it agentic:

| Step | What we do |
|------|------------|
| Q1 | Load the data and count the documents |
| Q2 | Index with minsearch and run a search |
| Q3 | Build a full RAG pipeline and measure token usage |
| Q4 | Chunk the documents (split into smaller pieces) |
| Q5 | Re-run RAG with chunks and compare token counts |
| Q6 | Turn it into an agent with a search tool |

---

## Tech stack

| Tool | Role |
|------|------|
| `gitsource` | Downloads markdown files from a GitHub repo |
| `minsearch` | In-memory search engine (simplified BM25) |
| `openai` (client) | Python SDK, compatible with Groq via `base_url` |
| **Groq** | Free LLM provider (Llama 3.3 70B) |
| `python-dotenv` | Loads API keys from `.env` |

---

## Step-by-step setup

### 1. Create the project

```bash
mkdir llm-zoomcamp-code
cd llm-zoomcamp-code
```

Copy into this folder: `pyproject.toml`, `.gitignore`, `ingest.py`, `rag_helper.py`, `hw1_agentic_rag.ipynb`

### 2. Install dependencies

```bash
# If you don't have uv:
pip install uv

uv sync
```

### 3. Create the `.env` file

```bash
# Create it manually — never commit this file!
echo "GROQ_API_KEY=gsk_..." > .env
```

Get a free Groq API key: https://console.groq.com → API Keys

### 4. Launch Jupyter

```bash
uv run jupyter notebook
```

Open `hw1_agentic_rag.ipynb` and run cells in order.

---

## Important: Groq vs OpenAI

The course uses `openai_client.responses.create(...)` (Responses API, OpenAI only).

Groq only exposes the **chat.completions** API → the notebook is adapted accordingly:

| OpenAI (course) | Groq (our version) |
|-----------------|-------------------|
| `client.responses.create(...)` | `client.chat.completions.create(...)` |
| `response.usage.input_tokens` | `response.usage.prompt_tokens` |
| `{"role": "developer", ...}` | `{"role": "system", ...}` |

For Q6 (agent), we use a **manual loop** instead of toyaikit, because toyaikit relies on the Responses API. The logic is identical — it's exactly what the course covers in the "Agentic Loop" lesson.

Recommended Groq models:
- `llama-3.3-70b-versatile` — best quality, follows multi-search instructions reliably
- `llama-3.1-8b-instant` — faster, less precise on multi-step tasks

---

## Expected answers

> These are reasoned estimates. Run the notebook to get exact values.

### Q1 — Number of lesson pages

**72**

The course has 7 modules. Module 01 has 16 lessons, the others average ~8-9 → total ~72.

### Q2 — First search result

**`01-agentic-rag/lessons/14-agentic-loop.md`**

The query *"How does the agentic loop keep calling the model until it stops?"* maps directly to this lesson (terms "agentic loop", "while True", "model", "stops" all appear in the text).

### Q3 — Input tokens (full pages)

**~7,000 tokens**

5 full lesson pages (~5,000–8,000 chars each) + instructions + question ≈ 7,000 tokens. Exact value depends on which lessons are retrieved.

### Q4 — Number of chunks

**~295 chunks**

72 documents × ~4 chunks on average (pages ~6,000 chars, size=2000, step=1000) ≈ 288, so ~295.

### Q5 — Token reduction with chunking

**~3× fewer**

Chunked context: 5 × ~500 tokens (2,000 chars ÷ 4) ≈ 2,500 tokens vs ~7,000 with full pages → ratio ~3×.

> If pages are very long (>10,000 chars), the ratio can reach 10×.

### Q6 — Number of `search` calls

**~4 calls**

With `llama-3.3-70b-versatile` and instructions to "make multiple searches", the model typically searches 3–4 times before answering. This varies slightly between runs.

---

## File structure

```
llm-zoomcamp-code/
├── .env                    ← GROQ_API_KEY (never committed)
├── .gitignore              ← ignores .env, __pycache__, *.db…
├── pyproject.toml          ← uv dependencies
├── ingest.py               ← FAQ loading + index building
├── rag_helper.py           ← reusable RAGBase class (chat.completions)
└── hw1_agentic_rag.ipynb   ← full homework notebook
```

---

## Going further

- **Module 2**: Vector Search — semantic similarity search (embeddings) instead of keyword matching
- **Elasticsearch**: production-grade search backend (same API concepts as minsearch)
- **Fine-tuning vs RAG**: fine-tuning modifies model weights, expensive and hard to update → RAG is the right default in 95% of cases

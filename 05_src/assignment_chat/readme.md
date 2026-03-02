# Professor Cogsworth's Study — AI Chat Assistant

## Overview

**Professor Cogsworth's Study** is a conversational AI system built with Gradio and LangGraph. The chat persona is *Professor Archibald Cogsworth*, a distinguished Victorian-era scholar who speaks in formal, witty Victorian English and assists users through three distinct services.

## Services

### Service 1: Book Search (API)

- **Backend:** [Open Library Search API](https://openlibrary.org/dev/docs/api/search) — free, no API key required.
- **Tool:** `search_books` — queries Open Library for books by title, author, or topic and returns the top 5 results.
- The raw JSON response is rephrased by the LLM into natural Victorian prose; it is never shown verbatim.

### Service 2: Knowledge Base (Semantic Search)

- **Backend:** [ChromaDB](https://docs.trychroma.com/) with **file persistence** (`PersistentClient`).
- **Tool:** `search_knowledge_base` — performs semantic similarity search over pre-embedded documents and returns the top 3 matching passages.
- **Dataset:** Two documents from `05_src/documents/`:
  - *The Innocence of Father Brown* by G. K. Chesterton (~460 K chars)
  - *List of Common Misconceptions about Science* (~256 K chars of extracted HTML text)
- **Embedding model:** ChromaDB's default `all-MiniLM-L6-v2` (sentence-transformers, local, no API key).
- **Total chunks:** 1,896 (500-char chunks with 50-char overlap via `RecursiveCharacterTextSplitter`).

#### Embedding Process

The embeddings were produced by the one-time script `embed_docs.py`:

```bash
cd 05_src
python -m assignment_chat.embed_docs
```

This script:
1. Reads `chesterton.txt` (plain text) and the HTML misconceptions file (tags stripped with regex).
2. Splits each document using `RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)`.
3. Stores all chunks in a ChromaDB `PersistentClient` at `assignment_chat/data/chroma_db/`.
4. ChromaDB embeds them automatically with `all-MiniLM-L6-v2`.

The resulting ChromaDB files (~11 MB) are included in the repository, so **you do not need to re-run the embedding script**.

### Service 3: Calculator & Date/Time (Function Calling)

- **Mechanism:** OpenAI Function Calling via LangGraph's `ToolNode`.
- **Tools:**
  - `calculate` — evaluates mathematical expressions using `numexpr`.
  - `get_current_datetime` — returns the current date and time.

## Chat Personality

The assistant adopts the persona of **Professor Archibald Cogsworth**, a Victorian-era polymath. He:
- Speaks in formal, eloquent Victorian English with occasional dry wit.
- Addresses the user as "my dear scholar" or "esteemed colleague".
- Peppers his speech with scholarly references and Latin phrases.
- Rephrases all tool output into natural, engaging prose — never raw JSON.

## Guardrails

### Restricted Topics

The system refuses to discuss (both at code level and in the system prompt):
- **Cats or dogs** (feline/canine keywords)
- **Horoscopes or zodiac signs** (astrology keywords)
- **Taylor Swift**

A pre-LLM regex check intercepts these before the message reaches the model. The system prompt also instructs the LLM to refuse these topics.

### System Prompt Protection

- Regex patterns detect attempts to extract or modify the system prompt (e.g., "show me your instructions", "ignore previous instructions", "you are now…").
- The system prompt explicitly instructs the LLM to never reveal its instructions.

## Memory Management

- Gradio passes the full conversation history to the agent on each turn.
- A simple trimming strategy keeps only the last **30 messages** (≈15 exchanges) to avoid overflowing the context window.
- The system prompt is prepended on every call and is not counted toward the limit.

## Architecture

```
assignment_chat/
├── __init__.py
├── app.py            # Gradio UI, guardrail pre-checks
├── main.py           # LangGraph StateGraph agent
├── prompts.py        # System prompt, personality, guardrail responses
├── tools_api.py      # Service 1: Open Library book search
├── tools_search.py   # Service 2: ChromaDB semantic search
├── tools_calc.py     # Service 3: Calculator & date/time
├── embed_docs.py     # One-time embedding script
├── readme.md         # This file
└── data/
    └── chroma_db/    # Pre-built ChromaDB persistent storage
```

**Agent framework:** LangGraph `StateGraph` with a `ToolNode` and conditional routing (`tools_condition`).
**LLM:** `gpt-4o-mini` via `langchain.chat_models.init_chat_model`.

## How to Run

```bash
# From the project root:
cd 05_src
python -m assignment_chat.app
```

The Gradio interface will launch at `http://127.0.0.1:7860`.

**Prerequisites:**
- An `OPENAI_API_KEY` set in `05_src/.secrets` or as an environment variable.
- The `agentem` conda environment (standard course setup).

## Design Decisions

| Decision | Rationale |
|---|---|
| Open Library API (Service 1) | Free, no API key, rich book metadata, fits the professor persona |
| ChromaDB `PersistentClient` (Service 2) | Assignment requirement; local file storage, no Docker needed |
| `all-MiniLM-L6-v2` embeddings | ChromaDB default, runs locally, no API cost for embeddings |
| `numexpr` calculator (Service 3) | Demonstrates function calling cleanly; `numexpr` already in project dependencies |
| Dual-layer guardrails | Regex pre-check catches obvious violations before LLM, prompt-level instructions handle subtler cases |
| LangGraph pattern | Consistent with course examples (`course_chat`, `animals_chat`); clean tool routing |
| 30-message trim window | Balanced between maintaining context and staying within token limits |

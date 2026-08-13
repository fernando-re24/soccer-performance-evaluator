# Soccer Player Performance Agent System

A local-first agent system for grounded, natural-language questions about
Champions League player performance — e.g. *"How did Lamine Yamal perform
in his last Champions League match compared to his average?"*

This repository is the **starter version**: it establishes the
architecture, project structure, database foundation, local LLM
integration, and a minimal agent workflow. It is intentionally small — the
research/RAG layer, multi-agent orchestration, and real data ingestion are
scoped as follow-up work (see [Roadmap](#roadmap)).

## Table of contents

1. [Project overview](#project-overview)
2. [Current architecture](#current-architecture)
3. [Future architecture](#future-architecture)
4. [Technology stack](#technology-stack)
5. [Local setup](#local-setup)
6. [Installing Ollama](#installing-ollama)
7. [Pulling and running the model](#pulling-and-running-the-model)
8. [Starting PostgreSQL](#starting-postgresql)
9. [Running migrations](#running-migrations)
10. [Seeding the database](#seeding-the-database)
11. [Starting FastAPI](#starting-fastapi)
12. [Example API request](#example-api-request)
13. [Running tests](#running-tests)
14. [Roadmap](#roadmap)

## Project overview

The eventual system will:

1. Maintain player/match statistics for the previous three Champions League seasons.
2. Update statistics after each matchday via a sports statistics API.
3. Calculate deterministic player performance metrics.
4. Use a local LLM to interpret the user's question.
5. Use tool/function calling to retrieve structured statistics.
6. Use a research agent to search the web for relevant articles.
7. Use RAG to retrieve relevant articles.
8. Use multiple agents to analyze and synthesize the evidence.
9. Verify that generated claims are supported by structured data or sources.
10. Return a grounded natural-language response with sources.

**This starter project implements the foundation for that**: configuration,
database schema + migrations, a replaceable LLM abstraction, a minimal
LangGraph workflow, deterministic analytics, a small synthetic dataset, and
a FastAPI entry point. Web search, scraping, embeddings, and multi-agent
verification exist as clearly-marked stubs, not full implementations.

### Architectural principles

These hold throughout the project, starter version included:

- **The LLM interprets and synthesizes. It never calculates.** Every
  statistic is computed by Python/SQL (`app/analytics/`); the LLM only
  narrates numbers it's handed.
- **Agents interact with the system through tools** (`app/tools/`), not by
  reaching into the database or LLM client directly.
- **Structured data and unstructured research stay conceptually separate**
  (`statistics`/`analytics` vs. `articles`/`evidence` in `AgentState`).
- **The LLM provider is replaceable.** The rest of the app depends on the
  `LLMClient` protocol in `app/llm/ollama.py`, not on Ollama's HTTP API.
- **The application runs entirely locally.** No cloud LLM, no hosted
  vector DB, no external frontend — Open WebUI will be the eventual UI.

## Current architecture

```mermaid
flowchart TD
    User[User] -->|POST /chat| API[FastAPI]
    API --> Graph[LangGraph workflow]

    subgraph Graph[LangGraph workflow]
        direction TB
        Orchestrator[orchestrator node<br/>resolve player from query] --> Analytics[analytics node<br/>deterministic stats lookup]
        Analytics --> Response[response node<br/>LLM narrates the numbers]
    end

    Analytics --> DB[(PostgreSQL<br/>+ pgvector)]
    Orchestrator --> DB
    Response --> LLM[LLMClient protocol]
    LLM --> Ollama[Ollama<br/>local Llama model]

    Response --> API
    API -->|answer + evidence| User
```

The graph is deliberately linear today: `START -> orchestrator ->
analytics -> response -> END`. `app/agents/research.py` exists as a node
function (web search stub) but isn't wired into the graph edges yet —
adding it is a matter of new edges, not restructuring.

## Future architecture

```mermaid
flowchart TD
    User[User] --> WebUI[Open WebUI]
    WebUI --> API[FastAPI]
    API --> Orchestrator[LangGraph Orchestrator]

    Orchestrator --> AnalyticsAgent[Analytics Agent]
    AnalyticsAgent --> Postgres[(PostgreSQL)]

    Orchestrator --> ResearchAgent[Research Agent]
    ResearchAgent --> WebSearch[Web Search]
    WebSearch --> ArticleStore[(Article Store / pgvector)]

    AnalyticsAgent --> Verification[Verification Agent]
    ArticleStore --> Verification
    Verification --> Evidence[Evidence]
    Evidence --> Llama[Llama]
    Llama --> API
    API --> WebUI
```

## Technology stack

| Concern | Choice |
|---|---|
| Language | Python 3.12+ |
| API | FastAPI + uvicorn |
| Agent workflow | LangGraph |
| LLM runtime | Ollama (local), small Llama 3.x instruct model |
| Database | PostgreSQL + pgvector |
| ORM / migrations | SQLAlchemy 2.0 + Alembic |
| HTTP client | httpx |
| Validation | Pydantic / Pydantic Settings |
| Tests | pytest |
| Local infra | Docker Compose |

No frontend is built here — [Open WebUI](https://github.com/open-webui/open-webui)
is the intended eventual interface, talking to the FastAPI `/chat` endpoint.

## Local setup

```bash
git clone <this repo>
cd soccer-performance-evaluator
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

`.env` defaults match `docker-compose.yml`'s defaults, so the two stay in
sync without edits for local development.

## Installing Ollama

**Option A — native install (recommended, works well on macOS/Linux/Windows):**

```bash
# macOS
brew install ollama
# or download from https://ollama.com/download

ollama serve   # if not already running as a background service
```

**Option B — Ollama via Docker** (useful on Linux hosts, or if you don't
want a native install; GPU passthrough varies by OS so this isn't the
default):

```bash
docker compose --profile ollama up -d ollama
```

If you use Option B, set `OLLAMA_BASE_URL=http://localhost:11434` in `.env`
when calling it from the host, same as Option A — the container publishes
port 11434.

## Pulling and running the model

```bash
ollama pull llama3.2:3b-instruct-q4_K_M
```

This matches the `OLLAMA_MODEL` default in `.env.example`. Any small Llama
3.x instruct-tuned model works — update `OLLAMA_MODEL` if you pick a
different one. Ollama serves the model on demand; there's no separate "run"
step needed once it's pulled.

## Starting PostgreSQL

```bash
docker compose up -d postgres
```

This starts a `pgvector/pgvector:pg16` container (Postgres + pgvector
preinstalled) with a persistent volume and the credentials from `.env`.

## Running migrations

```bash
alembic upgrade head
```

The initial migration creates the `vector` extension and the full starter
schema (`teams`, `players`, `competitions`, `seasons`, `matches`,
`player_match_stats`, and a minimal `articles` table for the future RAG
layer).

## Seeding the database

```bash
python -m scripts.seed_database
```

Populates a small **fully synthetic** dataset: 2 teams, 5 players, 4
matches, and player-match stats for each — enough to meaningfully answer
"How did Mateo Rojas perform in his last match compared to his average?"
Use `--reset` to wipe and reseed. This will be replaced by real data via
`app/data/` + `scripts/ingest_history.py` once a sports statistics provider
is integrated.

## Starting FastAPI

```bash
uvicorn app.main:app --reload
```

## Example API request

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How did Mateo Rojas perform in his last match compared to his average?"}'
```

```json
{
  "answer": "...",
  "evidence": [
    {
      "source_type": "statistics",
      "summary": "Mateo Rojas vs. season average, match on 2025-11-05",
      "detail": { "player_id": "...", "match_id": "...", "metrics": { "...": "..." } }
    }
  ]
}
```

If Ollama isn't running or the model hasn't been pulled, `/chat` still
returns a 200 with the computed statistics — it just skips the LLM
narration step and says so (see `app/agents/graph.py:response_node`).

## Running tests

```bash
docker compose up -d postgres   # tests run against a real Postgres, not mocks
pytest
```

Tests exercise models, deterministic analytics, tools, and the API
(`/health` and `/chat`, with the LLM client mocked so tests don't depend on
Ollama being installed). **Note:** the test suite truncates all seeded
tables as part of its cleanup between tests — re-run
`python -m scripts.seed_database` afterward if you want the demo data back
for manual `/chat` testing.

## Roadmap

Recommended next tickets, roughly in order:

1. **SCR-19** — Wire a real sports statistics API into `app/data/api.py` and implement `app/data/ingest.py`.
2. **SCR-20** — Implement `scripts/ingest_history.py` to backfill 3 seasons of real Champions League data.
3. **SCR-21** — Expose `app/tools/*` as real Ollama tool-calling functions (wire `ToolSpec`/`tools=` into `OllamaClient.chat`) instead of the orchestrator's keyword match.
4. **SCR-22** — Implement `app/research/search.py` against a real web search API.
5. **SCR-23** — Implement `app/research/scraper.py` (fetch + clean article text).
6. **SCR-24** — Implement `app/research/embeddings.py` and start writing to `Article.embedding`; add a pgvector similarity-search repository function.
7. **SCR-25** — Add a Research Agent node to the LangGraph workflow (parallel to Analytics), merging `articles`/`evidence`.
8. **SCR-26** — Add a Verification Agent node that checks LLM claims against `evidence` before returning a response.
9. **SCR-27** — Add a scheduled job to refresh stats after each matchday via `app/data/ingest.py`.
10. **SCR-28** — Harden `/chat` (rate limiting, input validation on message length, structured error responses).

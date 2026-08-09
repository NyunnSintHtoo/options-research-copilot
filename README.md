# Options Research Copilot

A full-stack RAG assistant for options & derivatives research. Ask a research
question and get an answer grounded in a curated finance corpus with inline
citations; ask a pricing question and an agent extracts the parameters,
validates them against a schema, and prices the option with closed-form
Black-Scholes or antithetic-variate Monte Carlo — with standard errors and a
95% confidence interval attached.

Built with **FastAPI + Next.js 15 (App Router, TypeScript, Tailwind)**, JWT
auth, sliding-window rate limiting, and a retrieval pipeline (BM25 + dense +
re-ranking) evaluated on a **hand-labeled 150-question benchmark**.

The demo is **anonymous-first**: no login required. The browser generates a
UUID once, stores it in localStorage, and sends it as an `X-Anon-Id` header;
the backend get-or-creates a lightweight anonymous identity for it. The full
JWT register/login flow remains available through the `/auth` API endpoints
(a valid bearer token always wins over the anon header).

The whole system runs **fully offline with zero external services** — no
Postgres, no Redis, no API keys required — while keeping real
pgvector / Redis / Anthropic code paths that activate via environment
variables.

## Architecture

```mermaid
flowchart LR
    subgraph web [Next.js 15 frontend]
        UI[Chat workspace / Eval dashboard]
    end

    subgraph api [FastAPI backend]
        MW[Identity: JWT or X-Anon-Id<br/>+ rate limit middleware]
        RT{Intent router}
        subgraph rag [RAG pipeline]
            BM25[BM25 index]
            DENSE[Dense retrieval<br/>hashed TF-IDF, 512-dim]
            RRF[Reciprocal Rank Fusion]
            RERANK[Lexical-proximity re-ranker]
            ANS[Answerer<br/>Claude or extractive fallback]
        end
        subgraph agent [Pricing agent]
            EXT[Param extraction<br/>LLM w/ retries → regex fallback]
            VAL[Pydantic schema validation]
            BS[Black-Scholes + Greeks]
            MC[Monte Carlo<br/>antithetic, SE + 95% CI]
        end
    end

    subgraph storage [Storage]
        PG[(Postgres + pgvector)]
        SQL[(SQLite + NumPy<br/>local fallback)]
        REDIS[(Redis rate limits<br/>in-memory fallback)]
    end

    UI -->|JWT bearer| MW --> RT
    RT -->|research| BM25 & DENSE
    BM25 --> RRF
    DENSE --> RRF
    RRF --> RERANK --> ANS --> UI
    RT -->|pricing| EXT --> VAL --> BS & MC
    BS & MC --> UI
    DENSE <--> PG
    DENSE <--> SQL
    MW <--> REDIS
```

## Retrieval evaluation (real, reproducible numbers)

Scored on `backend/eval/benchmark.jsonl` — 150 hand-labeled questions over
the 101-chunk corpus (`python eval/run_eval.py`; full output in
[`backend/eval/results.md`](backend/eval/results.md)):

| Configuration | Recall@5 | MRR | Hits |
|---|---|---|---|
| BM25 only | 0.9600 | 0.8541 | 144/150 |
| Dense only | 0.9467 | 0.7990 | 142/150 |
| Hybrid (RRF) | 0.9733 | 0.8591 | 146/150 |
| **Hybrid + re-rank** | **0.9800** | **0.8770** | **147/150** |

The production path (hybrid + re-rank) fuses BM25 and dense candidate lists
with Reciprocal Rank Fusion, then applies a second-stage rank fusion between
the fused ranking and the re-ranker's ranking — beating BM25-only by +2.0
points Recall@5 and +2.3 points MRR.

## Quickstart (fully local, no services)

Backend (Python 3.12+):

```bash
cd backend
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt   # Linux/macOS: .venv/bin/pip
.venv/Scripts/python ingest.py                  # chunk + index the corpus
.venv/Scripts/python eval/run_eval.py           # optional: reproduce the eval
.venv/Scripts/python -m uvicorn app.main:app --port 8000
```

Frontend (Node 20+):

```bash
cd frontend
npm install
npm run dev          # http://localhost:3000  (proxies to NEXT_PUBLIC_API_URL)
```

Open http://localhost:3000 and start asking — **no login needed** (the
frontend sends a per-browser `X-Anon-Id` automatically). Answer generation
picks the first available provider: Claude (`ANTHROPIC_API_KEY`), then
Gemini (`GEMINI_API_KEY`), then the deterministic extractive answerer —
it never crashes keyless.

Tests:

```bash
cd backend && .venv/Scripts/python -m pytest tests/ -q   # 52 tests
```

### Docker (production-shaped stack)

```bash
docker compose up --build
# postgres/pgvector + redis + api (ingests into pgvector on boot) + web
```

## Configuration

All via environment variables (see `backend/.env.example`):

| Variable | Default | Effect |
|---|---|---|
| `DATABASE_URL` | _(unset)_ | Set → Postgres + pgvector store; unset → SQLite + NumPy cosine scan |
| `REDIS_URL` | _(unset)_ | Set → Redis sorted-set rate limiter; unset → in-process sliding window |
| `ANTHROPIC_API_KEY` | _(unset)_ | Set → Claude answer generation + LLM param extraction; unset → deterministic fallbacks |
| `ANTHROPIC_MODEL` | `claude-sonnet-5` | Claude model id |
| `JWT_SECRET` | dev value | HS256 signing secret (change in production) |
| `RATE_LIMIT_REQUESTS` / `RATE_LIMIT_WINDOW` | 60 / 60s | Sliding-window limit per user (JWT sub) or IP |
| `NEXT_PUBLIC_API_URL` (frontend) | `http://localhost:8000` | Backend base URL |

## API

| Method | Path | Identity | Description |
|---|---|---|---|
| POST | `/auth/register` | – | Create account, returns JWT |
| POST | `/auth/login` | – | Returns JWT |
| GET | `/auth/me` | JWT | Current user (strict bearer-token route) |
| POST | `/search` | JWT or `X-Anon-Id` | Retrieval only: `{query, k, mode: hybrid\|bm25\|dense, rerank}` |
| POST | `/chat` | JWT or `X-Anon-Id` | Routed: research → cited answer + sources; pricing → structured result |
| POST | `/price` | JWT or `X-Anon-Id` | Pricing directly: NL `query` or explicit `params`, engine `auto\|black_scholes\|monte_carlo` |
| GET | `/health` | – | Status + active backends |
| GET | `/metrics/eval` | – | Latest benchmark results (drives the frontend eval page) |

Identity resolution: a valid JWT bearer token wins; otherwise a well-formed
`X-Anon-Id` header (8-64 chars of `A-Za-z0-9_-`) get-or-creates an anonymous
identity; neither → 401. Rate limits key off the resolved identity.
Interactive docs at `http://localhost:8000/docs`.

### The pricing agent

1. `detect_intent` classifies the chat query (pricing vs research).
2. Parameter extraction: with an API key, Claude emits strict JSON validated
   against the `OptionParams` Pydantic schema; validation errors are fed back
   and extraction retried (up to 2 attempts). A deterministic regex extractor
   is the guaranteed fallback (and the primary path keyless).
3. Engine selection: Black-Scholes closed form (full Greeks) by default;
   Monte Carlo (100k paths, antithetic variates, standard error + 95% CI,
   closed-form cross-check note) when requested.

Example:

```bash
curl -X POST localhost:8000/chat -H "X-Anon-Id: demo-anon-12345678" \
  -H "Content-Type: application/json" \
  -d '{"query": "Use Monte Carlo to price a 6-month call, spot 100, strike 105, vol 25%, rate 4%"}'
# → {"kind":"pricing","pricing":{"engine":"monte_carlo","price":5.7522,
#     "mc":{"paths":100000,"antithetic":true,"std_error":0.0276,
#           "ci_low":5.6981,"ci_high":5.8063}, ...}}
```

## Demo models vs production models

This repo is designed to run anywhere (including CI) with no model weights or
GPU, so the retrieval components ship with **deterministic, dependency-free
stand-ins** behind pluggable interfaces — documented honestly:

| Component | Demo implementation (this repo) | Production slot (swap-in) |
|---|---|---|
| Dense embedder | IDF-weighted hashed n-gram TF-IDF (512-dim), `Embedder` interface | `sentence-transformers` MiniLM, OpenAI/Voyage embedding APIs |
| Re-ranker | Lexical proximity + IDF coverage scorer, `Reranker` interface | Cross-encoder (`ms-marco-MiniLM`), Cohere/Voyage rerank APIs |
| Answer generation | Extractive sentence-stitching with citations | Claude (`claude-sonnet-5`) via `ANTHROPIC_API_KEY`, or Gemini (`gemini-2.5-flash`) via `GEMINI_API_KEY` — both already wired; precedence Anthropic > Gemini > extractive |

The storage, fusion, eval harness, and API layers are model-agnostic; only
`embed()` / `score()` change. The eval numbers above measure the demo models
— re-run `eval/run_eval.py` after swapping to measure your own.

## Repository layout

```
backend/
  app/            FastAPI app: routers, retrieval, rag, agent, storage, auth
  corpus/         10 markdown docs → 101 chunks at ingest
  eval/           benchmark.jsonl (150 q), run_eval.py, results.md/json
  tests/          52 pytest tests (auth, identity, retrieval, pricing, agent, rate limit)
  ingest.py       chunk + embed + index the corpus
frontend/
  app/            Next.js App Router: landing, chat workspace, eval page
  components/     Nav, PricingCard
  lib/api.ts      typed API client
docker-compose.yml  pgvector + redis + api + web
.github/workflows/ci.yml  pytest + eval + next build
```

## Deploying to GCP Cloud Run

The API image is self-contained (it bakes the SQLite index at build time), so
the minimal deploy is two Cloud Run services:

```bash
# Backend
gcloud builds submit backend --tag gcr.io/$PROJECT/orc-api
gcloud run deploy orc-api --image gcr.io/$PROJECT/orc-api --port 8000 \
  --set-env-vars JWT_SECRET=$(openssl rand -hex 32) \
  --allow-unauthenticated

# Frontend (point it at the deployed API URL)
gcloud builds submit frontend --tag gcr.io/$PROJECT/orc-web \
  --substitutions _API=https://orc-api-xxxx.run.app
gcloud run deploy orc-web --image gcr.io/$PROJECT/orc-web --port 3000 \
  --allow-unauthenticated
```

For a production-grade setup:

- **Postgres/pgvector**: create a Cloud SQL Postgres instance, enable the
  `vector` extension, set `DATABASE_URL` on the API service, and run
  `python ingest.py` once (Cloud Run job) to index into pgvector.
- **Redis**: point `REDIS_URL` at a Memorystore instance so rate limits are
  shared across replicas.
- **Claude**: set `ANTHROPIC_API_KEY` (Secret Manager) to enable generative
  answers and LLM parameter extraction.
- Set `CORS_ORIGINS` on the API to the web service URL, and
  `NEXT_PUBLIC_API_URL` on the web build to the API URL.

## Disclaimer

Educational demo for portfolio purposes — not investment advice, and not a
production pricing library.

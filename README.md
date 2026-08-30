# MCP Skills

[![Python](https://img.shields.io/badge/python-3.12-blue)](https://www.python.org)
[![FastMCP](https://img.shields.io/badge/FastMCP-3.4.5-4f8cff)](https://gofastmcp.com)
[![chromadb](https://img.shields.io/badge/chromadb-1.5+-green)](https://github.com/chroma-core/chroma)
[![License](https://img.shields.io/badge/license-MIT-yellow)](LICENSE)

> **Skill-discovery MCP server for AI agents.** Before starting any task, an
> agent asks this server **which skills, workflows, MCP servers or AI agents
> apply** - and gets ranked, LLM-validated answers backed by a **live research
> pipeline** that finds, converts and indexes new knowledge from the web.
> `get_task_advice()` gives one-call, full-catalog guidance for any requirement.

```mermaid
flowchart LR
    A[Agent] -->|"get_task_advice / get_*_combined(task)"| M[MCP Server]
    M -->|research + discover| W[GitHub / GitLab / Web]
    M --> V[(chroma vector DB: skills, workflows, mcpservers, agents)]
    M -->|preprocess / rank / advice| L[DeepSeek]
    M --> E[events.jsonl]
    E --> D[Web Dashboard :8787]
```

## Features

- **64 MCP tools** across 7 catalog families, each with the full ranker set:
  `get_{skills,workflows,mcpservers,agents,docs,tools,features}_{vector,llm,combined,for_task,batch}`
  plus `get_task_advice` (raw prompt -> DeepSeek parse -> combined search on
  ALL catalogs -> LLM post-processed guidance with **plan, references and
  how_to_read**; returns top **20 skills** + up to 15 MCP servers ordered
  **free/self-hostable first** with per-server `run_hint`), per-kind
  `sync_*`, catalog admin (`add_skill`, `create_workflow`, `add_mcp_server`,
  `add_agent`, deletes), browsing (`list_*`, `get_*`, `similar_skills`,
  `skill_health`) and `get_help` / `status`.
- **Seven vector-indexed catalogs**: 2,600+ skills, 83 workflows (reusable
  skill+LLM plans), 13,500+ MCP servers (install/platform/IDE guides), 47 AI
  agents/IDEs, 57 docs (reference links), 61 free/open-source tools, 117
  product features (ecommerce, crypto, banking, COBIT/ITIL, CRM...) - each
  indexed in chroma with per-kind IDF + BM25.
- **Three ranking engines** per catalog: **vector** (chroma cosine + BM25,
  ~10ms), **LLM** (DeepSeek semantic with reasons, ~10-30s), **combined**
  (vector candidates fused with LLM picks via reciprocal-rank fusion - the
  default). LLM calls never return empty: automatic vector-only fallback.
- **`get_task_advice(prompt)`**: the one-call advisor. DeepSeek parses the raw
  prompt into a clean requirement (intent, constraints, focus), preprocesses
  per-catalog search queries, runs combined ranking on every catalog, then
  post-processes into a concrete plan: summary, recommended items, phased
  **plan**, ordered steps, cautions, **references** (skill file paths, repo/
  docs URLs, install commands), **how_to_read** (exact MCP calls to fetch
  full details), **combined_ranking** (the precise COMBINED function per
  catalog, e.g. `get_skills_combined(task)`) and **report** (a generalized
  20-section methodology report where every section lists the MCP functions
  to call and the actual combined-ranked hits - including a System MCP
  Discovery section for the local `agent-mcp-orchestrator` MCP).
- **LLM routing (per-role, editable from the dashboard LLM tab)**: every LLM
  call (ranking, advice, research, workflow composer, reviewer, incidents)
  is routed through a provider + model selected per role - API providers
  (DeepSeek, OpenAI, OpenRouter, Ollama, custom) and the agent CLIs detected
  on this machine (opencode Go/Zen, Claude, Codex, Cursor, ...) with their
  related models. Default: `opencode` + `deepseek-v4-pro`. Providers without
  a working key automatically fall back to the best available provider.
  The LLM tab shows **prices ($/1M tokens) per model** (from models.dev,
  refreshed at startup and on demand), **searchable model inputs**, a
  **Test** button per role with the live result next to the dropdown, a
  **provider availability panel** (dead providers grayed out - 401/402/no
  key are detected by probing) and **"Use best available"** to switch every
  role to the healthiest provider.
- **Permanent advice cache**: every full task-advice report is stored with
  its prompt (vectorized with the stable hashing embedder) into a dedicated
  chroma collection. New advice requests return `past_advice` - the most
  similar cached reports with the prompt, advice summary, the **LLM that
  produced it**, elapsed time and cosine similarity - so agents can reuse
  past plans instead of recomputing them.
- **Embedding provider selectable in the LLM tab**: offline hashing (default,
  silent - no more probe 404 spam), OpenAI, OpenRouter, Ollama or custom
  OpenAI-compatible endpoint + model. Changing it requires re-indexing.
- **System MCP discovery**: `get_system_mcp_status()` reads the local
  `agent-mcp-orchestrator` dashboard and returns ONLY the MCP servers
  installed/running on this machine (the installable catalog is excluded by
  design), so agents never mistake catalog entries for live services.
- **Live research on every request**: DeepSeek enriches the task, searches
  GitHub + GitLab + DuckDuckGo, converts web pages into standard skills,
  auto-detects MCP servers & AI agents, dedupes, writes, syncs, indexes -
  then ranks.
- **Daily auto-discovery** (Windows Task Scheduler) + **540+ tracked sources**
  with purpose filters (skills / mcp / agents); manual "Add Source" from the
  dashboard for future discovery runs.
- **Web dashboard** (:8787): Overview with all-catalog recommendation box
  (vector / LLM / combined / **Task advice** with live phase progress),
  "Discover Anything" with purpose selector, per-category sync buttons,
  catalog CRUD tabs, Sources (purpose-tagged), **Tools tab**, Query test-bench
  + searchable MCP Tool Runner, **LLM tab** (per-role provider/model routing),
  Stats, MCP info, Health (loading spinners), Live Log (SSE), **Incidents tab**
  (admin continual-improvement).
- **Reinforcement-style eval loop**: `evals.py` (50), `evals1000.py` (1000),
  `evals_catalog.py` (recall@3), `evals_all.py` (100 wide-domain tasks x 4
  catalogs + LLM-judged relevance + advice end-to-end) - drives catalog and
  ranking optimizations (results below).

## Quick start

```bash
git clone <your-private-clone> && cd MCP-Skills
python -m venv .venv && . .venv\Scripts\Activate.ps1   # Windows
pip install -r requirements.txt
cp .env.example .env                                    # add DEEPSEEK_API_KEY
python mcp_skills_server.py                             # MCP stdio server
python dashboard.py                                     # http://127.0.0.1:8787
```

Register the MCP in opencode (`opencode.example.json`), Claude Code,
Cascade/Devin (`.cascade/mcp.json`), Cursor, etc. All config is env-driven
(`.env`, git-ignored) - see [security](docs/architecture/security.md).

## Agent usage

```text
1. Agent receives a task.
2. Call get_task_advice(task) once -> parsed requirement + ranked hits from
   all 7 catalogs + a plan (summary, recommended items, phases, steps,
   cautions) + references + how_to_read (the exact follow-up calls).
3. Follow how_to_read: get_skill(name) for full instructions,
   get_workflow(name) for the workflow steps, get_mcp_server(name) /
   get_agent(name) for install guides; open the docs/tool URLs in references.
4. Apply the plan phase by phase, then verify before completion.
5. Optionally create_workflow(task) to save a reusable plan for later.
```

Prefer the **COMBINED** variant for a single catalog - it is the best default
for every catalog: `get_skills_combined`, `get_workflows_combined`,
`get_mcpservers_combined`, `get_agents_combined`, `get_docs_combined`,
`get_tools_combined`, `get_features_combined`. Use `get_*_batch` for many
tasks in one call, `get_*_vector` when speed matters, `get_*_llm` for
ambiguous semantic tasks.

## Benchmarks

| Suite | Scope | Result |
|---|---|---|
| `evals.py` (50 tasks) | combined ranker + judge | avg 0.85, ~0% top-1 fails after optimization |
| `evals1000.py` (1000 tasks) | batched corrective | LLM-ranked avg 0.83-0.84, ~2% fails |
| `evals_catalog.py` (100 samples) | workflows/mcp/agents/cross | **100% recall@3** across all catalogs |
| `benchmark.py` (200/1000) | vector+BM25 hybrid | recall@1 0.935 / 0.645 |
| `evals_all.py --fast` (100 tasks) | vector coverage x 4 catalogs | **100% non-empty** on all catalogs |
| `evals50.py` (50 tasks) | vector coverage x 6 catalogs | **100% non-empty** on all 6 catalogs; judged skills avg 0.60 |
| `evals_all.py` (25 judged) | LLM-judged best-of-3 relevance | skills 0.58 / workflows 0.22 / mcp 0.32 / agents 0.38 (vector-only; combined/advice higher) |
| `evals_all.py` (10 advice) | `get_task_advice` end-to-end | **10/10 OK**, 0 empty catalogs, avg 5.8 steps |
| `advice100.py` (100 tasks) | `get_task_advice` full run + analysis | see `docs/architecture/advice100-analysis.md` |

## Documentation

- [Architecture](docs/architecture/overview.md) (mermaid diagrams)
- [Dashboard user guide (frontend)](docs/user-guide-frontend.md)
- [Session log](CHATLOG.md)
- [MCP tools reference (all 64)](docs/architecture/tools.md)
- [Ranking engines & get_task_advice](docs/architecture/advice-and-ranking.md)
- [Research & discovery pipeline](docs/architecture/research-pipeline.md)
- [Evaluation loop & results](docs/architecture/evals.md)
- [Security & configuration](docs/architecture/security.md)
- [Development guide](docs/architecture/development.md)

## Configuration & API keys

Copy `.env.example` to `.env` (same folder as `mcp_skills_server.py`, git-ignored)
and fill in the keys you want. **Only `DEEPSEEK_API_KEY` is required** - every
other backend is optional and falls back gracefully when unset.

### Required

| Variable | What it powers | Free tier | How to get it |
|---|---|---|---|
| `DEEPSEEK_API_KEY` | LLM ranking, corrective/combined ranking, `get_task_advice`, research planning, workflow composition, incident analysis | No free tier - small one-time trial credit on signup, then pay-as-you-go (very cheap) | 1. Create an account at [platform.deepseek.com](https://platform.deepseek.com) · 2. Open **API Keys** → **Create new API key** · 3. Copy it into `.env` |

### Embeddings (optional - falls back to the built-in hashing embedder)

| Variable | What it powers | Free tier | How to get it |
|---|---|---|---|
| `EMBED_BASE_URL` | OpenAI-compatible embeddings endpoint (OpenAI, Voyage, ...). DeepSeek has no embeddings API - the probe fails and the offline embedder is used automatically. | depends on provider | Your embedding provider's API base URL, e.g. `https://api.openai.com/v1` |
| `EMBED_API_KEY` | embeddings key (defaults to `DEEPSEEK_API_KEY`) | depends on provider | From the same provider as `EMBED_BASE_URL` |
| `EMBED_MODEL` | embeddings model id (default `deepseek-embedding`) | — | Provider docs, e.g. `text-embedding-3-small` |

### Discovery web-search backends (all optional - DuckDuckGo is the always-on fallback)

Search backends activate only when the API key is set **and** the matching
search MCP server is registered in the `mcpservers` catalog.
**Recommended free setup:** Brave (2k/mo) + Google CSE (100/day) + Tavily (1k/mo).

| Variable | Backend | Free tier | How to get it |
|---|---|---|---|
| `GOOGLE_CSE_KEY` + `GOOGLE_CSE_ID` | Google Custom Search JSON API | ✅ **100 searches/day free**, then $5/1k | 1. [programmablesearchengine.google.com](https://programmablesearchengine.google.com) → create a search engine (any site, e.g. `*`) → copy the **Search engine ID (CX)** · 2. [console.cloud.google.com](https://console.cloud.google.com) → enable **Custom Search API** → **Credentials** → create API key |
| `SERPER_API_KEY` | Serper.dev Google-SERP API | ⚠️ 2,500 one-time free credits | [serper.dev](https://serper.dev) → sign up → copy the API key from the dashboard |
| `TAVILY_API_KEY` | Tavily search (`tavily-mcp`) | ✅ **1,000 credits/month free** | [tavily.com](https://tavily.com) → sign up → dashboard → **API Keys** |
| `EXA_API_KEY` | Exa semantic search (`exa-mcp`) | ✅ **Free plan** (~1,000 requests/month) | [exa.ai](https://exa.ai) → sign up → dashboard → **API Key** |
| `BRAVE_API_KEY` | Brave Search API (`brave-search-mcp`) | ✅ **2,000 queries/month free** (1 QPS) | [brave.com/search/api](https://brave.com/search/api) → sign up → **Subscribe** (free Developer plan) → copy the key |
| `PERPLEXITY_API_KEY` | Perplexity LLM search (`perplexity-mcp`) | ❌ No free tier (pay-as-you-go) | [docs.perplexity.ai](https://docs.perplexity.ai) → sign up → **API Keys** |
| `PERPLEXITY_MODEL` | Perplexity model id (default `sonar`) | — | Leave default unless you want another model |
| `FIRECRAWL_API_KEY` | Firecrawl search (`firecrawl`) | ✅ **500 credits/month free** | [firecrawl.dev](https://firecrawl.dev) → sign up → dashboard → **API Keys** |

### Tuning (no keys)

`RESEARCH_ENABLED=1`, `RESEARCH_COOLDOWN=300` (s), `RESEARCH_BUDGET=25` (s),
`RESEARCH_MAX_NEW=4`, `EMBED_BATCH=64`, `EMBED_DIM=512`.

## Security

No API keys are committed; all config is env-var driven (`.env`, git-ignored).
See [security.md](docs/architecture/security.md) for the full threat model,
proxy sanitization, and deployment guidance.

## License

MIT

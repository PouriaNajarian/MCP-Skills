# MCP Skills

A **FastMCP** (Python) server that an agent calls *before starting any task* to get a
**ranked list of skills** relevant to that task. Built for **speed** (vector search)
and **accuracy** (DeepSeek API semantic ranking).

## Architecture

```
task ──► get_skills_for_task(task, use_llm=False)
            │
            ├─ [default, ~10ms] Hybrid retrieval
            │     chromadb (persistent HNSW, cosine) top-50 pool
            │     re-ranked: 0.6*cosine + 0.4*BM25(word-level, normalized)
            │     query expansion for brand terms (powerpoint→pptx, excel→xlsx)
            │     Embedder: OpenAI-compatible /embeddings API (ENV-configurable)
            │              └─ fallback: offline hashing embedder (IDF-weighted
            │                 char n-grams, 512-dim) - instant, no model download
            │
            └─ [use_llm=True, ~10-30s] DeepSeek semantic ranking
                  Full catalog sent to deepseek-v4-flash via the DeepSeek API
                  (DEEPSEEK_API_KEY); returns the semantically most relevant
                  skills with reasons. Falls back to the opencode skill-ranker
                  subagent if no API key, then to vector results.

sync_skills()  ─► scans skills/ + skills.json, compares content hashes stored
                  in vector metadata: NEW → embed+add, CHANGED → re-embed,
                  REMOVED → delete. Runs automatically at startup (background
                  thread) and is exposed as a tool.
```

### Benchmark

**200 seeded tasks** (random subset of the catalog):

| Algorithm | recall@1 | recall@3 | recall@5 |
|---|---|---|---|
| Baseline (cosine-only, IDF cap 4, no stopword fix) | 0.54 | 0.645 | 0.675 |
| + stopword filtering, fair task framing | 0.585 | 0.715 | 0.765 |
| + IDF cap 6.0 | 0.60 | 0.72 | 0.745 |
| **Final: BM25 hybrid (0.6 cosine + 0.4 BM25)** | **0.71** | **0.795** | **0.815** |

**1000 seeded tasks** (every skill in the catalog, sampled with replacement — the
honest full-coverage number):

| Algorithm | recall@1 | recall@3 | recall@5 |
|---|---|---|---|
| Baseline (cosine-only) | 0.57 | 0.666 | 0.701 |
| **Final: BM25 hybrid** | **0.645** | **0.73** | **0.765** |

Real-world queries: 8/9 in top-5 before query expansion → **9/9 in top-3** after
(brand expansion fixes "powerpoint presentation" → claude-pptx).
1000-task server loop: **22.8s total (~23ms/task through stdio)**.
DeepSeek LLM path: 100% on sampled hard cases (e.g. powerpoint → claude-pptx).

Remaining vector misses are mostly sibling/duplicate skills (e.g. `openai-figma-*`
vs `figma-community-*` copies) where a close equivalent is returned.

Re-run anytime: `python benchmark.py --server --n 1000`

### Why no DeepSeek embeddings?
DeepSeek's API exposes only chat models (`deepseek-v4-flash`, `deepseek-v4-pro`) —
verified: `/v1/embeddings` returns 404 and the model list has no embedding model.
The server probes the configured embeddings endpoint at startup and automatically
falls back to the built-in hashing embedder. DeepSeek is still used for the
**semantic ranking** path via its chat API.

## Tools (MCP)

- `get_skills_vector(task, limit=5)` — local index only: chromadb cosine top-50 pool re-ranked with word-level BM25 (~10ms)
- `get_skills_llm(task, limit=5)` — DeepSeek semantic ranking of the full catalog, with per-skill reasons (~10-30s)
- `get_skills_combined(task, limit=5)` — **the recommended method**: (1) ALWAYS runs live
  research (new skills found/written/indexed), (2) the local index produces candidates,
  (3) those candidates are INJECTED into DeepSeek which **validates each one (corrective
  phase: related vs noise)**, keeps the related ones and adds its own picks from the full
  catalog, (4) returns the final list tagged with `engines`, `corrected`, `llm_reason`
  (~60-110s). Requires a client MCP timeout >= 180s (opencode: `experimental.mcp_timeout`).
- `get_skills_for_task(task, limit, use_llm)` — backwards-compatible wrapper (use_llm=False → vector, True → llm)
- `list_all_skills(category=...)` — browse the catalog
- `get_skill(name)` — full detail of one skill **including `file_content`** (full SKILL.md)
- `list_categories()` — distinct categories
- `add_skill(name, description, category)` — creates `skills/<name>/SKILL.md` **and**
  `~/.claude/skills/<name>/SKILL.md` (so opencode loads it after restart), then syncs
  the vector DB
- `sync_skills()` — re-index (new/changed/removed detection)
- `status()` — active embedder, index health
- `similar_skills(name)` — related skills via vector similarity
- `skill_health()` — catalog quality report (missing names, near-duplicates, categories)

## Workflows, MCP servers & AI agents catalogs

Beyond skills, the server indexes three more catalogs into chroma (same
hash-based sync, per-kind IDF + BM25, hybrid search):

**Workflows** (`workflows.json`, seeded 18 + user-created) — reusable skill+LLM
plans: ordered steps that reference skills and give the LLM concrete
instructions. `create_workflow(task)` has the LLM compose a tailored workflow
grounded on the best matching skills, saves it, and indexes it. MCP tools:
`get_workflows_for_task`, `get_workflow`, `list_workflows`, `list_workflow_categories`,
`create_workflow`.

**MCP servers** (`mcpservers.json`, seeded 33) — well-known MCP servers with
install command (npx/uvx/pip/docker), source URL, supported platforms
(windows/linux/mac) and IDEs (opencode, claude, cursor, devin, cline...). MCP
tools: `search_mcp_servers(query, platform, ide, category)`, `get_mcp_server`,
`add_mcp_server` (also registers the source with purpose `mcp`).

**AI agents / IDEs** (`agents.json`, seeded 33) — CLI agents, IDEs, extensions,
platforms, and visual tools (ComfyUI for video/image/audio, Whisper for audio,
DaVinci Resolve, Blender...) filterable by **usage area** (coding, video, audio,
image, design, automation, agents, chat, local-llm, rag...), with install
instructions and tutorial links. MCP tools: `search_agents(query, usage_area,
platform, category)`, `get_agent`, `add_agent`.

Seed/regenerate with `python seed_catalog.py`; re-index everything with
`sync_skills()` (now covers all four catalogs).

### Dashboard tabs
- **Workflows** — searchable/sortable table, category filter, detail modal with
  steps, and a "Compose Workflow" box (LLM creates + saves a workflow for any
  requirement)
- **MCP Servers** — search + platform/IDE/category filters, source & install
  links
- **Agents** — search + usage-area/platform/category filters, source & docs
  links
- **Sources** — new **purpose filter** (Skills / MCP Servers / Agents); MCP and
  agent sources are registered automatically when added

## Eval / optimization loop (50 mini-projects)

`evals.py` runs 50 tasks across wide domains (web, backend, mobile, devops, infra, data,
ml, ai, security, docs, design, cloud, payments, testing, perf, seo, games, iot,
blockchain, automation, ops, tools, desktop, workflow) through `get_skills_combined`
with a DeepSeek judge. Reinforcement-style rounds improved avg relevance
0.73 → 0.81 → **0.85**, fixing catalog gaps (docker, terraform, cron, astro, jwt, rust,
redis, sveltekit, sql-schema, web-scraping skills) and query noise (file paths in tasks).
Top-1 skill is correct on ~100% of tasks; results in `eval_results.json`.
Samples live in `d:\projects\mcp-skill-samples\` (50 folders with tasks).

## 1000-task sweep (`evals1000.py` + `gen1000.py`)

`gen1000.py` deterministically generates 1000 tasks across 24 domains (42/domain);
`evals1000.py` runs them through `get_skills_batch` (batched corrective ranking) with
a batched DeepSeek judge. Results:

- **Corrective combined (LLM-ranked): avg 0.83-0.84, ~2% fails** — stable across
  the 50-task and 1000-task runs
- **Vector-only fallback: avg 0.48** — only hit when the DeepSeek API times out
  under sustained load; the batch corrective retries once, then degrades gracefully

## Sources page (dashboard)

The **Sources** tab lists every tracked skill source (websites/GitHub/GitLab repos)
from `sources.json`: name, type (github/gitlab/marketplace), skills found, last
checked, enabled status, URL — with search, type/enabled filters, and sortable
columns (like the Skills tab). You can enable/disable/remove sources; new ones are
added automatically by research/discovery. Backend: `GET /api/sources`,
`GET /api/sources/types`, `POST /api/sources/<name>/toggle`, `DELETE /api/sources/<name>`.

## Catalog

Built from the `skills/` folder (a copy of `C:\Users\PrNaj\.claude\skills`): every
`SKILL.md` contributes its frontmatter `name`, `description`, and folder category.
Extra entries live in `skills.json`. Data is indexed into chromadb (`.chroma/`).

## Setup

```powershell
cd "D:\Projects\MCP Skills"
pip install -r requirements.txt
```

## Embeddings configuration (optional)

Copy `.env.example` to `.env` and set:

- `EMBED_BASE_URL` — OpenAI-compatible embeddings endpoint (e.g. OpenAI, Voyage)
- `EMBED_API_KEY` — key for that endpoint
- `EMBED_MODEL` — model id
- `EMBED_BATCH`, `EMBED_DIM` — tuning (default 64 / 512)

Without a working endpoint the server automatically uses the built-in hashing
embedder, so it works offline and instantly.

The `.env` file is needed because MCP clients spawn stdio servers with a
**filtered environment** (the Python MCP SDK only passes a whitelist of variables).

## Register with opencode

Already registered globally in `~/.config/opencode/opencode.jsonc`:

```json
{
  "mcp": {
    "mcp-skills": {
      "type": "local",
      "command": ["python", "D:\\Projects\\MCP Skills\\mcp_skills_server.py"],
      "enabled": true
    }
  },
  "agent": {
    "skill-ranker": {
      "mode": "subagent",
      "model": "opencode/deepseek-v4-flash-free",
      "prompt": "You are a skill-ranking engine..."
    }
  }
}
```

Restart opencode after config changes. When opencode launches the server it passes
its full environment, so `DEEPSEEK_API_KEY` reaches the server for the `use_llm`
path.

## Live research (on every skill request)

Every `get_skills_vector` / `get_skills_llm` / `get_skills_combined` call FIRST
runs a live research pass (unless disabled or inside the cooldown):

1. **DeepSeek enriches the task** — expands it into search angles, keywords and
   domains, then plans GitHub queries, candidate repos and web URLs
2. **Multi-backend search** — GitHub search API (skipped automatically when rate
   limited), GitLab API (`/api/v4/projects`, own quota) and DuckDuckGo web search
   (no key, no quota); new repos are added to `sources.json` for daily checks
3. **Candidates gathered** — task-relevant `SKILL.md` files fetched from repos
   (GitHub + GitLab, content-ranked) and **web pages converted into standard
   skills** (raw SKILL.md detected directly; other pages are read and rewritten
   into frontmatter + instructions by DeepSeek)
4. **DeepSeek selects** the most relevant candidates (keyword-overlap fallback)
5. New skills are **written** to `skills/` + `~/.claude/skills`, **synced,
   vectorized and indexed** (name + near-identical-description dedupe against
   catalog and same-run staging)
6. Only then does the requested ranking run — so fresh discoveries participate

Config (env or `.env`): `RESEARCH_ENABLED` (default 1), `RESEARCH_COOLDOWN` (default 300s),
`RESEARCH_BUDGET` (default 25s), `RESEARCH_MAX_NEW` (default 4).

**Manual trigger**: the dashboard Overview page has a "Discover New Skills" box —
type a topic, it runs the same research pipeline (`POST /api/discover`, 20-90s)
and shows what was added (name, reason, source) or that everything was already
in the catalog. Activity is visible in the Live Log (`research_*` events).

## Register with agents

The same MCP server works in **opencode**, **Cascade (Devin)**, and any MCP client.

### opencode

Already registered globally in `~/.config/opencode/opencode.jsonc`, and a
self-contained project config ships as `opencode.json` in this repo:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "mcp-skills": {
      "type": "local",
      "command": ["python", "D:\\Projects\\MCP Skills\\mcp_skills_server.py"],
      "enabled": true
    }
  },
  "agent": {
    "skill-ranker": {
      "mode": "subagent",
      "model": "opencode/deepseek-v4-flash-free",
      "prompt": "You are a skill-ranking engine..."
    }
  }
}
```

### Cascade (Devin)

`.cascade/mcp.json` ships in this repo (Cascade reads it per-project):

```json
{
  "mcpServers": {
    "mcp-skills": {
      "command": "python",
      "args": ["D:\\Projects\\MCP Skills\\mcp_skills_server.py"],
      "env": {}
    }
  }
}
```

Copy `.cascade/mcp.json` (or `opencode.json`) into any project where you want
the agent to discover skills before starting work. Restart the agent after
adding. The server reads `.env` for API keys, so no env wiring is needed.

## Web Dashboard

A local web UI (`dashboard.py`) sharing the same module as the MCP server:
live activity feed, skill browsing/search, and multiple ways to add skills.

```powershell
python dashboard.py        # http://127.0.0.1:8787
```

Tabs:
- **Overview** — stat cards (catalog/indexed/categories), **Test a Task box** (describe a task → ranked skills instantly), embedder info, recent activity, Sync Now, Run Discovery
- **Skills** — search + category filter (skills grouped by family prefix, e.g. `claude`, `ms`, `stripe`, `google`), detail view with SKILL.md content, delete
- **Add Skill** — manual form, paste full markdown (frontmatter), or file upload (`.md` / `.zip` of SKILL.md files)
- **Query** — test `get_skills_for_task` (vector or DeepSeek LLM mode)
- **Live Log** — real-time event stream (SSE)

Everything is also exposed as a REST API under `/api/*` and both the stdio MCP
server and the dashboard append activity to `events.jsonl`:

| Event | When |
|---|---|
| `query` | every skill-discovery call (task, limit, top results) |
| `sync` | every index sync (+new/-removed/updated counts) |
| `skill_added` / `skill_deleted` | skill created or removed |
| `embedder` | which embedding mode is active |
| `server_start` / `dashboard_start` / `error` | lifecycle / failures |

Verified end-to-end via winremote MCP (UI Automation): Sync Now click → sync
event in log; Add Skill form (typed + submitted in the real browser) → skill in
catalog + `skill_added` event; Query tab → `query` event with `claude-pptx` at
rank 1 for "powerpoint presentation". Screenshots of the run are in
`dashboard-shots/`.

## Agent usage pattern

1. Agent receives a task like *"add a discount code to checkout"*.
2. Agent calls `get_skills_for_task(task)` → fast vector hits (e.g. `web-nextjs-development`,
   `stripe-stripe-best-practices`); for tricky semantics calls with `use_llm=True`.
3. Agent applies the returned skills, then verifies before completion.

# Architecture Overview

The MCP Skills system is a **skill-discovery platform**: any AI agent (opencode,
Claude Code, Cascade/Devin, Cursor, ...) asks it "what should I use for my
task?" and receives ranked, justified answers across **seven catalogs** (skills,
workflows, MCP servers, agents, docs, tools, features) backed by a live
research pipeline and a local vector index - or one `get_task_advice()` call
for full-catalog guidance.

```mermaid
flowchart TB
    subgraph Agents["AI Agents / IDEs"]
        A1[opencode]
        A2[Claude Code]
        A3["Cascade / Devin"]
        A4["Cursor / Cline"]
    end

    subgraph MCP["mcp-skills server (FastMCP, 64 tools)"]
        T1["get_task_advice / get_*_combined"]
        T2["get_{kind}_{vector,llm,combined,for_task,batch}"]
        T3["search_mcp_servers / search_agents / create_workflow"]
        T4["sync_* / add_* / get_help / status"]
    end

    subgraph Index["Vector DB (chromadb, one shared client)"]
        C1[(skills)]
        C2[(workflows)]
        C3[(mcpservers)]
        C4[(agents)]
        C5[(docs)]
        C6[(tools)]
        C7[(features)]
    end

    subgraph Research["Research pipeline (discover.py)"]
        R1["DeepSeek: enrich task + plan search"]
        R2["GitHub / GitLab / DuckDuckGo"]
        R3[web page -> standard skill]
        R4["auto-discover MCP servers & agents"]
        R5["dedupe + write + sync"]
    end

    subgraph Catalog["Catalog files"]
        S1["skills/*/SKILL.md"]
        S2["workflows.json"]
        S3["mcpservers.json"]
        S4["agents.json"]
        S5["sources.json - 540+ tracked, purpose-tagged"]
    end

    A1 -->|MCP stdio| MCP
    A2 -->|MCP stdio| MCP
    A3 -->|MCP stdio| MCP
    A4 -->|MCP stdio| MCP

    MCP --> Index
    MCP --> Research
    Research --> Catalog
    Catalog --> Index

    subgraph Web["Web dashboard (Flask, port 8787)"]
        D1["11 tabs: overview/skills/workflows/mcp/agents/sources/query/stats/mcp/health/events"]
        D2["SSE live log over events.jsonl"]
    end

    MCP -->|events.jsonl| Web
    Web -->|REST /api/*| MCP
```

## Components

| Component | File(s) | Role |
|---|---|---|
| MCP server | `mcp_skills_server.py` | 64 MCP tools, chroma index, BM25 hybrid, DeepSeek corrective ranking, full-catalog advice, per-role LLM routing (`llm_config.json`), orchestrator status bridge |
| Research pipeline | `discover.py` | on-demand + daily discovery, multi-backend web search, purpose-aware source tracking |
| Dashboard | `dashboard.py`, `templates/index.html` | web UI + REST API + SSE event stream |
| Catalogs | `skills/`, `workflows.json`, `mcpservers.json`, `agents.json`, `docs.json`, `tools.json`, `features.json` | the seven indexed catalogs |
| Evaluation | `benchmark.py`, `evals.py`, `evals1000.py`, `evals_catalog.py`, `evals_all.py`, `gen1000.py` | reinforcement-style eval loops |

## Ranking pipeline (combined)

```mermaid
sequenceDiagram
    participant Agent
    participant Server as mcp-skills
    participant Research as Research pipeline
    participant Vector as chroma + BM25
    participant LLM as DeepSeek API

    Agent->>Server: get_*_combined(task) / get_task_advice(prompt)
    Server->>Research: research_task(task)  [on-demand, cooldown-gated]
    Research->>Research: search GitHub/GitLab/DDG, convert pages, auto-add MCP/agents
    Research->>Vector: write new skills + sync index
    Server->>Vector: vector candidates (top pool, with scores)
    Server->>LLM: inject candidates + catalog (corrective / advice prompts)
    LLM-->>Server: validation + final picks + reasons / task advice plan
    Server-->>Agent: ranked items (engines, fallback, llm_reason) or advice
```

## Key design decisions

- **Hashing embedder** (no external model): character n-grams + phrase features,
  IDF-weighted, capped - fast and deterministic; pluggable OpenAI-compatible
  embeddings via `EMBED_*` env vars.
- **BM25 hybrid**: chroma cosine top-pool re-ranked with word-level BM25 +
  name boost + phrase weighting; query expansion (`_QUERY_SYNONYMS`) applied
  for every catalog before embedding.
- **Corrective combined**: the LLM validates vector hits and adds its own
  catalog picks - vector is a *proposal*, the LLM is the *judge*. LLM paths
  fall back to vector results instead of returning empty. **Combined is the
  best default variant for every catalog** (`get_skills_combined`,
  `get_workflows_combined`, `get_mcpservers_combined`, `get_agents_combined`,
  `get_docs_combined`, `get_tools_combined`, `get_features_combined`).
- **Full-catalog advice**: `get_task_advice` = LLM prompt parse -> LLM
  preprocess (intent + 7 per-catalog search intents) -> combined ranking x7 ->
  LLM postprocess (summary, recommended combo, steps, cautions) -> final
  review pass, with per-category `references` and `how_to_read` (exact MCP
  calls) attached to the result.
- **Thread safety**: one shared chroma client, `_collection_lock` around sync
  and search, per-kind sync tools (`sync_workflows`, `sync_mcpservers`,
  `sync_agents`) mirroring `sync_skills`; the dashboard exposes
  `POST /api/sync/<kind>` and per-kind buttons.
- **Multi-catalog**: workflows / MCP servers / agents share the same
  hash-based sync, per-kind IDF + BM25, hybrid search and tool families.
- **Events**: every query/research/sync/advice writes to `events.jsonl`
  (SSE-fed dashboard Live Log).
- **Proxy sanitization**: startup strips `socks4://` proxies that break
  httpx/chroma; server banner disabled to keep stdio clean.

See [tools.md](tools.md), [advice-and-ranking.md](advice-and-ranking.md),
[research-pipeline.md](research-pipeline.md), [evals.md](evals.md).


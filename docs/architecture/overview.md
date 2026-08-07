# Architecture Overview

The MCP Skills system is a **skill-discovery platform**: any AI agent (opencode,
Claude Code, Cascade/Devin, Cursor, ...) asks it "which skills apply to my task?"
and receives ranked, justified answers backed by a live research pipeline and a
local vector index.

```mermaid
flowchart TB
    subgraph Agents["AI Agents / IDEs"]
        A1[opencode]
        A2[Claude Code]
        A3[Cascade / Devin]
        A4[Cursor / Cline]
    end

    subgraph MCP["mcp-skills server (FastMCP)"]
        T1[get_skills_combined / vector / llm]
        T2[get_workflows_for_task / create_workflow]
        T3[search_mcp_servers / search_agents]
        T4[get_help / status / sync_skills / add_*]
    end

    subgraph Index["Vector DB (chromadb)"]
        C1[(skills)]
        C2[(workflows)]
        C3[(mcpservers)]
        C4[(agents)]
    end

    subgraph Research["Research pipeline (discover.py)"]
        R1[DeepSeek: enrich task + plan search]
        R2[GitHub / GitLab / DuckDuckGo]
        R3[web page -> standard skill]
        R4[dedupe + write + sync]
    end

    subgraph Catalog["Catalog files"]
        S1[skills/*/SKILL.md]
        S2[workflows.json]
        S3[mcpservers.json]
        S4[agents.json]
        S5[sources.json]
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
        D1[9 tabs: skills/workflows/mcp/agents/sources/query/stats/mcp/health/events]
        D2[SSE live log over events.jsonl]
    end

    MCP -->|events.jsonl| Web
    Web -->|REST /api/*| MCP
```

## Components

| Component | File(s) | Role |
|---|---|---|
| MCP server | `mcp_skills_server.py` | 25 MCP tools, chroma index, BM25 hybrid, DeepSeek corrective ranking |
| Research pipeline | `discover.py` | on-demand + daily discovery, multi-backend web search, source tracking |
| Dashboard | `dashboard.py`, `templates/index.html` | web UI + REST API + SSE event stream |
| Catalogs | `skills/`, `workflows.json`, `mcpservers.json`, `agents.json` | the four indexed catalogs |
| Benchmarks | `benchmark.py`, `evals.py`, `evals1000.py`, `evals_catalog.py`, `gen1000.py` | 50 / 1000 / 100-sample evaluation loops |

## Ranking pipeline (combined)

```mermaid
sequenceDiagram
    participant Agent
    participant Server as mcp-skills
    participant Research as Research pipeline
    participant Vector as chroma + BM25
    participant LLM as DeepSeek API

    Agent->>Server: get_skills_combined(task)
    Server->>Research: research_task(task)  [always runs]
    Research->>Research: search GitHub/GitLab/DDG, convert pages
    Research->>Vector: write new skills + sync index
    Server->>Vector: vector candidates (top pool, with scores)
    Server->>LLM: inject candidates + full catalog (corrective prompt)
    LLM-->>Server: validation (related/noise) + final picks + reasons
    Server-->>Agent: ranked skills (engines, corrected, llm_reason)
```

## Key design decisions

- **Hashing embedder** (no external model): character n-grams + phrase features,
  IDF-weighted, capped — fast and deterministic; pluggable OpenAI-compatible
  embeddings via `EMBED_*` env vars.
- **BM25 hybrid**: chroma cosine top-50 pool re-ranked with word-level BM25 +
  name boost + phrase weighting.
- **Corrective combined**: the LLM validates vector hits (corrective phase) and
  adds its own catalog picks — vector is a *proposal*, the LLM is the *judge*.
- **Multi-catalog**: workflows / MCP servers / agents share the same
  hash-based sync, per-kind IDF + BM25, hybrid search.
- **Events**: every query/research/sync writes to `events.jsonl` (SSE-fed
  dashboard Live Log).

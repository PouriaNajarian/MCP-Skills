# MCP Skills

[![Python](https://img.shields.io/badge/python-3.12-blue)](https://www.python.org)
[![FastMCP](https://img.shields.io/badge/FastMCP-3.4.5-4f8cff)](https://gofastmcp.com)
[![chromadb](https://img.shields.io/badge/chromadb-1.5+-green)](https://github.com/chroma-core/chroma)
[![License](https://img.shields.io/badge/license-MIT-yellow)](LICENSE)

> **Skill-discovery MCP server for AI agents.** Before starting any task, an
> agent asks this server which skills, workflows, MCP servers or AI tools apply -
> and gets ranked, LLM-validated answers backed by a **live research pipeline**
> that finds, converts and indexes new skills from the web.

```mermaid
flowchart LR
    A[Agent] -->|"get_skills_combined(task)"| M[MCP Server]
    M -->|research + discover| W[GitHub / GitLab / Web]
    M --> V[(chroma vector DB: skills, workflows, mcpservers, agents)]
    M -->|corrective validation| L[DeepSeek]
    M --> E[events.jsonl]
    E --> D[Web Dashboard :8787]
```

## Features

- **25 MCP tools**: `get_skills_combined` (research → vector → DeepSeek corrective
  ranking), `get_skills_vector`, `get_skills_llm`, `get_skills_batch`,
  workflow tools (`get_workflows_for_task`, `create_workflow`...), MCP-server &
  agent catalogs (`search_mcp_servers`, `search_agents`...), admin/help tools.
- **Four vector-indexed catalogs**: 600+ skills, workflows (LLM-composed
  skill+prompt plans), 33 MCP servers (install/platform/IDE guides), 33 AI
  agents/IDEs (usage-area filterable: coding, video, audio, design...).
- **Live research on every request**: DeepSeek enriches the task, searches
  GitHub + GitLab + DuckDuckGo, converts web pages into standard skills, dedupes,
  writes, syncs, indexes - then ranks.
- **Corrective combined ranking**: vector candidates are injected into the LLM
  which validates each (related vs noise) and adds its own picks with reasons.
- **Daily auto-discovery** (Windows Task Scheduler) + source tracking with
  purpose filters (skills / mcp / agents).
- **Web dashboard**: 9 tabs (Skills, Workflows, MCP Servers, Agents, Sources,
  Query test-bench + tool runner, Stats, MCP info, Health, Live Log via SSE).
- **Reinforcement-style eval loop**: 50 / 1000 / 100-sample suites that drive
  catalog and ranking optimizations.

## Quick start

```bash
git clone <your-private-clone> && cd MCP-Skills
python -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env                              # add DEEPSEEK_API_KEY
python mcp_skills_server.py                       # MCP stdio server
python dashboard.py                               # http://127.0.0.1:8787
```

Register the MCP in opencode (`opencode.example.json`), Claude Code,
Cascade/Devin (`.cascade/mcp.json`), Cursor, etc.

## Agent usage

```text
1. Agent receives a task.
2. Calls get_skills_combined(task)  -> research runs, then corrective ranking.
3. Reads top skills (engines, corrected flags, llm reasons).
4. Calls get_skill(name) for full instructions; applies them.
5. Optionally create_workflow(task) to save a reusable plan.
```

## Benchmarks

| Suite | Scope | Result |
|---|---|---|
| `evals.py` (50 tasks) | combined ranker + judge | avg 0.85, ~0% top-1 fails after optimization |
| `evals1000.py` (1000 tasks) | batched corrective | LLM-ranked avg 0.83-0.84, ~2% fails |
| `evals_catalog.py` (100 samples) | workflows/mcp/agents/cross | **100% recall@3** across all catalogs |
| `benchmark.py` (200/1000) | vector+BM25 hybrid | recall@1 0.935 / 0.645 |

## Documentation

- [Architecture](docs/architecture/overview.md) (mermaid diagrams)
- [Research pipeline](docs/architecture/research-pipeline.md)
- [Security & configuration](docs/architecture/security.md)
- [Development guide](docs/architecture/development.md)

## Security

No API keys are committed; all config is env-var driven (`.env`, git-ignored).
See [security.md](docs/architecture/security.md) for the full threat model,
proxy sanitization, and deployment guidance.

## License

MIT

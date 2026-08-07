# Development Guide

## Setup (any OS)

```bash
git clone https://github.com/PouriaNajarian/MCP-Skills.git   # private - use your token
cd MCP-Skills
python -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env                              # add DEEPSEEK_API_KEY
python seed_catalog.py                            # (re)generate the workflow/mcp/agent catalogs
```

## Run

```powershell
python mcp_skills_server.py          # MCP stdio server (register in any MCP client)
python dashboard.py                  # web UI http://127.0.0.1:8787
python mcp_skills_server.py --http   # same server over streamable HTTP :8788/mcp
python discover.py --run             # daily discovery (scheduled task auto-installs)
```

## Register with agents

Copy `opencode.example.json` -> `opencode.json` and set the absolute path to
your clone (and optionally `.cascade/mcp.json` for Devin Cascade). The global
opencode config can also load `docs/global-instructions.md` as agent
instructions to force skill discovery before every task.

## Evaluation loops (reinforcement-style)

```bash
python benchmark.py --server --n 1000   # skills recall@1/@3/@5 through the MCP
python evals.py                         # 50 wide-domain tasks (combined + judge)
python evals1000.py                     # 1000-task sweep via get_skills_batch
python evals_catalog.py                 # 100 samples: workflows/mcpservers/agents/cross
python evals1000.py rerun <ids>         # re-run failures after an optimization
```

Reported results (see README): combined ranker ~0.83-0.85 avg relevance,
~2% failures; catalogs 100% recall@3.

## Project structure

```text
MCP Skills/
├── mcp_skills_server.py      # MCP server: 25 tools, chroma, BM25, corrective combined
├── discover.py               # research pipeline + daily discovery + source tracking
├── dashboard.py              # Flask web UI backend + REST API + SSE
├── templates/index.html      # single-page dashboard (9 tabs)
├── seed_catalog.py           # seeds workflows.json / mcpservers.json / agents.json
├── benchmark.py / evals*.py / gen1000.py   # evaluation harnesses
├── skills/                   # skill catalog (SKILL.md folders)
├── workflows.json            # workflow catalog
├── mcpservers.json           # MCP server catalog
├── agents.json               # AI agent / IDE catalog
├── sources.json              # tracked discovery sources
├── docs/architecture/        # mermaid architecture + security docs
├── opencode.example.json     # opencode MCP registration template
└── .env.example              # env var reference (copy to .env)
```

## Contributing

1. Add/improve a skill: drop a `SKILL.md` in `skills/<name>/` (frontmatter:
   `name`, `description`) then call `sync_skills()`.
2. Add a workflow/MCP server/agent: use the dashboard add forms or the
   `add_*` MCP tools (auto-indexed + source-registered).
3. Improve ranking: run the eval loops, find failure classes, fix keywords /
   synonyms (`_QUERY_SYNONYMS`) / catalog data, re-run.
4. Keep `.env`, `.chroma/`, `events.jsonl`, `*_idf.json` out of commits.

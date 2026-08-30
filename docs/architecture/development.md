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
python evals50.py                # 50 wide-domain tasks x 6 catalogs + judge + task advice
python evals_all.py --fast      # 100 wide-domain tasks x 4 catalogs, vector coverage (~15s)
python evals_all.py --pass-b    # LLM-judged relevance sample (~25 min)
python evals_all.py --pass-c    # get_task_advice end-to-end (~25 min)
python benchmark.py --server --n 1000   # skills recall@1/@3/@5 through the MCP
python evals.py                         # 50 wide-domain tasks (combined + judge)
python evals1000.py                     # 1000-task sweep via get_skills_batch
python evals_catalog.py                 # 100 samples: workflows/mcpservers/agents/cross
python evals1000.py rerun <ids>         # re-run failures after an optimization
```

Reported results (see README + [evals.md](evals.md)): combined ranker
~0.83-0.85 avg relevance, ~2% failures; catalogs 100% recall@3;
`evals_all` 100% vector coverage + 10/10 advice.

## Project structure

```text
MCP Skills/
├── mcp_skills_server.py      # MCP server: 64 tools, chroma, BM25, corrective combined, task advice
├── llm_config.json           # per-role LLM provider/model routing (edited from the LLM tab)
├── advice100.py              # 100-task get_task_advice test + analysis
├── discover.py               # research pipeline + daily discovery + purpose-aware source tracking
├── dashboard.py              # Flask web UI backend + REST API + SSE
├── templates/index.html      # single-page dashboard (11 tabs, home = full-catalog recommendation)
├── seed_catalog.py           # seeds workflows.json / mcpservers.json / agents.json
├── benchmark.py / evals*.py / evals_all.py / evals50.py / gen1000.py   # evaluation harnesses
├── seed_more.py / seed_features.py / populate_workflows.py / link_feature_docs.py   # bulk curated data (merge-only, deduped)
├── skills/                   # skill catalog (SKILL.md folders)
├── workflows.json            # workflow catalog
├── mcpservers.json           # MCP server catalog
├── agents.json               # AI agent / IDE catalog
├── sources.json              # tracked discovery sources (purpose-tagged)
├── tools.json                 # free/open-source tools catalog
├── incidents.json              # admin incident register
├── docs/architecture/        # mermaid architecture, tools, ranking, evals, security docs
├── opencode.example.json     # opencode MCP registration template
└── .env.example              # env var reference (copy to .env)
```

## Contributing

1. Add/improve a skill: drop a `SKILL.md` in `skills/<name>/` (frontmatter:
   `name`, `description`) then call `sync_skills()`.
2. Add a workflow/MCP server/agent: use the dashboard add forms or the
   `add_*` MCP tools (auto-indexed + source-registered).
3. Add a source for future discovery: Sources tab "＋ Add Source" or
   `POST /api/sources` (name/url/type/purpose).
4. Improve ranking: run the eval loops, find failure classes, fix keywords /
   synonyms (`_QUERY_SYNONYMS`) / catalog data, re-run.
5. Add a tool: mirror an existing `get_*` family; if registering via the
   factory, never duplicate an existing name (FastMCP registry corruption
   hangs first calls).
6. Keep `.env`, `.chroma/`, `events.jsonl`, `*_idf.json`, `eval*results.json`
   out of commits.

# MCP Tools Reference (64 tools)

All tools are registered via FastMCP (stdio transport; optional `--http` mode
on `127.0.0.1:8788/mcp`). Every `get_*` tool takes `task`/`requirement` and an
optional `limit` (default 5). Results carry `ranking` (vector/llm/combined),
`engines` (which rankers contributed), `relevance`, `llm_reason` when the LLM
participated, and **`references`** - the sources an agent can read for full
details (skill file paths + `mcp-skills://` resources, workflow step skills,
repo/docs URLs, install commands).

## 1. Full-catalog advisors

| Tool | Description |
|---|---|
| `get_task_advice(prompt, limit=3)` | **Use first for any new task.** DeepSeek parses the raw prompt (requirement, intent, constraints, focus), preprocesses intent + per-catalog search queries, runs **combined** ranking on all seven catalogs, then post-processes the hits into a plan: `summary`, `recommended {skills[], workflow, mcpserver, agent, docs[], tools[], features[]}`, phased `plan[]`, `steps[]`, `cautions[]`, per-category `references[]`, `how_to_read` (exact MCP calls to fetch details, e.g. `get_skill("...")`), `combined_ranking` (the precise COMBINED function per catalog, e.g. `get_skills_combined(task)`) and **`report`** (a generalized methodology report - see below). Returns rich per-catalog lists: top **20 skills**, 15 MCP servers, 12 workflows/agents, 10 docs/tools/features; the MCP list is ordered **free/self-hostable first** (`self_host`, `run_hint` per server). Returns the parsed prompt alongside everything else. |
| `get_system_mcp_status()` | Live status of the MCP servers **installed on this machine**, read from the local `agent-mcp-orchestrator` dashboard (`ORCHESTRATOR_DASHBOARD_URL`, default `http://127.0.0.1:8790`). Returns ONLY installed servers (HTTP/SSE, frontends, stdio) - the installable catalog is deliberately excluded. |
| `discover_all(requirement, budget_s, max_new)` | Run the live research pipeline with category-aware GitHub/web queries to grow ALL catalogs at once: skills (written + indexed), MCP servers, AI agents, docs and tools (link-only). Returns a per-category summary. |

### 1b. Generated plan report (`advice.report`)

Every `get_task_advice` result carries `advice.report` - a generalized
methodology report (professional project-plan style, 20 sections):
Executive Summary, Goals & Success Criteria, Core Engineering Constraints,
Target Architecture & Stack, Repository / Monorepo Strategy, Functional Domain
Decomposition, Data Architecture & Schema, API Methodology, Frontend / UI
Methodology, Agent-MCP Operating Model, **System MCP Discovery
(agent-mcp-orchestrator)**, Knowledge / Memory Model, Full Development
Lifecycle, Testing Strategy, Deployment & Environments, Implementation
Phases, Master Backlog / TODOs, Definition of Done, Risks & Mitigations,
First Execution Checklist.

Each section has:

- `content` - task-specific, LLM-written (falls back to advice-derived text)
- `functions` - the exact MCP calls for that section, computed in code:
  `get_{catalog}_combined(task)` for the section's catalogs + the item readers
  for its top hits (`get_skill("...")`, `get_workflow("...")`,
  `get_mcp_server("...")`, `get_agent("...")`, ...)
- `hits` - the actual combined-ranked results already run for this advice

The agent can therefore execute the report section by section: read the
content, then call the listed functions instead of re-ranking.

The **System MCP Discovery** section carries the tools of the locally-running
`agent-mcp-orchestrator` MCP (not a catalog): `get_mcp_status()`,
`list_mcp_servers(filter)`, `get_server_info(name)`,
`get_server_logs(server, limit)`, `get_open_incidents()` - so the agent can
discover every MCP server on the system and connect the suitable ones where
the other sections need them.

## 2. Catalog tool families (7 x 5 = 35 tools)

Each catalog (`skills`, `workflows`, `mcpservers`, `agents`, `docs`, `tools`, `features`)
exposes the same five variations. The **combined** variant is the best default
for every catalog. Precise names:

| Catalog | Combined (best default) |
|---|---|
| skills | `get_skills_combined(task)` |
| workflows | `get_workflows_combined(task)` |
| mcpservers | `get_mcpservers_combined(task)` |
| agents | `get_agents_combined(task)` |
| docs | `get_docs_combined(task)` |
| tools | `get_tools_combined(task)` |
| features | `get_features_combined(task)` |

| Tool | Engine | Latency | Use when |
|---|---|---|---|
| `get_{catalog}_vector(task, limit)` | chroma cosine + BM25 hybrid (hashing embedder, offline) | ~10ms | speed-critical, many queries, offline |
| `get_{catalog}_llm(task, limit)` | DeepSeek semantic ranking with reasons (retry + fallback) | ~10-30s | ambiguous/vague tasks, brand names |
| `get_{catalog}_combined(task, limit)` | vector candidates + LLM picks fused (reciprocal-rank) | ~10-30s | **default - best quality** |
| `get_{catalog}_for_task(task, limit, use_llm=False)` | wrapper: False->vector, True->llm | ~10ms/30s | backwards-compatible single call |
| `get_{catalog}_batch(tasks[], limit=2)` | ONE DeepSeek call ranks up to 15 tasks | ~30-90s | many tasks, one round-trip |

LLM failures **never return empty**: retry once with a stricter prompt, then
fall back to vector results tagged `"fallback": "llm unavailable: ..."`.

## 3. Specialized retrieval & browsing (12)

| Tool | Description |
|---|---|
| `get_skill(name)` | full SKILL.md content (`file_content`) + references |
| `get_workflow(name)` / `get_mcp_server(name)` / `get_agent(name)` | full catalog entry + references (steps/skills, install, source, docs) |
| `get_related_docs(task, limit)` | combined ranking over the docs catalog (link-only entries) |
| `search_mcp_servers(query, platform, ide, category, use_llm)` | filterable MCP server search |
| `search_agents(query, usage_area, platform, category, use_llm)` | filterable agent/IDE search |
| `list_all_skills(category)` / `list_categories()` | browse skills |
| `list_workflows()` / `list_workflow_categories()` | browse workflows |
| `similar_skills(name, limit)` / `skill_health(name)` | skill neighbors / health |

## 4. Catalog administration (12)

| Tool | Description |
|---|---|
| `add_skill(name, description, category)` | register a skill (writes SKILL.md to `skills/`) |
| `create_workflow(task, name, category)` | **LLM-composed** reusable plan grounded on your skills |
| `add_mcp_server(...)` / `add_agent(...)` | add catalog entries (auto-indexed + source-registered) |
| `sync_skills()` | re-index **all** catalogs (skills + workflows + mcpservers + agents + docs + tools) |
| `sync_workflows()` / `sync_mcpservers()` / `sync_agents()` / `sync_docs()` / `sync_tools()` | re-index **one** catalog (content-hash add/update/remove) |
| `status()` | embedder info + per-catalog counts + chroma dir |

## 5. Help & meta (2)

| Tool | Description |
|---|---|
| `get_help(topic)` | usage guide (topics: `overview`, `advice`, `workflow`, `rankers`, `tools`, or a tool name) |
| `get_task_advice` | see section 1 |

## Example agent flow

```
user: "implement a stripe checkout page with a sales analytics dashboard"

1. get_task_advice(prompt)
   -> parsed, intent, categories (7), advice{summary, recommended, plan, steps,
      cautions}, references, how_to_read
2. follow how_to_read: get_skill("stripe-stripe-best-practices") -> file_content
   get_workflow("ui-implementation") -> steps
   get_mcp_server("stripe") -> install + repo
   open the docs/tool URLs from references
3. implement, verify (lint/tests/e2e per the plan's Verify phase)
```

Need a fresh search in one catalog? Use its combined variant (get_*_combined).

## Call from the dashboard

The Query tab (and home Overview box) call the same engine through
`POST /api/query` (`catalog`, `mode` = vector|llm|combined; `catalog=advice`
starts an async task-advice job - poll `GET /api/query/advice/<task_id>` for
status/phase). The MCP Tool Runner tab can call any of the 64 tools directly
via `POST /api/mcp/call`.

## LLM routing (llm_config.json)

Every LLM call carries a role (`default`, `rank`, `advice`, `research`,
`workflow`, `reviewer`, `incident`); `_llm_route(role)` resolves the
provider + model for that role from `llm_config.json` (written by the
dashboard **LLM tab** via `GET/POST /api/llm-config`):

- API providers: DeepSeek, OpenCode Go (`https://opencode.ai/zen/go/v1`),
  OpenCode Zen (`https://opencode.ai/zen/v1`), OpenRouter, OpenAI, Ollama,
  custom OpenAI-compatible endpoint.
- Agent CLIs detected on the machine (opencode, claude, codex, cursor,
  devin, gemini, aider, windsurf) listed with their related models; they
  route through their mapped API provider.
- Default: `opencode` + `deepseek-v4-pro`. If the configured provider has no
  key (or the call fails), the request falls back to DeepSeek, and callers
  degrade to vector results - the system never hard-fails on one provider.

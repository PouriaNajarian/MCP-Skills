# MCP Tools Reference (43 tools)

All tools are registered via FastMCP (stdio transport; optional `--http` mode
on `127.0.0.1:8788/mcp`). Every `get_*` tool takes `task`/`requirement` and an
optional `limit` (default 5). Results carry `ranking` (vector/llm/combined),
`engines` (which rankers contributed), `relevance`, and `llm_reason` when the
LLM participated.

## 1. Full-catalog advisor

| Tool | Description |
|---|---|
| `get_full_advice(requirement, limit=3)` | **Use first for any new task.** DeepSeek preprocesses the requirement (intent + per-catalog search queries), runs **combined** ranking on all four catalogs, then post-processes the hits into a plan: `summary`, `recommended {skills[], workflow, mcpserver, agent}`, `steps[]`, `cautions[]`. Returns `categories` per catalog + `intent` + `elapsed_s`. |

## 2. Catalog tool families (4 x 5 = 20 tools)

Each catalog (`skills`, `workflows`, `mcpservers`, `agents`) exposes the same
five variations:

| Tool | Engine | Latency | Use when |
|---|---|---|---|
| `get_{catalog}_vector(task, limit)` | chroma cosine + BM25 hybrid (hashing embedder, offline) | ~10ms | speed-critical, many queries, offline |
| `get_{catalog}_llm(task, limit)` | DeepSeek semantic ranking with reasons | ~10-30s | ambiguous/vague tasks, brand names |
| `get_{catalog}_combined(task, limit)` | vector candidates + LLM picks fused (reciprocal-rank) | ~10-30s | **default - best quality** |
| `get_{catalog}_for_task(task, limit, use_llm=False)` | wrapper: False->vector, True->llm | ~10ms/30s | backwards-compatible single call |
| `get_{catalog}_batch(tasks[], limit=2)` | ONE DeepSeek call ranks up to 15 tasks | ~30-90s | many tasks, one round-trip |

LLM failures **never return empty**: they fall back to vector results tagged
`"fallback": "llm unavailable: ..."`.

## 3. Catalog browsing & retrieval (9)

| Tool | Description |
|---|---|
| `list_all_skills(category="")` | browse the whole skills catalog |
| `list_workflows()` / `list_workflow_categories()` | workflows + their categories |
| `list_categories()` | skills category list (claude, ms, stripe, google, ...) |
| `get_skill(name)` | full SKILL.md content for one skill (also its `similar` via `similar_skills`) |
| `get_workflow(name)` / `get_mcp_server(name)` / `get_agent(name)` | single entry from each catalog |
| `search_mcp_servers(query, platform, ide, category)` | filterable MCP server search |
| `search_agents(query, usage_area, platform, category)` | filterable agent/IDE search |
| `similar_skills(name, limit)` | nearest neighbors for a skill |
| `skill_health(name)` | check a skill's stored files / health |

## 4. Catalog administration (8)

| Tool | Description |
|---|---|
| `add_skill(name, description, category)` | register a new skill (writes SKILL.md to `skills/` + optional `~/.claude/skills`) |
| `create_workflow(task, name=None, category=None)` | **LLM-composed** reusable plan grounded on your skills |
| `add_mcp_server(...)` | add an MCP server entry (install, platforms, IDEs, keywords) |
| `add_agent(...)` | add an agent/IDE entry (usage areas, platforms, install, docs) |
| `sync_skills()` | re-index **all** catalogs (skills + workflows + mcpservers + agents) |
| `sync_workflows()` / `sync_mcpservers()` / `sync_agents()` | re-index **one** catalog (content-hash add/update/remove) |
| `status()` | embedder info + per-catalog counts + chroma dir |

## 5. Help & meta

| Tool | Description |
|---|---|
| `get_help(topic)` | usage guide (topics: overview, workflow, rankers) |

## Example flow (opencode)

```
task: "implement a stripe checkout page with a sales analytics dashboard"

1. get_full_advice(requirement) ->
   intent: "Build a Stripe checkout page integrated with a sales analytics dashboard"
   skills:    [stripe-stripe-best-practices, backend-patterns]
   workflows: [tdd-feature-delivery, ui-implementation]
   mcpservers:[stripe, mcp-skills]
   agents:    [codex-cli, cursor]
   advice: summary + recommended + 6 steps + cautions
2. get_skill("stripe-stripe-best-practices") -> full instructions
3. follow the workflow steps, install the stripe MCP server, implement
```

## Call from the dashboard

The Query tab (and home Overview box) call the same engine through
`POST /api/query` (`catalog`, `mode` = vector|llm|combined, `catalog=advice`
for full advice) - plus the MCP Tool Runner tab can call any of the 43 tools
directly via `POST /api/mcp/call`.

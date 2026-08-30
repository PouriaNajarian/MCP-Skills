# Frontend Test Plan (dashboard :8787)

Automated + manual checks for every tab and section of the MCP Skills
dashboard. Run after any frontend/backend change:

## Quick API smoke (all endpoints return 200)

```powershell
foreach ($u in @("/","/api/status","/api/skills","/api/mcp/info","/api/llm-config",
  "/api/llm-health","/api/workflows","/api/mcpservers","/api/agents","/api/sources",
  "/api/tools","/api/features","/api/events/latest?n=5","/api/health")) {
  (Invoke-WebRequest ("http://127.0.0.1:8787"+$u) -UseBasicParsing).StatusCode
}
```

## Tab-by-tab checklist

| # | Tab | Sections | What to verify | Result |
|---|---|---|---|---|
| 1 | Overview | Discover Anything box, Get Recommendations box, catalog cards, Quick Actions, Embedding info, Daily Discovery, Recent Activity | cards show counts; recommendation query returns results; embedder shows HashEmbedder (offline) without probe errors | PASS |
| 2 | Skills | search, category filter, sortable table, Add Skill, detail modal | rows render (2,629 skills), View opens SKILL.md, Delete works | PASS |
| 3 | Workflows | search/category filter, table with MD links, Add Workflow | rows render (83), MD link downloads markdown | PASS |
| 4 | MCP Servers | search, platform/IDE/category filters, table + Source links | rows render (13,536), cleaned categories (agents/search/...), View modal | PASS |
| 5 | Agents | search/filter, table with Docs/Source links | rows render (47 incl. opencode) | PASS |
| 6 | Sources | type/purpose filters, add source | rows render (550 sources) | PASS |
| 7 | Tools | search/category filter, table, add tool | rows render (61 tools) | PASS |
| 8 | Features | search/category filter, table, add feature | rows render (117 features) | PASS |
| 9 | Query | Test Discovery & Search (catalog+mode dropdowns, run), results, **Tool Runner** (tool list, groups, args, Run), Task advice async + Generated plan report accordion | Tool Runner lists all 64 tools (search/group filter); advice shows progress with dynamic LLM label; report accordion + past-advice cache block | PASS (Tool Runner fixed after skill_health ZeroDivisionError fix) |
| 10 | LLM | per-role provider+model rows (searchable model input with prices, Test button with inline result), embedding row, provider availability panel (Check availability / Use best available), custom URL, Save | all 7 roles render; model lists from models.dev (go: 38, zen: 94) with $/1M prices; dead providers grayed (✔/✖ chips); Test button returns ok/latency inline; Save persists to llm_config.json | PASS |
| 11 | Stats | cards + per-category breakdowns + coverage | renders counts for all 7 catalogs | PASS |
| 12 | MCP | Task advice panel (combined-functions grid), How agents use this MCP flow, Ranking engines, Example calls, Discovery, Resources, HTTP transport, Live research, Catalog health, Stats, MCP Tools table, Configs | all sections render; 64 tools listed; configs copyable | PASS |
| 13 | Health | cards (server probe/catalog/task/uptime), MCP server panel, Services, Live research, System, Errors 24h | probe OK; panels render with spinner then data | PASS |
| 14 | Live Log | SSE event stream, Pause/Clear | events stream in (llm_config, llm_health, task_advice, advice_cache_stored...) | PASS |
| 15 | Incidents | cards, register table, analyze/add | register renders (0 open after remediation) | PASS |

## Known cosmetic issue

- `GET /favicon.ico` -> 404 (no favicon file) - console-only noise, no
  functional impact.

## LLM availability semantics

- `/api/llm-health` probes every provider with its cheapest model
  (cached 10 min): on this machine opencode (Go gateway) is OK;
  deepseek=402 (no balance), openrouter=401 (invalid key),
  opencode-zen=no key, openai=no key, ollama=not running.
- Dead providers appear grayed/disabled in the LLM tab; "Use best
  available" points all roles at the healthy provider; runtime calls
  fall back to the healthy provider automatically.

# Dashboard User Guide (frontend)

The web dashboard at `http://127.0.0.1:8787` (`python dashboard.py`) is the
admin + playground UI for the MCP Skills server. This guide covers every tab.

## Overview (home)

- **Discover Anything** — type a prompt, pick a purpose (All / Skills / MCP
  Servers / Agents / Docs & References / Tools), click Discover. The research
  pipeline searches GitHub/GitLab/DDG and adds new skills, MCP servers, agents,
  doc links and tool links (deduped). Results are grouped by category.
- **Get Recommendations** — type one prompt and choose:
  - a single catalog (Skills / Workflows / MCP Servers / Agents / Docs / Tools)
    with a ranker: **Vector** (~10ms, local index), **DeepSeek LLM** (~10-30s,
    semantic with reasons), **Combined** (both, best default);
  - **All catalogs** — runs the chosen ranker over every catalog, grouped;
  - **Task advice (prompt → full guidance)** — the full pipeline: intent → combined
    ranking on all 6 catalogs → plan with phases, steps, cautions, **Read full
    details** hints (`get_skill("...")` etc.) and reference links. Runs
    asynchronously with live phase progress (~2-5 min).
- Stat cards: catalog sizes + last sync; Quick Actions: Sync All / Sync
  Workflows / Sync MCP / Sync Agents / Run Discovery / Add Skill / Test a Query;
  Embedding info; Daily Discovery status; Recent Activity (live).

## Catalog tabs (Skills / Workflows / MCP Servers / Agents)

- Toolbar: search box, category/platform/IDE/usage filters, Refresh, count.
- Collapsible **add panels** above each table (manual form; workflows also
  support LLM-composed creation).
- Sortable columns (click headers; single click toggles asc/desc).
- Click a row name or **View** to open the detail modal (includes References
  for workflows/mcp/agents). Delete buttons are type-aware.

## Sources

- Sources tracked for discovery, with **purpose tags** (skills / mcp / agents /
  docs) shown as colored badges; filter by type/purpose/status.
- **＋ Add Source** collapsible registers any URL for future discovery runs
  (name, url, type, purpose).
- Enable/disable/remove sources; "Items Found" counts per source.

## Tools

- Table of free/open-source tools with source links, mapped to related skills.
- Search, category filter, sortable columns (Name / Category / Related Skill /
  License / Description / Source).
- **＋ Add Tool (manual)** collapsible: name, category, license, description,
  source URL, related skill.

## Query

- **Test Discovery & Search** — same engine as the home box: any catalog, any
  ranker, or Task advice (async with progress). Advice results include a
  "Re-rank any catalog (combined)" line naming the precise combined function
  per catalog (`get_skills_combined` / `get_workflows_combined` / ...), a
  **Similar past advice** block (cached full reports with prompt, summary,
  producing LLM and similarity %), and a **Generated plan report** accordion
  (20 sections; each shows its content, top catalog hits and the exact MCP
  functions to call in that section - including the System MCP Discovery
  section with the agent-mcp-orchestrator tools). Task advice now returns
  richer lists (top 20 skills, 15 MCP servers ordered free/self-hostable
  first with run hints). The waiting line shows the live provider/model in
  use.
- **Tool Runner** — call any of the 64 MCP tools directly:
  - picker: search by name/description, group filter (incl. ★ Recently used),
    click to select; the panel shows the param schema (required/default hints)
    and pre-fills example args or a schema skeleton;
  - client-side validation catches unknown keys / missing required / wrong
    types with friendly messages before the call;
  - **Run Tool** renders the JSON result; **Reset args** reloads the template.

## LLM

- **LLM tab** — pick a provider + model for every LLM role used by the
  system from **direct API connections only** (the Agent-CLI section was
  removed): DeepSeek, OpenCode Go, OpenCode Zen, OpenRouter, OpenAI,
  Ollama (local), **OmniRoute (local)** and **9Router (local)** (both
  OpenAI-compatible routers on `localhost:20128`), plus custom
  OpenAI-compatible endpoints. Model lists (with **$ prices per 1M
  tokens**) come from models.dev and refresh automatically when stale.
- **Searchable models**: the model field is a type-to-filter input
  (datalist) - start typing to find a model.
- **Test button** per role: runs a tiny completion with the selected
  provider/model and shows the result (`✔ ok 1451ms` / error) next to the
  dropdown without saving anything.
- **Provider availability panel**: "Check availability" probes every
  provider with its cheapest model and shows ✔/✖ chips; dead providers are
  grayed out (disabled) in the dropdowns. "Use best available" switches all
  roles to the healthiest provider/model. Runtime calls fall back to the
  best available provider automatically (no more 401/402 hard failures).
- **Embeddings row**: offline hashing (default, silent), OpenAI, OpenRouter,
  Ollama or custom OpenAI-compatible endpoint + model. Changing it requires
  re-indexing (Stats or sync_skills).
- **API keys & custom providers** panel (opens automatically when a provider
  is unavailable): per-provider key status (✔ key set / ⚠ no key), password
  input for the key, **Save (Windows)** — persists via `setx` to the user
  environment — and **Save (.env)** — writes the project `.env` — plus a
  **Test connection** button per provider. The **Add custom provider** form
  registers a new OpenAI-compatible provider (slug, label, base URL, key env
  variable, models) which then appears in every dropdown and in routing.
  Key values are never returned by the API.
- **Save Config** writes `llm_config.json` and applies to all future LLM
  calls immediately (no restart).

## Responsive layout

- The header/navbar is responsive: on narrow screens the nav wraps into a
  horizontally scrollable row (media queries at 1100px/600px), the header
  compacts, and badges are hidden — usable on mobile widths.

## Stats

- Cards + per-category breakdowns for skills, workflows, MCP servers, agents,
  sources and coverage.

## MCP

- **Task advice** panel first: the `get_task_advice` one-call advisor - what it
  returns (parsed prompt, 7 catalogs, plan/steps/cautions, references,
  how_to_read, combined_ranking, generated plan report) plus a
  COMBINED-functions grid (`get_skills_combined` / `get_workflows_combined` /
  ... - best default per catalog) and the follow-up calls an agent should
  make.
- "How agents use this MCP" - the advice-first agent flow (get_task_advice ->
  COMBINED functions per catalog (get_skills_combined / get_workflows_combined
  / ...) -> how_to_read item fetchers (get_skill / get_workflow /
  get_mcp_server / get_agent) -> System MCP Discovery via the local
  agent-mcp-orchestrator (get_mcp_status / list_mcp_servers /
  get_server_info / get_server_logs / get_open_incidents) -> apply -> verify),
  with the combined variants as the best per-catalog default, ranking engines,
  example calls, discovery flow, resources, HTTP transport, live research,
  catalog health, stats.
- **MCP Tools** table: search + group filter (Task advice / Skills / Workflows /
  MCP Servers / Agents / Docs / Tools / Admin / Help), sortable, **Test**
  button jumps to the Tool Runner pre-loaded.
- **Configs**: copy `opencode.json` / `.cascade/mcp.json` to register the MCP
  in any project.

## Health

- Cards (MCP server probe, catalog/indexed, scheduled task, uptime) and
  panels (MCP server, Services, Live research, System, Errors last 24h).
- Every panel shows a **loading spinner** while data loads; Refresh re-runs
  the probe.

## Live Log

- SSE event stream of everything the server does (research, sync, queries,
  advice, discovery, incidents). Pause / Clear view buttons.

## Incidents (admin continual improvement — not for user agents)

- Register of problems detected in daily activity, with LLM-researched
  **workaround** (do now) and **remediation** (root-cause fix).
- **Analyze Daily Activity** — scans the last 24h of events for problem
  patterns (errors, failures, 404/500s, timeouts), dedupes against existing
  incidents, researches each with DeepSeek and stores them (progress shown).
- Cards: Total / Open / Resolved / High severity / Last analysis; filters by
  status and severity; **View** modal shows investigation, workaround,
  remediation + copy buttons; **Resolve** marks an incident closed.
- **＋ Add Incident** registers a manual incident.

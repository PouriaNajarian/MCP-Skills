# MCP Skills — Project Session Log

> This file records the development session history so future agent sessions can
> pick up context without re-discovering it. Append new sessions at the bottom.

## How to run the system

| Service | Command | URL |
|---|---|---|
| MCP stdio server | `python mcp_skills_server.py` | registered as `mcp-skills` in opencode.json |
| HTTP transport | `python mcp_skills_server.py --http` | `http://127.0.0.1:8788/mcp` |
| Dashboard | `python dashboard.py` | `http://127.0.0.1:8787` |
| Daily discovery | `python discover.py --run` (scheduled task `MCP-Skills-Discovery` 09:00) | — |
| UI regression | `python pw_query_check.py` (needs `pip install playwright` + `python -m playwright install chromium`) | — |

**Gotchas**
- Restart the dashboard after editing `templates/index.html` — Flask caches the
  template when `debug=False` (stale UI after edits).
- The dashboard process dies silently sometimes; check `Get-NetTCPConnection
  -LocalPort 8787` and restart with `Start-Process python dashboard.py`.
- `socks4://` proxy env breaks httpx/chroma/winremote-mcp — sanitize env
  (`http_proxy`/`https_proxy`/`all_proxy`) before spawning.
- DeepSeek API is slow/unstable at times: every LLM path has vector fallback
  and never returns empty; full-advice runs 2-5 min and now polls asynchronously.
- chroma (1.5.9, rust bindings) first-call init in a fresh stdio process can
  hang — solved with eager client init at startup (45s watchdog).
- Use `--auto`/long timeouts with the python `mcp_client.py` for slow LLM calls.
- The global opencode config lives at `C:\Users\PrNaj\.config\opencode\opencode.jsonc`.

## Architecture in one paragraph

`mcp_skills_server.py` (FastMCP) serves **57 tools** over 6 chroma-ranked
catalogs: skills (635, folder of SKILL.md), workflows (27, reusable
skill+prompt plans), mcpservers (55), agents (47), docs (25, links only) and
tools (57, free/open-source, links only). Each catalog has the full ranker
family `get_{kind}_{vector,llm,combined,for_task,batch}` plus
`get_full_advice` (LLM preprocess → combined search on all catalogs → LLM
postprocess with plan + references + how_to_read) and `get_task_advice`
(raw prompt → DeepSeek parse → full advice). `discover.py` researches
GitHub/GitLab/DDG, converts pages to skills, auto-registers MCP servers,
agents, docs and tools (links only, no download), dedupes and syncs.
`dashboard.py` (Flask :8787) is the admin UI: home recommendation/discovery
boxes, per-catalog CRUD tabs, Sources (purpose-tagged), Tools tab, Query
test-bench + Tool Runner, Stats, MCP info, Health (with loading spinners),
Live Log (SSE) and the Incidents tab (admin continual-improvement: daily
activity analysis with DeepSeek remediation + workaround suggestions).

## Session history

### Session 1 — catalog families, full advice, sync, home page
- Added full tool-family parity for workflows/mcpservers/agents (vector/llm/
  combined/for_task/batch) via `Tool.from_function` factory; later extended to
  docs + tools (6 catalogs × 5 = 30 tools).
- `get_full_advice(requirement)`: LLM preprocess (intent + per-catalog search
  queries) → combined ranking per catalog → LLM postprocess (summary,
  recommended, plan phases, steps, cautions) → **references** (per item:
  skill file paths, repo/docs URLs, install commands) + **how_to_read**
  (exact MCP calls to fetch details).
- `get_task_advice(prompt)`: DeepSeek parses a raw user prompt into a clean
  requirement + constraints, then delegates to get_full_advice.
- Per-kind sync tools: sync_skills/sync_workflows/sync_mcpservers/sync_agents/
  sync_docs/sync_tools + `POST /api/sync/<kind>` + home quick-action buttons.
- Home page: "Get Recommendations" box (all catalogs + Full advice),
  "Discover Anything" with purpose selector, 6 stat cards, per-kind sync.
- Incidents tab (admin only): scans events.jsonl (24h) for problems, DeepSeek
  researches remediation + workaround per problem, stores in incidents.json,
  view/resolve/filters UI. Embedder probe failure now emits an error event so
  analysis catches it.
- Docs catalog: `docs.json` + chroma + `get_related_docs` + discovery registers
  doc links as purpose="docs" sources (no download).
- Tools catalog: `tools.json` + chroma + full family + discovery registers
  tool repos (link only) + dedicated Tools tab (search/filter/sort, collapsible
  manual add, delete, source links). Bulk-seeded 91 curated entries via
  `seed_more.py` (22 mcp servers, 14 agents, 8 workflows, 15 docs, 32 tools —
  merge-only, dedupe by name).

### Session 2 — bug hunt and hardening (driven by eval loops)
- `esc()` crashed on numeric param defaults → args textarea never updated when
  switching tools; fixed esc + moved fillToolArgs first + try/catch params.
- `/api/mcp/call` "unknown tool" for factory tools → factory binds module
  globals + registry fallback in dashboard.
- Tool Runner: replaced 43-option dropdown with searchable/groupable picker
  (recent, groups, schema hints, skeleton args); MCP-tab table Test buttons.
- `/api/events` SSE 500 (fh.tell() after close) → fixed, stream kept alive.
- Full advice "Failed to fetch" (proxy drops silent 2-5 min connections) →
  async task pattern: POST returns task_id, frontend polls with per-phase
  progress ("combined ranking: skills (vector + DeepSeek)").
- Table fixes: duplicated Name cell in workflows/mcpservers/agents (cols array
  included name + hardcoded name cell); sort broken by `const sort`
  reassignment ("Assignment to constant variable") → `let`; global
  `th.sortable` binding re-rendered the skills table on every catalog sort →
  scoped to tables.
- MCP tools group filter: get_full_advice now under its own "Full advice"
  group; get_mcpservers_* classification fixed (plural name).
- Incident modal never opened: `viewIncident` called missing `openModal()`
  → inline display block like the rest of the app.
- Incidents analyzer: fixed missing `import hashlib`, per-problem try/except +
  30s LLM timeout + fallback guidance, progress reporting.
- chroma startup: `_sync_done` never set on success (full re-index on every
  first search) → light `_ensure_synced`; eager client init with watchdog
  (first-call hangs in fresh processes).

### Session 3 — evaluation loop (reinforcement style)
- `evals_all.py` (100 tasks × 4 catalogs): vector coverage 100%, judged
  relevance skills .58 / workflows .22 / mcpservers .32 / agents .38 (judge
  calibrated to 3-point scale), full-advice 10/10 with 0 empty catalogs.
- `evals50.py` (50 tasks × 6 catalogs): coverage 100% all catalogs; judged
  skills avg .60; weak queries fixed via `_QUERY_SYNONYMS` (phrase-aware +
  applied inside `_search_kind_once`): shopping cart→ecommerce, fine tune→
  peft/lora, unit test→test driven, expo→react native, mysql/postgres, etc.
- `_rank_kind_llm` retries once with a stricter prompt when DeepSeek returns
  a truncated/non-array answer (was "no array → vector-only"); trailing-comma
  tolerant JSON parsing everywhere.

## Current catalog state

| Catalog | Count | File | Purpose |
|---|---|---|---|
| skills | 660 | `skills/*/SKILL.md` | how-to knowledge |
| workflows | 53 | `workflows.json` | reusable plans (26 added via populate_workflows.py) |
| mcpservers | 60 | `mcpservers.json` | tools to connect |
| agents | 47 | `agents.json` | AI agents/IDEs |
| docs | 57 | `docs.json` | doc links (32 feature-domain docs added) |
| tools | 61 | `tools.json` | FOSS tools |
| features | 117 | `features.json` | software features dataset (COBIT/ITIL, banking, crypto, CRM...) |
| sources | ~290 | `sources.json` | tracked for discovery |

### Session 4 highlights
- Features catalog: web-researched COBIT 2019 + ITIL 4/5 practice lists, banking/
  finance/crypto/CRM/ERP + vertical features (117 entries); Features tab with
  Help & Guidance panel; feature->docs linking (110/117 have source URLs +
  related docs via link_feature_docs.py).
- Workflow population: 26 DeepSeek-knowledge workflows referencing verified
  skill names (ecommerce, crypto exchange, banking, ITSM/COBIT, CRM, ERP, RAG,
  K8s, pentest, ...).
- Duplicate audit: zero exact duplicates across all 7 catalogs (skills fuzzy
  pairs are intentional vendor variants).
- Mermaid diagrams: labels with special chars quoted (overview/research/
  security), cylinder shapes preserved.
- opencode free-model agent test: 20 wide-domain problems -> 45 MCP calls,
  0 failures; 20/20 advice with plan+how_to_read+6+ categories; 10/10
  get_skill with file_content.

### Session 5 highlights
- Discovery robustness: GitHub quota guard checks BOTH core+search limits (403s
  no longer spam per-query errors - GitHub skipped gracefully, GitLab + web
  fallback used); keyword-aware category queries (skill/docs/mcp/agent/tool/
  feature added only when the phrase lacks them, priority over fallbacks,
  short tech tokens like mcp/crm kept); non-skill GitHub repos routed to the
  MCP/agent/docs/tool detectors instead of being dropped (google-analytics-mcp
  bug); detectors run before page fetches with a guaranteed 15s slice;
  same-name fork dedupe (added_mcp/added_agent sets) + _sync_kind_locked
  dedupe -> no more chroma DuplicateIDError; Playwright browser search
  fallback (DDG-lite/Brave/Bing with redirect unwrapping) when every API
  backend fails - verified it found google-analytics-mcp with all APIs down;
  Windows USER env fallback loader (HKCU\Environment) so setx-stored keys are
  picked up by fresh processes; Firecrawl backend live with real key; Google
  CSE cx stored (e7969d02bfafa4281) - 403 = Custom Search API must be enabled
  in Google Cloud Console for the key's project.
- Agent integration fix: the live opencode instructions file was the OLD
  version (get_skills_combined only) - synced with repo's global-instructions
  (get_full_advice first). Verified 63 mcp-skills tools incl. get_full_advice
  appear in fresh opencode sessions (6.4s handshake).

## Known issues / next steps
- DeepSeek API latency dominates full-advice (2-5 min); consider batching the
  6 combined rankings into fewer LLM calls.
- chroma multi-process access (dashboard + stdio server) can still contend
  during heavy syncs — prefer the dashboard for writes.
- The 1000-task suite (evals1000.py) hasn't been re-run since the tools/docs
  catalogs were added.

### Session 6 highlights
- MCP tab overhaul (advice-first showcase): dashboard /api/mcp/info now leads
  with a highlighted "Task advice (start here)" panel - get_task_advice one-call
  workflow (parsed prompt, 7 catalogs, plan/steps/cautions, references,
  how_to_read) with the exact follow-up calls (get_skill / get_workflow /
  get_mcp_server / get_agent) and the single-catalog fallback (get_*_combined).
  agent_flow rewritten to 7 advice-first steps (advice -> how_to_read -> apply
  -> single-catalog rankers -> search_mcp_servers/search_agents/discover_all/
  create_workflow -> verify); example_calls now lead with get_task_advice +
  how_to_read follow-ups; discovery panel shows get_help topics.
- Frontend: new advice panel markup + mdCode() helper (backticked tool names
  render as code) in templates/index.html.
- Server: _USAGE_GUIDE rewritten (Task advice - START HERE section, 63-tool
  listing, exact follow-up calls); get_help topics now: overview / advice /
  workflow / rankers / tools / <tool name>; skill-discovery prompt leads with
  get_task_advice + how_to_read; fixed how_to_read tools fallback
  search_tools -> get_tools_combined (nonexistent tool).
- Docs pass: README (63 tools ref, task advice), tools.md (63 tools, help
  topics, 63 in Tool Runner), overview.md (7 catalogs, 63 tools, advice
  pipeline incl. review + how_to_read), advice-and-ranking.md (7-catalog
  preprocess diagram, references/how_to_read design note), global-instructions
  (63 tools), user-guide-frontend (advice panel + 63 tools), development.md
  (63 tools). Both services restarted to pick up changes.

### Session 7 highlights
- Combined-is-default pass: every catalog's COMBINED variant is now marked
  BEST DEFAULT for agents - family tool descriptions (vector/llm say 'prefer
  get_{kind}_combined'), get_skills_vector/_llm/_combined docstrings,
  get_task_advice docstring (refine one catalog via get_*_combined), usage
  guide (Task advice step 6 + workflow step 5 + Core tools family note).
  Dashboard MCP tab: agent_flow step 5 now names get_skills_combined /
  get_workflows_combined / get_mcpservers_combined / get_agents_combined
  (+docs/tools/features) as the best per-catalog default; advice panel
  single_catalog line + engines (combined = BEST DEFAULT, vector/llm say
  'prefer combined') + example_calls now include get_workflows_combined.
  Docs synced: README, global-instructions, tools.md, advice-and-ranking,
  overview, user-guide-frontend.

### Session 8 highlights
- Precise combined function names everywhere: get_task_advice now returns
  advice.combined_ranking (per-catalog COMBINED function mapping: skills ->
  get_skills_combined(task), workflows -> get_workflows_combined(task), ...).
  Dashboard MCP tab advice panel now shows a COMBINED-functions grid
  (catalog -> function) + follow-up line naming all 7 combined functions
  first, then how_to_read fetchers (get_skill/get_workflow/get_mcp_server/
  get_agent) for full instructions; agent_flow step 3 lists the precise
  combined functions from advice.combined_ranking. Usage guide gained a
  'Combined variants per catalog' mapping block. Advice query results in the
  dashboard render a 'Re-rank any catalog (combined)' line. Docs synced
  (README, tools.md, advice-and-ranking, user-guide-frontend).

### Session 9 highlights
- Agent flow reworded so COMBINED functions lead EVERY step: agent_flow now has
  a dedicated step 3 listing the precise combined function per catalog
  (from advice.combined_ranking), with get_skill/get_workflow/get_mcp_server/
  get_agent demoted to step 4 ('fetch FULL instructions of chosen items');
  vector/batch/llm variants moved to a speed/scope step. Added a global
  Cache-Control: no-store after_request header so browsers never show stale
  MCP tab content.

### Session 10 highlights
- Generalized plan report in get_task_advice: advice.report now carries a
  19-section methodology report (Executive Summary, Goals, Constraints,
  Architecture, Repo, Domains, Data, API, Frontend, Agent-MCP model,
  Knowledge, Lifecycle, Testing, Deployment, Phases, Backlog, DoD, Risks,
  Checklist) modeled after a professional project plan. Section content is
  LLM-written per task (fallback: advice-derived text); per-section functions
  are computed in code (_SECTION_SPECS mapping -> get_*_combined(task) +
  item readers like get_skill/get_workflow/get_mcp_server/get_agent for the
  top hits) and hits embed the actual combined-ranked results already run.
  Verified end-to-end (real advice call, 112s, 19/19 sections with content +
  functions + hits). Dashboard advice results render the report as an
  accordion (content + top hits + callable functions). Fixed pre-existing
  _rank_kind_llm retry bug ('content' unbound when the first LLM call
  raised -> docs ranking silently degraded to vector-only).

### Session 11 highlights
- System MCP Discovery section: advice.report gained a special-cased
  'System MCP Discovery (agent-mcp-orchestrator)' section (after Agent-MCP
  Operating Model) that carries the tools of the locally-running
  agent-mcp-orchestrator MCP - get_mcp_status(), list_mcp_servers(filter),
  get_server_info(name), get_server_logs(server, limit),
  get_open_incidents() - so the user agent discovers every MCP server on the
  system and connects the suitable ones where the advice needs them.
  Report is now 20 sections. Usage guide gained a 'System MCP discovery
  (companion MCP)' section; skill-discovery prompt step 3 added; dashboard
  agent_flow step 5 (discover system MCPs via orchestrator) + advice
  follow_up line; docs synced (tools.md 1b, advice-and-ranking, README,
  user-guide-frontend).

### Session 12 highlights
- Catalog expansion via 4 new repos cloned into D:\Projects:
  - VoltAgent/awesome-agent-skills + heilcheng/awesome-agent-skills: awesome
    lists - 214 unique linked repos registered as discovery sources (purpose
    skills), no direct entries.
  - sickn33/agentic-awesome-skills: 2,000 skill folders - 1,828 imported into
    skills/ after dedupe (39 exact-name dupes vs existing catalog, 123
    near-duplicate descriptions at >=0.9 token overlap, 10 skipped for bad
    frontmatter); every imported SKILL.md gets source_repo:
    sickn33/agentic-awesome-skills.
  - obra/superpowers: all 14 skills already integrated as dev-* variants
    (verified: brainstorming ~ dev-brainstorming, etc.) - 0 imports, repo was
    already a source.
- sources.json: 330 -> 547 sources (3 repo sources + 214 awesome-list links).
- Full re-index via dashboard POST /api/sync: added 1918, total 2629 indexed
  (43s). Catalog 711 -> 2629 skills. Verified with a vector spot-check
  (accessibility audit task -> accessibility-compliance-accessibility-audit
  rank 1). New-vs-new near-dupe audit run: only template-family false
  positives (azure-*-sdk descriptions, psychologist family) - no action.
- Docs: README counts (2,600+ skills, 540+ sources), overview mermaid.

### Session 13 highlights
- mcpservers catalog standards pass: 14,879 entries audited and cleaned to
  13,535. Fixed: names normalized to kebab slugs (3,399 'owner/repo' names ->
  owner-repo), descriptions cleaned (emoji marker prefixes like '📇 ☁️ 🏠 - '
  stripped, whitespace collapsed, 0 emoji left), categories normalized from
  113 messy values ('org-cloud service', 'awesome-finance & fintech', ...) to
  89 canonical slugs via alias map, keywords derived from descriptions
  (14,736 entries), platforms/ides normalized. Deduped by slug name (1,212)
  and category+description (52); 63 entries with unusable descriptions
  dropped. All curated install-command entries preserved (brave-search,
  github, postgres, memory, ...).
- Fixed two real server bugs exposed by the scale-up: (1) chroma max batch
  5461 - single-call upserts crashed syncs; added _chunked_upsert/
  _chunked_delete (batch 2000) in both _sync_db_locked and _sync_kind_locked.
  (2) _sync_kind_locked never loaded the saved per-kind IDF when the corpus
  hash was unchanged (embeddings fell back to default weights); now
  embedder.load_idf(_kind_idf_file(kind)). Re-indexed mcpservers (205s).
  Verified searches: browser automation -> playwright #1; x402 task -> new
  slugified entries; postgres curated entry present.
- Docs: README count (13,500+ MCP servers).

### Session 14 highlights
- Per-role LLM routing (LLM tab): llm_config.json + _llm_route; providers =
  DeepSeek, OpenCode Go (https://opencode.ai/zen/go/v1), OpenCode Zen
  (https://opencode.ai/zen/v1), OpenRouter, OpenAI, Ollama, custom + agent
  CLIs detected on the machine (opencode/claude/codex/cursor/devin/gemini/
  aider/windsurf) with related models. Default opencode + deepseek-v4-pro,
  verified working via opencode auth.json key (gateway requires User-Agent
  header - added 'opencode/1' to _post_json). All _chat_completions sites
  tagged by role (rank/advice/research/workflow/reviewer/incident); provider
  failure -> DeepSeek fallback -> callers degrade to vector (never hard-fail).
  Dashboard LLM tab + GET/POST /api/llm-config; save verified round-trip.
- Advice richer output: top 20 skills, 15 mcps, 12 workflows/agents, 10
  docs/tools/features; MCP list ordered free/self-hostable first with
  self_host + run_hint; advice catalog ThreadPool 6->3 (gateway pressure).
- Orchestrator bridge: get_system_mcp_status tool (installed-only status
  from agent-mcp-orchestrator dashboard, catalog excluded) + catalog entry.
- Fixes: skill_health ZeroDivisionError on token-less descriptions (2629
  skills) + precomputed token sets; /api/mcp/info 500 (Tool Runner empty).
- advice100.py: 100-task get_task_advice harness (detached run, gitignored
  results) - first detached run died at 5/100 (env not set); relaunched with
  RESEARCH_ENABLED=0 + REVIEWER_ENABLED=0 via cmd wrapper.
- Tool sweep: all 64 tools smoke-tested (vector/browse paths) - PASS.
  Frontend sweep: 13/13 endpoints 200 (incl. /api/mcp/info + /api/llm-config).

### Session 15 highlights
- LLM tab v2: searchable model inputs (datalist type-to-filter) with $/1M
  prices from models.dev (llm_models.json with 544 models x 6 providers,
  refreshed by llm_models_refresh.py; server auto-refreshes when >6h old).
  Per-role Test button (POST /api/llm-test) shows result inline next to the
  dropdown. Provider availability panel (GET/POST /api/llm-health): probes
  each provider with its cheapest model (10-min cache), dead providers
  grayed out in dropdowns, 'Use best available' switches all roles. Fixed
  missing 'global' in _llm_health_check (cache never populated).
  Machine status: opencode go OK (deepseek-v4-flash/v4-pro), deepseek 402
  (no balance), openrouter 401, zen/openai no key, ollama down -> best =
  opencode/deepseek-v4-flash; runtime fallback chain now uses health-best
  then DeepSeek. User's broken default (muse-spark-1.2-contributor 500s)
  reset to opencode/deepseek-v4-pro. 'DeepSeek' wording replaced with LLM
  in Query/Overview/MCP tabs (LLM tab keeps provider names).
- Advice cache (permanent): get_task_advice stores prompt+full advice+LLM+
  elapsed into chroma 'advice_cache' (hashing-embedder vectors) and returns
  past_advice (similar cached reports with similarity %). Frontend renders
  the 'Similar past advice' block.
- Embedder: silent offline default (probe 404 spam gone), embedding row in
  LLM tab (offline/openai/openrouter/ollama/custom) wired into
  _create_embedder; requires re-index when changed.
- Frontend test plan: docs/test-plan-frontend.md (15 tabs x sections with
  results). Browser walk verified Overview/Skills/Workflows/MCP/Agents/
  Query/LLM/MCP tabs; remaining tabs verified via endpoint sweeps
  (13/13 200). Incidents: MCP Skills register 0 open; orchestrator #305
  playwright down handled by its auto-debug.

### Session 16 highlights
- LLM tab UX v3: availability chips bar (click chip = use that provider),
  custom searchable model combobox (type-to-filter dropdown with \$ prices,
  keyboard Enter/arrows/Esc, click-outside close), compact role rows with
  status dots + per-role Test button, Default row + collapsible per-role
  overrides, sticky Save bar. Verified via playwright python: 7 rows, 7
  combos, filtering works (gpt-4o -> 1 hit), 0 console errors.
- API keys & custom providers panel: GET /api/llm-providers (key status,
  values never returned), POST /api/llm-providers (custom OpenAI-compatible
  provider persisted in llm_config.json custom_providers, live-merged into
  _LLM_PROVIDERS via _refresh_custom_providers), POST /api/llm-keys
  (key_env + value + target: windows = setx user env + current process,
  dotenv = project .env). Password inputs + per-provider Test connection.
  Panel auto-opens when a provider has no key/failed probe.
- Responsive navbar: media queries 1100px (nav -> horizontal scroll row,
  header wraps) + 600px (compact, hide badges); verified overflow-x auto at
  520px viewport.

### Session 17 highlights
- Navbar redesigned: desktop = pill-style segmented nav (gradient active
  state, hover transitions); <=1050px = animated burger menu (3 bars -> X,
  dropdown panel with drop animation + shadow, closes on tab select and on
  outside click, aria-expanded). Verified with playwright: desktop nav
  visible/burger hidden; 480px burger opens/closes correctly, tab switching
  works, 0 page errors.

### Session 18 highlights
- Env-var key mapping for LLM providers: GET /api/llm-env lists all machine
  environment variable NAMES (process + HKCU + HKLM, values never returned);
  POST /api/llm-key-env persists per-provider overrides (llm_config.json
  provider_overrides: key_env override + no_auth flag); routing (_llm_route/
  _llm_resolve) honors overrides (env first, auth.json fallback unless
  no_auth). UI keys panel: per-provider 'use existing Windows/Linux/Mac env
  var' combobox (datalist) + paste-secret inputs + Test connection.
  Enhanced _load_windows_user_env: now also reads HKLM system env and the
  extra key vars (OPENCODE/OPENROUTER/NINEROUTER/Z_AI/GEMINI/OPENAI/...).
  Fixed this machine: OPENCODE_API_KEY held a junk value; wrote the real
  opencode-go key via the new Save (Windows) pipeline (setx) - opencode
  provider now routes env-first and probes OK (3/3, ~1.5s).

### Session 19 highlights
- Keys panel v2: per-row model input for Test connection (no more testing
  a random models[0]); empty-model guard in role Test buttons ('select a
  model first'); help accordion describing how to add/edit providers, use
  env vars, and where keys are persisted per OS.
- OS-independent env handling: /api/llm-env on Linux/Mac parses
  /etc/environment, ~/.profile, ~/.bashrc, ~/.zshrc, ~/.bash_profile and
  ~/.config/environment.d/*.conf for variable NAMES (values never
  returned); /api/llm-keys targets now include linux/mac/shell (export
  line to ~/.profile + ~/.mcp-servers/.env) beside windows (setx) and
  dotenv (project .env). UI labels follow the host OS (Save (Windows) /
  Save (Linux|Mac)).
- Fixed env precedence: _load_windows_user_env now lets HKCU (setx/user
  intent) OVERRIDE values inherited from the system env (a stale junk
  OPENCODE_API_KEY in HKLM was masking the real HKCU key -> 401s); HKLM
  only fills gaps. Verified: opencode Test connection = OK 1778ms via the
  Windows env var, 0 page errors.

### Session 20 highlights
- Provider availability auto-checks on page load (no manual click needed;
  chips appear ~10s after opening the LLM tab).
- Unavailable providers are no longer hard-disabled in the dropdowns
  (they were locking the user out when everything failed) - options stay
  selectable with a '✖ (unavailable)' suffix so the user can always switch
  and test.
- Warning banner in the availability bar when the saved default provider
  is dead, with a 'Use best available' shortcut; keys panel auto-opens when
  any provider fails. Chip errors trimmed. Verified via playwright: chips
  auto-appear, dead providers selectable, banner shows for the broken zen
  default, 0 page errors; OpenCode Go healthy (1543ms).

### Session 21 highlights
- Advice cache retrieval for agents: get_advice_cache(task/advice_id) +
  list_advice_cache() MCP tools (66 tools total). Every get_task_advice run
  now persists the FULL report to advice_cache/<id>.json (gitignored) in
  addition to the chroma entry, so agents can fetch complete past reports
  (advice/categories/how_to_read/combined_ranking/report) with similarity;
  past_advice blocks show the id + the exact tool calls. Nav redesign:
  icon-per-tab + grouped sections (main/catalog/tools/system) with
  separators; mobile burger panel shows group labels.
- Fixed provider-select collision: agent CLI 'opencode' shared the option
  value with the 'opencode' (OpenCode Go) API provider, so saving 'opencode
  go + deepseek-v4-flash' re-rendered as 'OpenCode (CLI)'. Agent options
  now use 'agent:<name>' values (stripped on save/change) and API providers
  win selection on name collisions. Verified: save+reload keeps OpenCode Go
  + deepseek-v4-flash, 0 page errors.

### Session 22 highlights
- Added catalog entries for the two tools a user agent failed to find:
  omniroute (diegosouzapw/OmniRoute, npm install -g omniroute, API+dashboard
  on :20128, MCP via omniroute --mcp or /api/mcp/stream) and 9router
  (decolua/9router, npm install -g 9router, dashboard :20128/dashboard, /v1
  API, Docker decolua/9router) - in mcpservers + tools + sources.
  Re-indexed both catalogs; the exact failing query now ranks
  omniroute + 9router as top-2.
- Systemic fix: get_task_advice now computes per-catalog coverage (top-hit
  relevance). When catalogs are weak (<0.35 or empty), advice gets
  research_needed=True + advice.research (discover_all call + search hints +
  web-research note) and a 'Live research first' step is appended - so
  agents are told to research instead of acting on irrelevant hits.
  Frontend renders the weak-coverage warning block.

### Session 23 highlights
- Tested the weak-coverage path with a concept NOT in the catalogs:
  'simulate quantum surface-code error correction with stim and pymatching'.
  Vector coverage confirmed weak (top skill 0.22 = irrelevant cloud-architect).
  get_task_advice result: coverage {skills .024, workflows .032, mcpservers
  .016, agents .031, docs .031, tools .031}, research_needed=True, weak
  catalogs = all six, research tool discover_all(...), 'Live research first'
  step appended, 20 report sections + how_to_read + combined_ranking intact,
  3 past_advice matches, 60.8s elapsed. Mechanism verified end-to-end.

### Session 24 highlights
- LLM tab now uses direct API connections only - removed the Agent-CLI
  optgroup from the provider dropdown. Added two local router providers:
  'omniroute' (localhost:20128/v1, OMNIROUTE_API_KEY, models auto/
  deepseek-v4-flash/gpt-4o-mini/claude-sonnet-4/glm-4.6/qwen3.7-max) and
  '9router' (localhost:20128/v1, 9ROUTER_API_KEY). Health matrix extended.
  Verified with playwright: 1 optgroup (no CLI), OmniRoute + 9Router in the
  list, OmniRoute chip OK (4745ms, best provider), 0 page errors.
- Connection tests on this machine: omniroute OK (deepseek-v4-flash 'ok'),
  deepseek 402 (no balance), openrouter 401, zen 401, openai no key,
  ollama down, opencode-go 400 transient. OmniRoute router itself is
  running on :20128 and answers /v1/chat/completions with OMNIROUTE_API_KEY.
- winremote MCP (8792) reachable (port up; streamable-HTTP handshake
  required for tool calls).

### Session 25 highlights
- Live model auto-load on LLM page: POST /api/llm-models fetches each
  provider's OpenAI-compatible /models endpoint (parallel, 12s timeout,
  10-min cache) and populates every role combobox with models that actually
  exist right now (live list preferred, capped at 250 suggestions; static
  models.dev entries kept as fallback). Per-row 'live N models' badges +
  'Reload models' button + status line. Verified with playwright: live
  models loaded for 5 providers, omniroute combo shows 250 live options
  (its /models returns 903), default badge 'live 903 models', 0 errors.
  live counts: omniroute 903, openrouter 444, 9router 0 (no key).

### Session 26 highlights
- OpenCode Zen now loads its models dynamically on LLM tab open (live
  /models endpoint works with the account key: 71 models). Verified zen
  models (deepseek-v4-pro/flash + glm-5.x) sorted first and marked with a
  green check in every dropdown; badge shows 'live 71 models' and updates
  when the provider changes. Root cause of earlier 401s: probing
  tier-restricted models (glm-4.6/gemini); the account's zen tier allows
  glm-5.x + deepseek-v4 family. Health matrix for zen now probes
  deepseek-v4-flash (OK) - zen reports green and is best-available.

### Session 27 highlights
- Fixed 400 on role Test buttons: switching provider could land on a
  non-chat model (omniroute's first live model was an image model
  aihorde/2DN; custom showed '(enter model id)'). Added per-provider
  LLM_VERIFIED chat-model lists (omniroute/openrouter/deepseek/openai/
  ollama/9router) - provider changes now auto-select a verified chat model
  (omniroute -> deepseek-v4-flash), and Test guards empty/'enter model id'/
  custom placeholders. Verified: omniroute test OK 3328ms via auto/best-free,
  custom reports 'no api key' gracefully, 0 errors.

### Session 28 highlights
- Both direct providers confirmed working: opencode-zen (direct
  https://opencode.ai/zen/v1, verified models deepseek-v4-pro/flash +
  glm-5.x, live 71 models) and omniroute (localhost:20128). Fixed provider
  switch defaulting to OmniRoute's image model (aihorde/2DN) when the
  verified model wasn't in the live prefixed list - fallback now prefers
  the provider's static chat model (deepseek-v4-flash). Verified: zen ->
  deepseek-v4-pro, omniroute -> deepseek-v4-flash, zen direct probes OK
  (deepseek-v4-pro 2.2s, glm-5.3 1.4s), 0 page errors.

### Session 29 highlights
- Unreachable providers now show a 'setup ↗' link to the provider's
  homepage (with setup/API-key hints in the tooltip): availability chips
  link for every failed provider (DeepSeek -> platform.deepseek.com,
  OpenRouter -> openrouter.ai/keys, OpenAI -> platform.openai.com/api-keys,
  Ollama -> ollama.com, opencode -> opencode.ai/docs/zen, OmniRoute ->
  omniroute.online, 9Router -> 9router.com). Keys panel rows without a key
  also show 'how to set up / get an API key' + hint. Backend:
  _LLM_PROVIDER_SETUP dict exposed in /api/llm-providers + /api/llm-health.
  Verified via playwright: 6 chips with setup links, 0 errors.

### Session 30 highlights
- Project knowledge persistence in the final advice: get_task_advice now
  appends two mandatory steps - PERSIST (save every loaded skill/workflow/
  MCP/agent/docs into the working project under .mcp-skills/ in separate
  folders + this full advice under .mcp-skills/advice/, and write/update
  AGENTS.md at the project root with the manifest + plan) and REPORT BACK
  (call get_task_advice again with updated status after each step, persist
  refreshed advice, continue). The report gained a 21st section 'Project
  Knowledge Persistence & Re-Advice Loop' (functions: get_skill ->
  .mcp-skills/skills/<name>/SKILL.md, get_workflow -> workflows/, get_mcp_
  server -> mcpservers/, get_agent -> agents/, advice report -> advice/,
  AGENTS.md manifest, re-advise per step). Usage guide, skill-discovery
  prompt and dashboard agent_flow (9 steps incl. PERSIST + REPORT BACK)
  updated. Verified: section emitted with 7 functions.

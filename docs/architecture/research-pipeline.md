# Research & Discovery Pipeline

```mermaid
flowchart TD
    TASK["Task from agent / dashboard"] --> ENRICH["DeepSeek: angles + keywords + plan"]
    ENRICH --> Q[Search queries]
    Q --> GH[GitHub search API]
    Q --> GL[GitLab projects API]
    Q --> DDG[DuckDuckGo web search]
    Q --> GOOG[Google search (CSE / Serper)]
    Q --> MCPSEARCH[Search-MCP backends: Tavily / Exa / Brave / Perplexity / Firecrawl]

    GH --> REPOS[New skill repos]
    GL --> REPOS
    DDG --> URLS["Web URLs / pages"]

    REPOS --> SCAN["Scan repos for task-relevant SKILL.md"]
    URLS --> CONV[Web page -> standard skill]
    SCAN --> CAND[Candidates]
    CONV --> CAND

    CAND --> DEDUP["is_junk + is_duplicate vs catalog & staged"]
    DEDUP --> SEL{DeepSeek selects top N}
    SEL -->|no api key| KW[keyword-overlap fallback]
    SEL --> WRITE["write skills/ + ~/.claude/skills"]
    KW --> WRITE

    WRITE --> SYNC["_sync_db: chroma + BM25 + IDF"]
    SYNC --> RANK[requested ranking runs on the updated index]

    URLS --> TOOLS["auto-discover MCP servers / agents / docs / tools from web repos"]
    TOOLS --> CATS["add to catalogs + purpose sources"]
```

## On-demand discovery (dashboard "Discover Anything")

`POST /api/discover {task, budget_s, max_new, purpose}` queues a research task
(FIFO worker, poll `/api/discover/status`; `purpose` biases the search queries).
The result reports `added` (skills) plus `mcp_found`, `agent_found`,
`docs_found` and `tools_found` (auto-discovery, links only), so one prompt can
grow all seven catalogs. The home page Discover box carries a **purpose
selector** (All / Skills / MCP Servers / Agents / Docs / Tools).

## Daily scheduled pipeline

`python discover.py --run` runs once per day (Windows Task Scheduler:
`MCP-Skills-Discovery`, 09:00, installable via `--install-scheduler`). It
follows the same flow over tracked sources (`sources.json`) using per-source
**offsets** so large repos (e.g. affaan-m/ECC with ~900 skills) are ingested in
batches across days. Skips itself if already run today (idempotent).

## Source tracking

`sources.json` entries: `{name, url, type (github/gitlab/marketplace), purpose
(skills/mcp/agents), enabled, last_checked, skills_found, last_offset}`.

- Web search backends: DuckDuckGo (always-on fallback) + **Google** (CSE
  `GOOGLE_CSE_KEY`/`GOOGLE_CSE_ID` or Serper `SERPER_API_KEY`) + every
  **search-MCP server in the mcpservers catalog**: Tavily, Exa, Brave Search,
  Perplexity and Firecrawl. A backend activates only when its API key env var
  is present AND the matching MCP server is registered in the catalog - so the
  catalog itself controls which searches discovery can use. All are optional
  and gracefully skipped on failure.
- **Browser fallback** (`PLAYWRIGHT_SEARCH_ENABLED=1`, default on): when every
  API backend fails or returns nothing (rate limits, 403/400, timeouts),
  discovery renders a real search engine with headless chromium (DuckDuckGo
  lite, Brave, Bing with redirect unwrapping) and extracts result URLs.
- New repos found by research/discovery are **auto-added** (purpose-tagged).
- **Manual registration**: `POST /api/sources {name, url, type, purpose}` from
  the Sources tab "＋ Add Source" panel - registers a source for future
  discovery runs.
- The dashboard **Sources** tab filters by type, **purpose** (colored tags),
  status and searches; sources can be enabled/disabled/removed.

## Deduplication guarantees

1. Name equality (case-insensitive) against catalog + same-run staging.
2. Near-identical descriptions (token overlap >= 0.9) - keeps genuine
   variants (e.g. `ms-azure-cosmos-py` vs `-ts`) while dropping vendor copies.
3. Placeholder/junk rejection (template markers, HTML soup, desc==name).
4. Per-kind content hashes for incremental sync (new/changed/removed).


# Security & Configuration

## Environment variables (never commit `.env`)

All configuration is env-var driven; the server also reads a `.env` file next to
`mcp_skills_server.py` (needed because MCP clients spawn stdio servers with a
**filtered environment** - the Python MCP SDK only forwards a whitelist).
Existing environment variables take precedence over `.env`.

| Variable | Purpose | Default |
|---|---|---|
| `DEEPSEEK_API_KEY` | DeepSeek chat API (corrective ranking, LLM ranking, research planning/selection) | - |
| `EMBED_BASE_URL` | OpenAI-compatible `/embeddings` endpoint (optional; probe fails -> offline hashing embedder) | `https://api.deepseek.com/v1` |
| `EMBED_API_KEY` | key for the embeddings endpoint | falls back to `DEEPSEEK_API_KEY` |
| `EMBED_MODEL` | embeddings model id | `deepseek-embedding` |
| `EMBED_BATCH` / `EMBED_DIM` | embedding batching / dimension tuning | `64` / `512` |
| `RESEARCH_ENABLED` | toggle the live-research phase | `1` |
| `RESEARCH_COOLDOWN` | seconds between research passes (GitHub unauth API: 10 searches/min) | `300` |
| `RESEARCH_BUDGET` | max seconds a research pass runs | `25` |
| `RESEARCH_MAX_NEW` | max new skills ingested per research pass | `4` |
| `DISCOVER_SOURCES_LIMIT` | max sources checked per daily run | (see `discover.py`) |
| `GOOGLE_CSE_KEY` / `GOOGLE_CSE_ID` | Google Custom Search JSON API (optional web search backend for discovery) | unset (DuckDuckGo fallback) |
| `SERPER_API_KEY` | Serper.dev Google-SERP API (optional alternative backend) | unset |

## Secrets handling

- `.env`, `events.jsonl`, idf/state files, `.chroma/`, `eval*results.json` are
  **git-ignored**.
- The repo contains **no API keys** (verified: `git grep sk-...` clean).
- `events.jsonl` may contain task text from agents - treat it as sensitive
  when deploying (git-ignored by default).
- `add_skill`/discovery write only to the catalog folders (no shell eval of
  user input anywhere).

## Network & transport hardening

- **Proxy sanitization**: httpx/chroma crash on `socks4://` proxy URLs (common
  with some VPN clients). The server strips unsupported proxy schemes at
  startup (`_sanitize_proxy_env`).
- **Startup safety**: FastMCP's banner performs an httpx version check that can
  crash behind broken proxies; the server runs with `show_banner=False`.
- **HTTP transport** (optional `--http`): binds `127.0.0.1:8788` by default -
  loopback only; do not expose publicly without auth (FastMCP auth is
  supported but not enabled here).
- **Timeouts**: all outbound calls (GitHub/GitLab/DDG/DeepSeek) are
  budget- and timeout-capped; research degrades gracefully (never blocks
  ranking for more than the configured budget).
- **MCP client timeout**: `get_skills_combined` takes 60-110s (research +
  corrective LLM). In opencode set `experimental.mcp_timeout` to `180000`
  (see `opencode.example.json`).

## Permissions model

The dashboard REST API is read-mostly; mutating endpoints (`add_*`,
`sync_skills`, `/api/discover`, source toggles) are unauthenticated **loopback
only** - bind the dashboard to `127.0.0.1` (default) and never expose port 8787
publicly. For multi-user deployments add auth in front (reverse proxy /
Firewall).

## Data flow trust boundaries

```mermaid
flowchart LR
    A[Agent prompt] -->|trusted| M[MCP tools]
    M -->|untrusted web data| R["Research: GitHub/GitLab/DDG pages"]
    R -->|normalized + deduped| C[Catalog files]
    M -->|task text| L[DeepSeek API]
    L -->|JSON only, parsed leniently| M
    M -->|events| E["events.jsonl - git-ignored"]
```

- Web content is only ever parsed into `name/description/body` frontmatter
  (never executed).
- DeepSeek responses are parsed as JSON with strict schema extraction; failures
  fall back deterministically (keyword scoring / RRF).

# Ranking Engines & get_task_advice

## The three ranking engines

Every catalog (skills, workflows, mcpservers, agents, docs, tools, features)
can be ranked three ways. All paths share the same index pipeline: content-hash
sync into chroma (cosine), per-kind IDF files + BM25 indexes, and a hashing
embedder (offline, deterministic) - no external embedding model required.

### 1. Vector (`get_*_vector`) - ~10ms
1. Query expansion: brand/abbreviation/phrase synonyms (`_QUERY_SYNONYMS`,
   e.g. `k8s -> kubernetes`, `shopping cart -> ecommerce commerce shop
   checkout cart`, `rag -> retrieval augmented generation embeddings vector`)
   are applied to the cleaned task.
2. chroma cosine search over the top pool (max(BM25_POOL, limit)).
3. Re-rank the pool with BM25 (word-level, phrase features weighted x2) +
   name boost; cosine and BM25 scores are blended.

### 2. LLM (`get_*_llm`) - ~10-30s
DeepSeek ranks the compact catalog (name + description, first 80 items) for
the task and returns a JSON array of picks with **reasons**. Results are
mapped back to exact catalog entries with `relevance: 1.0`, `engines: ["llm"]`
and `llm_reason`. On any failure (API error, invalid JSON, timeout) it
**falls back to vector results** tagged `"fallback": "llm unavailable: ..."` -
a pure-LLM call can never return empty.

### 3. Combined (`get_*_combined`) - the default
1. Vector candidates: `_search_kind(kind, task, max(limit*4, 12))`.
2. LLM picks: `_rank_kind_llm(kind, task, items, max(limit*2, 6))`.
3. **Reciprocal-rank fusion** (`_fuse`, K=60): both lists are merged by
   reciprocal rank; results carry `engines: ["vector","llm"]` and reasons
   from the LLM phase.

### 4. Batch (`get_*_batch`) - many tasks, one call
Up to 15 tasks are ranked in ONE DeepSeek call (indexed results, per-task
top-N with reasons). Each task also gets a vector fallback list; LLM picks
replace it when the batch call succeeds. Used by the 1000-task eval suite.

## Query expansion (offline recall booster)

`_QUERY_SYNONYMS` maps common shorthand/phrases to corpus vocabulary so the
hashing embedder and BM25 can match: technical abbreviations (`k8s`, `e2e`,
`rest`, `auth`), brand names (`powerpoint -> pptx`), and task phrases
(`landing page`, `rate limit`, `multi tenant`, `docker`, `rag`, `llm`...).
Expansion is applied inside `_search_kind_once` so **every** catalog and every
rank path benefits.

## get_task_advice(prompt) - full-catalog advisor

```
prompt
   |
   v
[0] LLM PROMPT PARSE  -> {requirement, intent, constraints, focus}
   (DeepSeek)
   |
   v
[1] LLM PREPROCESS  -> {intent, queries: {skills:[...], workflows:[...],
   (DeepSeek)           mcpservers:[...], agents:[...], docs:[...],
                        tools:[...], features:[...]}}
   |
   v
[2] COMBINED RANK x7 catalogs (2 queries each, deduped by name, top `limit`)
   |
   v
[3] LLM POSTPROCESS -> {summary, recommended{skills[], workflow, mcpserver,
   (DeepSeek)           agent, docs[], tools[], features[]}, plan[2-4 phases],
                        steps[3-6], cautions[0-3]}
   |
   v
[4] FINAL REVIEW     -> polished report (REVIEWER_MODEL; optional)
   |
   v
{original_prompt, parsed, requirement, intent, categories, advice
 (summary/recommended/plan/steps/cautions), references, how_to_read,
 combined_ranking, recommended_workflow, elapsed_s}
```

Design notes:
- **Final review step** (`_advice_review`): after post-processing, the report is
  polished by a dedicated reviewer model before it reaches the user agent -
  sharper summary, optimized step/phase order, trimmed cautions, schema and
  catalog names preserved. Configured via `REVIEWER_ENABLED` /
  `REVIEWER_BASE_URL` / `REVIEWER_API_KEY` / `REVIEWER_MODEL` (defaults to
  DeepSeek; point at Claude Opus 5 etc. for the best polish). On reviewer
  failure the original report is returned unchanged.
- **Preprocess** decomposes one requirement into seven search intents
  (how-to knowledge vs reusable plans vs tools-to-connect vs agents-to-run vs
  docs vs free tools vs product features) - a single keyword query cannot span
  all seven catalog languages.
- **Combined per catalog** guarantees both vector recall and LLM semantic
  judgment for every category.
- **Postprocess** turns raw hits into an actionable plan; its fallback (when
  the LLM answer is malformed) is built directly from the catalog hits, so
  the tool still returns guidance.
- **references + how_to_read**: the result carries `references` (skill file
  paths, docs/tool URLs, install commands) and `how_to_read` (the exact MCP
  calls to fetch full details - `get_skill("...")`, `get_workflow("...")`,
  `get_mcp_server("...")`, `get_agent("...")`) so the agent goes from plan to
  full instructions without re-ranking.
- **combined_ranking**: the result also carries the precise COMBINED function
  per catalog (skills -> `get_skills_combined(task)`, workflows ->
  `get_workflows_combined(task)`, mcpservers -> `get_mcpservers_combined(task)`,
  agents -> `get_agents_combined(task)`, docs -> `get_docs_combined(task)`,
  tools -> `get_tools_combined(task)`, features ->
  `get_features_combined(task)`) - the best default when the agent needs
  fresh candidates in a single catalog.
- **report (generalized plan)**: `_build_plan_report` attaches a 20-section
  methodology report (Executive Summary ... First Execution Checklist). Section
  content is LLM-written per task (falls back to advice-derived text); the
  `functions` per section are computed in CODE from a fixed section->catalog
  mapping (`get_*_combined(task)` + item readers for the top hits), and `hits`
  embeds the actual combined-ranked results already run for this advice. The
  agent executes the report section by section by calling the listed
  functions. The **System MCP Discovery** section is special-cased: it carries
  the tools of the locally-running `agent-mcp-orchestrator` MCP
  (`get_mcp_status`, `list_mcp_servers`, `get_server_info`,
  `get_server_logs`, `get_open_incidents`) so the agent discovers every MCP
  server on the system and wires the suitable ones into the other sections.
- JSON parsing is fence- and trailing-comma tolerant (`_parse_json_object`).
- `emit_event("task_advice", ...)` feeds the dashboard Live Log.

## When to use which

| Situation | Tool |
|---|---|
| New task, want the full picture | `get_task_advice` |
| One catalog, best default | `get_{catalog}_combined` (e.g. `get_skills_combined`, `get_workflows_combined`) |
| Many tasks at once | `get_{catalog}_batch` |
| Latency-critical / offline | `get_{catalog}_vector` |
| Vague wording, brands, synonyms | `get_{catalog}_llm` |
| Reusable plan for later | `create_workflow` |
| Which MCPs are actually installed locally | `get_system_mcp_status` |

## Rich advice output & MCP ordering

`get_task_advice` returns more than the plan: per-catalog hit lists sized by
`_ADVICE_CATALOG_LIMITS` (skills 20, mcpservers 15, workflows/agents 12,
docs/tools/features 10) regardless of the `limit` parameter, so the agent
gets a wide candidate pool. The MCP section is reordered so **free /
self-hostable servers come first** - each entry carries `self_host` and a
`run_hint` (`install & run: <install>` for entries with install commands,
`free: download repo and run (stdio) - <github url>` for downloadable repos,
`remote/paid service` otherwise) - so the agent can pick a runnable server
without re-ranking.

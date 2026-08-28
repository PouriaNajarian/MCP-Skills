# Evaluation Loop & Results

The project treats ranking quality as a **reinforcement loop**: run a wide
benchmark, LLM-judge the outputs, find failures, fix the backend/catalog, and
re-run to verify improvement. All suites are resume-safe (JSON on disk) and
respect `RESEARCH_ENABLED=0` for pure ranking measurements.

## Suites

| File | Scope | What it measures |
|---|---|---|
| `benchmark.py` | 200 / 1000 synthetic tasks | vector+BM25 hybrid recall@1 / recall@k |
| `evals.py` | 50 tasks | combined ranker vs LLM judge, top-1 accuracy |
| `evals1000.py` | 1000 tasks (`gen1000.py` generates) | batched corrective ranking, fail rate |
| `evals_catalog.py` | 100 samples | recall@3 per catalog (workflows/mcp/agents) + cross-catalog |
| `evals_all.py` | **100 wide-domain tasks** (10 domains x 10) | Pass A: vector coverage x 4 catalogs; Pass B: LLM-judged best-of-3 relevance; Pass C: `get_task_advice` end-to-end (ok rate, steps, empty catalogs, latency) |
| `evals50.py` | **50 wide-domain tasks x 6 catalogs** | vector coverage (skills/workflows/mcpservers/agents/docs/tools), judged relevance, `get_task_advice` structure (plan, how_to_read, references) |

## Latest results

| Metric | Value |
|---|---|
| Vector coverage (Pass A, 100 tasks x 4 catalogs / 50 tasks x 6 catalogs) | **100% non-empty** |
| Judged relevance, best-of-3 (Pass B, 25 tasks) | skills **0.58** / workflows **0.22** / mcpservers **0.32** / agents **0.38** |
| `get_task_advice` end-to-end (Pass C, 10 tasks) | **10/10 OK**, 0 empty catalogs, avg 5.8 steps, ~2.2 min |
| Combined ranker (evals.py, 50) | avg **0.85**, ~0% top-1 fails |
| Batched corrective (evals1000.py, 1000) | LLM-ranked avg **0.83-0.84**, ~2% fails |
| Catalog recall@3 (evals_catalog.py) | **100%** across all catalogs |

## What the loop fixed (recent iterations)

1. **`_load_kind("skills")` KeyError** - skills live in the folder catalog, not
   a JSON file; the generic combined/LLM paths crashed for the skills catalog
   (found by `get_task_advice` Pass C). Fixed by routing `skills` to
   `_load_catalog()`.
2. **Advice fallback KeyError** - `_advice_postprocess` fallback indexed
   `top["workflow"]` while the dict key was `top["workflows"]` (the mobile-UI
   task failed 1/10 in Pass C). Fixed; Pass C is now 10/10.
3. **chroma thread-safety hangs** - concurrent `PersistentClient` creation
   (startup sync thread + first tool call) crashed/hung with chroma
   `RustBindingsAPI` errors. Fixed with a single shared chroma client, a
   creation lock, and `_collection_lock` around `_sync_kind`.
4. **Duplicate tool registration** - the tool-family factory registered a
   second `get_workflows_for_task`, corrupting the FastMCP component registry
   and hanging first calls. Fixed by skipping the existing tool.
5. **`emit_event` duplicate `kind`** - passing `kind` both positionally and as
   a keyword crashed `sync_*` tools/endpoints. Fixed.
6. **Dead query synonyms** - `_QUERY_SYNONYMS` only matched single tokens and
   was never applied in `_search_kind_once`. Now phrase-aware and applied to
   every catalog (shopping-cart query went from `ms-skill-creator` to
   `ecom-ecommerce-setup`).
7. **Empty LLM answers** - `_rank_kind_llm` returned `[]` on API failure;
   now falls back to vector results tagged `fallback`.
8. **Fragile LLM JSON** - `_parse_json_object` now strips trailing commas
   (recurring DeepSeek output issue).
9. **Truncated LLM arrays** - `_rank_kind_llm` retries once with a stricter
   prompt when DeepSeek returns a non-array; otherwise falls back to vector.
10. **Weak vector recall** - phrase-aware `_QUERY_SYNONYMS` (fine tune ->
    peft/lora, unit test -> test driven, expo -> react native, mysql/postgres,
    shopping cart, webhook, idempotent, ...) applied inside `_search_kind_once`
    for every catalog; 4/4 weak judged cases fixed (evals50).

## Gaps still open (from Pass B)

- Small catalogs (19 workflows, 33 MCP servers, 33 agents) cannot cover every
  domain - judged relevance for vector-only top-3 is 0.22-0.38 there. The
  combined/advice path (LLM picks) is the recommended default and scores
  higher; the catalogs grow via discovery.
- Some domains (ansible provisioning, shopping carts) have no catalog entries;
  vector ranking honestly returns the nearest neighbors. Add skills/sources
  via `add_skill` / "Discover Anything" to close the gap.

## Running

```bash
python evals_all.py --fast     # Pass A only (~15s)
python evals_all.py --pass-b   # Pass B judge (~25 min, DeepSeek)
python evals_all.py --pass-c   # Pass C advice (~25 min)
python evals_all.py            # everything
```

Results land in `eval_all_results.json` (overwritten per run) - compare runs
to verify improvement.

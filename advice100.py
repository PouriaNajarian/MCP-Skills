"""Run get_task_advice over N example tasks (default 100) and analyze the
results: ok rate, per-catalog coverage, plan/report structure, latency.

Usage:
  python advice100.py --n 100 --workers 3 --limit 2 --out advice100_results.json

Env knobs (set before running):
  RESEARCH_ENABLED=0   skip live research (faster, deterministic catalog)
  REVIEWER_ENABLED=0   skip the final reviewer pass
"""
import argparse
import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mcp_skills_server as srv  # noqa: E402

RESULTS_LOCK = threading.Lock()
DONE = {"count": 0, "failed": 0}


def run_one(idx: int, task: str, limit: int) -> dict:
    t0 = time.time()
    try:
        r = srv.get_task_advice(task, limit=limit)
        elapsed = time.time() - t0
        out = {
            "index": idx,
            "task": task[:160],
            "ok": bool(r.get("advice")) and not r.get("error"),
            "elapsed_s": round(elapsed, 1),
            "intent": (r.get("intent") or "")[:100],
            "catalogs": {
                k: len(v)
                for k, v in (r.get("categories") or {}).items()
            },
            "advice_keys": sorted((r.get("advice") or {}).keys()),
            "steps": len((r.get("advice") or {}).get("steps") or []),
            "plan_phases": len((r.get("advice") or {}).get("plan") or []),
            "report_sections": len((r.get("advice") or {}).get("report") or []),
            "has_how_to_read": bool((r.get("advice") or {}).get("how_to_read")),
            "has_combined_ranking": bool((r.get("advice") or {}).get("combined_ranking")),
            "recommended": (r.get("advice") or {}).get("recommended") or {},
            "top_skills": [i.get("name") for i in (r.get("categories") or {}).get("skills", [])[:5]],
            "top_mcps": [i.get("name") for i in (r.get("categories") or {}).get("mcpservers", [])[:5]],
            "self_host_mcps_first": all(
                i.get("self_host", True)
                for i in (r.get("categories") or {}).get("mcpservers", [])[:3]
                if i.get("run_hint", "").startswith(("install", "free"))
            ),
        }
    except Exception as exc:  # noqa: BLE001
        out = {
            "index": idx,
            "task": task[:160],
            "ok": False,
            "elapsed_s": round(time.time() - t0, 1),
            "error": str(exc)[:300],
        }
    with RESULTS_LOCK:
        DONE["count"] += 1
        if not out.get("ok"):
            DONE["failed"] += 1
        print(
            f"[{DONE['count']}/{n_total}] {idx}: {'OK' if out.get('ok') else 'FAIL'} "
            f"({out.get('elapsed_s')}s) - {task[:70]}",
            flush=True,
        )
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--limit", type=int, default=2)
    ap.add_argument("--tasks-file", default="eval1000_tasks.json")
    ap.add_argument("--out", default="advice100_results.json")
    ap.add_argument("--partial-every", type=int, default=5,
                    help="write partial results every N completions")
    args = ap.parse_args()

    global n_total
    n_total = args.n

    tasks_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), args.tasks_file)
    if os.path.isfile(tasks_path):
        data = json.load(open(tasks_path, encoding="utf-8"))
        if isinstance(data, dict):
            data = data.get("tasks") or data.get("items") or list(data.values())
        tasks = [t if isinstance(t, str) else (t.get("task") or str(t)) for t in data][: args.n]
    else:
        tasks = [
            "build a REST api for a todo app",
            "deploy a next.js app to vercel",
            "write unit tests for a python library",
        ] * ((args.n // 3) + 1)
        tasks = tasks[: args.n]
    print(f"tasks: {len(tasks)}, workers: {args.workers}", flush=True)

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), args.out)
    results: list[dict] = []
    t_start = time.time()

    def dump_partial(final: bool = False):
        with RESULTS_LOCK:
            snapshot = list(results)
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "ran_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                    "final": final,
                    "count": len(snapshot),
                    "results": snapshot,
                },
                fh, ensure_ascii=False, indent=1,
            )

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(run_one, i, t, args.limit): i for i, t in enumerate(tasks)}
        for fut in as_completed(futures):
            r = fut.result()
            with RESULTS_LOCK:
                results.append(r)
                if len(results) % args.partial_every == 0:
                    dump_partial()
    dump_partial(final=True)
    total_s = time.time() - t_start
    print(f"\ndone in {total_s/60:.1f} min; results: {out_path}", flush=True)


if __name__ == "__main__":
    main()

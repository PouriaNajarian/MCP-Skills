"""Reinforcement-style eval loop for ALL MCP Skills functionality.

Pass A - 100 wide-domain tasks x 4 catalogs (vector): coverage + empty-rate
Pass B - 25-task sample: LLM judge scores relevance of top-3 per catalog
Pass C - 10-task sample: get_full_advice end-to-end (structure + judge)

Usage: python evals_all.py [--fast] [--resume]
Results: eval_all_results.json + printed report (compare across runs).
"""
import json
import os
import sys
import time
import traceback
from pathlib import Path

BASE = Path(__file__).parent
sys.path.insert(0, str(BASE))
os.environ.setdefault("RESEARCH_ENABLED", "0")

import mcp_skills_server as srv  # noqa: E402

RESULT_FILE = BASE / "eval_all_results.json"

DOMAINS = {
    "web-frontend": [
        "build a responsive landing page with animations",
        "implement a react dashboard with dark mode",
        "create an accessible modal dialog component",
        "optimize next.js first paint performance",
        "add a shopping cart with optimistic updates",
        "build a markdown blog with syntax highlighting",
        "implement infinite scroll list virtualization",
        "create a drag and drop kanban board",
        "add client-side search with debouncing",
        "build a form with multi-step wizard validation",
    ],
    "backend-api": [
        "design a rest api with rate limiting",
        "add jwt authentication to a fastapi service",
        "implement webhook handling with retries",
        "build a graphql gateway in node",
        "add background job queue with worker pool",
        "implement server sent events streaming",
        "design idempotent payment endpoints",
        "add api versioning strategy",
        "build a redis rate limiter middleware",
        "implement graceful shutdown in a service",
    ],
    "data-database": [
        "migrate mysql database to postgres",
        "design a schema for a multi-tenant saas",
        "add full text search to sqlite",
        "build an etl pipeline from csv to warehouse",
        "implement database migrations with versioning",
        "optimize slow sql queries with explain",
        "add connection pooling to a python app",
        "design a time series table for iot data",
        "implement audit logging for database changes",
        "build a materialized view for reporting",
    ],
    "security": [
        "run a security audit of a web application",
        "harden a node.js production server",
        "implement csrf protection for forms",
        "scan dependencies for known vulnerabilities",
        "set up secure secret storage for a service",
        "build a rate limiting layer for login endpoints",
        "conduct a threat model for a banking app",
        "add content security policy headers",
        "implement secure file upload with scanning",
        "audit api authentication and authorization",
    ],
    "devops-cloud": [
        "set up ci/cd pipeline with github actions",
        "deploy a containerized app to kubernetes",
        "configure terraform for aws infrastructure",
        "build a dockerfile for a python service",
        "set up monitoring with prometheus and grafana",
        "implement blue green deployment strategy",
        "add health checks to a docker compose setup",
        "configure load balancer for a web app",
        "automate server provisioning with ansible",
        "set up log aggregation for microservices",
    ],
    "ai-ml": [
        "fine tune a small language model for classification",
        "build a rag pipeline with vector embeddings",
        "deploy a trained model as a rest api",
        "set up batch inference for image classification",
        "implement prompt caching to reduce token costs",
        "build an agent that can browse the web",
        "add evaluation harness for llm outputs",
        "build a recommendation system with embeddings",
        "set up model monitoring for drift detection",
        "implement retrieval augmented generation with sql",
    ],
    "content-docs": [
        "write technical documentation for an api",
        "create an onboarding guide for a new repo",
        "generate a changelog from git history",
        "build a vitepress site for a design system",
        "write a competitive analysis report",
        "create a slide deck for a product launch",
        "document a database schema for developers",
        "write a security incident response plan",
        "create llms.txt for a documentation site",
        "write a blog post about microservices",
    ],
    "automation-tools": [
        "automate email sending with templates",
        "build a web scraper for javascript heavy sites",
        "create a bot that fills forms in browser",
        "automate pdf report generation weekly",
        "build a slack notification pipeline",
        "automate excel report creation from data",
        "create a scheduled data backup script",
        "build a social media posting scheduler",
        "automate invoice extraction from pdfs",
        "create a file watcher that triggers builds",
    ],
    "testing-quality": [
        "write unit tests for a payment service",
        "set up end to end testing with playwright",
        "add test coverage gate to ci",
        "implement property based testing for utilities",
        "write integration tests for a rest api",
        "set up visual regression testing",
        "add mutation testing to a python project",
        "build a test matrix for browser compatibility",
        "implement contract testing for microservices",
        "write performance tests with k6",
    ],
    "mobile-design": [
        "build a cross platform mobile app with expo",
        "design a mobile ui with figma tokens",
        "add push notifications to a react native app",
        "implement offline sync for a mobile app",
        "build a mobile design system in figma",
        "add biometric authentication to a mobile app",
        "create adaptive layouts for tablets",
        "implement dark mode in a mobile app",
        "build a media player ui for mobile",
        "add deep linking to a react native app",
    ],
}
ALL_TASKS = [t for ts in DOMAINS.values() for t in ts]


def judge_relevance(task: str, catalog: str, items: list[dict]) -> float:
    """LLM judge: BEST single-item relevance (0-1) among the candidates."""
    if not items:
        return 0.0
    scores = []
    for item in items:
        prompt = (
            f"Rate how relevant this {catalog[:-1] if catalog != 'mcpservers' else 'mcp server'} is for the task:\n"
            f"TASK: {task}\nITEM: {item['name']} - {item['description'][:100]}\n"
            'Return ONLY JSON: {"score": 2} where 2 = directly useful for this task, '
            "1 = somewhat related, 0 = not relevant."
        )
        try:
            data = srv._chat_completions([{"role": "user", "content": prompt}], timeout=45, max_tokens=100)
            text = data["choices"][0]["message"].get("content", "").strip()
            import re as _re
            m = _re.search(r"\"score\"\s*:\s*([012])", text)
            num = int(m.group(1)) if m else 0
            scores.append(num / 2.0)
        except Exception:
            scores.append(0.0)
    return max(scores) if scores else 0.0


def pass_a() -> dict:
    """All 100 tasks x 4 catalogs, vector ranking: coverage + latency."""
    rows = []
    kinds = ("skills", "workflows", "mcpservers", "agents")
    t0 = time.time()
    for task in ALL_TASKS:
        row = {"task": task, "catalogs": {}}
        for kind in kinds:
            try:
                res = srv._search_kind(kind, task, 3)
                row["catalogs"][kind] = {
                    "names": [i["name"] for i, _ in res],
                    "count": len(res),
                    "ms": None,
                }
            except Exception as exc:  # noqa: BLE001
                row["catalogs"][kind] = {"names": [], "count": 0, "error": str(exc)[:80]}
        rows.append(row)
    elapsed = time.time() - t0
    coverage = {k: sum(1 for r in rows if r["catalogs"][k]["count"] > 0) for k in kinds}
    return {"pass": "A", "rows": rows, "elapsed_s": round(elapsed, 1), "coverage": coverage}


def pass_b(sample: list[str]) -> dict:
    """25 tasks x 4 catalogs: LLM judge relevance of top-3 vector results
    (+ combined comparison on 5 tasks to quantify the LLM-engine gain)."""
    kinds = ("skills", "workflows", "mcpservers", "agents")
    scores = {k: [] for k in kinds}
    detail = []
    combined_cmp = []
    for ti, task in enumerate(sample):
        row = {"task": task, "scores": {}}
        for kind in kinds:
            items = [i for i, _ in srv._search_kind(kind, task, 3)]
            sc = judge_relevance(task, kind, items)
            scores[kind].append(sc)
            row["scores"][kind] = round(sc, 2)
            row[kind + "_top"] = [i["name"] for i in items[:2]]
        if ti < 5:
            try:
                ci = srv._rank_kind_combined("skills", task, 3)
                csc = judge_relevance(task, "skills", ci)
                combined_cmp.append({"task": task, "vector": row["scores"]["skills"],
                                     "combined": round(csc, 2),
                                     "combined_top": [i["name"] for i in ci[:2]]})
            except Exception as exc:  # noqa: BLE001
                combined_cmp.append({"task": task, "error": str(exc)[:60]})
        detail.append(row)
    return {
        "pass": "B", "sample_size": len(sample), "rows": detail,
        "avg": {k: round(sum(v) / len(v), 3) for k, v in scores.items()},
        "combined_vs_vector": combined_cmp,
    }


def pass_c(sample: list[str]) -> dict:
    """10 tasks: get_full_advice end-to-end quality."""
    rows = []
    for task in sample:
        t0 = time.time()
        try:
            advice = srv.get_full_advice(task, limit=3)
            a = advice.get("advice", {})
            cats = advice.get("categories", {})
            row = {
                "task": task,
                "ok": True,
                "elapsed_s": round(time.time() - t0, 1),
                "intent": str(advice.get("intent", ""))[:80],
                "summary_len": len(str(a.get("summary", ""))),
                "steps": len(a.get("steps", [])),
                "recommended": a.get("recommended", {}),
                "cat_counts": {k: len(v) for k, v in cats.items()},
                "cat_names": {k: [i["name"] for i in v][:2] for k, v in cats.items()},
            }
        except Exception as exc:  # noqa: BLE001
            row = {"task": task, "ok": False, "error": str(exc)[:150]}
        rows.append(row)
    ok = [r for r in rows if r.get("ok")]
    return {
        "pass": "C", "sample_size": len(rows),
        "ok_count": len(ok),
        "avg_elapsed_s": round(sum(r.get("elapsed_s", 0) for r in ok) / max(len(ok), 1), 1),
        "avg_steps": round(sum(r.get("steps", 0) for r in ok) / max(len(ok), 1), 1),
        "empty_cats": sum(1 for r in ok for c in r["cat_counts"].values() if c == 0),
        "rows": rows,
    }


def main() -> None:
    fast = "--fast" in sys.argv
    only_b = "--pass-b" in sys.argv
    only_c = "--pass-c" in sys.argv
    sample_b = ALL_TASKS[::4][:25]
    sample_c = ALL_TASKS[1::10][:10]
    results = {"started": time.strftime("%Y-%m-%d %H:%M:%S"), "fast": fast}
    try:
        if not only_b and not only_c:
            print("Pass A: 100 tasks x 4 catalogs (vector)...", flush=True)
            a = pass_a()
            print(f"  A done in {a['elapsed_s']}s | coverage: {a['coverage']}", flush=True)
            results["A"] = a
        if not fast and not only_c:
            print(f"Pass B: judging {len(sample_b)} tasks x 4 catalogs (LLM, ~1min/task)...", flush=True)
            b = pass_b(sample_b)
            print(f"  B avg relevance: {b['avg']}", flush=True)
            results["B"] = b
        if not fast and not only_b:
            print(f"Pass C: get_full_advice on {len(sample_c)} tasks (~1-2min each)...", flush=True)
            c = pass_c(sample_c)
            print(f"  C ok={c['ok_count']}/{c['sample_size']} avg_steps={c['avg_steps']} empty_cats={c['empty_cats']} avg_elapsed={c['avg_elapsed_s']}s", flush=True)
            results["C"] = c
        results["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
        RESULT_FILE.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"\nSaved to {RESULT_FILE}")
    except Exception:  # noqa: BLE001
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

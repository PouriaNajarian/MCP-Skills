"""Reinforcement test: 50 wide-area problems x ALL catalog functions.

Pass A - 50 tasks x 6 catalogs vector coverage (fast)
Pass B - 10 tasks: LLM-judged best-of-3 relevance (skills)
Pass C - 3 tasks: get_full_advice end-to-end (structure + references)
"""
import json
import os
import sys
import time
from pathlib import Path

BASE = Path(__file__).parent
sys.path.insert(0, str(BASE))
os.environ.setdefault("RESEARCH_ENABLED", "0")

import mcp_skills_server as srv  # noqa: E402

KINDS = ("skills", "workflows", "mcpservers", "agents", "docs", "tools")

TASKS = [
    "build a responsive landing page with animations",
    "implement a react dashboard with dark mode",
    "create an accessible modal dialog component",
    "optimize next.js first paint performance",
    "add a shopping cart with optimistic updates",
    "design a rest api with rate limiting",
    "add jwt authentication to a fastapi service",
    "implement webhook handling with retries",
    "build a graphql gateway in node",
    "add background job queue with worker pool",
    "migrate mysql database to postgres",
    "design a schema for a multi-tenant saas",
    "add full text search to sqlite",
    "build an etl pipeline from csv to warehouse",
    "optimize slow sql queries with explain",
    "run a security audit of a web application",
    "harden a node.js production server",
    "implement csrf protection for forms",
    "scan dependencies for known vulnerabilities",
    "set up secure secret storage for a service",
    "set up ci/cd pipeline with github actions",
    "deploy a containerized app to kubernetes",
    "configure terraform for aws infrastructure",
    "build a dockerfile for a python service",
    "set up monitoring with prometheus and grafana",
    "fine tune a small language model for classification",
    "build a rag pipeline with vector embeddings",
    "deploy a trained model as a rest api",
    "set up batch inference for image classification",
    "implement prompt caching to reduce token costs",
    "write technical documentation for an api",
    "create an onboarding guide for a new repo",
    "generate a changelog from git history",
    "build a vitepress site for a design system",
    "write a competitive analysis report",
    "automate email sending with templates",
    "build a web scraper for javascript heavy sites",
    "create a bot that fills forms in browser",
    "automate pdf report generation weekly",
    "build a slack notification pipeline",
    "write unit tests for a payment service",
    "set up end to end testing with playwright",
    "add test coverage gate to ci",
    "implement property based testing for utilities",
    "write integration tests for a rest api",
    "build a cross platform mobile app with expo",
    "design a mobile ui with figma tokens",
    "add push notifications to a react native app",
    "implement offline sync for a mobile app",
    "build a media player ui for mobile",
]


def judge(task, items):
    if not items:
        return 0.0
    best = 0.0
    for item in items[:3]:
        prompt = (f"Rate how relevant this skill is for the task:\nTASK: {task}\n"
                  f"ITEM: {item['name']} - {item['description'][:100]}\n"
                  'Return ONLY JSON: {"score": 2} where 2=directly useful, 1=somewhat, 0=not relevant.')
        try:
            d = srv._chat_completions([{"role": "user", "content": prompt}], timeout=25, max_tokens=80)
            import re
            m = re.search(r'"score"\s*:\s*([012])', d["choices"][0]["message"].get("content", ""))
            best = max(best, (int(m.group(1)) if m else 0) / 2.0)
        except Exception:
            pass
    return best


def main():
    t0 = time.time()
    print("Pass A: 50 tasks x 6 catalogs (vector)...", flush=True)
    coverage = {k: 0 for k in KINDS}
    empty_cases = []
    for task in TASKS:
        for kind in KINDS:
            try:
                res = srv._search_kind(kind, task, 3)
                if res:
                    coverage[kind] += 1
                elif len(empty_cases) < 6:
                    empty_cases.append((kind, task))
            except Exception as exc:  # noqa: BLE001
                print(f"  ERR {kind} {task[:30]}: {str(exc)[:80]}", flush=True)
    print(f"  coverage: {coverage} ({time.time()-t0:.0f}s)", flush=True)
    if empty_cases:
        print("  empty cases:", [(k, t[:40]) for k, t in empty_cases], flush=True)

    print("Pass B: judge 10 tasks (skills, vector top-3)...", flush=True)
    scores = []
    for task in TASKS[::5][:10]:
        items = [i for i, _ in srv._search_kind("skills", task, 3)]
        sc = judge(task, items)
        scores.append(round(sc, 2))
        print(f"  {sc:.2f} | {task[:45]} | {[i['name'] for i in items][:2]}", flush=True)
    print(f"  avg: {sum(scores)/len(scores):.2f}", flush=True)

    print("Pass C: get_full_advice x3 (real)...", flush=True)
    for task in TASKS[7::17][:3]:
        t1 = time.time()
        try:
            r = srv.get_full_advice(task, limit=2)
            adv = r.get("advice", {})
            print(f"  [{time.time()-t1:.0f}s] {task[:40]} | cats={ {k: len(v) for k, v in r.get('categories', {}).items()} } "
                  f"| plan={[p.get('phase') for p in (adv.get('plan') or [])]} "
                  f"| how_to_read={bool(adv.get('how_to_read'))} refs={sum(len(v) for v in (adv.get('references') or {}).values())}", flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"  FAIL {task[:40]}: {str(exc)[:120]}", flush=True)

    print("DONE", flush=True)


if __name__ == "__main__":
    main()

"""50-task reinforcement-style eval for the mcp-skills combined ranker.

Runs get_skills_combined (research + vector + corrective LLM) for each task,
then a batched DeepSeek judge scores top-3 relevance (0..1). Results go to
eval_results.json; failures drive optimization rounds.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

import mcp_skills_server as srv  # noqa: E402

TASKS = [
    ("01-web-nextjs-landing", "web", "Build a Next.js marketing landing page with Tailwind"),
    ("02-python-fastapi-api", "backend", "Create a REST API with FastAPI and Postgres"),
    ("03-react-native-mobile", "mobile", "Build a React Native todo app with Expo"),
    ("04-docker-microservice", "devops", "Containerize a Node microservice with Docker Compose"),
    ("05-terraform-aws-infra", "infra", "Provision AWS infrastructure with Terraform"),
    ("06-kubernetes-deploy", "devops", "Deploy a stateless app to Kubernetes with Helm"),
    ("07-sql-db-schema", "data", "Design a SQL schema for an e-commerce store"),
    ("08-ml-model-train", "ml", "Train and evaluate a scikit-learn classifier"),
    ("09-nlp-chatbot", "ai", "Build a retrieval chatbot with embeddings"),
    ("10-cybersecurity-audit", "security", "Audit a web app for OWASP Top 10 issues"),
    ("11-word-docx-gen", "docs", "Generate a Word report with tables from data"),
    ("12-excel-report", "data", "Build an Excel report with charts and formulas"),
    ("13-pptx-pitch", "docs", "Create a sales pitch deck in PowerPoint"),
    ("14-pdf-invoice", "docs", "Generate a PDF invoice with Python"),
    ("15-figma-to-react", "design", "Convert a Figma design into React components"),
    ("16-azure-functions", "cloud", "Deploy an Azure Functions HTTP API"),
    ("17-gcp-cloud-run", "cloud", "Deploy a container to Google Cloud Run"),
    ("18-stripe-payments", "payments", "Integrate Stripe Checkout subscriptions"),
    ("19-git-workflow", "workflow", "Set up a git branching and release workflow"),
    ("20-testing-jest", "testing", "Write unit tests with Jest for a TS module"),
    ("21-playwright-e2e", "testing", "Add Playwright end-to-end tests to a web app"),
    ("22-perf-optimization", "perf", "Optimize page load time and Core Web Vitals"),
    ("23-seo-optimize", "seo", "Improve SEO: metadata, structured data, sitemap"),
    ("24-api-graphql", "backend", "Build a GraphQL API with Apollo Server"),
    ("25-websocket-realtime", "backend", "Add real-time WebSocket chat to a Node app"),
    ("26-cli-python-tool", "tools", "Create a Python CLI tool with click and tests"),
    ("27-desktop-electron", "desktop", "Build a desktop app with Electron"),
    ("28-game-pygame", "games", "Make a 2D arcade game with Python pygame"),
    ("29-iot-esp32", "iot", "Firmware for an ESP32 sensor with MQTT"),
    ("30-blockchain-wallet", "blockchain", "Simple Ethereum wallet integration with web3"),
    ("31-cron-scheduler", "automation", "Scheduled job with cron for data backups"),
    ("32-logging-observability", "ops", "Add structured logging and metrics to a service"),
    ("33-sentry-error-tracking", "ops", "Integrate Sentry for error monitoring"),
    ("34-cicd-github-actions", "devops", "Set up GitHub Actions CI/CD pipeline"),
    ("35-auth-jwt", "security", "Implement JWT authentication with refresh tokens"),
    ("36-cache-redis", "backend", "Add Redis caching to an API"),
    ("37-message-queue-kafka", "backend", "Event streaming with Kafka consumer/producer"),
    ("38-serverless-lambda", "cloud", "Serverless API with AWS Lambda and API Gateway"),
    ("39-django-admin", "backend", "Build an admin dashboard with Django"),
    ("40-flutter-app", "mobile", "Build a Flutter counter app with state management"),
    ("41-vue3-spa", "web", "Create a Vue 3 SPA with Pinia"),
    ("42-sveltekit-site", "web", "Build a SvelteKit site with SSR"),
    ("43-astro-blog", "web", "Static blog with Astro and markdown"),
    ("44-rust-cli", "tools", "Write a fast CLI utility in Rust"),
    ("45-go-api", "backend", "HTTP API in Go with chi router"),
    ("46-scrapy-crawler", "data", "Scrape a website with Scrapy"),
    ("47-pandas-analysis", "data", "Analyze CSV sales data with pandas"),
    ("48-selenium-testing", "testing", "Automate browser testing with Selenium"),
    ("49-firebase-auth", "cloud", "Firebase authentication in a web app"),
    ("50-supabase-stack", "backend", "Full-stack app with Supabase auth + Postgres"),
]

RESULTS_FILE = BASE_DIR / "eval_results.json"


def run_all(limit: int | None = None, resume: bool = True) -> list[dict]:
    results = []
    if resume and RESULTS_FILE.exists():
        results = json.loads(RESULTS_FILE.read_text(encoding="utf-8"))
        done = {r["id"] for r in results}
    else:
        done = set()

    items = TASKS if limit is None else TASKS[:limit]
    for tid, domain, task in items:
        if tid in done:
            continue
        print(f"[{tid}] {task[:55]} ...", flush=True)
        t0 = time.time()
        try:
            skills = srv.get_skills_combined(task, limit=3)
            top = [
                {"name": s["name"], "engines": s.get("engines", []),
                 "reason": (s.get("llm_reason") or "")[:120]}
                for s in skills[:3]
            ]
            results.append({"id": tid, "domain": domain, "task": task, "top": top,
                            "elapsed_s": round(time.time() - t0, 1)})
        except Exception as exc:  # noqa: BLE001
            results.append({"id": tid, "domain": domain, "task": task,
                            "top": [], "error": str(exc)[:150],
                            "elapsed_s": round(time.time() - t0, 1)})
        RESULTS_FILE.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    return results


def judge(results: list[dict]) -> list[dict]:
    """Batched DeepSeek judge: score top-3 relevance per task (0..1)."""
    scored = [r for r in results if "score" not in r and r.get("top")]
    batch = []
    for r in scored:
        batch.append({
            "id": r["id"],
            "task": r["task"],
            "skills": [t["name"] for t in r["top"]],
        })
    for i in range(0, len(batch), 10):
        chunk = batch[i : i + 10]
        prompt = (
            "For each task, rate how relevant the suggested skills are "
            "(0.0 = none relevant, 1.0 = perfect). Domain-generic skills are "
            "VALID (e.g. claude-docx for any Word document task, openai-pdf for "
            "any PDF task, eng-ci-cd for pipelines). Return ONLY JSON: "
            '[{"id": "...", "score": 0.0, "note": "..."}]\n\n'
            + json.dumps(chunk, ensure_ascii=False)
        )
        try:
            data = srv._chat_completions(
                [{"role": "user", "content": prompt}], timeout=60, max_tokens=4000
            )
            content = data["choices"][0]["message"].get("content", "")
            start, end = content.find("["), content.rfind("]")
            items = json.loads(content[start : end + 1]) if start != -1 and end != -1 else []
            scores = {str(it.get("id")): float(it.get("score", 0.0)) for it in items if isinstance(it, dict)}
            for r in results:
                if r["id"] in scores:
                    r["score"] = scores[r["id"]]
            print(f"  judged {len(scores)} tasks", flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"  judge batch failed: {str(exc)[:100]}", flush=True)
        time.sleep(1)
    RESULTS_FILE.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    return results


def summarize(results: list[dict]) -> None:
    scored = [r for r in results if "score" in r]
    if not scored:
        print("no scores yet")
        return
    avg = sum(r["score"] for r in scored) / len(scored)
    fails = [r for r in scored if r["score"] < 0.5]
    print(f"\n=== SCORED {len(scored)}/{len(results)} | avg {avg:.2f} | fails {len(fails)} ===")
    for r in sorted(fails, key=lambda x: x["score"])[:12]:
        print(f"  {r['score']:.2f} {r['id']}: {[t['name'] for t in r['top']]}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "judge":
        results = json.loads(RESULTS_FILE.read_text(encoding="utf-8"))
        judge(results)
        summarize(results)
    elif mode == "rerun":
        # rerun: evals.py rerun 04-docker-microservice,05-terraform-aws-infra
        ids = {x.strip() for x in sys.argv[2].split(",")}
        results = json.loads(RESULTS_FILE.read_text(encoding="utf-8"))
        results = [r for r in results if r["id"] not in ids]
        RESULTS_FILE.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
        results = run_all()
        judge(results)
        summarize(results)
    else:
        limit = int(mode) if mode.isdigit() else None
        results = run_all(limit=limit)
        judge(results)
        summarize(results)

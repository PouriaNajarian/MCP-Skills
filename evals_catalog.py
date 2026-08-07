"""100-sample eval across the new catalogs (workflows / MCP servers / agents).

Each sample has a known expected item; recall@1/@3 is measured for vector
search over the respective catalog. Optimize the catalogs' keywords/
descriptions based on misses, then re-run.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

import mcp_skills_server as srv  # noqa: E402

SAMPLES = [
    # --- workflows (25) ---
    ("workflows", "debug a production incident quickly", "debug-production-issue"),
    ("workflows", "build an ai feature with tests", "build-ai-feature"),
    ("workflows", "write tests first for a feature", "tdd-feature-delivery"),
    ("workflows", "turn figma design into react components", "design-to-code"),
    ("workflows", "build an etl data pipeline", "data-pipeline-build"),
    ("workflows", "audit app security owasp", "security-audit"),
    ("workflows", "speed up slow page loads", "performance-optimization"),
    ("workflows", "deploy service to cloud with ci cd", "cloud-deployment"),
    ("workflows", "review a pull request", "code-review-pass"),
    ("workflows", "migrate legacy codebase to modern stack", "legacy-migration"),
    ("workflows", "implement a ui page with accessibility", "ui-implementation"),
    ("workflows", "integrate llm chat into app", "llm-app-integration"),
    ("workflows", "train and deploy an ml model", "ml-model-lifecycle"),
    ("workflows", "build and package a 2d game", "game-development"),
    ("workflows", "learn a new framework fast", "learning-new-stack"),
    ("workflows", "cut a release with changelog", "release-shipping"),
    ("workflows", "design and evaluate llm prompts", "prompt-engineering-workflow"),
    ("workflows", "generate project documentation and adrs", "documentation-generation"),
    ("workflows", "incident recovery with logs", "debug-production-issue"),
    ("workflows", "test-driven refactor of legacy code", "tdd-feature-delivery"),
    ("workflows", "secure a web application", "security-audit"),
    ("workflows", "measure and fix core web vitals", "performance-optimization"),
    ("workflows", "containerize and deploy a microservice", "cloud-deployment"),
    ("workflows", "set up observability for a service", "cloud-deployment"),
    ("workflows", "review code for security issues", "code-review-pass"),
    # --- MCP servers (25) ---
    ("mcpservers", "browser automation and e2e testing", "playwright"),
    ("mcpservers", "search the web via api", "brave-search"),
    ("mcpservers", "postgres database queries", "postgres"),
    ("mcpservers", "sqlite local database access", "sqlite"),
    ("mcpservers", "github issues and pull requests", "github"),
    ("mcpservers", "up to date framework documentation", "context7"),
    ("mcpservers", "persistent memory knowledge graph", "memory"),
    ("mcpservers", "fetch web pages as markdown", "fetch"),
    ("mcpservers", "step by step reasoning", "sequential-thinking"),
    ("mcpservers", "scrape websites with anti bot", "firecrawl"),
    ("mcpservers", "sentry error tracking", "sentry"),
    ("mcpservers", "redis cache operations", "redis"),
    ("mcpservers", "elasticsearch search", "elasticsearch"),
    ("mcpservers", "vector database rag", "chroma"),
    ("mcpservers", "qdrant vector search", "qdrant"),
    ("mcpservers", "slack messaging", "slack"),
    ("mcpservers", "notion notes and databases", "notion"),
    ("mcpservers", "google maps places", "google-maps"),
    ("mcpservers", "stripe payments integration", "stripe"),
    ("mcpservers", "aws s3 lambda", "aws"),
    ("mcpservers", "azure functions cloud", "azure"),
    ("mcpservers", "terraform infrastructure", "terraform"),
    ("mcpservers", "docker containers", "docker"),
    ("mcpservers", "kubernetes workloads", "kubernetes"),
    ("mcpservers", "windows desktop ui automation", "winremote"),
    # --- agents (25) ---
    ("agents", "terminal coding agent open source", "opencode"),
    ("agents", "anthropic cli coding agent", "claude-code"),
    ("agents", "openai terminal agent", "codex-cli"),
    ("agents", "autonomous cloud software engineer", "devin"),
    ("agents", "ai first code editor", "cursor"),
    ("agents", "ai pair programming in terminal with git", "aider"),
    ("agents", "vscode coding agent extension", "cline"),
    ("agents", "vscode custom modes extension", "roo-code"),
    ("agents", "google terminal agent", "gemini-cli"),
    ("agents", "github copilot completions", "github-copilot"),
    ("agents", "self hosted autonomous agent openhands", "openhands"),
    ("agents", "node based image video generation", "comfyui"),
    ("agents", "llmops platform rag apps", "dify"),
    ("agents", "drag and drop llm workflows", "flowise"),
    ("agents", "workflow automation with ai nodes", "n8n"),
    ("agents", "multi agent python framework", "crewai"),
    ("agents", "microsoft multi agent framework", "autogen"),
    ("agents", "self hosted chat ui with rag", "open-webui"),
    ("agents", "run local llms with gui", "lm-studio"),
    ("agents", "speech to text transcription", "whisper"),
    ("agents", "stable diffusion image generation ui", "stable-diffusion-webui"),
    ("agents", "professional video editing", "davinci-resolve"),
    ("agents", "3d modeling and animation", "blender"),
    ("agents", "screen recording and streaming", "obs-studio"),
    ("agents", "offline local llm chat app", "jan"),
    # --- cross-catalog (25): each catalog must return its expected item ---
    ("cross", "deploy and containerize a rest api service", ("workflows", "cloud-deployment")),
    ("cross", "kusto database query skill", ("skills", "ms-azure-kusto")),
    ("cross", "mcp server for web search", ("mcpservers", "brave-search")),
    ("cross", "cli coding agent with mcp support", ("agents", "opencode")),
    ("cross", "dockerfile node app", ("skills", "docker-containerization")),
    ("cross", "workflow to review code", ("workflows", "code-review-pass")),
    ("cross", "vector database mcp", ("mcpservers", "chroma")),
    ("cross", "video generation tool", ("agents", "comfyui")),
    ("cross", "python game pygame", ("skills", "pygame-game-development")),
    ("cross", "terraform aws infra", ("skills", "terraform-iac")),
    ("cross", "mcp for browser e2e", ("mcpservers", "playwright")),
    ("cross", "audio transcription", ("agents", "whisper")),
    ("cross", "excel report skill", ("skills", "claude-xlsx")),
    ("cross", "workflow for tdd", ("workflows", "tdd-feature-delivery")),
    ("cross", "redis cache mcp", ("mcpservers", "redis")),
    ("cross", "local llm chat", ("agents", "lm-studio")),
    ("cross", "fastapi skill", ("skills", "ms-fastapi-router-py")),
    ("cross", "workflow for security audit", ("workflows", "security-audit")),
    ("cross", "sentry error mcp", ("mcpservers", "sentry")),
    ("cross", "autonomous agent", ("agents", "devin")),
    ("cross", "sveltekit skill", ("skills", "sveltekit-development")),
    ("cross", "workflow to design to code", ("workflows", "design-to-code")),
    ("cross", "github mcp", ("mcpservers", "github")),
    ("cross", "rag chatbot agent platform", ("agents", "dify")),
    ("cross", "jwt auth skill", ("skills", "jwt-authentication")),
]


def run() -> dict:
    results = []
    for kind, task, expected in SAMPLES:
        if kind == "cross":
            target_kind, expected_name = expected
            if target_kind == "skills":
                top = [i["name"] for i, _ in srv._vector_search(task, 5)]
            else:
                top = [i["name"] for i, _ in srv._search_kind(target_kind, task, 5)]
            hit1 = top and top[0] == expected_name
            hit3 = expected_name in top[:3]
            results.append({"kind": "cross:" + target_kind, "task": task, "expected": expected_name,
                            "top": top[:3], "recall@1": hit1, "recall@3": hit3})
        else:
            top = [i["name"] for i, _ in srv._search_kind(kind, task, 5)]
            hit1 = bool(top) and top[0] == expected
            hit3 = expected in top[:3]
            results.append({"kind": kind, "task": task, "expected": expected,
                            "top": top[:3], "recall@1": hit1, "recall@3": hit3})
    return results


if __name__ == "__main__":
    results = run()
    (BASE_DIR / "eval_catalog_results.json").write_text(
        json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    for kind in ("workflows", "mcpservers", "agents", "cross"):
        subset = [r for r in results if r["kind"].startswith(kind)]
        n = len(subset)
        r1 = sum(1 for r in subset if r["recall@1"])
        r3 = sum(1 for r in subset if r["recall@3"])
        print(f"{kind:12} n={n:3} recall@1={r1/n:.2f} ({r1}) recall@3={r3/n:.2f} ({r3})")
        for r in subset:
            if not r["recall@3"]:
                print(f"   MISS {r['task'][:50]:52} expected={r['expected']:24} got={r['top']}")

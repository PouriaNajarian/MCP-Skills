"""Deterministic generator for 1000 wide-area skill-discovery tasks."""
from __future__ import annotations

import json
import random
from pathlib import Path

BASE = Path(__file__).parent

ACTIONS = [
    "build", "set up", "fix", "optimize", "migrate", "secure", "deploy",
    "test", "document", "package", "analyze", "automate", "integrate",
    "refactor", "monitor", "design", "debug", "scale", "backup", "convert",
]

USE_CASES = [
    "a todo app", "an e-commerce store", "a blog", "a dashboard", "a REST api",
    "a cli tool", "a microservice", "a data pipeline", "a chat application",
    "a booking system", "an inventory system", "a crm", "a cms", "a portfolio site",
    "an auth service", "a payment gateway", "an analytics platform",
    "a notification service", "a search feature", "a recommendation engine",
    "a file upload service", "a realtime sync", "a queue worker", "a cron job",
    "a web scraper", "an email sender", "a barcode scanner app", "a map view",
    "a video player", "a form builder", "an admin panel", "a leaderboard",
    "a multiplayer game lobby", "a weather app", "a fitness tracker",
    "a calendar widget", "a report generator", "an import/export tool",
    "a config management system", "a feature flag service",
]

DOMAINS = {
    "web": ["Next.js", "Vue 3", "SvelteKit", "Astro", "React", "Remix", "Nuxt", "Gatsby", "Vite", "HTMX"],
    "backend": ["FastAPI", "Django", "Flask", "Express", "NestJS", "Fastify", "Go chi", "Rust axum", "Spring Boot", "Rails"],
    "mobile": ["React Native", "Flutter", "Expo", "Ionic", "Kotlin Compose", "SwiftUI"],
    "data": ["Postgres", "MySQL", "MongoDB", "Redis", "SQLite", "ClickHouse", "Elasticsearch", "Snowflake", "DuckDB", "Cassandra"],
    "ml": ["PyTorch", "TensorFlow", "scikit-learn", "XGBoost", "LangChain", "Hugging Face", "spaCy", "LightGBM", "Keras", "ONNX"],
    "devops": ["Docker", "Kubernetes", "Terraform", "Ansible", "GitHub Actions", "Jenkins", "Argo CD", "Helm", "Prometheus", "GitLab CI"],
    "cloud": ["AWS", "Azure", "GCP", "Cloudflare", "Vercel", "Netlify", "Fly.io", "Heroku", "Supabase", "Firebase"],
    "frontend": ["Tailwind CSS", "Sass", "CSS Grid", "Framer Motion", "Chart.js", "D3.js", "Three.js", "Alpine.js", "Storybook", "Web Components"],
    "security": ["OAuth2", "JWT", "SAML", "MFA", "encryption", "TLS/SSL", "OWASP", "Keycloak", "Vault", "WAF"],
    "docs": ["Word", "Excel", "PowerPoint", "PDF", "Markdown", "Jupyter", "Notion", "LaTeX", "Sphinx", "MkDocs"],
    "testing": ["Jest", "Vitest", "Playwright", "pytest", "Selenium", "Cypress", "Karma", "JUnit", "Mocha", "TestCafe"],
    "payments": ["Stripe", "PayPal", "Square", "Razorpay", "Adyen", "Braintree", "Mollie", "Paddle", "Lemon Squeezy", "Klarna"],
    "automation": ["cron", "Airflow", "Zapier", "n8n", "Make", "Celery", "Prefect", "Luigi", "Dagster", "Windows Task Scheduler"],
    "tools": ["CLI", "VS Code extension", "shell scripting", "PowerShell", "Makefile", "git hooks", "pre-commit", "Cargo", "Poetry", "uv"],
    "design": ["Figma", "brand identity", "UI/UX", "logo design", "color palette", "typography", "icon set", "motion design", "wireframes", "design system"],
    "ops": ["structured logging", "metrics", "alerting", "tracing", "backups", "disaster recovery", "incident response", "on-call", "SLOs", "runbooks"],
    "games": ["pygame", "Unity", "Godot", "Three.js", "PixiJS", "Phaser", "Bevy", "LÖVE", "TIC-80", "Babylon.js"],
    "iot": ["ESP32", "Arduino", "Raspberry Pi", "MQTT", "Zigbee", "LoRaWAN", "Home Assistant", "Firmata", "ESP-IDF", "MicroPython"],
    "blockchain": ["Ethereum", "Solidity", "web3.js", "Bitcoin", "NFTs", "Hardhat", "Foundry", "Solana", "Polygon", "Chainlink"],
    "workflow": ["git branching", "code review", "semantic versioning", "changelogs", "monorepos", "git submodules", "release trains", "conventional commits", "merge queues", "feature flags"],
    "perf": ["Lighthouse", "Core Web Vitals", "profiling", "caching", "CDN", "lazy loading", "bundle splitting", "SQL query tuning", "worker threads", "compression"],
    "seo": ["meta tags", "structured data", "sitemaps", "analytics", "backlinks", "canonical URLs", "OG tags", "robots.txt", "hreflang", "page speed"],
    "desktop": ["Electron", "Tauri", "WinUI", "Qt", "Tkinter", "PyQt", "WPF", "Avalonia", "JavaFX", "GTK"],
    "ai": ["RAG", "embeddings", "fine-tuning", "prompt engineering", "agents", "vector search", "semantic search", "LLM evaluation", "guardrails", "cost optimization"],
}

OBJECTIVES = [
    "with a clean structure", "with tests", "with CI/CD", "with monitoring",
    "with security best practices", "with documentation", "with caching",
    "with error handling", "with a plugin system", "with configuration files",
    "with a REST interface", "with a CLI interface", "with realtime updates",
    "with pagination", "with authentication", "with rate limiting",
    "with migrations", "with a health endpoint", "with telemetry", "with retries",
]


def generate(n: int = 1000, seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    tasks: list[dict] = []
    seen: set[str] = set()
    domain_keys = list(DOMAINS.keys())

    while len(tasks) < n:
        domain = domain_keys[len(tasks) % len(domain_keys)]
        tech = rng.choice(DOMAINS[domain])
        action = rng.choice(ACTIONS)
        use_case = rng.choice(USE_CASES)
        objective = rng.choice(OBJECTIVES)
        variants = [
            f"{action} {use_case} with {tech} {objective}",
            f"{action} a {tech}-based {use_case} {objective}",
            f"{tech} {action} for {use_case} {objective}",
        ]
        task = rng.choice(variants)
        key = task.lower()
        if key in seen:
            continue
        seen.add(key)
        tasks.append({"id": f"{len(tasks)+1:04d}", "domain": domain, "task": task})
    return tasks


if __name__ == "__main__":
    tasks = generate(1000)
    (BASE / "eval1000_tasks.json").write_text(
        json.dumps(tasks, indent=1, ensure_ascii=False), encoding="utf-8"
    )
    from collections import Counter

    print("tasks:", len(tasks))
    print("domains:", len(set(t["domain"] for t in tasks)))
    print(Counter(t["domain"] for t in tasks).most_common())
    for t in tasks[:5]:
        print("  ", t["id"], t["domain"], "|", t["task"])

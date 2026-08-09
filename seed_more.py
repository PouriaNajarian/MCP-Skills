"""Seed more curated free/open-source MCP servers, agents, workflows, docs and
tools into the catalogs. MERGE-ONLY: entries whose name already exists are
skipped (dedupe by lowercased name). Run: python seed_more.py"""
import json
import sys
from pathlib import Path

BASE = Path(__file__).parent
sys.path.insert(0, str(BASE))


def merge(path: Path, key: str, entries: list[dict]) -> tuple[int, int]:
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {key: []}
    items = data.get(key, [])
    seen = {i["name"].lower() for i in items}
    added = 0
    for e in entries:
        if e["name"].lower() in seen:
            continue
        items.append(e)
        seen.add(e["name"].lower())
        added += 1
    data[key] = items
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    return added, len(items)


MCP_SERVERS = [
    {"name": "github-mcp", "category": "vcs", "description": "GitHub API: repos, issues, PRs, code search.", "source_url": "https://github.com/github/github-mcp-server", "install": "npx -y @github/mcp-server", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude", "cursor"], "keywords": ["github", "git", "issues", "pr"]},
    {"name": "gitlab-mcp", "category": "vcs", "description": "GitLab API: projects, merge requests, CI pipelines.", "source_url": "https://gitlab.com/gitlab-org/gitlab-mcp-server", "install": "uvx gitlab-mcp-server", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude"], "keywords": ["gitlab", "ci", "merge requests"]},
    {"name": "slack-mcp", "category": "communication", "description": "Slack API: messages, channels, threads.", "source_url": "https://github.com/modelcontextprotocol/servers", "install": "npx -y @modelcontextprotocol/server-slack", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude", "cursor"], "keywords": ["slack", "messaging", "chat"]},
    {"name": "notion-mcp", "category": "productivity", "description": "Notion API: pages, databases, search.", "source_url": "https://github.com/makenotion/notion-mcp-server", "install": "npx -y @notionhq/notion-mcp-server", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude", "cursor"], "keywords": ["notion", "docs", "wiki"]},
    {"name": "openai-mcp", "category": "ai", "description": "OpenAI API: chat completions, embeddings, assistants.", "source_url": "https://github.com/openai/openai-mcp", "install": "npx -y @openai/mcp", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude", "cursor"], "keywords": ["openai", "gpt", "embeddings", "assistants"]},
    {"name": "anthropic-mcp", "category": "ai", "description": "Anthropic API: Claude chat, tool use, embeddings.", "source_url": "https://github.com/anthropics/anthropic-sdk-python", "install": "pip install anthropic && npx -y @anthropic-ai/mcp-server", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude"], "keywords": ["anthropic", "claude", "llm"]},
    {"name": "mysql-mcp", "category": "database", "description": "MySQL query and schema access.", "source_url": "https://github.com/designcomputer/mysql_mcp_server", "install": "uvx mysql-mcp-server", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude", "cursor"], "keywords": ["mysql", "sql", "database"]},
    {"name": "redis-mcp", "category": "database", "description": "Redis commands: get/set, pub/sub, keys.", "source_url": "https://github.com/redis/mcp-redis", "install": "npx -y @redis/mcp-redis", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude"], "keywords": ["redis", "cache", "queue"]},
    {"name": "qdrant-mcp", "category": "database", "description": "Qdrant vector search: collections, points, search.", "source_url": "https://github.com/qdrant/mcp-server-qdrant", "install": "npx -y @qdrant/mcp-server-qdrant", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude", "cursor"], "keywords": ["vector", "embeddings", "rag"]},
    {"name": "weaviate-mcp", "category": "database", "description": "Weaviate vector database: collections, objects, hybrid search.", "source_url": "https://github.com/weaviate/mcp-server-weaviate", "install": "npx -y mcp-server-weaviate", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude"], "keywords": ["vector", "hybrid search", "rag"]},
    {"name": "apify-mcp", "category": "web", "description": "Apify actors: web scraping, data extraction, crawling.", "source_url": "https://github.com/apify/actors-mcp-server", "install": "npx -y apify-mcp-server", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude", "cursor"], "keywords": ["scraping", "crawling", "actors"]},
    {"name": "tavily-mcp", "category": "web", "description": "Tavily search API: AI-optimized web search.", "source_url": "https://github.com/tavily-ai/tavily-mcp", "install": "npx -y @tavily/mcp-server", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude"], "keywords": ["search", "web", "tavily"]},
    {"name": "exa-mcp", "category": "web", "description": "Exa semantic web search and content retrieval.", "source_url": "https://github.com/exa-labs/exa-mcp-server", "install": "npx -y exa-mcp-server", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude", "cursor"], "keywords": ["search", "semantic", "web"]},
    {"name": "youtube-mcp", "category": "media", "description": "YouTube: transcripts, video metadata, search.", "source_url": "https://github.com/mcp-youtube/server", "install": "pip install mcp-youtube", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude"], "keywords": ["youtube", "transcript", "video"]},
    {"name": "linear-mcp", "category": "productivity", "description": "Linear issues, projects, cycles.", "source_url": "https://github.com/linearapp/linear-mcp-server", "install": "npx -y @linear/mcp-server", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude"], "keywords": ["linear", "issues", "project management"]},
    {"name": "jira-mcp", "category": "productivity", "description": "Jira issues, sprints, projects.", "source_url": "https://github.com/sooperset/mcp-atlassian", "install": "uvx mcp-atlassian", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude"], "keywords": ["jira", "issues", "agile"]},
    {"name": "kubernetes-mcp", "category": "devops", "description": "Kubernetes cluster: pods, deployments, logs, port-forward.", "source_url": "https://github.com/Flux159/mcp-server-kubernetes", "install": "uvx mcp-server-kubernetes", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude"], "keywords": ["kubernetes", "k8s", "deployments", "pods"]},
    {"name": "aws-mcp", "category": "cloud", "description": "AWS services: S3, Lambda, EC2, IAM via SDK.", "source_url": "https://github.com/awslabs/mcp", "install": "npx -y @awslabs/mcp", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude", "cursor"], "keywords": ["aws", "s3", "lambda", "ec2"]},
    {"name": "azure-mcp", "category": "cloud", "description": "Azure services: storage, functions, AI via SDK.", "source_url": "https://github.com/Azure/azure-mcp", "install": "npx -y @azure/mcp", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude"], "keywords": ["azure", "microsoft", "cloud"]},
    {"name": "vercel-mcp", "category": "cloud", "description": "Vercel: projects, deployments, env vars, logs.", "source_url": "https://vercel.com/docs/integrations/mcp", "install": "npx -y vercel-mcp", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude"], "keywords": ["vercel", "deploy", "frontend"]},
    {"name": "neon-mcp", "category": "database", "description": "Neon serverless Postgres: branches, databases, connections.", "source_url": "https://github.com/neondatabase/mcp-server-neon", "install": "npx -y @neondatabase/mcp-server-neon", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude"], "keywords": ["postgres", "serverless", "neon"]},
    {"name": "kibana-mcp", "category": "observability", "description": "Elasticsearch/Kibana: queries, logs, indices.", "source_url": "https://github.com/mirkobrombin/mcp-server-kibana", "install": "uvx mcp-server-kibana", "platforms": ["windows", "linux", "mac"], "ides": ["opencode", "claude"], "keywords": ["elasticsearch", "kibana", "logs"]},
]

AGENTS = [
    {"name": "qwen-code", "category": "cli-agent", "description": "Alibaba Qwen Code CLI: terminal coding agent.", "usage_areas": ["coding"], "platforms": ["windows", "linux", "mac"], "install": "npm i -g @qwen-code/qwen-code", "source_url": "https://github.com/QwenLM/qwen-code", "tutorial": "https://qwenlm.github.io", "keywords": ["qwen", "coding agent", "cli"]},
    {"name": "gemini-cli", "category": "cli-agent", "description": "Google Gemini CLI: agentic coding in terminal.", "usage_areas": ["coding"], "platforms": ["windows", "linux", "mac"], "install": "npm i -g @google/gemini-cli", "source_url": "https://github.com/google-gemini/gemini-cli", "tutorial": "https://github.com/google-gemini/gemini-cli", "keywords": ["gemini", "google", "cli agent"]},
    {"name": "marscode", "category": "ide", "description": "ByteDance MarsCode: AI IDE with agents.", "usage_areas": ["coding"], "platforms": ["windows", "linux", "mac", "web"], "install": "Download from marscode.com", "source_url": "https://www.marscode.com", "tutorial": "https://docs.marscode.com", "keywords": ["marscode", "ide", "agent"]},
    {"name": "trae", "category": "ide", "description": "ByteDance Trae: AI-native IDE.", "usage_areas": ["coding"], "platforms": ["windows", "mac"], "install": "Download from trae.ai", "source_url": "https://www.trae.ai", "tutorial": "https://www.trae.ai/docs", "keywords": ["trae", "ide", "ai"]},
    {"name": "zed-ai", "category": "ide", "description": "Zed editor with AI agent features.", "usage_areas": ["coding"], "platforms": ["windows", "linux", "mac"], "install": "Download from zed.dev", "source_url": "https://zed.dev", "tutorial": "https://zed.dev/docs", "keywords": ["zed", "editor", "ai agent"]},
    {"name": "continue-dev", "category": "ide-extension", "description": "Continue: open-source AI code assistant extension.", "usage_areas": ["coding"], "platforms": ["windows", "linux", "mac"], "install": "VS Code / JetBrains marketplace: Continue", "source_url": "https://github.com/continuedev/continue", "tutorial": "https://docs.continue.dev", "keywords": ["continue", "assistant", "vscode"]},
    {"name": "bolt-new", "category": "platform", "description": "StackBlitz Bolt: prompt-to-app web builder.", "usage_areas": ["coding", "design"], "platforms": ["web"], "install": "bolt.new", "source_url": "https://bolt.new", "tutorial": "https://stackblitz.com", "keywords": ["bolt", "web app", "no-code"]},
    {"name": "v0", "category": "platform", "description": "Vercel v0: AI UI generation from prompts.", "usage_areas": ["design", "coding"], "platforms": ["web"], "install": "v0.dev", "source_url": "https://v0.dev", "tutorial": "https://v0.dev/docs", "keywords": ["v0", "ui", "vercel", "react"]},
    {"name": "lovable", "category": "platform", "description": "Lovable: AI app builder - prompt to fullstack app.", "usage_areas": ["coding", "design"], "platforms": ["web"], "install": "lovable.dev", "source_url": "https://lovable.dev", "tutorial": "https://lovable.dev", "keywords": ["lovable", "app builder", "fullstack"]},
    {"name": "replit-agent", "category": "platform", "description": "Replit Agent: autonomous app development in browser.", "usage_areas": ["coding"], "platforms": ["web"], "install": "replit.com", "source_url": "https://replit.com", "tutorial": "https://docs.replit.com", "keywords": ["replit", "agent", "browser"]},
    {"name": "warp-terminal", "category": "tool", "description": "Warp: AI-native terminal with command AI.", "usage_areas": ["coding", "devops"], "platforms": ["windows", "linux", "mac"], "install": "Download from warp.dev", "source_url": "https://www.warp.dev", "tutorial": "https://docs.warp.dev", "keywords": ["terminal", "warp", "ai"]},
    {"name": "openinterpreter", "category": "cli-agent", "description": "Open Interpreter: run code locally via natural language.", "usage_areas": ["coding", "automation"], "platforms": ["windows", "linux", "mac"], "install": "pip install open-interpreter", "source_url": "https://github.com/OpenInterpreter/open-interpreter", "tutorial": "https://docs.openinterpreter.com", "keywords": ["interpreter", "code execution", "automation"]},
    {"name": "aichat", "category": "cli-agent", "description": "AIChat: all-in-one CLI for 20+ LLM providers.", "usage_areas": ["coding"], "platforms": ["windows", "linux", "mac"], "install": "cargo install aichat", "source_url": "https://github.com/sigoden/aichat", "tutorial": "https://github.com/sigoden/aichat", "keywords": ["aichat", "cli", "llm"]},
    {"name": "gptme", "category": "cli-agent", "description": "GPTMe: terminal agent with tools and vision.", "usage_areas": ["coding"], "platforms": ["windows", "linux", "mac"], "install": "pip install gptme", "source_url": "https://github.com/ErikBjare/gptme", "tutorial": "https://gptme.org", "keywords": ["gptme", "terminal agent", "tools"]},
    {"name": "jan", "category": "platform", "description": "Jan: offline open-source AI assistant with local models.", "usage_areas": ["chat", "coding"], "platforms": ["windows", "linux", "mac"], "install": "Download from jan.ai", "source_url": "https://jan.ai", "tutorial": "https://jan.ai/docs", "keywords": ["jan", "local llm", "offline"]},
    {"name": "invoke-ai", "category": "visual-tool", "description": "InvokeAI: professional AI image generation studio.", "usage_areas": ["image", "design"], "platforms": ["windows", "linux", "mac"], "install": "pip install invokeai", "source_url": "https://github.com/invoke-ai/InvokeAI", "tutorial": "https://invoke-ai.github.io", "keywords": ["image generation", "stable diffusion", "studio"]},
]

WORKFLOWS = [
    {"name": "api-security-review", "category": "security", "description": "Review an API surface for security flaws end-to-end.", "steps": [{"step": "1", "skill": "eng-security-and-hardening", "instruction": "Inventory endpoints and trust boundaries."}, {"step": "2", "skill": "sec-api-review", "instruction": "Review auth, authorization and data exposure."}, {"step": "3", "skill": "sec-owasp-testing", "instruction": "Run OWASP top-10 checks."}, {"step": "4", "skill": "cf-code-review", "instruction": "Fix findings and verify."}], "keywords": ["security", "api", "review"]},
    {"name": "database-migration", "category": "data", "description": "Migrate a database between engines safely.", "steps": [{"step": "1", "skill": "sql-schema-design", "instruction": "Map the schema and types."}, {"step": "2", "skill": "eng-test-driven-development", "instruction": "Write verification queries first."}, {"step": "3", "skill": "eng-incremental-implementation", "instruction": "Migrate in batches with rollback."}], "keywords": ["migration", "database", "schema"]},
    {"name": "ml-finetune-loop", "category": "ai", "description": "Fine-tune a small model with eval-driven iteration.", "steps": [{"step": "1", "skill": "ml-fine-tuning", "instruction": "Prepare dataset and PEFT config."}, {"step": "2", "skill": "ml-model-evaluation", "instruction": "Define metrics and eval set."}, {"step": "3", "skill": "eng-test-driven-development", "instruction": "Train-eval loop until target."}], "keywords": ["ml", "fine-tune", "evaluation"]},
    {"name": "incident-response", "category": "operations", "description": "Respond to a production incident systematically.", "steps": [{"step": "1", "skill": "dev-systematic-debugging", "instruction": "Reproduce and isolate."}, {"step": "2", "skill": "diagnosing-bugs", "instruction": "Find root cause."}, {"step": "3", "skill": "eng-observability-and-instrumentation", "instruction": "Instrument and monitor the fix."}], "keywords": ["incident", "production", "oncall"]},
    {"name": "dependency-upgrade", "category": "maintenance", "description": "Upgrade dependencies safely with changelog review.", "steps": [{"step": "1", "skill": "dependency-doctor", "instruction": "Audit the manifest for footguns."}, {"step": "2", "skill": "eng-test-driven-development", "instruction": "Run the full test suite."}, {"step": "3", "skill": "eng-deprecation-and-migration", "instruction": "Apply breaking changes incrementally."}], "keywords": ["dependencies", "upgrade", "changelog"]},
    {"name": "api-integration", "category": "integration", "description": "Integrate a third-party API with retries and tests.", "steps": [{"step": "1", "skill": "api-design", "instruction": "Design the client contract."}, {"step": "2", "skill": "eng-test-driven-development", "instruction": "Mock-based unit tests first."}, {"step": "3", "skill": "eng-observability-and-instrumentation", "instruction": "Add retries, timeouts and logs."}], "keywords": ["api", "integration", "client"]},
    {"name": "frontend-build-release", "category": "frontend", "description": "Ship a frontend feature with design review.", "steps": [{"step": "1", "skill": "cf-frontend-design", "instruction": "Build with design tokens and a11y."}, {"step": "2", "skill": "web-accessibility", "instruction": "Run WCAG checks."}, {"step": "3", "skill": "web-performance-optimization", "instruction": "Verify Core Web Vitals."}, {"step": "4", "skill": "eng-shipping-and-launch", "instruction": "Release with monitoring."}], "keywords": ["frontend", "release", "design"]},
    {"name": "data-pipeline", "category": "data", "description": "Build a robust ETL data pipeline.", "steps": [{"step": "1", "skill": "ml-data-pipeline", "instruction": "Ingest and validate raw data."}, {"step": "2", "skill": "ml-feature-engineering", "instruction": "Transform and enrich."}, {"step": "3", "skill": "cron-scheduler", "instruction": "Schedule with idempotency."}], "keywords": ["etl", "pipeline", "data"]},
]

DOCS = [
    {"name": "nextjs-docs", "description": "Next.js documentation - App Router, Server Components, data fetching.", "category": "web", "url": "https://nextjs.org/docs", "keywords": ["next.js", "react", "app router"]},
    {"name": "react-docs", "description": "React documentation - components, hooks, rendering.", "category": "web", "url": "https://react.dev", "keywords": ["react", "hooks", "components"]},
    {"name": "nodejs-docs", "description": "Node.js documentation - APIs, modules, streams.", "category": "programming", "url": "https://nodejs.org/docs/latest/api", "keywords": ["node", "javascript", "apis"]},
    {"name": "typescript-docs", "description": "TypeScript documentation - handbook, references.", "category": "programming", "url": "https://www.typescriptlang.org/docs", "keywords": ["typescript", "types", "handbook"]},
    {"name": "tailwindcss-docs", "description": "Tailwind CSS documentation - utilities, config, themes.", "category": "web", "url": "https://tailwindcss.com/docs", "keywords": ["tailwind", "css", "styling"]},
    {"name": "stripe-docs", "description": "Stripe documentation - payments, checkout, webhooks, connect.", "category": "payments", "url": "https://docs.stripe.com", "keywords": ["stripe", "payments", "checkout", "webhooks"]},
    {"name": "docker-docs", "description": "Docker documentation - Dockerfile, compose, registry.", "category": "devops", "url": "https://docs.docker.com", "keywords": ["docker", "containers", "compose"]},
    {"name": "kubernetes-docs", "description": "Kubernetes documentation - concepts, deployment, networking.", "category": "devops", "url": "https://kubernetes.io/docs", "keywords": ["kubernetes", "k8s", "containers"]},
    {"name": "postgresql-docs", "description": "PostgreSQL documentation - SQL, indexes, tuning.", "category": "databases", "url": "https://www.postgresql.org/docs", "keywords": ["postgres", "sql", "database"]},
    {"name": "openai-api-docs", "description": "OpenAI API documentation - models, chat, embeddings, agents.", "category": "ai", "url": "https://platform.openai.com/docs", "keywords": ["openai", "gpt", "api"]},
    {"name": "anthropic-api-docs", "description": "Anthropic Claude API documentation - models, tool use, prompt caching.", "category": "ai", "url": "https://docs.anthropic.com", "keywords": ["anthropic", "claude", "api"]},
    {"name": "mcp-registry", "description": "Official Model Context Protocol registry of servers and integrations.", "category": "mcp", "url": "https://registry.modelcontextprotocol.io", "keywords": ["mcp", "registry", "servers"]},
    {"name": "huggingface-docs", "description": "Hugging Face documentation - transformers, datasets, hub.", "category": "ai", "url": "https://huggingface.co/docs", "keywords": ["huggingface", "transformers", "models"]},
    {"name": "pytorch-docs", "description": "PyTorch documentation - tensors, nn, training.", "category": "ai", "url": "https://pytorch.org/docs", "keywords": ["pytorch", "deep learning", "training"]},
    {"name": "git-docs", "description": "Git documentation - reference and guides.", "category": "devops", "url": "https://git-scm.com/doc", "keywords": ["git", "version control"]},
]

TOOLS = [
    {"name": "pytest", "description": "Mature full-featured Python testing framework.", "category": "testing", "license": "MIT", "url": "https://pytest.org", "skill": "eng-test-driven-development", "keywords": ["python", "unit tests"]},
    {"name": "Jest", "description": "Delightful JavaScript testing framework with zero config.", "category": "testing", "license": "MIT", "url": "https://jestjs.io", "skill": "web-testing-strategy", "keywords": ["javascript", "unit tests"]},
    {"name": "Cypress", "description": "Fast, easy and reliable browser-based E2E testing.", "category": "testing", "license": "MIT", "url": "https://www.cypress.io", "skill": "e2e-testing", "keywords": ["e2e", "browser", "cypress"]},
    {"name": "Selenium", "description": "Automates browsers for web testing across many languages.", "category": "testing", "license": "Apache-2.0", "url": "https://www.selenium.dev", "skill": "e2e-testing", "keywords": ["browser", "automation"]},
    {"name": "Postman", "description": "API platform for building, testing and documenting APIs.", "category": "testing", "license": "Free (commercial)", "url": "https://www.postman.com", "skill": "api-design", "keywords": ["api", "testing", "collections"]},
    {"name": "Ansible", "description": "IT automation: configuration management and provisioning.", "category": "devops", "license": "GPL-3.0", "url": "https://www.ansible.com", "skill": "terraform-iac", "keywords": ["provisioning", "config management"]},
    {"name": "Helm", "description": "Kubernetes package manager for deploying charts.", "category": "devops", "license": "Apache-2.0", "url": "https://helm.sh", "skill": "google-gke-basics", "keywords": ["kubernetes", "charts", "deploy"]},
    {"name": "K9s", "description": "Terminal UI for managing Kubernetes clusters.", "category": "devops", "license": "Apache-2.0", "url": "https://k9scli.io", "skill": "ms-azure-kubernetes", "keywords": ["kubernetes", "tui"]},
    {"name": "ArgoCD", "description": "Declarative GitOps continuous delivery for Kubernetes.", "category": "devops", "license": "Apache-2.0", "url": "https://argoproj.github.io/cd", "skill": "google-gke-app-onboarding", "keywords": ["gitops", "cd", "kubernetes"]},
    {"name": "Loki", "description": "Horizontally-scalable log aggregation from Grafana Labs.", "category": "observability", "license": "AGPL-3.0", "url": "https://grafana.com/oss/loki", "skill": "eng-observability-and-instrumentation", "keywords": ["logs", "aggregation"]},
    {"name": "Jaeger", "description": "Open-source end-to-end distributed tracing.", "category": "observability", "license": "Apache-2.0", "url": "https://www.jaegertracing.io", "skill": "eng-observability-and-instrumentation", "keywords": ["tracing", "distributed"]},
    {"name": "DuckDB", "description": "In-process analytical SQL database for data analysis.", "category": "data", "license": "MIT", "url": "https://duckdb.org", "skill": "sql-schema-design", "keywords": ["analytics", "sql", "embedded"]},
    {"name": "ClickHouse", "description": "Fast open-source column-oriented database for analytics.", "category": "data", "license": "Apache-2.0", "url": "https://clickhouse.com", "skill": "google-bigquery-basics", "keywords": ["analytics", "columnar", "sql"]},
    {"name": "Kafka", "description": "Distributed event streaming platform.", "category": "data", "license": "Apache-2.0", "url": "https://kafka.apache.org", "skill": "ms-azure-eventhub-py", "keywords": ["streaming", "events", "queue"]},
    {"name": "RabbitMQ", "description": "Open-source message broker supporting multiple protocols.", "category": "data", "license": "MPL-2.0", "url": "https://www.rabbitmq.com", "skill": "redis-caching", "keywords": ["message broker", "queue"]},
    {"name": "MLflow", "description": "Open platform for the machine learning lifecycle.", "category": "ai", "license": "Apache-2.0", "url": "https://mlflow.org", "skill": "ml-model-monitoring", "keywords": ["ml", "experiments", "registry"]},
    {"name": "DVC", "description": "Data version control for ML projects.", "category": "ai", "license": "Apache-2.0", "url": "https://dvc.org", "skill": "ml-data-pipeline", "keywords": ["data versioning", "ml"]},
    {"name": "PyTorch", "description": "Open-source ML framework with GPU acceleration.", "category": "ai", "license": "BSD-3-Clause", "url": "https://pytorch.org", "skill": "ml-model-development", "keywords": ["deep learning", "tensors"]},
    {"name": "NumPy", "description": "Fundamental package for scientific computing in Python.", "category": "data", "license": "BSD-3-Clause", "url": "https://numpy.org", "skill": "ml-model-development", "keywords": ["arrays", "numerical"]},
    {"name": "Pandas", "description": "Data analysis and manipulation toolkit for Python.", "category": "data", "license": "BSD-3-Clause", "url": "https://pandas.pydata.org", "skill": "ml-data-pipeline", "keywords": ["dataframes", "analysis"]},
    {"name": "scikit-learn", "description": "Simple ML library for classic machine learning.", "category": "ai", "license": "BSD-3-Clause", "url": "https://scikit-learn.org", "skill": "ml-model-development", "keywords": ["ml", "classification", "regression"]},
    {"name": "LangChain", "description": "Framework for developing LLM applications.", "category": "ai", "license": "MIT", "url": "https://www.langchain.com", "skill": "ml-fine-tuning", "keywords": ["llm", "rag", "agents"]},
    {"name": "Neovim", "description": "Hyperextensible Vim-based text editor.", "category": "frontend", "license": "Apache-2.0", "url": "https://neovim.io", "skill": "coding-standards", "keywords": ["editor", "vim"]},
    {"name": "ripgrep", "description": "Line-oriented search tool that recursively searches directories.", "category": "frontend", "license": "MIT", "url": "https://github.com/BurntSushi/ripgrep", "skill": "diagnosing-bugs", "keywords": ["search", "regex", "grep"]},
    {"name": "jq", "description": "Lightweight command-line JSON processor.", "category": "devops", "license": "MIT", "url": "https://jqlang.github.io/jq", "skill": "backend-patterns", "keywords": ["json", "cli"]},
    {"name": "httpie", "description": "User-friendly command-line HTTP client.", "category": "testing", "license": "BSD-3-Clause", "url": "https://httpie.io", "skill": "api-design", "keywords": ["http", "cli", "rest"]},
    {"name": "ImageMagick", "description": "Create, edit, compose and convert digital images.", "category": "media", "license": "Apache-2.0", "url": "https://imagemagick.org", "skill": "ffmpeg", "keywords": ["images", "convert"]},
    {"name": "GIMP", "description": "GNU Image Manipulation Program - free raster editor.", "category": "design", "license": "GPL-3.0", "url": "https://www.gimp.org", "skill": "claude-canvas-design", "keywords": ["image editor", "raster"]},
    {"name": "Blender", "description": "Free and open-source 3D creation suite.", "category": "design", "license": "GPL-2.0", "url": "https://www.blender.org", "skill": "ai-video-gen", "keywords": ["3d", "modeling", "animation"]},
    {"name": "Audacity", "description": "Free, open-source cross-platform audio editor.", "category": "media", "license": "GPL-3.0", "url": "https://www.audacityteam.org", "skill": "elevenlabs", "keywords": ["audio", "editor"]},
    {"name": "OBS Studio", "description": "Free and open-source software for recording and streaming.", "category": "media", "license": "GPL-2.0", "url": "https://obsproject.com", "skill": "ffmpeg", "keywords": ["streaming", "recording"]},
    {"name": "HandBrake", "description": "Open-source video transcoder.", "category": "media", "license": "GPL-2.0", "url": "https://handbrake.fr", "skill": "ffmpeg", "keywords": ["video", "transcode"]},
]


if __name__ == "__main__":
    total_added = 0
    for path, key, entries, label in (
        (BASE / "mcpservers.json", "servers", MCP_SERVERS, "MCP servers"),
        (BASE / "agents.json", "agents", AGENTS, "agents"),
        (BASE / "workflows.json", "workflows", WORKFLOWS, "workflows"),
        (BASE / "docs.json", "docs", DOCS, "docs"),
        (BASE / "tools.json", "tools", TOOLS, "tools"),
    ):
        added, total = merge(path, key, entries)
        total_added += added
        print(f"{label:12s}: +{added} added (total {total})")
    print(f"TOTAL ADDED: {total_added}")

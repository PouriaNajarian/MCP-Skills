"""Populate the workflow catalog with DeepSeek-knowledge workflows covering
the feature/skill/MCP/agent/tool catalogs (current + future domains).

Every step references REAL skill names verified against the skills catalog.
Merge-only (dedupe by workflow name). Run: python populate_workflows.py
"""
import json
import sys
from pathlib import Path

BASE = Path(__file__).parent
sys.path.insert(0, str(BASE))
import mcp_skills_server as srv  # noqa: E402

WORKFLOWS = [
    # ---- ecommerce / marketplace (features: basket, checkout, catalog, wishlist) ----
    {"name": "ecommerce-build", "category": "ecommerce",
     "description": "Build an ecommerce platform: catalog, basket, checkout, payments and orders.",
     "steps": [
         {"step": "1", "skill": "eng-spec-driven-development", "instruction": "Spec the MVP: catalog, basket, checkout, orders."},
         {"step": "2", "skill": "sql-schema-design", "instruction": "Design product/order/cart schema with indexes."},
         {"step": "3", "skill": "eng-api-and-interface-design", "instruction": "Design cart/checkout REST API contract."},
         {"step": "4", "skill": "stripe-stripe-best-practices", "instruction": "Integrate Stripe Checkout + webhooks."},
         {"step": "5", "skill": "eng-test-driven-development", "instruction": "TDD the cart and checkout logic."},
         {"step": "6", "skill": "e2e-testing", "instruction": "E2E the purchase flow with test cards."}],
     "keywords": ["ecommerce", "basket", "checkout", "catalog", "orders"]},
    {"name": "marketplace-build", "category": "ecommerce",
     "description": "Build a multi-vendor marketplace with seller onboarding, commissions and payouts.",
     "steps": [
         {"step": "1", "skill": "eng-spec-driven-development", "instruction": "Spec seller/vendor model and commission rules."},
         {"step": "2", "skill": "sql-schema-design", "instruction": "Schema: sellers, listings, orders, payouts."},
         {"step": "3", "skill": "stripe-stripe-best-practices", "instruction": "Connect-style split payments and payouts."},
         {"step": "4", "skill": "eng-security-and-hardening", "instruction": "Secure seller onboarding and KYC data."},
         {"step": "5", "skill": "eng-test-driven-development", "instruction": "TDD commission math and payout flows."}],
     "keywords": ["marketplace", "sellers", "commissions", "payouts"]},
    {"name": "subscription-saas-build", "category": "saas",
     "description": "Build a subscription SaaS with plans, billing, auth and usage metering.",
     "steps": [
         {"step": "1", "skill": "eng-spec-driven-development", "instruction": "Spec plans, entitlements and metering."},
         {"step": "2", "skill": "eng-api-and-interface-design", "instruction": "Design auth + billing API surface."},
         {"step": "3", "skill": "stripe-stripe-best-practices", "instruction": "Subscriptions, invoices, webhook handling."},
         {"step": "4", "skill": "eng-security-and-hardening", "instruction": "RBAC, tenant isolation, secret handling."},
         {"step": "5", "skill": "eng-observability-and-instrumentation", "instruction": "Usage metering + billing alerts."},
         {"step": "6", "skill": "eng-shipping-and-launch", "instruction": "Launch checklist and rollback plan."}],
     "keywords": ["saas", "subscriptions", "billing", "metering"]},

    # ---- crypto / exchange (features: order book, spot/futures, wallets, staking) ----
    {"name": "crypto-exchange-build", "category": "crypto",
     "description": "Build a crypto exchange: order book, wallets, KYC and market data.",
     "steps": [
         {"step": "1", "skill": "eng-spec-driven-development", "instruction": "Spec trading, wallet and KYC scope."},
         {"step": "2", "skill": "sql-schema-design", "instruction": "Schema: accounts, orders, balances, ledger."},
         {"step": "3", "skill": "eng-api-and-interface-design", "instruction": "Order placement and market data APIs."},
         {"step": "4", "skill": "eng-security-and-hardening", "instruction": "Hot/cold wallet custody, withdrawal whitelisting."},
         {"step": "5", "skill": "eng-test-driven-development", "instruction": "TDD order matching and balance logic."},
         {"step": "6", "skill": "eng-observability-and-instrumentation", "instruction": "Trade auditing and anomaly alerts."}],
     "keywords": ["crypto", "exchange", "order book", "wallets", "kyc"]},
    {"name": "defi-integration-build", "category": "crypto",
     "description": "Integrate DeFi: swaps, liquidity pools and smart-contract interactions.",
     "steps": [
         {"step": "1", "skill": "eng-spec-driven-development", "instruction": "Spec swaps, pools, routing scope."},
         {"step": "2", "skill": "eng-api-and-interface-design", "instruction": "Design quote/swap API with slippage params."},
         {"step": "3", "skill": "eng-security-and-hardening", "instruction": "Contract address allowlists and approval limits."},
         {"step": "4", "skill": "eng-test-driven-development", "instruction": "TDD quote math and tx simulation."},
         {"step": "5", "skill": "eng-observability-and-instrumentation", "instruction": "Monitor tx failures and gas."}],
     "keywords": ["defi", "swaps", "liquidity", "smart contracts"]},

    # ---- banking / finance ----
    {"name": "banking-app-build", "category": "banking",
     "description": "Build a banking app: accounts, cards, transfers, KYC/AML and fraud.",
     "steps": [
         {"step": "1", "skill": "eng-spec-driven-development", "instruction": "Spec accounts, cards, transfers, KYC."},
         {"step": "2", "skill": "sql-schema-design", "instruction": "Schema: accounts, ledger, cards, beneficiaries."},
         {"step": "3", "skill": "eng-security-and-hardening", "instruction": "KYC/AML, PSD2 SCA, session security."},
         {"step": "4", "skill": "eng-api-and-interface-design", "instruction": "Payment initiation and status APIs."},
         {"step": "5", "skill": "eng-test-driven-development", "instruction": "TDD transfer and ledger double-entry logic."},
         {"step": "6", "skill": "eng-observability-and-instrumentation", "instruction": "Fraud rules and reconciliation alerts."}],
     "keywords": ["banking", "accounts", "cards", "transfers", "kyc", "fraud"]},
    {"name": "fintech-payments-build", "category": "finance",
     "description": "Build a payments platform: merchant onboarding, payouts, split payments.",
     "steps": [
         {"step": "1", "skill": "eng-spec-driven-development", "instruction": "Spec merchants, fees, payouts."},
         {"step": "2", "skill": "stripe-stripe-best-practices", "instruction": "Connect onboarding + split payments."},
         {"step": "3", "skill": "sql-schema-design", "instruction": "Schema: merchants, balances, payout batches."},
         {"step": "4", "skill": "eng-api-and-interface-design", "instruction": "Payment/refund/payout APIs."},
         {"step": "5", "skill": "eng-test-driven-development", "instruction": "TDD fee and reconciliation logic."}],
     "keywords": ["fintech", "payments", "payouts", "merchants"]},

    # ---- IT service management (COBIT/ITIL features) ----
    {"name": "itsm-platform-build", "category": "it-service-management",
     "description": "Build an ITSM platform: incident/problem/change, service desk, SLA.",
     "steps": [
         {"step": "1", "skill": "eng-spec-driven-development", "instruction": "Spec incident, problem, change, request flows."},
         {"step": "2", "skill": "sql-schema-design", "instruction": "Schema: tickets, CMDB, SLAs, escalations."},
         {"step": "3", "skill": "eng-api-and-interface-design", "instruction": "Ticket lifecycle + webhook APIs."},
         {"step": "4", "skill": "eng-test-driven-development", "instruction": "TDD SLA timers and escalation logic."},
         {"step": "5", "skill": "eng-observability-and-instrumentation", "instruction": "SLA breach + MTTR dashboards."}],
     "keywords": ["itsm", "itil", "incidents", "service desk", "sla"]},
    {"name": "it-governance-program", "category": "it-governance",
     "description": "Establish COBIT/ITIL-aligned IT governance: risk, compliance, portfolio.",
     "steps": [
         {"step": "1", "skill": "eng-spec-driven-development", "instruction": "Define governance scope (EDM/APO/BAI/DSS/MEA)."},
         {"step": "2", "skill": "eng-security-and-hardening", "instruction": "Map controls to ISO 27001 + COBIT."},
         {"step": "3", "skill": "eng-documentation-and-adrs", "instruction": "Document policies, RACI, metrics."},
         {"step": "4", "skill": "eng-observability-and-instrumentation", "instruction": "KPI/control evidence dashboards."},
         {"step": "5", "skill": "eng-code-review-and-quality", "instruction": "Audit readiness review."}],
     "keywords": ["cobit", "itil", "governance", "compliance", "risk"]},

    # ---- CRM ----
    {"name": "crm-platform-build", "category": "crm",
     "description": "Build a CRM: contacts, leads, pipeline, campaigns, support.",
     "steps": [
         {"step": "1", "skill": "eng-spec-driven-development", "instruction": "Spec contacts, leads, pipeline, campaigns."},
         {"step": "2", "skill": "sql-schema-design", "instruction": "Schema: contacts, leads, opportunities, activities."},
         {"step": "3", "skill": "eng-api-and-interface-design", "instruction": "CRM API + webhook sync."},
         {"step": "4", "skill": "eng-test-driven-development", "instruction": "TDD lead scoring and pipeline math."},
         {"step": "5", "skill": "eng-performance-optimization", "instruction": "Indexes + query optimization for lists."}],
     "keywords": ["crm", "leads", "pipeline", "campaigns"]},

    # ---- ERP / ops ----
    {"name": "erp-implementation", "category": "erp",
     "description": "Implement ERP modules: inventory, procurement, manufacturing, finance.",
     "steps": [
         {"step": "1", "skill": "eng-spec-driven-development", "instruction": "Scope modules: inventory, PO, MRP, GL."},
         {"step": "2", "skill": "sql-schema-design", "instruction": "Schema: items, warehouses, POs, BOM, GL."},
         {"step": "3", "skill": "eng-api-and-interface-design", "instruction": "Module APIs + integration contracts."},
         {"step": "4", "skill": "eng-test-driven-development", "instruction": "TDD reorder logic and 3-way match."},
         {"step": "5", "skill": "eng-incremental-implementation", "instruction": "Roll out module by module."}],
     "keywords": ["erp", "inventory", "procurement", "manufacturing"]},

    # ---- platform / integration workflows ----
    {"name": "api-gateway-build", "category": "backend",
     "description": "Build an API gateway: routing, auth, rate limiting, observability.",
     "steps": [
         {"step": "1", "skill": "eng-api-and-interface-design", "instruction": "Design routes, versioning, error model."},
         {"step": "2", "skill": "api-design", "instruction": "Rate limiting and quota policies."},
         {"step": "3", "skill": "eng-security-and-hardening", "instruction": "JWT/API-key auth, TLS, CORS."},
         {"step": "4", "skill": "eng-observability-and-instrumentation", "instruction": "Request logging, tracing, metrics."},
         {"step": "5", "skill": "eng-test-driven-development", "instruction": "Contract tests per route."}],
     "keywords": ["api gateway", "rate limiting", "auth", "routing"]},
    {"name": "webhook-infrastructure", "category": "backend",
     "description": "Build reliable outbound webhooks: delivery, retries, signatures, replay.",
     "steps": [
         {"step": "1", "skill": "eng-api-and-interface-design", "instruction": "Webhook event schema + versioning."},
         {"step": "2", "skill": "backend-patterns", "instruction": "Outbox pattern + delivery queue."},
         {"step": "3", "skill": "eng-security-and-hardening", "instruction": "HMAC signatures + replay protection."},
         {"step": "4", "skill": "eng-observability-and-instrumentation", "instruction": "Delivery metrics + dead-letter alerts."},
         {"step": "5", "skill": "eng-test-driven-development", "instruction": "TDD retry/backoff and idempotency."}],
     "keywords": ["webhooks", "retries", "signatures", "outbox"]},
    {"name": "frontend-design-system", "category": "frontend",
     "description": "Build a design system: tokens, components, docs, a11y.",
     "steps": [
         {"step": "1", "skill": "cf-frontend-design", "instruction": "Design tokens: color, type, spacing, radii."},
         {"step": "2", "skill": "web-ui-component-development", "instruction": "Build core components with states."},
         {"step": "3", "skill": "web-accessibility", "instruction": "WCAG AA audit: contrast, focus, labels."},
         {"step": "4", "skill": "web-performance-optimization", "instruction": "Bundle budgets and CSS size."},
         {"step": "5", "skill": "eng-documentation-and-adrs", "instruction": "Component docs + usage guidance."}],
     "keywords": ["design system", "tokens", "components", "a11y"]},
    {"name": "nextjs-app-build", "category": "frontend",
     "description": "Build a Next.js app: routing, data fetching, SSR, deployment.",
     "steps": [
         {"step": "1", "skill": "web-nextjs-development", "instruction": "App Router structure and layouts."},
         {"step": "2", "skill": "eng-api-and-interface-design", "instruction": "Server actions / API routes contract."},
         {"step": "3", "skill": "cf-frontend-design", "instruction": "UI with design tokens + responsive."},
         {"step": "4", "skill": "web-performance-optimization", "instruction": "LCP/INP optimization and caching."},
         {"step": "5", "skill": "web-ci-cd", "instruction": "CI/CD pipeline to preview/prod."}],
     "keywords": ["next.js", "react", "ssr", "frontend"]},

    # ---- data / ML ----
    {"name": "rag-pipeline-build", "category": "ai",
     "description": "Build a RAG pipeline: ingestion, embeddings, retrieval, evaluation.",
     "steps": [
         {"step": "1", "skill": "ml-data-pipeline", "instruction": "Ingest + chunk + clean documents."},
         {"step": "2", "skill": "ml-feature-engineering", "instruction": "Embedding strategy + metadata enrichment."},
         {"step": "3", "skill": "eng-api-and-interface-design", "instruction": "Retrieval API with reranking."},
         {"step": "4", "skill": "ml-model-evaluation", "instruction": "Recall/hallucination eval set."},
         {"step": "5", "skill": "eng-observability-and-instrumentation", "instruction": "Query/quality monitoring."}],
     "keywords": ["rag", "embeddings", "retrieval", "evaluation"]},
    {"name": "ml-finetune-deploy", "category": "ai",
     "description": "Fine-tune and deploy a small model: data, PEFT, eval, serving.",
     "steps": [
         {"step": "1", "skill": "ml-data-pipeline", "instruction": "Prepare + split + validate dataset."},
         {"step": "2", "skill": "ml-fine-tuning", "instruction": "PEFT/LoRA training run."},
         {"step": "3", "skill": "ml-model-evaluation", "instruction": "Eval vs baseline on held-out set."},
         {"step": "4", "skill": "eng-api-and-interface-design", "instruction": "Model serving API + batching."},
         {"step": "5", "skill": "eng-shipping-and-launch", "instruction": "Canary rollout + rollback."}],
     "keywords": ["fine-tune", "peft", "lora", "deploy", "eval"]},
    {"name": "data-warehouse-build", "category": "data",
     "description": "Build a data warehouse: ELT, modeling, reporting, quality.",
     "steps": [
         {"step": "1", "skill": "ml-data-pipeline", "instruction": "ELT ingestion + schema evolution."},
         {"step": "2", "skill": "sql-schema-design", "instruction": "Star schema + dbt-style models."},
         {"step": "3", "skill": "eng-performance-optimization", "instruction": "Query optimization + partitioning."},
         {"step": "4", "skill": "eng-observability-and-instrumentation", "instruction": "Data quality + freshness checks."},
         {"step": "5", "skill": "cron-scheduler", "instruction": "Scheduled refreshes + alerting."}],
     "keywords": ["warehouse", "elt", "modeling", "reporting"]},

    # ---- devops / infra ----
    {"name": "k8s-deploy-pipeline", "category": "devops",
     "description": "Deploy a service to Kubernetes: containerize, manifests, GitOps, monitoring.",
     "steps": [
         {"step": "1", "skill": "docker-containerization", "instruction": "Multi-stage Dockerfile + .dockerignore."},
         {"step": "2", "skill": "google-gke-basics", "instruction": "Cluster + workload manifests (deploy, svc, hpa)."},
         {"step": "3", "skill": "web-ci-cd", "instruction": "CI build + image push + CD deploy."},
         {"step": "4", "skill": "eng-observability-and-instrumentation", "instruction": "Prometheus metrics + dashboards."},
         {"step": "5", "skill": "eng-shipping-and-launch", "instruction": "Health probes, rollback, canary."}],
     "keywords": ["kubernetes", "docker", "gitops", "ci/cd"]},
    {"name": "terraform-cloud-setup", "category": "devops",
     "description": "Provision cloud infrastructure with Terraform: state, modules, drift.",
     "steps": [
         {"step": "1", "skill": "terraform-iac", "instruction": "State backend + locking."},
         {"step": "2", "skill": "eng-api-and-interface-design", "instruction": "Module design + input contracts."},
         {"step": "3", "skill": "eng-security-and-hardening", "instruction": "IAM least privilege + secret handling."},
         {"step": "4", "skill": "web-ci-cd", "instruction": "Plan/apply pipeline with manual gate."},
         {"step": "5", "skill": "eng-code-review-and-quality", "instruction": "fmt/validate/tflint in CI."}],
     "keywords": ["terraform", "iac", "state", "modules"]},

    # ---- security ----
    {"name": "api-security-hardening", "category": "security",
     "description": "Harden an API: auth, input validation, rate limits, audit.",
     "steps": [
         {"step": "1", "skill": "sec-api-review", "instruction": "Review auth, authz, data exposure."},
         {"step": "2", "skill": "eng-security-and-hardening", "instruction": "Fix authn/authz + input validation."},
         {"step": "3", "skill": "api-design", "instruction": "Rate limiting + abuse protection."},
         {"step": "4", "skill": "sec-owasp-testing", "instruction": "OWASP top-10 regression checks."},
         {"step": "5", "skill": "eng-observability-and-instrumentation", "instruction": "Audit log + anomaly alerts."}],
     "keywords": ["security", "api", "hardening", "owasp"]},
    {"name": "pentest-engagement", "category": "security",
     "description": "Run a penetration test engagement: recon, testing, reporting.",
     "steps": [
         {"step": "1", "skill": "web-web-research", "instruction": "Recon: endpoints, tech, exposed assets."},
         {"step": "2", "skill": "sec-owasp-testing", "instruction": "OWASP top-10 manual + tooled testing."},
         {"step": "3", "skill": "sec-api-review", "instruction": "API auth/authz abuse cases."},
         {"step": "4", "skill": "e2e-testing", "instruction": "Exploit validation with Playwright."},
         {"step": "5", "skill": "eng-documentation-and-adrs", "instruction": "Findings report + remediation plan."}],
     "keywords": ["pentest", "security", "owasp", "reporting"]},

    # ---- testing / quality ----
    {"name": "test-strategy-rollout", "category": "testing",
     "description": "Establish a test strategy: unit, integration, E2E, coverage gates.",
     "steps": [
         {"step": "1", "skill": "web-testing-strategy", "instruction": "Define pyramid + risk matrix."},
         {"step": "2", "skill": "eng-test-driven-development", "instruction": "Unit/integration suites per module."},
         {"step": "3", "skill": "e2e-testing", "instruction": "Critical user journeys with Playwright."},
         {"step": "4", "skill": "web-ci-cd", "instruction": "Coverage + flake gates in CI."},
         {"step": "5", "skill": "eng-code-review-and-quality", "instruction": "Mutation spot-checks on hot paths."}],
     "keywords": ["testing", "strategy", "coverage", "e2e"]},

    # ---- operations / debugging ----
    {"name": "production-incident-response", "category": "operations",
     "description": "Respond to a production incident: triage, RCA, fix, postmortem.",
     "steps": [
         {"step": "1", "skill": "dev-systematic-debugging", "instruction": "Reproduce, isolate, hypotheses."},
         {"step": "2", "skill": "diagnosing-bugs", "instruction": "Root cause with evidence."},
         {"step": "3", "skill": "eng-observability-and-instrumentation", "instruction": "Add metrics/logs for the fix."},
         {"step": "4", "skill": "eng-test-driven-development", "instruction": "Regression test for the bug."},
         {"step": "5", "skill": "eng-documentation-and-adrs", "instruction": "Postmortem + action items."}],
     "keywords": ["incident", "rca", "postmortem", "production"]},
    {"name": "performance-tuning", "category": "performance",
     "description": "Tune performance: profile, optimize hot paths, cache, verify.",
     "steps": [
         {"step": "1", "skill": "eng-performance-optimization", "instruction": "Profile + identify bottlenecks."},
         {"step": "2", "skill": "redis-caching", "instruction": "Cache strategy + invalidation."},
         {"step": "3", "skill": "sql-schema-design", "instruction": "Query/index optimization."},
         {"step": "4", "skill": "web-performance-optimization", "instruction": "Frontend budgets + Core Web Vitals."},
         {"step": "5", "skill": "eng-test-driven-development", "instruction": "Regression benchmarks."}],
     "keywords": ["performance", "caching", "optimization", "profiling"]},

    # ---- automation / scraping ----
    {"name": "browser-automation-suite", "category": "automation",
     "description": "Build browser automation: scraping, form bots, E2E, scheduling.",
     "steps": [
         {"step": "1", "skill": "web-scraping", "instruction": "Selectors + anti-bot handling."},
         {"step": "2", "skill": "e2e-testing", "instruction": "Playwright flows for forms/journeys."},
         {"step": "3", "skill": "eng-api-and-interface-design", "instruction": "Automation API + job model."},
         {"step": "4", "skill": "cron-scheduler", "instruction": "Scheduled runs + retries."},
         {"step": "5", "skill": "eng-observability-and-instrumentation", "instruction": "Run logs + failure alerts."}],
     "keywords": ["automation", "scraping", "playwright", "scheduler"]},
]


def main():
    existing = srv._load_kind("workflows")
    seen = {w["name"].lower() for w in existing}
    catalog = {s["name"].lower() for s in srv._load_catalog()}
    added = 0
    for wf in WORKFLOWS:
        if wf["name"].lower() in seen:
            continue
        missing = [st.get("skill") for st in wf["steps"] if st.get("skill") and st["skill"].lower() not in catalog]
        if missing:
            print(f"SKIP {wf['name']} (missing skills: {missing})")
            continue
        existing.append(wf)
        seen.add(wf["name"].lower())
        added += 1
    srv._save_kind("workflows", existing)
    srv._sync_kind("workflows")
    print(f"workflows: +{added} added (total {len(existing)})")


if __name__ == "__main__":
    main()

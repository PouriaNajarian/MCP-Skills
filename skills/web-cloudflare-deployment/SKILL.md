---
name: web-cloudflare-deployment
description: Cloudflare Pages and Workers deployment with Wrangler. Covers project configuration, environment management, bindings setup, custom domains, observability, and CI/CD integration.
---

# Skill: Cloudflare Deployment

## Used By
- [[framework-manager]]
- [[devops-lead]]
- [[cloud-engineer]]
- [[backend-dev]]
- [[deploy-bot]]

## Description
Cloudflare Pages and Workers deployment with Wrangler. Covers project configuration, environment management, bindings setup, custom domains, observability, and CI/CD integration.

## Key Areas
- Wrangler configuration (`wrangler.toml` / `wrangler.jsonc`)
- Cloudflare Pages deployment (Next.js static/SSR, build commands)
- Cloudflare Workers deployment (Hono, custom Workers)
- Bindings: KV, D1, R2, Durable Objects, Queues, AI, Analytics Engine
- Environment management (development, preview, production)
- Secrets and environment variables
- Custom domains and routing rules
- Observability: logs, analytics, tail workers
- CI/CD with GitHub Actions and Wrangler
- Rollback strategies

## MCP Tools
- [[mcp-cloudflare]] — Deploy, configure & interrogate Cloudflare resources
- [[mcp-context7]] — Up-to-date Wrangler and Cloudflare docs
- [[mcp-github]] — CI/CD workflow management
- [[mcp-filesystem]] — Read and write configuration files

## Methodology
1. Fetch current Wrangler docs via `context7`
2. Configure `wrangler.toml` with correct bindings and environments
3. Set up secrets via `wrangler secret put` — never commit to version control
4. Deploy to preview environment first (`--env preview`)
5. Verify deployment health and Worker URL
6. Run observability checks for errors and logs
7. Deploy to production after validation
8. Document rollback procedure in deployment report

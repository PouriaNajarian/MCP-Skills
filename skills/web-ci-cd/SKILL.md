---
name: web-ci-cd
description: Continuous integration and continuous deployment for Next.js + Hono + Cloudflare projects. Covers GitHub Actions pipelines, automated testing, deployment automation, environment management, and rol...
---

# Skill: CI/CD

## Used By
- [[devops-lead]]
- [[cloud-engineer]]
- [[deploy-bot]]
- [[dependency-checker]]

## Description
Continuous integration and continuous deployment for Next.js + Hono + Cloudflare projects. Covers GitHub Actions pipelines, automated testing, deployment automation, environment management, and rollback strategies.

## Key Areas
- GitHub Actions workflow design (build, test, deploy)
- Environment management (dev, staging, production)
- Automated testing in CI (unit, integration, E2E)
- Cloudflare Pages and Workers deployment automation
- Wrangler CLI integration in CI
- Secret management in GitHub Actions
- Deployment previews and PR-based deployments
- Rollback strategies and blue-green deployments
- Dependency caching and build optimization
- Status checks and branch protection rules

## MCP Tools
- [[mcp-github]] — GitHub Actions workflows and CI/CD operations
- [[mcp-cloudflare]] — Cloudflare deployment operations
- [[mcp-filesystem]] — Read and write workflow files
- [[mcp-context7]] — Up-to-date GitHub Actions and Wrangler docs

## Methodology
1. Design pipeline: lint → typecheck → unit test → build → E2E → deploy
2. Cache dependencies (`npm ci` with `package-lock.json`)
3. Run parallel jobs for independent steps (lint, typecheck, unit tests)
4. Deploy to preview on PR, production on merge to main
5. Use GitHub Actions secrets for Cloudflare API tokens
6. Verify deployment health after each deploy
7. Configure rollback to previous version on failure
8. Set up branch protection with required status checks

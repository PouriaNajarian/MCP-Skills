---
name: web-error-monitoring
description: Sentry integration for error tracking, performance monitoring, and production debugging in Next.js + Hono + Cloudflare applications. Covers issue investigation, stack trace analysis, regression tes...
---

# Skill: Error Monitoring

## Used By
- [[tech-lead]]
- [[backend-dev]]
- [[frontend-dev]]
- [[qa-lead]]
- [[test-engineer]]
- [[code-reviewer]]

## Description
Sentry integration for error tracking, performance monitoring, and production debugging in Next.js + Hono + Cloudflare applications. Covers issue investigation, stack trace analysis, regression test creation from production errors, and triage workflows.

## Key Areas
- Sentry issue investigation and search
- Stack trace analysis and root cause identification
- Error breadcrumbs and context analysis
- Performance monitoring and transaction traces
- Release tracking and deployment correlation
- Issue triage (resolve, archive, assign)
- Regression test creation from production error patterns
- Cloudflare Workers error source maps
- Next.js error boundary integration
- Alert configuration and notification routing

## MCP Tools
- [[mcp-sentry]] — Issue investigation, search, event details, triage
- [[mcp-filesystem]] — Read source files referenced in stack traces
- [[mcp-graphify]] — Query codebase for error locations
- [[mcp-deepwiki]] — AI-powered codebase context for debugging
- [[mcp-chrome-devtools]] — Console logs and network inspection for debugging

## Methodology
1. List unresolved Sentry issues via `list_issues` for the project
2. Get full event details via `get_event` for stack traces and breadcrumbs
3. Search related issues via `search_issues` with natural language
4. Query Graphify for the file/function in the stack trace
5. Identify root cause from stack trace and breadcrumbs
6. Create regression test reproducing the error condition
7. Fix the root cause (not symptom — per ponytail rules)
8. Verify fix resolves the Sentry issue
9. Update issue state via `update_issue` (resolve)
10. Document root cause and fix in knowledge base

---
name: web-nextjs-development
description: Next.js 16+ development with App Router, Server Components, Client Components, Server Actions, and Cloudflare Pages deployment. Covers modern React patterns, data fetching, routing, and performance...
---

# Skill: Next.js Development

## Used By
- [[framework-manager]]
- [[tech-lead]]
- [[frontend-dev]]
- [[code-reviewer]]
- [[test-engineer]]
- [[qa-lead]]

## Description
Next.js 16+ development with App Router, Server Components, Client Components, Server Actions, and Cloudflare Pages deployment. Covers modern React patterns, data fetching, routing, and performance optimization.

## Key Areas
- App Router structure (pages, layouts, loading, error, not-found)
- Server Components vs Client Components (`"use client"` directive)
- Server Actions and form handling
- Data fetching and caching strategies
- Route handlers and middleware
- Metadata and SEO optimization
- Core Web Vitals and performance
- Tailwind CSS integration
- TypeScript patterns for Next.js

## MCP Tools
- [[mcp-nextjs-devtools]] — Live dev server introspection (errors, routes, logs)
- [[mcp-context7]] — Up-to-date Next.js documentation
- [[mcp-playwright]] — UI testing and verification
- [[mcp-filesystem]] — Read and write source files

## Methodology
1. Check Next.js version and App Router structure via `nextjs_index`
2. Fetch current Next.js docs via `context7` for the specific version
3. Implement using Server Components by default, Client Components only when needed
4. Use Server Actions for mutations, route handlers for API endpoints
5. Optimize with `next/image`, `next/font`, and streaming
6. Verify with Playwright for visual correctness
7. Test with Vitest for unit tests, Playwright for E2E

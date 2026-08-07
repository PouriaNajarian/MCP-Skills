---
name: web-hono-api-development
description: Hono framework development for Cloudflare Workers — ultra-fast, edge-native API development with TypeScript. Covers routing, middleware, validation, error handling, and Cloudflare bindings integrat...
---

# Skill: Hono API Development

## Used By
- [[framework-manager]]
- [[tech-lead]]
- [[backend-dev]]
- [[api-dev]]
- [[code-reviewer]]
- [[test-engineer]]

## Description
Hono framework development for Cloudflare Workers — ultra-fast, edge-native API development with TypeScript. Covers routing, middleware, validation, error handling, and Cloudflare bindings integration.

## Key Areas
- Hono route definitions and route groups
- Middleware patterns (auth, logging, CORS, rate limiting)
- Zod validation middleware (`@hono/zod-openapi`)
- Error handling and custom errors
- Cloudflare bindings (KV, D1, R2, Durable Objects, Queues, AI)
- OpenAPI/Swagger generation from Hono routes
- Context and variable injection
- Streaming responses
- WebSocket HMR (Hono Workers)

## MCP Tools
- [[mcp-context7]] — Up-to-date Hono documentation
- [[mcp-cloudflare]] — Cloudflare Workers bindings management
- [[mcp-filesystem]] — Read and write source files
- [[mcp-deepwiki]] — AI-powered codebase context

## Methodology
1. Fetch current Hono docs via `context7`
2. Define route structure with route groups for organization
3. Add Zod schemas for request validation and OpenAPI generation
4. Implement middleware chain (auth → logging → validation → handler)
5. Integrate Cloudflare bindings via `c.env` context
6. Implement structured error handling with custom error classes
7. Generate OpenAPI spec from route definitions
8. Test handlers with Vitest and `unstable_dev` from Wrangler

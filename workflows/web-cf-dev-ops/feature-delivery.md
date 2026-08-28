---
description: End-to-end feature delivery from architecture to deployment for Next.js + Hono + Cloudflare projects
---
# Feature Delivery

End-to-end feature delivery from architecture to deployment for Next.js + Hono + Cloudflare projects. Covers planning, parallel development, testing, code review, and documentation.

## Steps

1. **Research current best practices** — Search the web for latest suitable skills, tools, and techniques. Compare findings against existing skills and MCP definitions. Update framework artifacts if a better approach is found.

2. **Define technical architecture** — Define Next.js App Router structure (pages, layouts, loading, error boundaries). Define Hono API routes and handlers. Define Cloudflare bindings needed (KV, D1, R2, etc.). Define API contracts and data models. Define implementation plan and task breakdown. Define quality gates and acceptance criteria.

3. **Implement frontend** — Build Next.js pages, components, and Server Actions. Use Server Components by default, Client Components only when needed. Implement data fetching and caching strategies. Add Tailwind CSS styling and shadcn/ui components. Optimize with `next/image`, `next/font`, and streaming.

4. **Implement backend** — Build Hono routes, handlers, and Cloudflare Workers logic. Add Zod schemas for request validation. Implement middleware chain (auth, logging, validation, handler). Integrate Cloudflare bindings via `c.env` context. Implement structured error handling.

5. **Write tests** — Write unit tests with Vitest (components, handlers, utilities). Write integration tests for API endpoints and Cloudflare bindings. Write E2E tests with Playwright for critical user flows. Set coverage thresholds (80% statements, 70% branches).

6. **Configure deployment** — Set up Wrangler config with correct bindings and environments. Configure secrets via `wrangler secret put`. Set up CI/CD pipeline if needed.

7. **Review and validate** — Review all implementations for correctness, security, and quality. Verify test coverage and quality. Check TypeScript type safety. Verify ESLint and Prettier compliance. Identify refactoring opportunities.

8. **Document** — Compile feature documentation. Update README and API docs. Create deployment guide. Update knowledge base with reusable techniques and lessons learned.

## Quality Gates

- [ ] Architecture approved
- [ ] All implementations pass linting and type checking
- [ ] Unit test coverage >= 80%
- [ ] E2E tests pass for critical flows
- [ ] Code review approved
- [ ] Documentation updated

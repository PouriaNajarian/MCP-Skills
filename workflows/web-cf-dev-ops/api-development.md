---
description: Design and implement APIs with Hono on Cloudflare Workers — routing, validation, testing, and OpenAPI docs
---
# API Development

Design and implement APIs with Hono on Cloudflare Workers. Covers API design, route implementation, validation, testing, and documentation.

## Steps

1. **Research current best practices** — Search the web for latest Hono, Zod, and OpenAPI best practices. Compare findings against existing skills and MCP definitions. Update framework artifacts if a better approach is found.

2. **Design API contracts** — Define API endpoints and route structure. Define data models and Zod schemas. Define authentication and authorization. Define error response standards. Plan route groups for organization.

3. **Implement Hono routes** — Define route structure with route groups. Add Zod schemas for request validation and OpenAPI generation. Implement middleware chain (auth, logging, validation, handler). Integrate Cloudflare bindings via `c.env` context. Implement structured error handling with custom error classes. Add streaming responses where needed.

4. **Write tests** — Write unit tests for handlers with Vitest. Write integration tests using Wrangler's `unstable_dev` for Workers. Test all validation scenarios (valid input, invalid input, edge cases). Test auth and authorization flows.

5. **Generate OpenAPI spec** — Generate OpenAPI/Swagger spec from Hono route definitions. Verify spec is valid and complete. Add examples and descriptions for all endpoints.

6. **Review and validate** — Review API for correctness, security, and OpenAPI compliance. Verify validation and error handling. Check rate limiting and auth. Confirm no secrets in code.

7. **Document** — Generate API documentation from OpenAPI spec. Compile final API report. Update README with API usage examples.

## Quality Gates

- [ ] API design approved
- [ ] OpenAPI spec generated and valid
- [ ] Zod validation on all endpoints
- [ ] Unit and integration tests pass
- [ ] Code review approved
- [ ] API documentation generated

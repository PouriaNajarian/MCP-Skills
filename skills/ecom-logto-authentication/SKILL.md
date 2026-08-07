---
name: ecom-logto-authentication
description: Logto OIDC/OAuth2 authentication integration with Next.js App Router and Cloudflare Workers. Covers SDK configuration, sign-in/sign-out flows, callback handling, token management, multi-tenant auth...
---

# Skill: Logto Authentication Integration

## Used By
- [[tech-lead]]
- [[backend-dev]]
- [[api-dev]]
- [[frontend-dev]]
- [[code-reviewer]]
- [[test-engineer]]

## Description
Logto OIDC/OAuth2 authentication integration with Next.js App Router and Cloudflare Workers. Covers SDK configuration, sign-in/sign-out flows, callback handling, token management, multi-tenant auth, and JWT/JWK bridge between Logto and custom Worker APIs.

## Key Areas
- Logto SDK for Next.js (`@logto/next`) — server actions, context, handleSignIn/handleSignOut
- OIDC callback route handler (`/callback/route.ts`)
- Logto context — `getLogtoContext` for auth state, access tokens, claims
- JWT bridge — custom JWT/JWK issued by Worker, JWKS endpoint for verification
- Multi-tenant auth — tenant_id in JWT payload, tenant access control middleware
- Token revocation — blacklisted_tokens table, check on every request
- Session management — Logto session cookie + Worker session in D1
- M2M authentication — Logto M2M app for Worker-to-Logto API calls
- Identity providers — OAuth2/OIDC external providers (Google, GitHub, etc.)
- Password security — bcryptjs hashing, strength validation, lockout policy

## MCP Tools
- [[mcp-context7]] — Up-to-date Logto SDK documentation
- [[mcp-cloudflare]] — Cloudflare Workers bindings for auth
- [[mcp-filesystem]] — Read and write auth-related code
- [[mcp-deepwiki]] — AI-powered codebase context for auth flows
- [[mcp-playwright]] — E2E testing of auth flows

## Methodology
1. Fetch current Logto docs via `context7` for `@logto/next`
2. Configure Logto SDK in `src/app/logto.ts` with env vars
3. Implement callback handler in `src/app/callback/route.ts`
4. Create sign-in/sign-out client components using `handleSignIn`/`handleSignOut`
5. Use `getLogtoContext` in Server Components for auth state
6. Implement JWT bridge in Worker: generate custom JWT after Logto auth
7. Expose JWKS at `/.well-known/jwks.json` for token verification
8. Add JWT auth middleware for API route protection
9. Implement token revocation via blacklist table
10. Add tenant access control in `authJwkMiddleware`
11. Test auth flow end-to-end with Playwright
12. Audit auth events via `auditLogger`

## Configuration

### Environment Variables
| Variable | Description |
|----------|-------------|
| `LOGTO_APP_ID` | Logto application ID |
| `LOGTO_APP_SECRET` | Logto application secret |
| `LOGTO_ENDPOINT` | Logto server URL |
| `LOGTO_API_RESOURCE` | API resource indicator |
| `LOGTO_M2M_APP_ID` | M2M app ID for Worker |
| `LOGTO_M2M_APP_SECRET` | M2M app secret for Worker |
| `JWT_SECRET` | Custom JWT signing secret (min 32 chars) |
| `COOKIE_SECRET` | Cookie signing secret (min 32 chars) |

### Logto App Configuration
- **App type**: Traditional web app
- **Redirect URIs**: `http://localhost:3000/callback`, `https://<domain>/callback`
- **Post sign-out redirect URIs**: `http://localhost:3000`, `https://<domain>`
- **API resources**: `https://api.<domain>/`

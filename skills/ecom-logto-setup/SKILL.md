---
name: ecom-logto-setup
description: Setup and configuration of a Logto instance for development and production. Covers cloud Logto, self-hosted Logto, app creation, redirect URI configuration, resource/API definition, and M2M client ...
---

# Skill: Logto Setup & Configuration

> **Prerequisite for:** `project-local-test` and `project-deploy` workflows
> **Related skill:** [logto-authentication.md](logto-authentication.md) (integration patterns)

## Description
Setup and configuration of a Logto instance for development and production. Covers cloud Logto, self-hosted Logto, app creation, redirect URI configuration, resource/API definition, and M2M client setup.

## When to Use
- Before running `project-local-test` workflow
- Before running `project-deploy` workflow
- When configuring a new Logto environment
- When adding a new API resource to Logto

## Methodology

### 1. Logto Instance Setup

#### Option A — Logto Cloud (Recommended for MVP)
1. Sign up at [https://cloud.logto.io](https://cloud.logto.io)
2. Create a new tenant
3. Note the endpoint URL: `https://<tenant-id>.logto.app`
4. Skip to Step 2

#### Option B — Self-Hosted Logto
1. Deploy using Docker:
```bash
docker run -d \
  --name logto \
  -p 3001:3001 \
  -p 3002:3002 \
  -e ENDPOINT=https://logto.yourdomain.com \
  -e ADMIN_ENDPOINT=https://logto.yourdomain.com/admin \
  logto/logto:latest
```
2. Note the endpoint URL: `http://localhost:3001` (dev) or `https://logto.yourdomain.com` (prod)
3. Skip to Step 2

### 2. Create Logto Application

1. Go to Logto Admin Console → **Applications** → **Create Application**
2. Select **Next.js (NextAuth)** or **Traditional Web** application type
3. Configure:
   - **App name:** `logto-cf-auth-app`
   - **Redirect URIs:**
     - Development: `http://localhost:3000/callback`
     - Production: `https://logto-cf-auth-app.<subdomain>.workers.dev/callback`
   - **Post sign-out redirect URIs:**
     - Development: `http://localhost:3000/`
     - Production: `https://logto-cf-auth-app.<subdomain>.workers.dev/`
4. Save and note:
   - **App ID** → `LOGTO_APP_ID`
   - **App Secret** → `LOGTO_APP_SECRET`

### 3. Create API Resource

1. Go to **API Resources** → **Create API Resource**
2. Configure:
   - **API identifier:** `https://api.logto-cf-auth-app.workers.dev/`
   - **Name:** `Logto CF Auth API`
3. This identifier must match `LOGTO_API_RESOURCE` in `.env` and `WORKER_RESOURCE_INDICATOR` in `wrangler.toml`

### 4. Create M2M Application (for Worker)

1. Go to **Applications** → **Create Application** → **Machine-to-Machine**
2. Configure:
   - **App name:** `logto-cf-auth-worker`
   - **API Resources:** Select `Logto CF Auth API`
3. Save and note:
   - **App ID** → `LOGTO_M2M_APP_ID`
   - **App Secret** → `LOGTO_M2M_APP_SECRET`

### 5. Configure Environment Variables

#### `.env` (frontend — Next.js)
```env
LOGTO_APP_ID=<from-step-2>
LOGTO_APP_SECRET=<from-step-2>
LOGTO_ENDPOINT=https://<tenant-id>.logto.app
NEXTAUTH_URL=http://localhost:3000
COOKIE_SECRET=<generate-32+-char-random-string>
LOGTO_API_RESOURCE=https://api.logto-cf-auth-app.workers.dev/
```

#### `wrangler.toml` [vars] (Worker)
```toml
ISSUER_ENDPOINT=https://<tenant-id>.logto.app
WORKER_RESOURCE_INDICATOR=https://api.logto-cf-auth-app.workers.dev/
```

#### Wrangler Secrets (Worker)
```bash
wrangler secret put JWT_SECRET
wrangler secret put LOGTO_M2M_APP_ID
wrangler secret put LOGTO_M2M_APP_SECRET
wrangler secret put COOKIE_SECRET
```

### 6. Verify Configuration

1. Start frontend: `npm run dev`
2. Navigate to `http://localhost:3000`
3. Click "Sign In" — should redirect to Logto
4. Complete authentication
5. Should redirect back to `http://localhost:3000/callback` then `/`
6. User info should display

## Common Issues

| Issue | Cause | Fix |
|-------|-------|-----|
| Redirect URI mismatch | Logto app config doesn't match `.env` | Update redirect URIs in Logto console |
| Invalid resource indicator | API resource not created or identifier mismatch | Create API resource with exact identifier |
| M2M token fetch fails | M2M app not configured or wrong credentials | Verify M2M app ID/secret and API resource access |
| Cookie secret too short | `COOKIE_SECRET` < 32 characters | Generate longer random string |
| CORS errors | Worker CORS origin doesn't match frontend | Update `CORS_ORIGIN` in `wrangler.toml` |

## MCP Tools
- **brave-search** — Search for latest Logto docs
- **context7** — Fetch Logto SDK documentation
- **deepwiki** — Query Logto GitHub wiki
- **filesystem** — Read/write `.env` and `wrangler.toml`

## Checklist
- [ ] Logto instance running (cloud or self-hosted)
- [ ] Next.js application created in Logto
- [ ] Redirect URIs configured (dev + prod)
- [ ] API resource created with correct identifier
- [ ] M2M application created for Worker
- [ ] `.env` file configured with all variables
- [ ] `wrangler.toml` [vars] configured
- [ ] Wrangler secrets set (for production)
- [ ] Sign-in flow tested locally

## 2-Minute Timeout Fallback

> If a CLI agent using this skill produces no output for 2 minutes, Cascade takes over. See AGENTS.md.

## 3-Minute Idle → Switch to Parallel Task

> If blocked or idle for 3 minutes, start another task simultaneously. Never sit idle. See AGENTS.md.

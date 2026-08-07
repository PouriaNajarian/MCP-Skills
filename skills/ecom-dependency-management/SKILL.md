---
name: ecom-dependency-management
description: Manage npm dependencies, resolve version conflicts, handle peer dependency issues, and ensure compatibility between Next.js, Hono, Cloudflare tools, and the framework stack.
---

# Skill: Dependency Management

> **Used by:** dependency-checker, backend-dev, frontend-dev, cloud-engineer
> **Related MCP:** [filesystem.md](../mcp/filesystem.md)

## Description
Manage npm dependencies, resolve version conflicts, handle peer dependency issues, and ensure compatibility between Next.js, Hono, Cloudflare tools, and the framework stack.

## When to Use
- `npm install` fails with ERESOLVE
- Peer dependency conflicts between packages
- Node.js version incompatibility warnings
- Replacing deprecated packages
- Upgrading major versions of dependencies

## Methodology

### 1. Diagnose Conflict

```bash
# Get detailed error report
npm install 2>&1 | Select-String "ERESOLVE|peer|conflict"

# Check installed versions
npm ls <package-name>

# Check what wants a specific version
npm why <package-name>
```

### 2. Resolution Strategies (in order of preference)

#### Strategy A — Find Compatible Version
```bash
# Check available versions
npm view <package> versions --json

# Install specific compatible version
npm install <package>@<version>
```

#### Strategy B — Replace with Alternative Package
When a package doesn't support a required version:
1. Search for alternative that supports the target version
2. Verify the alternative has similar API surface
3. Update imports and usage
4. Test thoroughly

Example: `@cloudflare/next-on-pages` → `@opennextjs/cloudflare` for Next.js 16

#### Strategy C — Use --legacy-peer-deps
When peer deps are incorrectly specified but packages work together:
```bash
npm install --legacy-peer-deps
```
Add to `.npmrc`:
```
legacy-peer-deps=true
```

#### Strategy D — Override Peer Dep
```json
// package.json
"overrides": {
  "@some/package": "^2.0.0"
}
```

### 3. Node.js Version Management

```bash
# Check current version
node --version

# Wrangler 4.x requires Node >= 22
# Next.js 16 requires Node >= 18.18

# If Node version is too old:
# Use nvm-windows: https://github.com/coreybutler/nvm-windows
nvm install 22
nvm use 22
```

### 4. Verify Installation

```bash
# Verify all packages installed
npm ls --depth=0

# Check for vulnerabilities
npm audit

# Run typecheck
npm run typecheck

# Run build
npm run build
```

## Common Conflicts for This Stack

| Package | Conflict | Resolution |
|---------|----------|------------|
| `@cloudflare/next-on-pages` | Requires `next <=15.5.2` | Replace with `@opennextjs/cloudflare` |
| `wrangler@4.x` | Requires `node >=22.0.0` | Upgrade Node.js or use `wrangler@3.x` |
| `@logto/next@3.x` | May conflict with Next.js 16 | Use `--legacy-peer-deps` if needed |
| `drizzle-orm` + `@cloudflare/workers-types` | Type mismatches | Pin both to compatible versions |
| `tailwindcss@4.x` + `@tailwindcss/postcss` | Must match major versions | Keep both at v4 |

## .npmrc Recommendations

```ini
# If peer dep conflicts are known and safe
legacy-peer-deps=true

# Or use overrides for specific packages
# (in package.json "overrides" field)
```

## MCP Tools
- **filesystem** — Read/write `package.json`, `.npmrc`
- **brave-search** — Search for compatibility info
- **context7** — Fetch package documentation
- **github** — Check package issues and releases

## Checklist
- [ ] `npm install` succeeds without errors
- [ ] No EBADENGINE warnings (or acceptable)
- [ ] `npm audit` shows no critical vulnerabilities
- [ ] `npm run typecheck` passes
- [ ] `npm run build` succeeds
- [ ] All imports resolve correctly

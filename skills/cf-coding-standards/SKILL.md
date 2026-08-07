---
name: cf-coding-standards
description: Use when writing or reviewing TypeScript in this repo. Covers the no-`any` rule and where to put new types, the uppercase-acronym style guide, and the rules for naming, imports, and exports.
---

# Coding Standards (Cloudflare)

> Source: [mcpservers.org/agent-skills/cloudflare/coding-standards](https://mcpservers.org/agent-skills/cloudflare/coding-standards)
> Author: Cloudflare (official)

## Description
Use when writing or reviewing TypeScript in this repo. Covers the no-`any` rule and where to put new types, the uppercase-acronym style guide, and the rules for naming, imports, and exports.

## Key Rules
- No `any` type — use `unknown` and narrow with type guards
- Uppercase acronyms: `URL`, `HTTP`, `API` — not `Url`, `Http`, `Api`
- Type placement: prefer inline types for simple cases, extracted types for reused ones
- Import ordering: stdlib → third-party → local
- Export patterns: named exports preferred over default exports
- Naming: camelCase for variables/functions, PascalCase for types/components

## When to Use
- Writing TypeScript code
- Reviewing TypeScript code
- Establishing coding conventions

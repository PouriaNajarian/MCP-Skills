# Workflow: Fw Api Development

**Category:** `framework`  
**Slug:** `fw-api-development`

## Purpose

Framework-style API design and implementation with Hono on Cloudflare Workers.

## Keywords

`api`, `hono`, `cloudflare`, `framework`, `openapi`, `zod`

## Trigger

Run this workflow when:
- The task matches: api, hono, cloudflare
- A framework-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — web-web-research

**Skill:** `web-web-research`  
**Action:** Research latest Hono, Zod, and OpenAPI best practices.

```text
1. Invoke skill: web-web-research
2. Research latest Hono, Zod, and OpenAPI best practices.
3. Verify the output before proceeding to the next step
```

### Step 2 — eng-api-and-interface-design

**Skill:** `eng-api-and-interface-design`  
**Action:** Define API contracts, endpoints, data models, auth, and error standards.

```text
1. Invoke skill: eng-api-and-interface-design
2. Define API contracts, endpoints, data models, auth, and error standards.
3. Verify the output before proceeding to the next step
```

### Step 3 — web-hono-api-development

**Skill:** `web-hono-api-development`  
**Action:** Implement Hono routes, Zod schemas, and OpenAPI spec.

```text
1. Invoke skill: web-hono-api-development
2. Implement Hono routes, Zod schemas, and OpenAPI spec.
3. Verify the output before proceeding to the next step
```

### Step 4 — web-testing-strategy

**Skill:** `web-testing-strategy`  
**Action:** Design and implement API unit and integration tests.

```text
1. Invoke skill: web-testing-strategy
2. Design and implement API unit and integration tests.
3. Verify the output before proceeding to the next step
```

### Step 5 — web-code-review

**Skill:** `web-code-review`  
**Action:** Review API for correctness, security, and OpenAPI compliance.

```text
1. Invoke skill: web-code-review
2. Review API for correctness, security, and OpenAPI compliance.
3. Verify the output before proceeding to the next step
```

### Step 6 — web-documentation

**Skill:** `web-documentation`  
**Action:** Generate API documentation from OpenAPI spec and compile final report.

```text
1. Invoke skill: web-documentation
2. Generate API documentation from OpenAPI spec and compile final report.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (web-web-research): output verified
- [ ] Step 2 (eng-api-and-interface-design): output verified
- [ ] Step 3 (web-hono-api-development): output verified
- [ ] Step 4 (web-testing-strategy): output verified
- [ ] Step 5 (web-code-review): output verified
- [ ] Step 6 (web-documentation): output verified
- [ ] All steps completed successfully
- [ ] Final deliverable meets acceptance criteria

## Agent Usage

```text
1. Agent receives a task matching this workflow.
2. Follow steps 1-6 in order, loading each skill.
3. Execute each skill's instructions before moving to the next step.
4. Check quality gates before declaring done.
```

## Relationship to Other Workflows

- This workflow belongs to the **framework** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("fw-api-development")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

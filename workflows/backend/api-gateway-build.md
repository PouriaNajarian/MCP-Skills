# Workflow: Api Gateway Build

**Category:** `backend`  
**Slug:** `api-gateway-build`

## Purpose

Build an API gateway: routing, auth, rate limiting, observability.

## Keywords

`api gateway`, `rate limiting`, `auth`, `routing`

## Trigger

Run this workflow when:
- The task matches: api gateway, rate limiting, auth
- A backend-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — eng-api-and-interface-design

**Skill:** `eng-api-and-interface-design`  
**Action:** Design routes, versioning, error model.

```text
1. Invoke skill: eng-api-and-interface-design
2. Design routes, versioning, error model.
3. Verify the output before proceeding to the next step
```

### Step 2 — api-design

**Skill:** `api-design`  
**Action:** Rate limiting and quota policies.

```text
1. Invoke skill: api-design
2. Rate limiting and quota policies.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-security-and-hardening

**Skill:** `eng-security-and-hardening`  
**Action:** JWT/API-key auth, TLS, CORS.

```text
1. Invoke skill: eng-security-and-hardening
2. JWT/API-key auth, TLS, CORS.
3. Verify the output before proceeding to the next step
```

### Step 4 — eng-observability-and-instrumentation

**Skill:** `eng-observability-and-instrumentation`  
**Action:** Request logging, tracing, metrics.

```text
1. Invoke skill: eng-observability-and-instrumentation
2. Request logging, tracing, metrics.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** Contract tests per route.

```text
1. Invoke skill: eng-test-driven-development
2. Contract tests per route.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (eng-api-and-interface-design): output verified
- [ ] Step 2 (api-design): output verified
- [ ] Step 3 (eng-security-and-hardening): output verified
- [ ] Step 4 (eng-observability-and-instrumentation): output verified
- [ ] Step 5 (eng-test-driven-development): output verified
- [ ] All steps completed successfully
- [ ] Final deliverable meets acceptance criteria

## Agent Usage

```text
1. Agent receives a task matching this workflow.
2. Follow steps 1-5 in order, loading each skill.
3. Execute each skill's instructions before moving to the next step.
4. Check quality gates before declaring done.
```

## Relationship to Other Workflows

- This workflow belongs to the **backend** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("api-gateway-build")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

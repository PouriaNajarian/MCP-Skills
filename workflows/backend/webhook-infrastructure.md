# Workflow: Webhook Infrastructure

**Category:** `backend`  
**Slug:** `webhook-infrastructure`

## Purpose

Build reliable outbound webhooks: delivery, retries, signatures, replay.

## Keywords

`webhooks`, `retries`, `signatures`, `outbox`

## Trigger

Run this workflow when:
- The task matches: webhooks, retries, signatures
- A backend-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — eng-api-and-interface-design

**Skill:** `eng-api-and-interface-design`  
**Action:** Webhook event schema + versioning.

```text
1. Invoke skill: eng-api-and-interface-design
2. Webhook event schema + versioning.
3. Verify the output before proceeding to the next step
```

### Step 2 — backend-patterns

**Skill:** `backend-patterns`  
**Action:** Outbox pattern + delivery queue.

```text
1. Invoke skill: backend-patterns
2. Outbox pattern + delivery queue.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-security-and-hardening

**Skill:** `eng-security-and-hardening`  
**Action:** HMAC signatures + replay protection.

```text
1. Invoke skill: eng-security-and-hardening
2. HMAC signatures + replay protection.
3. Verify the output before proceeding to the next step
```

### Step 4 — eng-observability-and-instrumentation

**Skill:** `eng-observability-and-instrumentation`  
**Action:** Delivery metrics + dead-letter alerts.

```text
1. Invoke skill: eng-observability-and-instrumentation
2. Delivery metrics + dead-letter alerts.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** TDD retry/backoff and idempotency.

```text
1. Invoke skill: eng-test-driven-development
2. TDD retry/backoff and idempotency.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (eng-api-and-interface-design): output verified
- [ ] Step 2 (backend-patterns): output verified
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
- Use `get_workflow("webhook-infrastructure")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

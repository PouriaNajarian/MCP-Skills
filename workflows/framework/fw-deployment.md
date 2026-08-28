# Workflow: Fw Deployment

**Category:** `framework`  
**Slug:** `fw-deployment`

## Purpose

Framework-style Cloudflare Pages and Workers deployment with CI/CD and rollback.

## Keywords

`deployment`, `cloudflare`, `wrangler`, `ci-cd`, `framework`

## Trigger

Run this workflow when:
- The task matches: deployment, cloudflare, wrangler
- A framework-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — web-web-research

**Skill:** `web-web-research`  
**Action:** Search for latest Wrangler and Cloudflare deployment best practices.

```text
1. Invoke skill: web-web-research
2. Search for latest Wrangler and Cloudflare deployment best practices.
3. Verify the output before proceeding to the next step
```

### Step 2 — eng-shipping-and-launch

**Skill:** `eng-shipping-and-launch`  
**Action:** Define deployment strategy, environment configs, rollback procedure, and health checks.

```text
1. Invoke skill: eng-shipping-and-launch
2. Define deployment strategy, environment configs, rollback procedure, and health checks.
3. Verify the output before proceeding to the next step
```

### Step 3 — web-cloudflare-deployment

**Skill:** `web-cloudflare-deployment`  
**Action:** Configure Wrangler, Cloudflare bindings, and environment settings.

```text
1. Invoke skill: web-cloudflare-deployment
2. Configure Wrangler, Cloudflare bindings, and environment settings.
3. Verify the output before proceeding to the next step
```

### Step 4 — web-code-review

**Skill:** `web-code-review`  
**Action:** Review deployment config for correctness and security.

```text
1. Invoke skill: web-code-review
2. Review deployment config for correctness and security.
3. Verify the output before proceeding to the next step
```

### Step 5 — web-documentation

**Skill:** `web-documentation`  
**Action:** Compile deployment guide and runbook with rollback procedure.

```text
1. Invoke skill: web-documentation
2. Compile deployment guide and runbook with rollback procedure.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (web-web-research): output verified
- [ ] Step 2 (eng-shipping-and-launch): output verified
- [ ] Step 3 (web-cloudflare-deployment): output verified
- [ ] Step 4 (web-code-review): output verified
- [ ] Step 5 (web-documentation): output verified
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

- This workflow belongs to the **framework** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("fw-deployment")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

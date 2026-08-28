# Workflow: Fw Verify Ponytail

**Category:** `framework`  
**Slug:** `fw-verify-ponytail`

## Purpose

Framework-style ponytail output token reduction verification.

## Keywords

`ponytail`, `token-reduction`, `verify`, `agents-md`, `framework`

## Trigger

Run this workflow when:
- The task matches: ponytail, token-reduction, verify
- A framework-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — web-web-research

**Skill:** `web-web-research`  
**Action:** Research latest output token reduction patterns.

```text
1. Invoke skill: web-web-research
2. Research latest output token reduction patterns.
3. Verify the output before proceeding to the next step
```

### Step 2 — dev-verification-before-completion

**Skill:** `dev-verification-before-completion`  
**Action:** Verify ponytail output token reduction is active via AGENTS.md rules.

```text
1. Invoke skill: dev-verification-before-completion
2. Verify ponytail output token reduction is active via AGENTS.md rules.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (web-web-research): output verified
- [ ] Step 2 (dev-verification-before-completion): output verified
- [ ] All steps completed successfully
- [ ] Final deliverable meets acceptance criteria

## Agent Usage

```text
1. Agent receives a task matching this workflow.
2. Follow steps 1-2 in order, loading each skill.
3. Execute each skill's instructions before moving to the next step.
4. Check quality gates before declaring done.
```

## Relationship to Other Workflows

- This workflow belongs to the **framework** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("fw-verify-ponytail")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

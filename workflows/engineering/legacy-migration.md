# Workflow: Legacy Migration

**Category:** `engineering`  
**Slug:** `legacy-migration`

## Purpose

Migrate a legacy codebase to a modern stack safely.

## Keywords

`migrate`, `legacy`, `modernize`, `refactor`

## Trigger

Run this workflow when:
- The task matches: migrate, legacy, modernize
- A engineering-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — eng-deprecation-and-migration

**Skill:** `eng-deprecation-and-migration`  
**Action:** Plan incremental migration with a rollback path.

```text
1. Invoke skill: eng-deprecation-and-migration
2. Plan incremental migration with a rollback path.
3. Verify the output before proceeding to the next step
```

### Step 2 — dev-writing-plans

**Skill:** `dev-writing-plans`  
**Action:** Break into ordered, shippable increments.

```text
1. Invoke skill: dev-writing-plans
2. Break into ordered, shippable increments.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** Lock behavior with characterization tests before changing.

```text
1. Invoke skill: eng-test-driven-development
2. Lock behavior with characterization tests before changing.
3. Verify the output before proceeding to the next step
```

### Step 4 — dev-verification-before-completion

**Skill:** `dev-verification-before-completion`  
**Action:** Verify parity between old and new implementations.

```text
1. Invoke skill: dev-verification-before-completion
2. Verify parity between old and new implementations.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (eng-deprecation-and-migration): output verified
- [ ] Step 2 (dev-writing-plans): output verified
- [ ] Step 3 (eng-test-driven-development): output verified
- [ ] Step 4 (dev-verification-before-completion): output verified
- [ ] All steps completed successfully
- [ ] Final deliverable meets acceptance criteria

## Agent Usage

```text
1. Agent receives a task matching this workflow.
2. Follow steps 1-4 in order, loading each skill.
3. Execute each skill's instructions before moving to the next step.
4. Check quality gates before declaring done.
```

## Relationship to Other Workflows

- This workflow belongs to the **engineering** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("legacy-migration")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

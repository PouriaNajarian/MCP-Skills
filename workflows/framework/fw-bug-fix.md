# Workflow: Fw Bug Fix

**Category:** `framework`  
**Slug:** `fw-bug-fix`

## Purpose

Framework-style root cause analysis and bug fix with regression testing and verification.

## Keywords

`bug`, `fix`, `root-cause`, `regression`, `framework`

## Trigger

Run this workflow when:
- The task matches: bug, fix, root-cause
- A framework-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — web-web-research

**Skill:** `web-web-research`  
**Action:** Search for known issues, CVEs, and fixes related to the bug.

```text
1. Invoke skill: web-web-research
2. Search for known issues, CVEs, and fixes related to the bug.
3. Verify the output before proceeding to the next step
```

### Step 2 — dev-systematic-debugging

**Skill:** `dev-systematic-debugging`  
**Action:** Identify root cause (not symptom), trace the real flow, define fix plan.

```text
1. Invoke skill: dev-systematic-debugging
2. Identify root cause (not symptom), trace the real flow, define fix plan.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-frontend-ui-engineering

**Skill:** `eng-frontend-ui-engineering`  
**Action:** Implement the frontend fix if needed.

```text
1. Invoke skill: eng-frontend-ui-engineering
2. Implement the frontend fix if needed.
3. Verify the output before proceeding to the next step
```

### Step 4 — backend-patterns

**Skill:** `backend-patterns`  
**Action:** Implement the backend fix if needed.

```text
1. Invoke skill: backend-patterns
2. Implement the backend fix if needed.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** Create regression tests for the bug.

```text
1. Invoke skill: eng-test-driven-development
2. Create regression tests for the bug.
3. Verify the output before proceeding to the next step
```

### Step 6 — dev-verification-before-completion

**Skill:** `dev-verification-before-completion`  
**Action:** Verify bug is resolved, run regression tests, check for side effects.

```text
1. Invoke skill: dev-verification-before-completion
2. Verify bug is resolved, run regression tests, check for side effects.
3. Verify the output before proceeding to the next step
```

### Step 7 — web-documentation

**Skill:** `web-documentation`  
**Action:** Compile bug fix report with root cause, fix, and regression tests.

```text
1. Invoke skill: web-documentation
2. Compile bug fix report with root cause, fix, and regression tests.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (web-web-research): output verified
- [ ] Step 2 (dev-systematic-debugging): output verified
- [ ] Step 3 (eng-frontend-ui-engineering): output verified
- [ ] Step 4 (backend-patterns): output verified
- [ ] Step 5 (eng-test-driven-development): output verified
- [ ] Step 6 (dev-verification-before-completion): output verified
- [ ] Step 7 (web-documentation): output verified
- [ ] All steps completed successfully
- [ ] Final deliverable meets acceptance criteria

## Agent Usage

```text
1. Agent receives a task matching this workflow.
2. Follow steps 1-7 in order, loading each skill.
3. Execute each skill's instructions before moving to the next step.
4. Check quality gates before declaring done.
```

## Relationship to Other Workflows

- This workflow belongs to the **framework** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("fw-bug-fix")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

# Workflow: Frontend Build Release

**Category:** `frontend`  
**Slug:** `frontend-build-release`

## Purpose

Ship a frontend feature with design review.

## Keywords

`frontend`, `release`, `design`

## Trigger

Run this workflow when:
- The task matches: frontend, release, design
- A frontend-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — cf-frontend-design

**Skill:** `cf-frontend-design`  
**Action:** Build with design tokens and a11y.

```text
1. Invoke skill: cf-frontend-design
2. Build with design tokens and a11y.
3. Verify the output before proceeding to the next step
```

### Step 2 — web-accessibility

**Skill:** `web-accessibility`  
**Action:** Run WCAG checks.

```text
1. Invoke skill: web-accessibility
2. Run WCAG checks.
3. Verify the output before proceeding to the next step
```

### Step 3 — web-performance-optimization

**Skill:** `web-performance-optimization`  
**Action:** Verify Core Web Vitals.

```text
1. Invoke skill: web-performance-optimization
2. Verify Core Web Vitals.
3. Verify the output before proceeding to the next step
```

### Step 4 — eng-shipping-and-launch

**Skill:** `eng-shipping-and-launch`  
**Action:** Release with monitoring.

```text
1. Invoke skill: eng-shipping-and-launch
2. Release with monitoring.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (cf-frontend-design): output verified
- [ ] Step 2 (web-accessibility): output verified
- [ ] Step 3 (web-performance-optimization): output verified
- [ ] Step 4 (eng-shipping-and-launch): output verified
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

- This workflow belongs to the **frontend** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("frontend-build-release")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

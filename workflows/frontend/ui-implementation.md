# Workflow: Ui Implementation

**Category:** `frontend`  
**Slug:** `ui-implementation`

## Purpose

Implement a UI page/component with design tokens and accessibility.

## Keywords

`ui`, `component`, `accessibility`, `responsive`

## Trigger

Run this workflow when:
- The task matches: ui, component, accessibility
- A frontend-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — eng-frontend-ui-engineering

**Skill:** `eng-frontend-ui-engineering`  
**Action:** Build accessible, responsive UI per design intent.

```text
1. Invoke skill: eng-frontend-ui-engineering
2. Build accessible, responsive UI per design intent.
3. Verify the output before proceeding to the next step
```

### Step 2 — web-ui-component-development

**Skill:** `web-ui-component-development`  
**Action:** Use the design system components and tokens.

```text
1. Invoke skill: web-ui-component-development
2. Use the design system components and tokens.
3. Verify the output before proceeding to the next step
```

### Step 3 — web-accessibility

**Skill:** `web-accessibility`  
**Action:** Pass WCAG checks: contrast, keyboard, aria.

```text
1. Invoke skill: web-accessibility
2. Pass WCAG checks: contrast, keyboard, aria.
3. Verify the output before proceeding to the next step
```

### Step 4 — web-performance-optimization

**Skill:** `web-performance-optimization`  
**Action:** Keep the page fast (lazy load, no layout shift).

```text
1. Invoke skill: web-performance-optimization
2. Keep the page fast (lazy load, no layout shift).
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (eng-frontend-ui-engineering): output verified
- [ ] Step 2 (web-ui-component-development): output verified
- [ ] Step 3 (web-accessibility): output verified
- [ ] Step 4 (web-performance-optimization): output verified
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
- Use `get_workflow("ui-implementation")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

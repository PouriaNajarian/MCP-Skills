# Workflow: Frontend Design System

**Category:** `frontend`  
**Slug:** `frontend-design-system`

## Purpose

Build a design system: tokens, components, docs, a11y.

## Keywords

`design system`, `tokens`, `components`, `a11y`

## Trigger

Run this workflow when:
- The task matches: design system, tokens, components
- A frontend-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — cf-frontend-design

**Skill:** `cf-frontend-design`  
**Action:** Design tokens: color, type, spacing, radii.

```text
1. Invoke skill: cf-frontend-design
2. Design tokens: color, type, spacing, radii.
3. Verify the output before proceeding to the next step
```

### Step 2 — web-ui-component-development

**Skill:** `web-ui-component-development`  
**Action:** Build core components with states.

```text
1. Invoke skill: web-ui-component-development
2. Build core components with states.
3. Verify the output before proceeding to the next step
```

### Step 3 — web-accessibility

**Skill:** `web-accessibility`  
**Action:** WCAG AA audit: contrast, focus, labels.

```text
1. Invoke skill: web-accessibility
2. WCAG AA audit: contrast, focus, labels.
3. Verify the output before proceeding to the next step
```

### Step 4 — web-performance-optimization

**Skill:** `web-performance-optimization`  
**Action:** Bundle budgets and CSS size.

```text
1. Invoke skill: web-performance-optimization
2. Bundle budgets and CSS size.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-documentation-and-adrs

**Skill:** `eng-documentation-and-adrs`  
**Action:** Component docs + usage guidance.

```text
1. Invoke skill: eng-documentation-and-adrs
2. Component docs + usage guidance.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (cf-frontend-design): output verified
- [ ] Step 2 (web-ui-component-development): output verified
- [ ] Step 3 (web-accessibility): output verified
- [ ] Step 4 (web-performance-optimization): output verified
- [ ] Step 5 (eng-documentation-and-adrs): output verified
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

- This workflow belongs to the **frontend** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("frontend-design-system")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

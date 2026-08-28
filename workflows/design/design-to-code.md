# Workflow: Design To Code

**Category:** `design`  
**Slug:** `design-to-code`

## Purpose

Convert a Figma design into production React/Next.js components.

## Keywords

`figma`, `design`, `react`, `components`, `ui`

## Trigger

Run this workflow when:
- The task matches: figma, design, react
- A design-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — figma-figma-design-to-code

**Skill:** `figma-figma-design-to-code`  
**Action:** Fetch the design context (tokens, layout, variants) before coding.

```text
1. Invoke skill: figma-figma-design-to-code
2. Fetch the design context (tokens, layout, variants) before coding.
3. Verify the output before proceeding to the next step
```

### Step 2 — figma-figma-use

**Skill:** `figma-figma-use`  
**Action:** Extract precise geometry/spacing/typography from the file.

```text
1. Invoke skill: figma-figma-use
2. Extract precise geometry/spacing/typography from the file.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-frontend-ui-engineering

**Skill:** `eng-frontend-ui-engineering`  
**Action:** Implement responsive, accessible components matching the spec.

```text
1. Invoke skill: eng-frontend-ui-engineering
2. Implement responsive, accessible components matching the spec.
3. Verify the output before proceeding to the next step
```

### Step 4 — web-ui-component-development

**Skill:** `web-ui-component-development`  
**Action:** Use the existing component library/tokens; no hardcoded values.

```text
1. Invoke skill: web-ui-component-development
2. Use the existing component library/tokens; no hardcoded values.
3. Verify the output before proceeding to the next step
```

### Step 5 — dev-verification-before-completion

**Skill:** `dev-verification-before-completion`  
**Action:** Compare rendered output to the design (parity check).

```text
1. Invoke skill: dev-verification-before-completion
2. Compare rendered output to the design (parity check).
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (figma-figma-design-to-code): output verified
- [ ] Step 2 (figma-figma-use): output verified
- [ ] Step 3 (eng-frontend-ui-engineering): output verified
- [ ] Step 4 (web-ui-component-development): output verified
- [ ] Step 5 (dev-verification-before-completion): output verified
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

- This workflow belongs to the **design** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("design-to-code")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

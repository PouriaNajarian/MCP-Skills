# Workflow: Nextjs App Build

**Category:** `frontend`  
**Slug:** `nextjs-app-build`

## Purpose

Build a Next.js app: routing, data fetching, SSR, deployment.

## Keywords

`next.js`, `react`, `ssr`, `frontend`

## Trigger

Run this workflow when:
- The task matches: next.js, react, ssr
- A frontend-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — web-nextjs-development

**Skill:** `web-nextjs-development`  
**Action:** App Router structure and layouts.

```text
1. Invoke skill: web-nextjs-development
2. App Router structure and layouts.
3. Verify the output before proceeding to the next step
```

### Step 2 — eng-api-and-interface-design

**Skill:** `eng-api-and-interface-design`  
**Action:** Server actions / API routes contract.

```text
1. Invoke skill: eng-api-and-interface-design
2. Server actions / API routes contract.
3. Verify the output before proceeding to the next step
```

### Step 3 — cf-frontend-design

**Skill:** `cf-frontend-design`  
**Action:** UI with design tokens + responsive.

```text
1. Invoke skill: cf-frontend-design
2. UI with design tokens + responsive.
3. Verify the output before proceeding to the next step
```

### Step 4 — web-performance-optimization

**Skill:** `web-performance-optimization`  
**Action:** LCP/INP optimization and caching.

```text
1. Invoke skill: web-performance-optimization
2. LCP/INP optimization and caching.
3. Verify the output before proceeding to the next step
```

### Step 5 — web-ci-cd

**Skill:** `web-ci-cd`  
**Action:** CI/CD pipeline to preview/prod.

```text
1. Invoke skill: web-ci-cd
2. CI/CD pipeline to preview/prod.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (web-nextjs-development): output verified
- [ ] Step 2 (eng-api-and-interface-design): output verified
- [ ] Step 3 (cf-frontend-design): output verified
- [ ] Step 4 (web-performance-optimization): output verified
- [ ] Step 5 (web-ci-cd): output verified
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
- Use `get_workflow("nextjs-app-build")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

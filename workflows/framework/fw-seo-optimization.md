# Workflow: Fw Seo Optimization

**Category:** `framework`  
**Slug:** `fw-seo-optimization`

## Purpose

Framework-style SEO optimization: Schema.org, sitemap, robots.txt, Open Graph, Core Web Vitals.

## Keywords

`seo`, `schema`, `sitemap`, `open-graph`, `framework`

## Trigger

Run this workflow when:
- The task matches: seo, schema, sitemap
- A framework-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — web-web-research

**Skill:** `web-web-research`  
**Action:** Research latest SEO best practices and techniques.

```text
1. Invoke skill: web-web-research
2. Research latest SEO best practices and techniques.
3. Verify the output before proceeding to the next step
```

### Step 2 — web-frontend-seo

**Skill:** `web-frontend-seo`  
**Action:** Implement Schema.org structured data, sitemaps, robots.txt, Open Graph, Core Web Vitals.

```text
1. Invoke skill: web-frontend-seo
2. Implement Schema.org structured data, sitemaps, robots.txt, Open Graph, Core Web Vitals.
3. Verify the output before proceeding to the next step
```

### Step 3 — web-performance-optimization

**Skill:** `web-performance-optimization`  
**Action:** Optimize Core Web Vitals as ranking signals.

```text
1. Invoke skill: web-performance-optimization
2. Optimize Core Web Vitals as ranking signals.
3. Verify the output before proceeding to the next step
```

### Step 4 — dev-verification-before-completion

**Skill:** `dev-verification-before-completion`  
**Action:** Verify SEO with Lighthouse and search console.

```text
1. Invoke skill: dev-verification-before-completion
2. Verify SEO with Lighthouse and search console.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (web-web-research): output verified
- [ ] Step 2 (web-frontend-seo): output verified
- [ ] Step 3 (web-performance-optimization): output verified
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

- This workflow belongs to the **framework** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("fw-seo-optimization")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

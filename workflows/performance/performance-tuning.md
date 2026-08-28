# Workflow: Performance Tuning

**Category:** `performance`  
**Slug:** `performance-tuning`

## Purpose

Tune performance: profile, optimize hot paths, cache, verify.

## Keywords

`performance`, `caching`, `optimization`, `profiling`

## Trigger

Run this workflow when:
- The task matches: performance, caching, optimization
- A performance-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — eng-performance-optimization

**Skill:** `eng-performance-optimization`  
**Action:** Profile + identify bottlenecks.

```text
1. Invoke skill: eng-performance-optimization
2. Profile + identify bottlenecks.
3. Verify the output before proceeding to the next step
```

### Step 2 — redis-caching

**Skill:** `redis-caching`  
**Action:** Cache strategy + invalidation.

```text
1. Invoke skill: redis-caching
2. Cache strategy + invalidation.
3. Verify the output before proceeding to the next step
```

### Step 3 — sql-schema-design

**Skill:** `sql-schema-design`  
**Action:** Query/index optimization.

```text
1. Invoke skill: sql-schema-design
2. Query/index optimization.
3. Verify the output before proceeding to the next step
```

### Step 4 — web-performance-optimization

**Skill:** `web-performance-optimization`  
**Action:** Frontend budgets + Core Web Vitals.

```text
1. Invoke skill: web-performance-optimization
2. Frontend budgets + Core Web Vitals.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** Regression benchmarks.

```text
1. Invoke skill: eng-test-driven-development
2. Regression benchmarks.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (eng-performance-optimization): output verified
- [ ] Step 2 (redis-caching): output verified
- [ ] Step 3 (sql-schema-design): output verified
- [ ] Step 4 (web-performance-optimization): output verified
- [ ] Step 5 (eng-test-driven-development): output verified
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

- This workflow belongs to the **performance** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("performance-tuning")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

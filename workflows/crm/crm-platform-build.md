# Workflow: Crm Platform Build

**Category:** `crm`  
**Slug:** `crm-platform-build`

## Purpose

Build a CRM: contacts, leads, pipeline, campaigns, support.

## Keywords

`crm`, `leads`, `pipeline`, `campaigns`

## Trigger

Run this workflow when:
- The task matches: crm, leads, pipeline
- A crm-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — eng-spec-driven-development

**Skill:** `eng-spec-driven-development`  
**Action:** Spec contacts, leads, pipeline, campaigns.

```text
1. Invoke skill: eng-spec-driven-development
2. Spec contacts, leads, pipeline, campaigns.
3. Verify the output before proceeding to the next step
```

### Step 2 — sql-schema-design

**Skill:** `sql-schema-design`  
**Action:** Schema: contacts, leads, opportunities, activities.

```text
1. Invoke skill: sql-schema-design
2. Schema: contacts, leads, opportunities, activities.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-api-and-interface-design

**Skill:** `eng-api-and-interface-design`  
**Action:** CRM API + webhook sync.

```text
1. Invoke skill: eng-api-and-interface-design
2. CRM API + webhook sync.
3. Verify the output before proceeding to the next step
```

### Step 4 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** TDD lead scoring and pipeline math.

```text
1. Invoke skill: eng-test-driven-development
2. TDD lead scoring and pipeline math.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-performance-optimization

**Skill:** `eng-performance-optimization`  
**Action:** Indexes + query optimization for lists.

```text
1. Invoke skill: eng-performance-optimization
2. Indexes + query optimization for lists.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (eng-spec-driven-development): output verified
- [ ] Step 2 (sql-schema-design): output verified
- [ ] Step 3 (eng-api-and-interface-design): output verified
- [ ] Step 4 (eng-test-driven-development): output verified
- [ ] Step 5 (eng-performance-optimization): output verified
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

- This workflow belongs to the **crm** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("crm-platform-build")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

# Workflow: Erp Implementation

**Category:** `erp`  
**Slug:** `erp-implementation`

## Purpose

Implement ERP modules: inventory, procurement, manufacturing, finance.

## Keywords

`erp`, `inventory`, `procurement`, `manufacturing`

## Trigger

Run this workflow when:
- The task matches: erp, inventory, procurement
- A erp-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — eng-spec-driven-development

**Skill:** `eng-spec-driven-development`  
**Action:** Scope modules: inventory, PO, MRP, GL.

```text
1. Invoke skill: eng-spec-driven-development
2. Scope modules: inventory, PO, MRP, GL.
3. Verify the output before proceeding to the next step
```

### Step 2 — sql-schema-design

**Skill:** `sql-schema-design`  
**Action:** Schema: items, warehouses, POs, BOM, GL.

```text
1. Invoke skill: sql-schema-design
2. Schema: items, warehouses, POs, BOM, GL.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-api-and-interface-design

**Skill:** `eng-api-and-interface-design`  
**Action:** Module APIs + integration contracts.

```text
1. Invoke skill: eng-api-and-interface-design
2. Module APIs + integration contracts.
3. Verify the output before proceeding to the next step
```

### Step 4 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** TDD reorder logic and 3-way match.

```text
1. Invoke skill: eng-test-driven-development
2. TDD reorder logic and 3-way match.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-incremental-implementation

**Skill:** `eng-incremental-implementation`  
**Action:** Roll out module by module.

```text
1. Invoke skill: eng-incremental-implementation
2. Roll out module by module.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (eng-spec-driven-development): output verified
- [ ] Step 2 (sql-schema-design): output verified
- [ ] Step 3 (eng-api-and-interface-design): output verified
- [ ] Step 4 (eng-test-driven-development): output verified
- [ ] Step 5 (eng-incremental-implementation): output verified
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

- This workflow belongs to the **erp** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("erp-implementation")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

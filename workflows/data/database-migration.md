# Workflow: Database Migration

**Category:** `data`  
**Slug:** `database-migration`

## Purpose

Migrate a database between engines safely.

## Keywords

`migration`, `database`, `schema`

## Trigger

Run this workflow when:
- The task matches: migration, database, schema
- A data-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — sql-schema-design

**Skill:** `sql-schema-design`  
**Action:** Map the schema and types.

```text
1. Invoke skill: sql-schema-design
2. Map the schema and types.
3. Verify the output before proceeding to the next step
```

### Step 2 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** Write verification queries first.

```text
1. Invoke skill: eng-test-driven-development
2. Write verification queries first.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-incremental-implementation

**Skill:** `eng-incremental-implementation`  
**Action:** Migrate in batches with rollback.

```text
1. Invoke skill: eng-incremental-implementation
2. Migrate in batches with rollback.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (sql-schema-design): output verified
- [ ] Step 2 (eng-test-driven-development): output verified
- [ ] Step 3 (eng-incremental-implementation): output verified
- [ ] All steps completed successfully
- [ ] Final deliverable meets acceptance criteria

## Agent Usage

```text
1. Agent receives a task matching this workflow.
2. Follow steps 1-3 in order, loading each skill.
3. Execute each skill's instructions before moving to the next step.
4. Check quality gates before declaring done.
```

## Relationship to Other Workflows

- This workflow belongs to the **data** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("database-migration")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

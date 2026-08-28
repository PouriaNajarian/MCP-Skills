# Workflow: Itsm Platform Build

**Category:** `it-service-management`  
**Slug:** `itsm-platform-build`

## Purpose

Build an ITSM platform: incident/problem/change, service desk, SLA.

## Keywords

`itsm`, `itil`, `incidents`, `service desk`, `sla`

## Trigger

Run this workflow when:
- The task matches: itsm, itil, incidents
- A it-service-management-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — eng-spec-driven-development

**Skill:** `eng-spec-driven-development`  
**Action:** Spec incident, problem, change, request flows.

```text
1. Invoke skill: eng-spec-driven-development
2. Spec incident, problem, change, request flows.
3. Verify the output before proceeding to the next step
```

### Step 2 — sql-schema-design

**Skill:** `sql-schema-design`  
**Action:** Schema: tickets, CMDB, SLAs, escalations.

```text
1. Invoke skill: sql-schema-design
2. Schema: tickets, CMDB, SLAs, escalations.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-api-and-interface-design

**Skill:** `eng-api-and-interface-design`  
**Action:** Ticket lifecycle + webhook APIs.

```text
1. Invoke skill: eng-api-and-interface-design
2. Ticket lifecycle + webhook APIs.
3. Verify the output before proceeding to the next step
```

### Step 4 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** TDD SLA timers and escalation logic.

```text
1. Invoke skill: eng-test-driven-development
2. TDD SLA timers and escalation logic.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-observability-and-instrumentation

**Skill:** `eng-observability-and-instrumentation`  
**Action:** SLA breach + MTTR dashboards.

```text
1. Invoke skill: eng-observability-and-instrumentation
2. SLA breach + MTTR dashboards.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (eng-spec-driven-development): output verified
- [ ] Step 2 (sql-schema-design): output verified
- [ ] Step 3 (eng-api-and-interface-design): output verified
- [ ] Step 4 (eng-test-driven-development): output verified
- [ ] Step 5 (eng-observability-and-instrumentation): output verified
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

- This workflow belongs to the **it-service-management** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("itsm-platform-build")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

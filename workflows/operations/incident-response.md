# Workflow: Incident Response

**Category:** `operations`  
**Slug:** `incident-response`

## Purpose

Respond to a production incident systematically.

## Keywords

`incident`, `production`, `oncall`

## Trigger

Run this workflow when:
- The task matches: incident, production, oncall
- A operations-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — dev-systematic-debugging

**Skill:** `dev-systematic-debugging`  
**Action:** Reproduce and isolate.

```text
1. Invoke skill: dev-systematic-debugging
2. Reproduce and isolate.
3. Verify the output before proceeding to the next step
```

### Step 2 — diagnosing-bugs

**Skill:** `diagnosing-bugs`  
**Action:** Find root cause.

```text
1. Invoke skill: diagnosing-bugs
2. Find root cause.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-observability-and-instrumentation

**Skill:** `eng-observability-and-instrumentation`  
**Action:** Instrument and monitor the fix.

```text
1. Invoke skill: eng-observability-and-instrumentation
2. Instrument and monitor the fix.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (dev-systematic-debugging): output verified
- [ ] Step 2 (diagnosing-bugs): output verified
- [ ] Step 3 (eng-observability-and-instrumentation): output verified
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

- This workflow belongs to the **operations** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("incident-response")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

# Workflow: Production Incident Response

**Category:** `operations`  
**Slug:** `production-incident-response`

## Purpose

Respond to a production incident: triage, RCA, fix, postmortem.

## Keywords

`incident`, `rca`, `postmortem`, `production`

## Trigger

Run this workflow when:
- The task matches: incident, rca, postmortem
- A operations-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — dev-systematic-debugging

**Skill:** `dev-systematic-debugging`  
**Action:** Reproduce, isolate, hypotheses.

```text
1. Invoke skill: dev-systematic-debugging
2. Reproduce, isolate, hypotheses.
3. Verify the output before proceeding to the next step
```

### Step 2 — diagnosing-bugs

**Skill:** `diagnosing-bugs`  
**Action:** Root cause with evidence.

```text
1. Invoke skill: diagnosing-bugs
2. Root cause with evidence.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-observability-and-instrumentation

**Skill:** `eng-observability-and-instrumentation`  
**Action:** Add metrics/logs for the fix.

```text
1. Invoke skill: eng-observability-and-instrumentation
2. Add metrics/logs for the fix.
3. Verify the output before proceeding to the next step
```

### Step 4 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** Regression test for the bug.

```text
1. Invoke skill: eng-test-driven-development
2. Regression test for the bug.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-documentation-and-adrs

**Skill:** `eng-documentation-and-adrs`  
**Action:** Postmortem + action items.

```text
1. Invoke skill: eng-documentation-and-adrs
2. Postmortem + action items.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (dev-systematic-debugging): output verified
- [ ] Step 2 (diagnosing-bugs): output verified
- [ ] Step 3 (eng-observability-and-instrumentation): output verified
- [ ] Step 4 (eng-test-driven-development): output verified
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

- This workflow belongs to the **operations** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("production-incident-response")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

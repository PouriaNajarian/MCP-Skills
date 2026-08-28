# Workflow: It Governance Program

**Category:** `it-governance`  
**Slug:** `it-governance-program`

## Purpose

Establish COBIT/ITIL-aligned IT governance: risk, compliance, portfolio.

## Keywords

`cobit`, `itil`, `governance`, `compliance`, `risk`

## Trigger

Run this workflow when:
- The task matches: cobit, itil, governance
- A it-governance-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — eng-spec-driven-development

**Skill:** `eng-spec-driven-development`  
**Action:** Define governance scope (EDM/APO/BAI/DSS/MEA).

```text
1. Invoke skill: eng-spec-driven-development
2. Define governance scope (EDM/APO/BAI/DSS/MEA).
3. Verify the output before proceeding to the next step
```

### Step 2 — eng-security-and-hardening

**Skill:** `eng-security-and-hardening`  
**Action:** Map controls to ISO 27001 + COBIT.

```text
1. Invoke skill: eng-security-and-hardening
2. Map controls to ISO 27001 + COBIT.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-documentation-and-adrs

**Skill:** `eng-documentation-and-adrs`  
**Action:** Document policies, RACI, metrics.

```text
1. Invoke skill: eng-documentation-and-adrs
2. Document policies, RACI, metrics.
3. Verify the output before proceeding to the next step
```

### Step 4 — eng-observability-and-instrumentation

**Skill:** `eng-observability-and-instrumentation`  
**Action:** KPI/control evidence dashboards.

```text
1. Invoke skill: eng-observability-and-instrumentation
2. KPI/control evidence dashboards.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-code-review-and-quality

**Skill:** `eng-code-review-and-quality`  
**Action:** Audit readiness review.

```text
1. Invoke skill: eng-code-review-and-quality
2. Audit readiness review.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (eng-spec-driven-development): output verified
- [ ] Step 2 (eng-security-and-hardening): output verified
- [ ] Step 3 (eng-documentation-and-adrs): output verified
- [ ] Step 4 (eng-observability-and-instrumentation): output verified
- [ ] Step 5 (eng-code-review-and-quality): output verified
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

- This workflow belongs to the **it-governance** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("it-governance-program")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

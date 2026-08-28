# Workflow: Fintech Payments Build

**Category:** `finance`  
**Slug:** `fintech-payments-build`

## Purpose

Build a payments platform: merchant onboarding, payouts, split payments.

## Keywords

`fintech`, `payments`, `payouts`, `merchants`

## Trigger

Run this workflow when:
- The task matches: fintech, payments, payouts
- A finance-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — eng-spec-driven-development

**Skill:** `eng-spec-driven-development`  
**Action:** Spec merchants, fees, payouts.

```text
1. Invoke skill: eng-spec-driven-development
2. Spec merchants, fees, payouts.
3. Verify the output before proceeding to the next step
```

### Step 2 — stripe-stripe-best-practices

**Skill:** `stripe-stripe-best-practices`  
**Action:** Connect onboarding + split payments.

```text
1. Invoke skill: stripe-stripe-best-practices
2. Connect onboarding + split payments.
3. Verify the output before proceeding to the next step
```

### Step 3 — sql-schema-design

**Skill:** `sql-schema-design`  
**Action:** Schema: merchants, balances, payout batches.

```text
1. Invoke skill: sql-schema-design
2. Schema: merchants, balances, payout batches.
3. Verify the output before proceeding to the next step
```

### Step 4 — eng-api-and-interface-design

**Skill:** `eng-api-and-interface-design`  
**Action:** Payment/refund/payout APIs.

```text
1. Invoke skill: eng-api-and-interface-design
2. Payment/refund/payout APIs.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** TDD fee and reconciliation logic.

```text
1. Invoke skill: eng-test-driven-development
2. TDD fee and reconciliation logic.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (eng-spec-driven-development): output verified
- [ ] Step 2 (stripe-stripe-best-practices): output verified
- [ ] Step 3 (sql-schema-design): output verified
- [ ] Step 4 (eng-api-and-interface-design): output verified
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

- This workflow belongs to the **finance** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("fintech-payments-build")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

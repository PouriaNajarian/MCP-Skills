# Workflow: Marketplace Build

**Category:** `ecommerce`  
**Slug:** `marketplace-build`

## Purpose

Build a multi-vendor marketplace with seller onboarding, commissions and payouts.

## Keywords

`marketplace`, `sellers`, `commissions`, `payouts`

## Trigger

Run this workflow when:
- The task matches: marketplace, sellers, commissions
- A ecommerce-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — eng-spec-driven-development

**Skill:** `eng-spec-driven-development`  
**Action:** Spec seller/vendor model and commission rules.

```text
1. Invoke skill: eng-spec-driven-development
2. Spec seller/vendor model and commission rules.
3. Verify the output before proceeding to the next step
```

### Step 2 — sql-schema-design

**Skill:** `sql-schema-design`  
**Action:** Schema: sellers, listings, orders, payouts.

```text
1. Invoke skill: sql-schema-design
2. Schema: sellers, listings, orders, payouts.
3. Verify the output before proceeding to the next step
```

### Step 3 — stripe-stripe-best-practices

**Skill:** `stripe-stripe-best-practices`  
**Action:** Connect-style split payments and payouts.

```text
1. Invoke skill: stripe-stripe-best-practices
2. Connect-style split payments and payouts.
3. Verify the output before proceeding to the next step
```

### Step 4 — eng-security-and-hardening

**Skill:** `eng-security-and-hardening`  
**Action:** Secure seller onboarding and KYC data.

```text
1. Invoke skill: eng-security-and-hardening
2. Secure seller onboarding and KYC data.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** TDD commission math and payout flows.

```text
1. Invoke skill: eng-test-driven-development
2. TDD commission math and payout flows.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (eng-spec-driven-development): output verified
- [ ] Step 2 (sql-schema-design): output verified
- [ ] Step 3 (stripe-stripe-best-practices): output verified
- [ ] Step 4 (eng-security-and-hardening): output verified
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

- This workflow belongs to the **ecommerce** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("marketplace-build")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

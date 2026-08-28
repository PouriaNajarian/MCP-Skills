# Workflow: Ecommerce Build

**Category:** `ecommerce`  
**Slug:** `ecommerce-build`

## Purpose

Build an ecommerce platform: catalog, basket, checkout, payments and orders.

## Keywords

`ecommerce`, `basket`, `checkout`, `catalog`, `orders`

## Trigger

Run this workflow when:
- The task matches: ecommerce, basket, checkout
- A ecommerce-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — eng-spec-driven-development

**Skill:** `eng-spec-driven-development`  
**Action:** Spec the MVP: catalog, basket, checkout, orders.

```text
1. Invoke skill: eng-spec-driven-development
2. Spec the MVP: catalog, basket, checkout, orders.
3. Verify the output before proceeding to the next step
```

### Step 2 — sql-schema-design

**Skill:** `sql-schema-design`  
**Action:** Design product/order/cart schema with indexes.

```text
1. Invoke skill: sql-schema-design
2. Design product/order/cart schema with indexes.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-api-and-interface-design

**Skill:** `eng-api-and-interface-design`  
**Action:** Design cart/checkout REST API contract.

```text
1. Invoke skill: eng-api-and-interface-design
2. Design cart/checkout REST API contract.
3. Verify the output before proceeding to the next step
```

### Step 4 — stripe-stripe-best-practices

**Skill:** `stripe-stripe-best-practices`  
**Action:** Integrate Stripe Checkout + webhooks.

```text
1. Invoke skill: stripe-stripe-best-practices
2. Integrate Stripe Checkout + webhooks.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** TDD the cart and checkout logic.

```text
1. Invoke skill: eng-test-driven-development
2. TDD the cart and checkout logic.
3. Verify the output before proceeding to the next step
```

### Step 6 — e2e-testing

**Skill:** `e2e-testing`  
**Action:** E2E the purchase flow with test cards.

```text
1. Invoke skill: e2e-testing
2. E2E the purchase flow with test cards.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (eng-spec-driven-development): output verified
- [ ] Step 2 (sql-schema-design): output verified
- [ ] Step 3 (eng-api-and-interface-design): output verified
- [ ] Step 4 (stripe-stripe-best-practices): output verified
- [ ] Step 5 (eng-test-driven-development): output verified
- [ ] Step 6 (e2e-testing): output verified
- [ ] All steps completed successfully
- [ ] Final deliverable meets acceptance criteria

## Agent Usage

```text
1. Agent receives a task matching this workflow.
2. Follow steps 1-6 in order, loading each skill.
3. Execute each skill's instructions before moving to the next step.
4. Check quality gates before declaring done.
```

## Relationship to Other Workflows

- This workflow belongs to the **ecommerce** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("ecommerce-build")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

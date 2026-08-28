# Workflow: Fw Ecommerce Setup

**Category:** `framework`  
**Slug:** `fw-ecommerce-setup`

## Purpose

Framework-style ecommerce setup: product catalog, cart, checkout, orders, shadcn/ui storefront.

## Keywords

`ecommerce`, `catalog`, `cart`, `checkout`, `framework`

## Trigger

Run this workflow when:
- The task matches: ecommerce, catalog, cart
- A framework-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — web-web-research

**Skill:** `web-web-research`  
**Action:** Research latest ecommerce patterns and tools.

```text
1. Invoke skill: web-web-research
2. Research latest ecommerce patterns and tools.
3. Verify the output before proceeding to the next step
```

### Step 2 — eng-spec-driven-development

**Skill:** `eng-spec-driven-development`  
**Action:** Spec the MVP: catalog, cart, checkout, orders.

```text
1. Invoke skill: eng-spec-driven-development
2. Spec the MVP: catalog, cart, checkout, orders.
3. Verify the output before proceeding to the next step
```

### Step 3 — ecom-ecommerce-setup

**Skill:** `ecom-ecommerce-setup`  
**Action:** Set up ecommerce features on Cloudflare Workers + Next.js + D1.

```text
1. Invoke skill: ecom-ecommerce-setup
2. Set up ecommerce features on Cloudflare Workers + Next.js + D1.
3. Verify the output before proceeding to the next step
```

### Step 4 — ecom-logto-authentication

**Skill:** `ecom-logto-authentication`  
**Action:** Integrate Logto OIDC/OAuth2 authentication.

```text
1. Invoke skill: ecom-logto-authentication
2. Integrate Logto OIDC/OAuth2 authentication.
3. Verify the output before proceeding to the next step
```

### Step 5 — stripe-stripe-best-practices

**Skill:** `stripe-stripe-best-practices`  
**Action:** Integrate Stripe Checkout + webhooks.

```text
1. Invoke skill: stripe-stripe-best-practices
2. Integrate Stripe Checkout + webhooks.
3. Verify the output before proceeding to the next step
```

### Step 6 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** TDD the cart and checkout logic.

```text
1. Invoke skill: eng-test-driven-development
2. TDD the cart and checkout logic.
3. Verify the output before proceeding to the next step
```

### Step 7 — e2e-testing

**Skill:** `e2e-testing`  
**Action:** E2E the purchase flow with test cards.

```text
1. Invoke skill: e2e-testing
2. E2E the purchase flow with test cards.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (web-web-research): output verified
- [ ] Step 2 (eng-spec-driven-development): output verified
- [ ] Step 3 (ecom-ecommerce-setup): output verified
- [ ] Step 4 (ecom-logto-authentication): output verified
- [ ] Step 5 (stripe-stripe-best-practices): output verified
- [ ] Step 6 (eng-test-driven-development): output verified
- [ ] Step 7 (e2e-testing): output verified
- [ ] All steps completed successfully
- [ ] Final deliverable meets acceptance criteria

## Agent Usage

```text
1. Agent receives a task matching this workflow.
2. Follow steps 1-7 in order, loading each skill.
3. Execute each skill's instructions before moving to the next step.
4. Check quality gates before declaring done.
```

## Relationship to Other Workflows

- This workflow belongs to the **framework** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("fw-ecommerce-setup")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

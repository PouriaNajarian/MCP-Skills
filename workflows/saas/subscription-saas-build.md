# Workflow: Subscription Saas Build

**Category:** `saas`  
**Slug:** `subscription-saas-build`

## Purpose

Build a subscription SaaS with plans, billing, auth and usage metering.

## Keywords

`saas`, `subscriptions`, `billing`, `metering`

## Trigger

Run this workflow when:
- The task matches: saas, subscriptions, billing
- A saas-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — eng-spec-driven-development

**Skill:** `eng-spec-driven-development`  
**Action:** Spec plans, entitlements and metering.

```text
1. Invoke skill: eng-spec-driven-development
2. Spec plans, entitlements and metering.
3. Verify the output before proceeding to the next step
```

### Step 2 — eng-api-and-interface-design

**Skill:** `eng-api-and-interface-design`  
**Action:** Design auth + billing API surface.

```text
1. Invoke skill: eng-api-and-interface-design
2. Design auth + billing API surface.
3. Verify the output before proceeding to the next step
```

### Step 3 — stripe-stripe-best-practices

**Skill:** `stripe-stripe-best-practices`  
**Action:** Subscriptions, invoices, webhook handling.

```text
1. Invoke skill: stripe-stripe-best-practices
2. Subscriptions, invoices, webhook handling.
3. Verify the output before proceeding to the next step
```

### Step 4 — eng-security-and-hardening

**Skill:** `eng-security-and-hardening`  
**Action:** RBAC, tenant isolation, secret handling.

```text
1. Invoke skill: eng-security-and-hardening
2. RBAC, tenant isolation, secret handling.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-observability-and-instrumentation

**Skill:** `eng-observability-and-instrumentation`  
**Action:** Usage metering + billing alerts.

```text
1. Invoke skill: eng-observability-and-instrumentation
2. Usage metering + billing alerts.
3. Verify the output before proceeding to the next step
```

### Step 6 — eng-shipping-and-launch

**Skill:** `eng-shipping-and-launch`  
**Action:** Launch checklist and rollback plan.

```text
1. Invoke skill: eng-shipping-and-launch
2. Launch checklist and rollback plan.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (eng-spec-driven-development): output verified
- [ ] Step 2 (eng-api-and-interface-design): output verified
- [ ] Step 3 (stripe-stripe-best-practices): output verified
- [ ] Step 4 (eng-security-and-hardening): output verified
- [ ] Step 5 (eng-observability-and-instrumentation): output verified
- [ ] Step 6 (eng-shipping-and-launch): output verified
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

- This workflow belongs to the **saas** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("subscription-saas-build")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

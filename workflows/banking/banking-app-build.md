# Workflow: Banking App Build

**Category:** `banking`  
**Slug:** `banking-app-build`

## Purpose

Build a banking app: accounts, cards, transfers, KYC/AML and fraud.

## Keywords

`banking`, `accounts`, `cards`, `transfers`, `kyc`, `fraud`

## Trigger

Run this workflow when:
- The task matches: banking, accounts, cards
- A banking-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — eng-spec-driven-development

**Skill:** `eng-spec-driven-development`  
**Action:** Spec accounts, cards, transfers, KYC.

```text
1. Invoke skill: eng-spec-driven-development
2. Spec accounts, cards, transfers, KYC.
3. Verify the output before proceeding to the next step
```

### Step 2 — sql-schema-design

**Skill:** `sql-schema-design`  
**Action:** Schema: accounts, ledger, cards, beneficiaries.

```text
1. Invoke skill: sql-schema-design
2. Schema: accounts, ledger, cards, beneficiaries.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-security-and-hardening

**Skill:** `eng-security-and-hardening`  
**Action:** KYC/AML, PSD2 SCA, session security.

```text
1. Invoke skill: eng-security-and-hardening
2. KYC/AML, PSD2 SCA, session security.
3. Verify the output before proceeding to the next step
```

### Step 4 — eng-api-and-interface-design

**Skill:** `eng-api-and-interface-design`  
**Action:** Payment initiation and status APIs.

```text
1. Invoke skill: eng-api-and-interface-design
2. Payment initiation and status APIs.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** TDD transfer and ledger double-entry logic.

```text
1. Invoke skill: eng-test-driven-development
2. TDD transfer and ledger double-entry logic.
3. Verify the output before proceeding to the next step
```

### Step 6 — eng-observability-and-instrumentation

**Skill:** `eng-observability-and-instrumentation`  
**Action:** Fraud rules and reconciliation alerts.

```text
1. Invoke skill: eng-observability-and-instrumentation
2. Fraud rules and reconciliation alerts.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (eng-spec-driven-development): output verified
- [ ] Step 2 (sql-schema-design): output verified
- [ ] Step 3 (eng-security-and-hardening): output verified
- [ ] Step 4 (eng-api-and-interface-design): output verified
- [ ] Step 5 (eng-test-driven-development): output verified
- [ ] Step 6 (eng-observability-and-instrumentation): output verified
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

- This workflow belongs to the **banking** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("banking-app-build")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

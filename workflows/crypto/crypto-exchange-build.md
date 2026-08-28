# Workflow: Crypto Exchange Build

**Category:** `crypto`  
**Slug:** `crypto-exchange-build`

## Purpose

Build a crypto exchange: order book, wallets, KYC and market data.

## Keywords

`crypto`, `exchange`, `order book`, `wallets`, `kyc`

## Trigger

Run this workflow when:
- The task matches: crypto, exchange, order book
- A crypto-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — eng-spec-driven-development

**Skill:** `eng-spec-driven-development`  
**Action:** Spec trading, wallet and KYC scope.

```text
1. Invoke skill: eng-spec-driven-development
2. Spec trading, wallet and KYC scope.
3. Verify the output before proceeding to the next step
```

### Step 2 — sql-schema-design

**Skill:** `sql-schema-design`  
**Action:** Schema: accounts, orders, balances, ledger.

```text
1. Invoke skill: sql-schema-design
2. Schema: accounts, orders, balances, ledger.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-api-and-interface-design

**Skill:** `eng-api-and-interface-design`  
**Action:** Order placement and market data APIs.

```text
1. Invoke skill: eng-api-and-interface-design
2. Order placement and market data APIs.
3. Verify the output before proceeding to the next step
```

### Step 4 — eng-security-and-hardening

**Skill:** `eng-security-and-hardening`  
**Action:** Hot/cold wallet custody, withdrawal whitelisting.

```text
1. Invoke skill: eng-security-and-hardening
2. Hot/cold wallet custody, withdrawal whitelisting.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** TDD order matching and balance logic.

```text
1. Invoke skill: eng-test-driven-development
2. TDD order matching and balance logic.
3. Verify the output before proceeding to the next step
```

### Step 6 — eng-observability-and-instrumentation

**Skill:** `eng-observability-and-instrumentation`  
**Action:** Trade auditing and anomaly alerts.

```text
1. Invoke skill: eng-observability-and-instrumentation
2. Trade auditing and anomaly alerts.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (eng-spec-driven-development): output verified
- [ ] Step 2 (sql-schema-design): output verified
- [ ] Step 3 (eng-api-and-interface-design): output verified
- [ ] Step 4 (eng-security-and-hardening): output verified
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

- This workflow belongs to the **crypto** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("crypto-exchange-build")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

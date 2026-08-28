# Workflow: Defi Integration Build

**Category:** `crypto`  
**Slug:** `defi-integration-build`

## Purpose

Integrate DeFi: swaps, liquidity pools and smart-contract interactions.

## Keywords

`defi`, `swaps`, `liquidity`, `smart contracts`

## Trigger

Run this workflow when:
- The task matches: defi, swaps, liquidity
- A crypto-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — eng-spec-driven-development

**Skill:** `eng-spec-driven-development`  
**Action:** Spec swaps, pools, routing scope.

```text
1. Invoke skill: eng-spec-driven-development
2. Spec swaps, pools, routing scope.
3. Verify the output before proceeding to the next step
```

### Step 2 — eng-api-and-interface-design

**Skill:** `eng-api-and-interface-design`  
**Action:** Design quote/swap API with slippage params.

```text
1. Invoke skill: eng-api-and-interface-design
2. Design quote/swap API with slippage params.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-security-and-hardening

**Skill:** `eng-security-and-hardening`  
**Action:** Contract address allowlists and approval limits.

```text
1. Invoke skill: eng-security-and-hardening
2. Contract address allowlists and approval limits.
3. Verify the output before proceeding to the next step
```

### Step 4 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** TDD quote math and tx simulation.

```text
1. Invoke skill: eng-test-driven-development
2. TDD quote math and tx simulation.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-observability-and-instrumentation

**Skill:** `eng-observability-and-instrumentation`  
**Action:** Monitor tx failures and gas.

```text
1. Invoke skill: eng-observability-and-instrumentation
2. Monitor tx failures and gas.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (eng-spec-driven-development): output verified
- [ ] Step 2 (eng-api-and-interface-design): output verified
- [ ] Step 3 (eng-security-and-hardening): output verified
- [ ] Step 4 (eng-test-driven-development): output verified
- [ ] Step 5 (eng-observability-and-instrumentation): output verified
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

- This workflow belongs to the **crypto** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("defi-integration-build")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

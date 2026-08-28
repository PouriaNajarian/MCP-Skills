# Workflow: Fw Token Reduction Setup

**Category:** `framework`  
**Slug:** `fw-token-reduction-setup`

## Purpose

Framework-style full token reduction setup: headroom proxy + ponytail + graphify + obsidian.

## Keywords

`token-reduction`, `headroom`, `ponytail`, `graphify`, `obsidian`, `framework`

## Trigger

Run this workflow when:
- The task matches: token-reduction, headroom, ponytail
- A framework-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — web-web-research

**Skill:** `web-web-research`  
**Action:** Research latest token reduction techniques and tools.

```text
1. Invoke skill: web-web-research
2. Research latest token reduction techniques and tools.
3. Verify the output before proceeding to the next step
```

### Step 2 — eng-context-engineering

**Skill:** `eng-context-engineering`  
**Action:** Start the headroom proxy for input token reduction.

```text
1. Invoke skill: eng-context-engineering
2. Start the headroom proxy for input token reduction.
3. Verify the output before proceeding to the next step
```

### Step 3 — dev-verification-before-completion

**Skill:** `dev-verification-before-completion`  
**Action:** Verify ponytail output token reduction is active via AGENTS.md.

```text
1. Invoke skill: dev-verification-before-completion
2. Verify ponytail output token reduction is active via AGENTS.md.
3. Verify the output before proceeding to the next step
```

### Step 4 — eng-documentation-and-adrs

**Skill:** `eng-documentation-and-adrs`  
**Action:** Set up Graphify codebase knowledge graph and Obsidian knowledge graph.

```text
1. Invoke skill: eng-documentation-and-adrs
2. Set up Graphify codebase knowledge graph and Obsidian knowledge graph.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (web-web-research): output verified
- [ ] Step 2 (eng-context-engineering): output verified
- [ ] Step 3 (dev-verification-before-completion): output verified
- [ ] Step 4 (eng-documentation-and-adrs): output verified
- [ ] All steps completed successfully
- [ ] Final deliverable meets acceptance criteria

## Agent Usage

```text
1. Agent receives a task matching this workflow.
2. Follow steps 1-4 in order, loading each skill.
3. Execute each skill's instructions before moving to the next step.
4. Check quality gates before declaring done.
```

## Relationship to Other Workflows

- This workflow belongs to the **framework** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("fw-token-reduction-setup")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

# Workflow: Prompt Engineering Workflow

**Category:** `ai`  
**Slug:** `prompt-engineering-workflow`

## Purpose

Design, evaluate, and refine prompts for an AI feature.

## Keywords

`prompt`, `llm`, `evaluation`, `guardrails`

## Trigger

Run this workflow when:
- The task matches: prompt, llm, evaluation
- A ai-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — claude-claude-api

**Skill:** `claude-claude-api`  
**Action:** Design prompts with clear role, task, constraints, output format.

```text
1. Invoke skill: claude-claude-api
2. Design prompts with clear role, task, constraints, output format.
3. Verify the output before proceeding to the next step
```

### Step 2 — google-gemini-api

**Skill:** `google-gemini-api`  
**Action:** Compare behavior across providers where relevant.

```text
1. Invoke skill: google-gemini-api
2. Compare behavior across providers where relevant.
3. Verify the output before proceeding to the next step
```

### Step 3 — ml-model-evaluation

**Skill:** `ml-model-evaluation`  
**Action:** Build a small eval set; measure before/after changes.

```text
1. Invoke skill: ml-model-evaluation
2. Build a small eval set; measure before/after changes.
3. Verify the output before proceeding to the next step
```

### Step 4 — dev-verification-before-completion

**Skill:** `dev-verification-before-completion`  
**Action:** Test edge cases: injection, off-topic, refusal paths.

```text
1. Invoke skill: dev-verification-before-completion
2. Test edge cases: injection, off-topic, refusal paths.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (claude-claude-api): output verified
- [ ] Step 2 (google-gemini-api): output verified
- [ ] Step 3 (ml-model-evaluation): output verified
- [ ] Step 4 (dev-verification-before-completion): output verified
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

- This workflow belongs to the **ai** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("prompt-engineering-workflow")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

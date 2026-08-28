# Workflow: Ml Finetune Loop

**Category:** `ai`  
**Slug:** `ml-finetune-loop`

## Purpose

Fine-tune a small model with eval-driven iteration.

## Keywords

`ml`, `fine-tune`, `evaluation`

## Trigger

Run this workflow when:
- The task matches: ml, fine-tune, evaluation
- A ai-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — ml-fine-tuning

**Skill:** `ml-fine-tuning`  
**Action:** Prepare dataset and PEFT config.

```text
1. Invoke skill: ml-fine-tuning
2. Prepare dataset and PEFT config.
3. Verify the output before proceeding to the next step
```

### Step 2 — ml-model-evaluation

**Skill:** `ml-model-evaluation`  
**Action:** Define metrics and eval set.

```text
1. Invoke skill: ml-model-evaluation
2. Define metrics and eval set.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** Train-eval loop until target.

```text
1. Invoke skill: eng-test-driven-development
2. Train-eval loop until target.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (ml-fine-tuning): output verified
- [ ] Step 2 (ml-model-evaluation): output verified
- [ ] Step 3 (eng-test-driven-development): output verified
- [ ] All steps completed successfully
- [ ] Final deliverable meets acceptance criteria

## Agent Usage

```text
1. Agent receives a task matching this workflow.
2. Follow steps 1-3 in order, loading each skill.
3. Execute each skill's instructions before moving to the next step.
4. Check quality gates before declaring done.
```

## Relationship to Other Workflows

- This workflow belongs to the **ai** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("ml-finetune-loop")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

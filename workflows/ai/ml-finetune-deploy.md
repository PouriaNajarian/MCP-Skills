# Workflow: Ml Finetune Deploy

**Category:** `ai`  
**Slug:** `ml-finetune-deploy`

## Purpose

Fine-tune and deploy a small model: data, PEFT, eval, serving.

## Keywords

`fine-tune`, `peft`, `lora`, `deploy`, `eval`

## Trigger

Run this workflow when:
- The task matches: fine-tune, peft, lora
- A ai-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — ml-data-pipeline

**Skill:** `ml-data-pipeline`  
**Action:** Prepare + split + validate dataset.

```text
1. Invoke skill: ml-data-pipeline
2. Prepare + split + validate dataset.
3. Verify the output before proceeding to the next step
```

### Step 2 — ml-fine-tuning

**Skill:** `ml-fine-tuning`  
**Action:** PEFT/LoRA training run.

```text
1. Invoke skill: ml-fine-tuning
2. PEFT/LoRA training run.
3. Verify the output before proceeding to the next step
```

### Step 3 — ml-model-evaluation

**Skill:** `ml-model-evaluation`  
**Action:** Eval vs baseline on held-out set.

```text
1. Invoke skill: ml-model-evaluation
2. Eval vs baseline on held-out set.
3. Verify the output before proceeding to the next step
```

### Step 4 — eng-api-and-interface-design

**Skill:** `eng-api-and-interface-design`  
**Action:** Model serving API + batching.

```text
1. Invoke skill: eng-api-and-interface-design
2. Model serving API + batching.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-shipping-and-launch

**Skill:** `eng-shipping-and-launch`  
**Action:** Canary rollout + rollback.

```text
1. Invoke skill: eng-shipping-and-launch
2. Canary rollout + rollback.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (ml-data-pipeline): output verified
- [ ] Step 2 (ml-fine-tuning): output verified
- [ ] Step 3 (ml-model-evaluation): output verified
- [ ] Step 4 (eng-api-and-interface-design): output verified
- [ ] Step 5 (eng-shipping-and-launch): output verified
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

- This workflow belongs to the **ai** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("ml-finetune-deploy")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

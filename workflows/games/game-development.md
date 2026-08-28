# Workflow: Game Development

**Category:** `games`  
**Slug:** `game-development`

## Purpose

Build and package a 2D game for a target platform.

## Keywords

`game`, `pygame`, `2d`, `arcade`, `package`

## Trigger

Run this workflow when:
- The task matches: game, pygame, 2d
- A games-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — pygame-game-development

**Skill:** `pygame-game-development`  
**Action:** Set up game loop, sprites, input, collision.

```text
1. Invoke skill: pygame-game-development
2. Set up game loop, sprites, input, collision.
3. Verify the output before proceeding to the next step
```

### Step 2 — eng-test-driven-development

**Skill:** `eng-test-driven-development`  
**Action:** Test game logic (movement, scoring) separately from rendering.

```text
1. Invoke skill: eng-test-driven-development
2. Test game logic (movement, scoring) separately from rendering.
3. Verify the output before proceeding to the next step
```

### Step 3 — dev-writing-plans

**Skill:** `dev-writing-plans`  
**Action:** Deliver in ordered steps to a final build.

```text
1. Invoke skill: dev-writing-plans
2. Deliver in ordered steps to a final build.
3. Verify the output before proceeding to the next step
```

### Step 4 — dev-verification-before-completion

**Skill:** `dev-verification-before-completion`  
**Action:** Run the packaged binary and verify it works.

```text
1. Invoke skill: dev-verification-before-completion
2. Run the packaged binary and verify it works.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (pygame-game-development): output verified
- [ ] Step 2 (eng-test-driven-development): output verified
- [ ] Step 3 (dev-writing-plans): output verified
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

- This workflow belongs to the **games** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("game-development")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

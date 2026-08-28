# Workflow: Release Shipping

**Category:** `workflow`  
**Slug:** `release-shipping`

## Purpose

Cut a release: version, changelog, tag, publish.

## Keywords

`release`, `version`, `changelog`, `publish`, `tag`

## Trigger

Run this workflow when:
- The task matches: release, version, changelog
- A workflow-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — eng-git-workflow-and-versioning

**Skill:** `eng-git-workflow-and-versioning`  
**Action:** Choose the semantic version bump and branch strategy.

```text
1. Invoke skill: eng-git-workflow-and-versioning
2. Choose the semantic version bump and branch strategy.
3. Verify the output before proceeding to the next step
```

### Step 2 — claude-doc-coauthoring

**Skill:** `claude-doc-coauthoring`  
**Action:** Draft the changelog from commit history.

```text
1. Invoke skill: claude-doc-coauthoring
2. Draft the changelog from commit history.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-ci-cd-and-automation

**Skill:** `eng-ci-cd-and-automation`  
**Action:** Automate build, publish, and release notes.

```text
1. Invoke skill: eng-ci-cd-and-automation
2. Automate build, publish, and release notes.
3. Verify the output before proceeding to the next step
```

### Step 4 — dev-verification-before-completion

**Skill:** `dev-verification-before-completion`  
**Action:** Verify the published artifact installs cleanly.

```text
1. Invoke skill: dev-verification-before-completion
2. Verify the published artifact installs cleanly.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (eng-git-workflow-and-versioning): output verified
- [ ] Step 2 (claude-doc-coauthoring): output verified
- [ ] Step 3 (eng-ci-cd-and-automation): output verified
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

- This workflow belongs to the **workflow** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("release-shipping")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*

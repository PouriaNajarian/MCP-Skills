"""Generate workflow MD files organized by category folders and update workflows.json with md_path.

Run: python generate_workflow_mds.py
"""
import json
from pathlib import Path

BASE = Path(__file__).parent
WORKFLOWS_FILE = BASE / "workflows.json"
WORKFLOWS_DIR = BASE / "workflows"


def generate_md(wf: dict) -> str:
    """Generate a rich MD file for a workflow from its JSON definition."""
    name = wf.get("name", "unnamed")
    category = wf.get("category", "general")
    description = wf.get("description", "")
    keywords = wf.get("keywords", [])
    steps = wf.get("steps", [])

    lines = []
    lines.append(f"# Workflow: {name.replace('-', ' ').title()}")
    lines.append("")
    lines.append(f"**Category:** `{category}`  ")
    lines.append(f"**Slug:** `{name}`")
    lines.append("")
    lines.append("## Purpose")
    lines.append("")
    lines.append(description)
    lines.append("")
    if keywords:
        lines.append("## Keywords")
        lines.append("")
        lines.append(", ".join(f"`{k}`" for k in keywords))
        lines.append("")

    lines.append("## Trigger")
    lines.append("")
    lines.append("Run this workflow when:")
    lines.append(f"- The task matches: {', '.join(keywords[:3]) if keywords else description[:80]}")
    lines.append(f"- A {category}-related deliverable is needed")
    lines.append("- Multiple skills must be coordinated in sequence")
    lines.append("")

    lines.append("## Steps")
    lines.append("")
    for step in steps:
        step_num = step.get("step", "?")
        skill = step.get("skill", "")
        instruction = step.get("instruction", "")
        lines.append(f"### Step {step_num} — {skill}")
        lines.append("")
        lines.append(f"**Skill:** `{skill}`  ")
        lines.append(f"**Action:** {instruction}")
        lines.append("")
        lines.append(f"```text")
        lines.append(f"1. Invoke skill: {skill}")
        lines.append(f"2. {instruction}")
        lines.append(f"3. Verify the output before proceeding to the next step")
        lines.append(f"```")
        lines.append("")

    lines.append("## Quality Gates")
    lines.append("")
    for i, step in enumerate(steps, 1):
        skill = step.get("skill", "")
        lines.append(f"- [ ] Step {i} ({skill}): output verified")
    lines.append("- [ ] All steps completed successfully")
    lines.append("- [ ] Final deliverable meets acceptance criteria")
    lines.append("")

    lines.append("## Agent Usage")
    lines.append("")
    lines.append("```text")
    lines.append("1. Agent receives a task matching this workflow.")
    lines.append(f"2. Follow steps 1-{len(steps)} in order, loading each skill.")
    lines.append("3. Execute each skill's instructions before moving to the next step.")
    lines.append("4. Check quality gates before declaring done.")
    lines.append("```")
    lines.append("")

    lines.append("## Relationship to Other Workflows")
    lines.append("")
    lines.append(f"- This workflow belongs to the **{category}** category.")
    lines.append("- Combine with `get_task_advice(task)` for cross-catalog recommendations.")
    lines.append("- Use `get_workflow(\"" + name + "\")` to retrieve this workflow programmatically.")
    lines.append("")

    lines.append("---")
    lines.append(f"*Generated from `workflows.json` by `generate_workflow_mds.py`*")
    lines.append("")

    return "\n".join(lines)


def main():
    data = json.loads(WORKFLOWS_FILE.read_text(encoding="utf-8"))
    workflows = data.get("workflows", [])
    generated = 0
    updated = 0

    for wf in workflows:
        name = wf.get("name", "")
        category = wf.get("category", "general")
        if not name:
            continue

        # Create category folder
        cat_dir = WORKFLOWS_DIR / category
        cat_dir.mkdir(parents=True, exist_ok=True)

        # Generate MD file
        md_path = f"workflows/{category}/{name}.md"
        md_full = BASE / md_path
        md_content = generate_md(wf)

        # Check if file exists and changed
        if md_full.exists():
            old = md_full.read_text(encoding="utf-8")
            if old != md_content:
                md_full.write_text(md_content, encoding="utf-8")
                updated += 1
            # else: unchanged
        else:
            md_full.write_text(md_content, encoding="utf-8")
            generated += 1

        # Add md_path to workflow entry
        wf["md_path"] = md_path

    # Save updated workflows.json
    WORKFLOWS_FILE.write_text(
        json.dumps(data, indent=1, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"Workflow MD files: +{generated} new, ~{updated} updated")
    print(f"Total workflows with md_path: {sum(1 for w in workflows if w.get('md_path'))}")
    print(f"Categories: {sorted(set(w.get('category', 'general') for w in workflows))}")


if __name__ == "__main__":
    main()

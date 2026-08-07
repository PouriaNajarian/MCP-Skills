# Global agent rules (load via opencode.json "instructions")

## MANDATORY: discover skills before every development task

This machine runs the **mcp-skills** MCP server (registered as `mcp-skills`).
Before starting ANY development task - planning, coding, fixing, refactoring,
or packaging - you MUST:

1. Call `get_skills_combined` with the task description (fuses the local vector
   index with DeepSeek semantic ranking and runs live research for new skills).
   If the task is urgent, `get_skills_vector` (~10ms) is the fast path.
2. Inspect the returned skills (name, category, description, engines, reason).
3. Call `get_skill(name)` for each skill you intend to use to read its full
   instructions.
4. Apply the skills' guidance to the task.

If unsure how to use the server, call `get_help()` first.

The MCP server also exposes: `get_workflows_for_task`, `create_workflow`,
`search_mcp_servers`, `search_agents`, `list_all_skills`, `list_categories`,
`add_skill`, `sync_skills`, `status`, `similar_skills`, `skill_health`.

# Global agent rules (load via opencode.json "instructions")

## MANDATORY: discover skills & guidance before every development task

This machine runs the **mcp-skills** MCP server (registered as `mcp-skills`).
Before starting ANY development task - planning, coding, fixing, refactoring,
or packaging - you MUST:

1. Call `get_task_advice(prompt)` with the raw task description. It parses the
   prompt into a clean requirement and returns one complete plan: recommended
   **skills**, **workflow**, **MCP server** and **agent** per catalog (combined
   ranking = local vector index fused with DeepSeek), plus ordered steps and
   cautions.
   - If you only need one catalog, use its **combined** variant - the best
     default per catalog: `get_skills_combined`, `get_workflows_combined`,
     `get_mcpservers_combined`, `get_agents_combined` (also
     `get_docs_combined` / `get_tools_combined` / `get_features_combined`).
   - If the task is urgent, `get_skills_vector` (~10ms) is the fast path.
   - For many tasks at once, `get_skills_batch`/`get_agents_batch`/... rank up
     to 15 tasks in one call.
2. Inspect the returned items (name, category, description, engines, reason).
3. Call `get_skill(name)` for each skill you intend to use to read its full
   instructions; follow the recommended workflow and install/use the
   recommended MCP server/agent if applicable.
4. Apply the guidance to the task, then verify before completion.

If unsure how to use the server, call `get_help()` first.

To know which MCP servers are actually installed and running on this machine,
call `get_system_mcp_status()` - it reads the local agent-mcp-orchestrator
dashboard and returns ONLY installed servers (never catalog entries).

The dashboard has an **LLM tab** (`http://127.0.0.1:8787`) where each LLM role
(ranking, advice, research, workflow, reviewer, incidents) can be pointed at a
provider + model - API providers and the agent CLIs installed on this machine
(opencode Go/Zen, Claude, Codex, ...). Default: opencode + deepseek-v4-pro.
Providers without a working key fall back to DeepSeek automatically.

Full tool list (64): `get_task_advice`, `get_system_mcp_status`, the seven
`get_{skills,workflows,mcpservers,agents,docs,tools,features}_{vector,llm,
combined,for_task,batch}` families, `get_skill/get_workflow/get_mcp_server/get_agent`,
`get_related_docs`, `search_mcp_servers`, `search_agents`, `similar_skills`,
`skill_health`, `list_all_skills`, `list_categories`, `list_workflows`,
`list_workflow_categories`, `add_skill`, `create_workflow`, `add_mcp_server`,
`add_agent`, `sync_skills`, `sync_workflows`, `sync_mcpservers`,
`sync_agents`, `sync_docs`, `sync_tools`, `status`, `get_help`.

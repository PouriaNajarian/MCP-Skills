"""MCP Skills Dashboard.

A local web dashboard for the mcp-skills server: live activity feed,
skill browsing/search, manual skill creation, file upload (SKILL.md / zip),
paste-content form, test query tool, and sync controls.

Run:
    python dashboard.py            # http://127.0.0.1:8787
"""

from __future__ import annotations

import io
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import time
import zipfile
from pathlib import Path

from flask import Flask, Response, jsonify, render_template, request

BASE_DIR = Path(__file__).parent
import sys  # noqa: E402

sys.path.insert(0, str(BASE_DIR))
import mcp_skills_server as srv  # noqa: E402

app = Flask(__name__)


@app.after_request
def _no_cache(resp):
    # Dashboard data changes constantly (MCP tab, catalogs, advice); prevent
    # browsers from serving stale cached HTML/JSON.
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    return resp


_sync_thread_started = False
_sync_lock = threading.Lock()


def _sanitize_name(name: str) -> str:
    clean = re.sub(r"[^a-z0-9-]+", "-", name.strip().lower()).strip("-")
    return clean or "unnamed-skill"


def _parse_markdown(content: str) -> tuple[str, str]:
    """Return (name, description) from SKILL.md frontmatter."""
    meta = srv._parse_frontmatter(content)
    name = (meta.get("name") or "").strip()
    description = (meta.get("description") or "").strip()
    return name, description


def _write_skill_files(name: str, description: str) -> list[str]:
    frontmatter = (
        "---\n"
        f"name: {name}\n"
        f"description: {description}\n"
        "---\n"
    )
    written = []
    for target in (srv.SKILLS_DIR, srv.CLAUDE_SKILLS_DIR):
        try:
            folder = target / name
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "SKILL.md").write_text(frontmatter, encoding="utf-8")
            written.append(str(folder))
        except OSError as exc:
            srv.emit_event("error", action="write_skill", target=str(target), error=str(exc))
    return written


def _start_sync_if_needed() -> None:
    global _sync_thread_started
    if not _sync_thread_started:
        _sync_thread_started = True
        threading.Thread(target=_background_sync, daemon=True).start()


def _background_sync() -> None:
    try:
        with _sync_lock:
            srv._ensure_synced()
    except Exception as exc:  # noqa: BLE001
        srv.emit_event("error", action="startup_sync", error=str(exc))


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------


@app.get("/")
def index():
    return render_template("index.html")


# ---------------------------------------------------------------------------
# Status / sync
# ---------------------------------------------------------------------------


@app.get("/api/status")
def status():
    _start_sync_if_needed()
    try:
        return jsonify(srv.status())
    except Exception as exc:  # noqa: BLE001
        return jsonify({"error": str(exc)}), 500


@app.post("/api/sync")
def sync_now():
    with _sync_lock:
        stats = srv._sync_db()
    srv.emit_event("sync", **{k: v for k, v in stats.items() if isinstance(v, (int, float, str))})
    return jsonify(stats)


@app.post("/api/sync/<kind>")
def sync_kind_now(kind: str):
    """Re-index one catalog kind only (workflows / mcpservers / agents / skills)."""
    if kind not in ("skills", "workflows", "mcpservers", "agents"):
        return jsonify({"error": f"unknown kind '{kind}'"}), 400
    with _sync_lock:
        if kind == "skills":
            stats = srv._sync_db()
        else:
            stats = srv._sync_kind(kind)
    srv.emit_event("sync_kind", **{k: v for k, v in stats.items() if k != "kind" and isinstance(v, (int, float, str))})
    return jsonify(stats)


# ---------------------------------------------------------------------------
# Skills CRUD
# ---------------------------------------------------------------------------


@app.get("/api/skills")
def list_skills():
    _start_sync_if_needed()
    category = request.args.get("category", "").strip()
    q = request.args.get("q", "").strip().lower()
    skills = srv._load_catalog()
    if category:
        skills = [s for s in skills if s.get("category", "") == category]
    if q:
        skills = [
            s for s in skills
            if q in s["name"].lower() or q in (s.get("description", "") or "").lower()
        ]
    return jsonify(skills)


@app.get("/api/skills/<name>/similar")
def similar_skills(name: str):
    """Skills related to the given skill (vector similarity)."""
    return jsonify(srv.similar_skills(name, limit=8))


@app.get("/api/skills/<name>")
def skill_detail(name: str):
    skill = srv.get_skill(name)
    if skill is None:
        return jsonify({"error": f"skill '{name}' not found"}), 404
    content = ""
    source = skill.get("source", "")
    if source:
        path = BASE_DIR / source
        if path.is_file():
            content = path.read_text(encoding="utf-8", errors="replace")
    return jsonify({**skill, "file_content": content})


@app.post("/api/skills")
def add_skill():
    data = request.get_json(silent=True) or {}
    name = _sanitize_name(data.get("name", ""))
    description = (data.get("description", "") or "").strip()
    category = (data.get("category", "") or "").strip() or "general"
    if not name:
        return jsonify({"error": "name is required"}), 400
    if not description:
        return jsonify({"error": "description is required"}), 400
    return jsonify(srv.add_skill(name=name, description=description, category=category))


@app.post("/api/skills/paste")
def paste_skill():
    """Add a skill from pasted full markdown (with frontmatter)."""
    data = request.get_json(silent=True) or {}
    content = (data.get("content") or "").strip()
    if not content:
        return jsonify({"error": "content is required"}), 400
    name, description = _parse_markdown(content)
    if not name:
        name = _sanitize_name(data.get("fallback_name", ""))
    if not name or not description:
        return jsonify(
            {
                "error": "could not parse frontmatter - need 'name:' and 'description:' fields",
                "parsed_name": name,
            }
        ), 400
    written = _write_skill_files(name, description)
    stats = srv._sync_db()
    srv.emit_event("skill_added", name=name, via="paste", description=description[:120])
    return jsonify({"name": name, "written_to": written, "sync": stats})


@app.post("/api/skills/upload")
def upload_skills():
    """Upload one .md file or a .zip of SKILL.md files."""
    if "file" not in request.files:
        return jsonify({"error": "no file uploaded"}), 400
    file = request.files["file"]
    filename = (file.filename or "").lower()
    raw = file.read()

    added: list[dict[str, str]] = []
    errors: list[str] = []

    def ingest(content: bytes, display_name: str) -> None:
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            errors.append(f"{display_name}: not valid UTF-8")
            return
        name, description = _parse_markdown(text)
        if not name:
            name = _sanitize_name(Path(display_name).stem)
        if not name:
            errors.append(f"{display_name}: could not derive a skill name")
            return
        if name.lower() in {s["name"].lower() for s in srv._load_catalog()}:
            errors.append(f"{display_name}: skill '{name}' already exists")
            return
        written = _write_skill_files(name, description or "Skill uploaded from dashboard.")
        added.append({"name": name, "written_to": written})

    if filename.endswith(".zip"):
        try:
            with zipfile.ZipFile(io.BytesIO(raw)) as zf:
                for info in zf.infolist():
                    if info.is_dir() or not info.filename.lower().endswith((".md", ".markdown")):
                        continue
                    try:
                        ingest(zf.read(info), Path(info.filename).name)
                    except (KeyError, RuntimeError) as exc:
                        errors.append(f"{info.filename}: {exc}")
        except zipfile.BadZipFile:
            return jsonify({"error": "invalid zip file"}), 400
    elif filename.endswith((".md", ".markdown", ".txt")):
        ingest(raw, filename)
    else:
        return jsonify({"error": "unsupported file type - use .md, .markdown, .txt or .zip"}), 400

    stats = srv._sync_db() if added else {}
    for item in added:
        srv.emit_event("skill_added", name=item["name"], via="upload")
    return jsonify({"added": added, "errors": errors, "sync": stats})


@app.delete("/api/skills/<name>")
def delete_skill(name: str):
    target = _sanitize_name(name)
    removed = []
    for folder in (srv.SKILLS_DIR / target, srv.CLAUDE_SKILLS_DIR / target):
        if folder.is_dir():
            import shutil

            shutil.rmtree(folder, ignore_errors=True)
            removed.append(str(folder))
    stats = srv._sync_db()
    srv.emit_event("skill_deleted", name=target, via="dashboard")
    return jsonify({"name": target, "removed": removed, "sync": stats})


@app.get("/api/categories")
def categories():
    return jsonify(srv.list_categories())


# ---------------------------------------------------------------------------
# Query tool
# ---------------------------------------------------------------------------


@app.post("/api/query")
def run_query():
    data = request.get_json(silent=True) or {}
    task = (data.get("task") or "").strip()
    limit = int(data.get("limit", 5))
    catalog = str(data.get("catalog") or "skills")
    if not task:
        return jsonify({"error": "task is required"}), 400
    t0 = time.time()

    if catalog in ("workflows", "mcpservers", "agents", "docs", "tools", "features"):
        mode = str(data.get("mode") or "vector")
        if mode == "llm":
            results = srv._rank_kind_llm(catalog, task, srv._load_kind(catalog), limit)
        elif mode == "combined":
            results = srv._rank_kind_combined(catalog, task, limit)
        else:
            results = [
                {**item, "relevance": round(score, 3), "ranking": "vector", "catalog": catalog}
                for item, score in srv._search_kind(catalog, task, limit)
            ]
        return jsonify({"results": results, "elapsed_ms": round((time.time() - t0) * 1000),
                        "catalog": catalog, "mode": mode, "used_llm": mode in ("llm", "combined")})

    if catalog == "advice":
        # Long-running (1-3 min): run in a background thread and return a
        # task_id so the browser polls instead of holding a silent connection
        # (proxies/VPNs drop idle connections -> "Failed to fetch").
        tid = uuid.uuid4().hex[:10]
        with _advice_lock:
            _advice_tasks[tid] = {"state": "running", "started": time.time(), "task": task}

        def worker():
            try:
                def cb(phase: str):
                    with _advice_lock:
                        _advice_tasks[tid]["phase"] = phase

                res = srv.get_task_advice(task, limit=limit, progress_cb=cb)
                with _advice_lock:
                    st = _advice_tasks[tid]
                    _advice_tasks[tid] = {
                        "state": "done", "result": res, "task": task,
                        "elapsed_ms": round((time.time() - st["started"]) * 1000),
                    }
            except Exception as exc:  # noqa: BLE001
                with _advice_lock:
                    _advice_tasks[tid] = {"state": "error", "task": task, "error": str(exc)[:300]}

        threading.Thread(target=worker, daemon=True).start()
        return jsonify({"task_id": tid, "catalog": "advice", "queued": True})

    if catalog == "all":
        out = {}
        out["skills"] = [
            {**s, "relevance": round(sc, 3), "catalog": "skills"}
            for s, sc in srv._vector_search(task, limit)
        ]
        for kind in ("workflows", "mcpservers", "agents", "docs", "tools", "features"):
            out[kind] = [
                {**i, "relevance": round(sc, 3), "catalog": kind}
                for i, sc in srv._search_kind(kind, task, limit)
            ]
        return jsonify({"results": out, "elapsed_ms": round((time.time() - t0) * 1000),
                        "catalog": "all", "used_llm": False})

    mode = str(data.get("mode") or ("llm" if data.get("use_llm") else "vector"))
    if mode not in ("vector", "llm", "combined"):
        return jsonify({"error": f"unknown mode '{mode}' - use vector, llm or combined"}), 400
    if mode == "llm":
        results = srv.get_skills_llm(task, limit=limit)
    elif mode == "combined":
        results = srv.get_skills_combined(task, limit=limit)
    else:
        results = srv.get_skills_vector(task, limit=limit)
    return jsonify(
        {
            "results": results,
            "elapsed_ms": round((time.time() - t0) * 1000),
            "mode": mode,
            "used_llm": mode in ("llm", "combined"),
        }
    )


# ---------------------------------------------------------------------------
# Skill discovery (daily pipeline)
# ---------------------------------------------------------------------------

sys.path.insert(0, str(BASE_DIR))
import discover  # noqa: E402

_discovery_running = False


@app.post("/api/discovery")
def discovery_run():
    """Run the discovery pipeline in the background (--force)."""
    global _discovery_running
    if _discovery_running:
        return jsonify({"error": "discovery already running"}), 409
    body = request.get_json(silent=True) or {}
    force = bool(body.get("force", True))
    _discovery_running = True

    def job():
        try:
            discover.run_discovery(dry_run=False, force=force)
        except Exception as exc:  # noqa: BLE001
            srv.emit_event("discovery_error", phase="dashboard", error=str(exc)[:200])
        finally:
            global _discovery_running
            _discovery_running = False

    threading.Thread(target=job, daemon=True).start()
    return jsonify({"started": True, "force": force})


_advice_tasks: dict[str, dict] = {}
_advice_lock = threading.Lock()


@app.get("/api/query/advice/<task_id>")
def advice_status(task_id: str):
    """Poll status of a background task-advice job."""
    with _advice_lock:
        t = _advice_tasks.get(task_id)
    if not t:
        return jsonify({"done": True, "error": "unknown or expired task"}), 404
    if t["state"] == "done":
        return jsonify({"done": True, "result": t["result"], "elapsed_ms": t["elapsed_ms"]})
    if t["state"] == "error":
        return jsonify({"done": True, "error": t["error"]})
    return jsonify({"done": False, "elapsed_s": round(time.time() - t["started"], 1),
                    "phase": t.get("phase", "queued")})

    threading.Thread(target=job, daemon=True).start()
    return jsonify({"started": True, "force": force})


@app.get("/api/discovery/status")
def discovery_status():
    state = discover.load_state()
    sources = discover.load_sources()
    return jsonify(
        {
            "state": state,
            "sources": len(sources),
            "sources_enabled": sum(1 for s in sources if s.get("enabled", True)),
            "running": _discovery_running,
        }
    )


# ---------------------------------------------------------------------------
# MCP info (dashboard "MCP" tab)
# ---------------------------------------------------------------------------


def _mcp_tools_sync() -> list[dict]:
    """Introspect the FastMCP tool registry (list_tools is async)."""
    import asyncio

    async def go():
        tools = await srv.mcp.list_tools()
        return [
            {
                "name": t.name,
                "description": (t.description or "").strip(),
                "parameters": t.parameters or {},
            }
            for t in tools
        ]

    try:
        return asyncio.run(go())
    except Exception as exc:  # noqa: BLE001
        return [{"name": "error", "description": str(exc)[:200], "parameters": {}}]


def _mcp_resources_sync() -> dict:
    """Introspect resource URIs (static + templates)."""
    import asyncio

    async def go():
        static = [str(r.uri) for r in await srv.mcp.list_resources()]
        templates = ["mcp-skills://skills/{name}"]
        return {"static": static, "templates": templates}

    try:
        return asyncio.run(go())
    except Exception as exc:  # noqa: BLE001
        return {"static": [], "templates": [], "error": str(exc)[:120]}


@app.get("/api/mcp/info")
def mcp_info():
    """Everything an agent/user needs to use the MCP server."""
    configs = {}
    for label, path in (
        ("opencode.json", BASE_DIR / "opencode.json"),
        (".cascade/mcp.json", BASE_DIR / ".cascade" / "mcp.json"),
    ):
        try:
            configs[label] = path.read_text(encoding="utf-8")
        except OSError:
            configs[label] = ""

    state = discover.load_state() if "discover" in sys.modules else {}
    return jsonify(
        {
            "server_name": srv.mcp.name,
            "server_version": getattr(srv.mcp, "version", None),
            "server_script": str(BASE_DIR / "mcp_skills_server.py"),
            "tools": _mcp_tools_sync(),
            "resources": _mcp_resources_sync(),
            "http_transport": {
                "enabled": "mcp_skills_server" in sys.modules and False,
                "command": "python mcp_skills_server.py --http",
                "endpoint": "http://127.0.0.1:8788/mcp",
                "note": "Run the command to expose the same MCP server over streamable HTTP "
                "for remote/browser-based clients (Cascade, other machines, ...).",
            },
            "research": {
                "enabled": srv.RESEARCH_ENABLED,
                "cooldown_s": srv.RESEARCH_COOLDOWN,
                "budget_s": srv.RESEARCH_BUDGET,
                "max_new": srv.RESEARCH_MAX_NEW,
                "how": "Every skill request first runs live research: DeepSeek plans "
                "the search, GitHub + web fetches gather candidates, DeepSeek selects, "
                "new skills are written and indexed, then the requested ranking runs.",
            },
            "health": srv.skill_health(),
            "configs": configs,
            "stats": {
                "catalog_size": len(srv._load_catalog()),
                "last_discovery": state.get("last_run_date"),
                "events_file": str(srv.EVENTS_FILE),
            },
            "agent_flow": [
                "1. Agent receives a task (or raw user prompt) from the user.",
                "2. CALL get_task_advice(prompt) FIRST - the one-call advisor. DeepSeek parses the prompt into a clean requirement (intent, constraints, focus), runs combined ranking (vector + LLM) across ALL 7 catalogs (skills, workflows, MCP servers, agents, docs, tools, features), and returns a ready-to-execute plan: summary, recommended items, phased plan (Setup -> Implement -> Verify), ordered steps, cautions, references (skill paths, docs/tool URLs, install commands), how_to_read (the exact MCP calls to fetch full details) and combined_ranking (the precise COMBINED function per catalog).",
                "3. For every catalog you work in, use its precise COMBINED function (from advice.combined_ranking) - the best default per catalog: skills -> get_skills_combined(task), workflows -> get_workflows_combined(task), mcpservers -> get_mcpservers_combined(task), agents -> get_agents_combined(task), docs -> get_docs_combined(task), tools -> get_tools_combined(task), features -> get_features_combined(task). Each returns the best-ranked candidates for that catalog.",
                "4. After choosing items, fetch their FULL instructions via advice.how_to_read: get_skill(name) -> full SKILL.md, get_workflow(name) -> ordered steps, get_mcp_server(name) / get_agent(name) -> install + usage guides; open the docs/tool URLs in advice.references.",
                "5. Discover every MCP server running on this system via the locally-running agent-mcp-orchestrator MCP: get_mcp_status() -> live status of all servers (HTTP/SSE, frontends, stdio, remote); list_mcp_servers(filter) -> every known MCP server with transport/port/install + agent hints; get_server_info(name) -> how to connect one; get_server_logs(server) -> health; get_open_incidents() -> known problems. Then connect the suitable servers where the advice sections need them (e.g. browser automation, git, cloud, memory).",
                "6. Apply the plan: follow the recommended workflow's steps, install/connect the recommended MCP server/agent if needed, then implement phase by phase and heed the cautions.",
                "7. Speed/scope variations: urgent or many queries -> get_*_vector (~10ms) or get_*_batch (up to 15 tasks, one call); ambiguous semantic tasks -> get_*_llm.",
                "8. PERSIST everything into the working project: save every skill/workflow/MCP server/agent/docs you loaded under .mcp-skills/ (skills/, workflows/, mcpservers/, agents/, docs/, advice/ - one folder per category) plus this full advice, and write/update AGENTS.md at the project root with a manifest of the saved items and this plan - so later sessions can develop without re-asking.",
                "9. REPORT BACK after each step: call get_task_advice(prompt + updated status) again, save the refreshed advice into .mcp-skills/advice/, and apply it before the next step - never batch steps without re-checking.",
                "10. Verify before completion (skills include verification workflows for this).",
            ],
            "advice": {
                "tool": "get_task_advice",
                "tagline": "START HERE for every new task. ONE call turns any raw prompt into ranked recommendations from ALL 7 catalogs plus a ready-to-execute plan, with the exact follow-up calls to fetch full details.",
                "returns": "parsed prompt (requirement, intent, constraints, focus) + categories (7 catalogs, combined-ranked) + advice {summary, recommended, plan phases, steps, cautions} + references (skill paths, docs/tool URLs, install commands) + how_to_read (exact MCP calls) + combined_ranking (the COMBINED function per catalog) + report (generalized methodology report: 20 sections, each with its MCP functions + actual catalog hits, incl. System MCP Discovery via the local agent-mcp-orchestrator) + recommended_workflow (steps + md_path).",
                "combined_functions": [
                    ("skills", "get_skills_combined(task)"),
                    ("workflows", "get_workflows_combined(task)"),
                    ("mcpservers", "get_mcpservers_combined(task)"),
                    ("agents", "get_agents_combined(task)"),
                    ("docs", "get_docs_combined(task)"),
                    ("tools", "get_tools_combined(task)"),
                    ("features", "get_features_combined(task)"),
                ],
                "follow_up": [
                    'advice.combined_ranking -> the precise COMBINED function per catalog: get_skills_combined(task), get_workflows_combined(task), get_mcpservers_combined(task), get_agents_combined(task), get_docs_combined(task), get_tools_combined(task), get_features_combined(task)',
                    'advice.report -> the generated plan: every section (Executive Summary, Architecture, Data, API, Frontend, Testing, Deployment, Phases, Backlog, ...) lists the exact MCP functions to call and the actual combined-ranked hits',
                    'advice.report -> "System MCP Discovery" section: use the locally-running agent-mcp-orchestrator MCP (get_mcp_status / list_mcp_servers / get_server_info / get_server_logs / get_open_incidents) to discover every MCP server on the system and connect the suitable ones',
                    'advice.how_to_read -> get_skill("name") / get_workflow("name") / get_mcp_server("name") / get_agent("name") to read the FULL instructions of a chosen item',
                    'advice.references -> skill file paths, docs/tool URLs and install commands',
                    'advice.plan + steps + cautions -> implement phase by phase (Setup -> Implement -> Verify)',
                    'verify before completion (the plan includes a Verify phase)',
                ],
                "single_catalog": "One catalog only? The COMBINED variant is the best default per catalog: get_skills_combined(task), get_workflows_combined(task), get_mcpservers_combined(task), get_agents_combined(task) (plus get_docs_combined / get_tools_combined / get_features_combined). Fast: get_*_vector (~10ms). Many tasks: get_*_batch (15 tasks, one call). Semantic/ambiguous: get_*_llm.",
            },
            "engines": [
                {
                    "name": "vector",
                    "tool": "get_skills_vector",
                    "speed": "~10ms",
                    "how": "chromadb cosine search (top-50 pool) re-ranked with word-level BM25 + phrase matching + name boost. Best lexical recall. Prefer the combined variant for best quality.",
                },
                {
                    "name": "llm",
                    "tool": "get_skills_llm",
                    "speed": "~10-30s",
                    "how": "full catalog sent to the configured LLM (see the LLM tab; e.g. opencode/deepseek-v4-pro or deepseek-v4-flash) which returns the most semantically relevant skills with reasons. Best for semantic/ambiguous tasks. Prefer the combined variant unless you need pure-LLM picks.",
                },
                {
                    "name": "combined",
                    "tool": "get_skills_combined",
                    "speed": "~10-30s",
                    "how": "BEST DEFAULT per catalog (get_skills_combined / get_workflows_combined / ...): ALWAYS runs live research first (new skills found+indexed), then the local index produces candidates which are INJECTED into DeepSeek for corrective validation (related vs noise), plus DeepSeek's own picks from the full catalog. Final list tagged with engines and correction flags.",
                },
            ],
            "discovery": {
                "how": "At connect time MCP clients call tools/list - every tool name + description is injected into the agent's context, so the agent 'sees' get_task_advice (described as 'USE THIS FIRST'), the seven get_*_* ranking families, get_skill/get_workflow/get_mcp_server/get_agent and get_help. The skill-discovery prompt walks an agent through the advice-first flow; the mcp-skills://help resource carries the full usage guide.",
                "prompts": ["skill-discovery"],
                "resources": ["mcp-skills://help"],
                "help_tool": "get_help",
                "help_topics": ["overview", "advice", "workflow", "rankers", "tools"],
                "tool_descriptions_count": 11,
            },
            "example_calls": [
                {
                    "label": "ONE-CALL ADVISOR - use this first for every new task",
                    "code": 'get_task_advice({"prompt": "implement a stripe checkout page with a sales analytics dashboard"})',
                },
                {
                    "label": "Then follow how_to_read - full skill instructions",
                    "code": 'get_skill({"name": "stripe-stripe-best-practices"})',
                },
                {
                    "label": "Read the recommended workflow steps",
                    "code": 'get_workflow({"name": "ui-implementation"})',
                },
                {
                    "label": "Single-catalog best default (combined - get_skills_combined)",
                    "code": 'get_skills_combined({"task": "deploy a fastapi app to azure", "limit": 5})',
                },
                {
                    "label": "Workflows best default (combined - get_workflows_combined)",
                    "code": 'get_workflows_combined({"task": "deploy a fastapi app to azure", "limit": 5})',
                },
                {
                    "label": "Fast local ranking (~10ms)",
                    "code": 'get_skills_vector({"task": "deploy a fastapi app to azure", "limit": 5})',
                },
                {
                    "label": "Semantic ranking (DeepSeek, ambiguous tasks)",
                    "code": 'get_skills_llm({"task": "make a powerpoint presentation about sales", "limit": 5})',
                },
                {
                    "label": "Save a reusable plan for later",
                    "code": 'create_workflow({"task": "compare competitors for my saas product"})',
                },
            ],
        }
    )


# ---------------------------------------------------------------------------
# LLM routing config (per-role provider/model, edited from the LLM tab)
# ---------------------------------------------------------------------------


@app.get("/api/llm-config")
def llm_config_get():
    cfg = srv._load_llm_config()

    def _entries(names, provider):
        prices = srv._llm_model_prices(provider)
        return [
            {
                "id": m,
                "price_in": (prices.get(m) or {}).get("price_in"),
                "price_out": (prices.get(m) or {}).get("price_out"),
            }
            for m in names
        ]

    providers = [
        {
            "name": k,
            "label": v["label"],
            "models": [e["id"] for e in _entries(v["models"], k)],
            "model_entries": _entries(v["models"], k),
            "kind": "api",
        }
        for k, v in srv._LLM_PROVIDERS.items()
    ]
    agents = []
    for a in srv._detect_installed_agents():
        a = dict(a)
        a["model_entries"] = _entries(a.get("models") or [], a.get("name") or "")
        agents.append(a)
    return jsonify(
        {
            "roles": [
                {"id": r, "label": srv._LLM_ROLE_LABELS.get(r, r)} for r in srv._LLM_ROLES
            ],
            "providers": providers,
            "agents": agents,
            "embed_providers": [
                {"name": k, "label": v["label"], "models": v["models"]}
                for k, v in srv._EMBED_PROVIDERS.items()
            ],
            "current": cfg,
            "fallback_note": (
                "Providers without an API key on this machine automatically "
                "fall back to the best available provider. Agent CLIs route "
                "through their mapped API (OpenRouter/OpenAI). Changing the "
                "embedding provider requires a re-sync of the index (Stats or "
                "MCP sync_skills)."
            ),
        }
    )


@app.post("/api/llm-config")
def llm_config_post():
    data = request.get_json(force=True) or {}
    cfg = srv._load_llm_config()
    if isinstance(data.get("default"), dict):
        cfg["default"] = {
            "provider": str(data["default"].get("provider") or "opencode"),
            "model": str(data["default"].get("model") or "deepseek-v4-pro"),
        }
    if isinstance(data.get("roles"), dict):
        roles = {}
        for k, v in data["roles"].items():
            if isinstance(v, dict) and v.get("provider"):
                roles[str(k)] = {
                    "provider": str(v["provider"]),
                    "model": str(v.get("model") or ""),
                }
        cfg["roles"] = roles
    if isinstance(data.get("custom"), dict):
        cfg["custom"] = {
            "base_url": str(data["custom"].get("base_url") or "").strip(),
            "model": str(data["custom"].get("model") or "").strip(),
        }
    if isinstance(data.get("embedding"), dict):
        cfg["embedding"] = {
            "provider": str(data["embedding"].get("provider") or "offline"),
            "model": str(data["embedding"].get("model") or ""),
        }
    if isinstance(data.get("embedding_custom"), dict):
        cfg["embedding_custom"] = {
            "base_url": str(data["embedding_custom"].get("base_url") or "").strip(),
            "model": str(data["embedding_custom"].get("model") or "").strip(),
        }
    srv._save_llm_config(cfg)
    srv.emit_event(
        "llm_config",
        default=f"{cfg.get('default', {}).get('provider')}/{cfg.get('default', {}).get('model')}",
    )
    return jsonify({"ok": True, "config": cfg})


@app.get("/api/llm-health")
def llm_health_get():
    """Cached availability of every LLM provider (+ cheapest-model probe)."""
    cached = srv._llm_health_cached()
    if cached is None:
        threading.Thread(target=srv._llm_health_check, kwargs={"force": True}, daemon=True).start()
        return jsonify({"checking": True, "providers": {}, "best": None})
    return jsonify({"checking": False, **cached})


@app.post("/api/llm-health")
def llm_health_post():
    threading.Thread(target=srv._llm_health_check, kwargs={"force": True}, daemon=True).start()
    return jsonify({"started": True})


@app.post("/api/llm-test")
def llm_test():
    """Test one provider+model with a tiny completion (LLM tab Test button)."""
    data = request.get_json(force=True) or {}
    provider = str(data.get("provider") or "opencode")
    model = str(data.get("model") or "deepseek-v4-pro")
    return jsonify(srv._probe_llm(provider, model, timeout=30))


@app.post("/api/llm-models")
def llm_models_post():
    """Live model list per provider (fetched from each provider's /models
    endpoint, cached 10 min). provider='all' returns every provider."""
    data = request.get_json(force=True) or {}
    provider = str(data.get("provider") or "all").strip()
    if provider == "all":
        return jsonify({"providers": srv._llm_live_models_all()})
    if provider not in srv._LLM_PROVIDERS:
        return jsonify({"error": f"unknown provider '{provider}'"}), 400
    return jsonify(
        {
            "provider": provider,
            "models": srv._llm_live_models(provider),
            "static": list(srv._LLM_PROVIDERS[provider].get("models", []))[:12],
        }
    )


@app.get("/api/llm-providers")
def llm_providers_get():
    """Provider registry + key status (values never returned)."""
    import platform

    cfg = srv._load_llm_config()
    overrides = cfg.get("provider_overrides") or {}
    providers = []
    for name, p in srv._LLM_PROVIDERS.items():
        st = srv._llm_key_status(name)
        ov = overrides.get(name) or {}
        providers.append(
            {
                "name": name,
                "label": p["label"],
                "base_url": p["base_url"],
                "key_env": ov.get("key_env") or p.get("key_env") or "",
                "auth_id": "" if ov.get("no_auth") else (p.get("auth_id") or ""),
                "models": list(p["models"])[:8],
                "key_set": st["set"],
                "key_source": st["source"],
                "override_key_env": bool(ov.get("key_env")),
                "no_auth": bool(ov.get("no_auth")),
            }
        )
    for prov in providers:
        prov["custom"] = any(
            c.get("name") == prov["name"]
            for c in (cfg.get("custom_providers") or [])
        )
        prov["setup"] = srv._LLM_PROVIDER_SETUP.get(prov["name"]) or {}
    return jsonify({"providers": providers, "os": platform.system().lower()})


@app.post("/api/llm-providers")
def llm_providers_post():
    """Add/update a custom OpenAI-compatible provider (persisted in
    llm_config.json custom_providers)."""
    data = request.get_json(force=True) or {}
    name = str(data.get("name") or "").strip()
    if not name or not re.fullmatch(r"[a-z0-9_-]+", name):
        return jsonify({"error": "name must be a lowercase slug (a-z 0-9 - _)"}), 400
    if name in srv._LLM_PROVIDERS and name not in (
        "custom",
    ):
        return jsonify({"error": f"provider '{name}' is built-in; pick a new name"}), 400
    entry = {
        "name": name,
        "label": str(data.get("label") or name).strip() or name,
        "base_url": str(data.get("base_url") or "").strip(),
        "key_env": str(data.get("key_env") or "LLM_CUSTOM_API_KEY").strip() or "LLM_CUSTOM_API_KEY",
        "models": [m.strip() for m in (data.get("models") or []) if str(m).strip()],
    }
    cfg = srv._load_llm_config()
    customs = [c for c in (cfg.get("custom_providers") or []) if c.get("name") != name]
    customs.append(entry)
    cfg["custom_providers"] = customs
    srv._save_llm_config(cfg)
    return jsonify({"ok": True, "provider": entry})


@app.post("/api/llm-keys")
def llm_keys_post():
    """Set an API key environment variable for a provider.

    target: 'windows' -> setx (persistent user env) + current process;
    'linux'/'mac'/'shell' -> append export line to ~/.profile + write
    ~/.mcp-servers/.env; 'dotenv' -> write/update the project .env file.
    Values are never echoed back.
    """
    data = request.get_json(force=True) or {}
    key_env = str(data.get("key_env") or "").strip()
    value = str(data.get("value") or "").strip()
    target = str(data.get("target") or "windows")
    if not key_env or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key_env):
        return jsonify({"error": "invalid variable name"}), 400
    if not value:
        return jsonify({"error": "empty key value"}), 400
    os.environ[key_env] = value
    results = []
    if target in ("windows", "both"):
        try:
            subprocess.run(
                ["setx", key_env, value],
                capture_output=True, text=True, timeout=30,
            )
            results.append("windows: setx persisted for new processes")
        except Exception as exc:  # noqa: BLE001
            results.append(f"windows: setx failed ({exc})")
    if target in ("linux", "mac", "shell", "both"):
        try:
            profile = Path.home() / ".profile"
            export_line = f'export {key_env}="{value}"'
            if profile.is_file():
                lines = profile.read_text(encoding="utf-8", errors="replace").splitlines()
                out, replaced = [], False
                for line in lines:
                    if re.match(rf"^\s*export\s+{re.escape(key_env)}=", line):
                        out.append(export_line)
                        replaced = True
                    else:
                        out.append(line)
                if not replaced:
                    out.append(export_line)
                profile.write_text("\n".join(out) + "\n", encoding="utf-8")
            else:
                profile.write_text(export_line + "\n", encoding="utf-8")
            results.append(f"shell: export line written to {profile}")
        except Exception as exc:  # noqa: BLE001
            results.append(f"shell: write failed ({exc})")
        try:
            mcp_env_dir = Path.home() / ".mcp-servers"
            mcp_env_dir.mkdir(parents=True, exist_ok=True)
            env_file = mcp_env_dir / ".env"
            if env_file.is_file():
                lines = env_file.read_text(encoding="utf-8", errors="replace").splitlines()
                out, replaced = [], False
                for line in lines:
                    if line.strip().startswith(key_env + "="):
                        out.append(f"{key_env}={value}")
                        replaced = True
                    else:
                        out.append(line)
                if not replaced:
                    out.append(f"{key_env}={value}")
                env_file.write_text("\n".join(out) + "\n", encoding="utf-8")
            else:
                env_file.write_text(f"{key_env}={value}\n", encoding="utf-8")
            results.append(f"shell: written to {env_file}")
        except Exception as exc:  # noqa: BLE001
            results.append(f"shell env-file write failed ({exc})")
    if target in ("dotenv", "both"):
        try:
            env_path = srv.BASE_DIR / ".env"
            if env_path.is_file():
                lines = env_path.read_text(encoding="utf-8").splitlines()
                out, replaced = [], False
                for line in lines:
                    if line.strip().startswith(key_env + "="):
                        out.append(f"{key_env}={value}")
                        replaced = True
                    else:
                        out.append(line)
                if not replaced:
                    out.append(f"{key_env}={value}")
                env_path.write_text("\n".join(out) + "\n", encoding="utf-8")
            else:
                env_path.write_text(f"{key_env}={value}\n", encoding="utf-8")
            results.append("dotenv: written to project .env")
        except Exception as exc:  # noqa: BLE001
            results.append(f"dotenv: write failed ({exc})")
    srv.emit_event("llm_key_set", key_env=key_env, target=target)
    return jsonify({"ok": True, "key_env": key_env, "applied": results})


@app.get("/api/llm-env")
def llm_env_get():
    """Names of environment variables available on this machine. Values are
    never returned. Sources: process env; on Windows also HKCU + HKLM
    registry; on Linux/Mac also shell rc files (/etc/environment,
    ~/.profile, ~/.bashrc, ~/.zshrc, ~/.config/environment.d/*.conf)."""
    names = set(os.environ.keys())
    if os.name == "nt":
        import winreg

        for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            try:
                with winreg.OpenKey(hive, "Environment") as k:
                    i = 0
                    while True:
                        try:
                            names.add(winreg.EnumValue(k, i)[0])
                            i += 1
                        except OSError:
                            break
            except OSError:
                pass
    else:
        shell_files = [Path("/etc/environment"), Path.home() / ".profile",
                       Path.home() / ".bashrc", Path.home() / ".zshrc",
                       Path.home() / ".bash_profile"]
        env_d = Path.home() / ".config" / "environment.d"
        if env_d.is_dir():
            shell_files += sorted(env_d.glob("*.conf"))
        for f in shell_files:
            try:
                text = f.read_text(encoding="utf-8", errors="replace")
                for m in re.finditer(r"(?m)^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=", text):
                    names.add(m.group(1))
            except OSError:
                pass
    # interesting first (API/KEY/TOKEN-like), then the rest alphabetically
    interesting = sorted(n for n in names if re.search(r"API|KEY|TOKEN|SECRET|OPEN|AI", n, re.I))
    others = sorted(n for n in names if n not in interesting)
    return jsonify({"vars": interesting + others})


@app.post("/api/llm-key-env")
def llm_key_env_post():
    """Point a provider at an existing environment variable name (persisted
    as a provider override in llm_config.json). No key value is transferred."""
    data = request.get_json(force=True) or {}
    provider = str(data.get("provider") or "").strip()
    key_env = str(data.get("key_env") or "").strip()
    no_auth = bool(data.get("no_auth"))
    if provider not in srv._LLM_PROVIDERS:
        return jsonify({"error": f"unknown provider '{provider}'"}), 400
    if key_env and not re.fullmatch(r"[^\s=]+", key_env):
        return jsonify({"error": "invalid variable name"}), 400
    cfg = srv._load_llm_config()
    overrides = dict(cfg.get("provider_overrides") or {})
    ov = dict(overrides.get(provider) or {})
    if key_env:
        ov["key_env"] = key_env
    elif "key_env" in ov:
        ov.pop("key_env")
    if no_auth:
        ov["no_auth"] = True
    elif "no_auth" in ov:
        ov.pop("no_auth")
    if ov:
        overrides[provider] = ov
    else:
        overrides.pop(provider, None)
    cfg["provider_overrides"] = overrides
    srv._save_llm_config(cfg)
    srv.emit_event("llm_key_env", provider=provider, key_env=key_env)
    return jsonify({"ok": True, "provider": provider, "key_env": key_env})


# ---------------------------------------------------------------------------
# Health page
# ---------------------------------------------------------------------------

_DASH_STARTED = time.time()
_probe_cache: dict | None = None
_probe_cache_at: float = 0.0


def _probe_stdio_server() -> dict:
    """Spawn the real MCP server over stdio and verify initialize + tools/list."""
    global _probe_cache, _probe_cache_at
    now = time.time()
    if _probe_cache is not None and now - _probe_cache_at < 60:
        return _probe_cache
    import asyncio
    import subprocess as sp

    result = {"ok": False, "tools": 0, "latency_ms": 0, "error": ""}
    t0 = time.time()
    try:
        proc = sp.Popen(
            ["python", str(BASE_DIR / "mcp_skills_server.py")],
            stdin=sp.PIPE, stdout=sp.PIPE, stderr=sp.DEVNULL,
            text=True, encoding="utf-8", errors="replace", bufsize=1,
        )

        async def handshake():
            import json as j

            def write(msg):
                proc.stdin.write(j.dumps(msg) + "\n")
                proc.stdin.flush()

            async def read_until(mid, deadline=12):
                import asyncio as aio

                while True:
                    try:
                        line = await aio.wait_for(
                            aio.to_thread(proc.stdout.readline), timeout=min(deadline, 12)
                        )
                    except (aio.TimeoutError, EOFError):
                        return None
                    if not line:
                        return None
                    try:
                        resp = j.loads(line)
                    except j.JSONDecodeError:
                        continue
                    if resp.get("id") == mid:
                        return resp
                    if resp.get("method", "").startswith("notifications"):
                        continue

            write({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
                "protocolVersion": "2024-11-05", "capabilities": {},
                "clientInfo": {"name": "health-check", "version": "1.0"}}})
            await read_until(1)
            write({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})
            write({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
            resp = await read_until(2)
            if resp is None:
                return 0
            return len(resp.get("result", {}).get("tools", []))

        tools = asyncio.run(asyncio.wait_for(handshake(), timeout=15))
        result["ok"] = True
        result["tools"] = tools
    except Exception as exc:  # noqa: BLE001
        result["error"] = str(exc)[:150]
    finally:
        try:
            proc.terminate()
        except Exception:  # noqa: BLE001
            pass
    result["latency_ms"] = round((time.time() - t0) * 1000)
    _probe_cache = result
    _probe_cache_at = time.time()
    return result


def _scheduled_task_info() -> dict:
    proc = subprocess.run(
        ["schtasks", "/query", "/tn", "MCP-Skills-Discovery", "/v", "/fo", "list"],
        capture_output=True, text=True, timeout=30,
    )
    info: dict = {}
    for line in (proc.stdout + proc.stderr).splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            key = key.strip().lower()
            val = val.strip()
            if key in ("taskname", "status", "last run time", "last result", "next run time"):
                info[key] = val
    return info


def _system_info() -> dict:
    import shutil

    import psutil

    mem = psutil.virtual_memory()
    disk = shutil.disk_usage(str(BASE_DIR))
    try:
        cpu = psutil.cpu_percent(interval=0.3)
    except Exception:  # noqa: BLE001
        cpu = None
    return {
        "cpu_percent": cpu,
        "cpu_count": os.cpu_count(),
        "memory_percent": round(mem.percent, 1),
        "memory_gb": round(mem.total / 1024 ** 3, 1),
        "disk_percent": round(100.0 * disk.used / disk.total, 1),
        "disk_free_gb": round(disk.free / 1024 ** 3, 1),
        "hostname": os.environ.get("COMPUTERNAME", "unknown"),
        "python": sys.version.split()[0],
    }


@app.get("/api/health")
def health():
    """Full health report: MCP server, services, scheduler, system."""
    now = time.time()

    # recent errors from the event log
    errors = []
    try:
        lines = srv.EVENTS_FILE.read_text(encoding="utf-8", errors="replace").splitlines()
        for line in lines[-400:]:
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            if ev.get("kind") == "error" and now - ev.get("t", 0) < 86400:
                errors.append({"at": ev.get("t"), "source": ev.get("action", ""), "detail": str(ev.get("error", ""))[:150]})
    except OSError:
        pass

    state = discover.load_state()
    sources = discover.load_sources()
    try:
        chroma_size_mb = round(
            sum(f.stat().st_size for f in (BASE_DIR / ".chroma").rglob("*") if f.is_file()) / 1024 ** 2, 1
        )
    except OSError:
        chroma_size_mb = 0

    stdio_probe = _probe_stdio_server()
    st = srv.status()
    research = research_status().get_json()
    return jsonify(
        {
            "mcp_server": {
                "in_process": True,
                "name": srv.mcp.name,
                "tools": len(_mcp_tools_sync()),
                "catalog_size": st["catalog_size"],
                "indexed_skills": st["indexed_skills"],
                "embedder": st["embedder"],
                "embedder_model": st["embedder_model"],
                "chroma_dir": st["chroma_dir"],
                "chroma_size_mb": chroma_size_mb,
                "events_file": str(srv.EVENTS_FILE),
                "last_sync_event": None,
                "stdio_probe": stdio_probe,
            },
            "services": {
                "dashboard": {
                    "pid": os.getpid(),
                    "uptime_s": round(now - _DASH_STARTED),
                    "port": 8787,
                    "started_at": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(_DASH_STARTED)),
                },
                "discovery": {
                    "last_run_date": state.get("last_run_date"),
                    "ran_at": state.get("ran_at"),
                    "last_added": state.get("added", 0),
                    "sources_tracked": len(sources),
                    "sources_enabled": sum(1 for s in sources if s.get("enabled", True)),
                    "running": _discovery_running,
                },
                "scheduled_task": _scheduled_task_info(),
            },
            "research": {
                "enabled": research.get("enabled"),
                "cooldown_s": research.get("cooldown_s"),
                "budget_s": research.get("budget_s"),
                "max_new": research.get("max_new"),
                "today_runs": research.get("today_runs", 0),
                "today_added": research.get("today_added", 0),
                "last_added": research.get("last_added", []),
            },
            "system": _system_info(),
            "recent_errors_24h": errors[-20:],
        }
    )


@app.get("/api/research/status")
def research_status():
    """Live research configuration + last run summary (from the event log)."""
    last_done = None
    last_added = []
    today_runs = 0
    today_added = 0
    try:
        lines = srv.EVENTS_FILE.read_text(encoding="utf-8", errors="replace").splitlines()
        today = time.strftime("%Y-%m-%d")
        for line in lines[-600:]:
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            if ev.get("kind") == "research_done":
                stamp = time.strftime("%Y-%m-%d", time.localtime(ev.get("t", 0)))
                if stamp == today:
                    today_runs += 1
                    today_added += len(ev.get("added") or [])
                last_done = ev
                last_added = [a.get("name") for a in (ev.get("added") or [])]
            elif ev.get("kind") == "research_skill_added":
                pass
    except OSError:
        pass
    return jsonify(
        {
            "enabled": srv.RESEARCH_ENABLED,
            "cooldown_s": srv.RESEARCH_COOLDOWN,
            "budget_s": srv.RESEARCH_BUDGET,
            "max_new": srv.RESEARCH_MAX_NEW,
            "today_runs": today_runs,
            "today_added": today_added,
            "last_run": last_done,
            "last_added": last_added,
        }
    )


# ---------------------------------------------------------------------------
# Manual skill discovery (frontend "Discover new skills" box)
# ---------------------------------------------------------------------------

import queue as queue_mod  # noqa: E402
import uuid  # noqa: E402

_discover_queue: "queue_mod.Queue[dict]" = queue_mod.Queue()
_discover_worker_started = False
_discover_current: dict | None = None
_discover_results: dict[str, dict] = {}
_worker_lock = threading.Lock()
_current_lock = threading.Lock()


def _discover_worker() -> None:
    """Process discovery tasks FIFO. Never exits; daemon thread."""
    global _discover_current
    while True:
        item = _discover_queue.get()
        if item is None:
            break
        task_id = item["id"]
        with _current_lock:
            _discover_current = {
                "task_id": task_id,
                "task": item["task"],
                "started_at": time.time(),
            }
        try:
            purpose = item.get("purpose", "all")
            boost = {
                "skills": " skill",
                "mcp": " mcp server",
                "agents": " ai agent ide",
                "docs": " documentation reference",
                "tools": " free open source tool",
                "features": " software feature product platform",
            }.get(purpose, "")
            result = discover.research_task(
                item["task"] + boost,
                budget_s=item["budget_s"],
                max_new=item["max_new"],
            )
            result["task_id"] = task_id
            with _current_lock:
                _discover_results[task_id] = result
                # keep memory bounded
                while len(_discover_results) > 25:
                    _discover_results.pop(next(iter(_discover_results)))
        except Exception as exc:  # noqa: BLE001
            srv.emit_event("discovery_error", phase="dashboard-discover", error=str(exc)[:200])
            with _current_lock:
                _discover_results[task_id] = {"task_id": task_id, "error": str(exc)[:300]}
        finally:
            with _current_lock:
                _discover_current = None
        _discover_queue.task_done()


def _ensure_worker() -> None:
    global _discover_worker_started
    with _worker_lock:
        if not _discover_worker_started:
            _discover_worker_started = True
            threading.Thread(target=_discover_worker, daemon=True).start()


@app.post("/api/discover")
def discover_now():
    """Queue an on-demand research task and return current queue state.

    If a discovery run is already in progress, the new task is queued and the
    response includes the CURRENTLY RUNNING task's data + queue position;
    tasks run FIFO and continue automatically. Poll /api/discover/status
    with ?task_id= until the result is ready.
    """
    data = request.get_json(silent=True) or {}
    task = (data.get("task") or "").strip()
    budget = float(data.get("budget_s", 60))
    max_new = int(data.get("max_new", 5))
    if not task:
        return jsonify({"error": "task is required"}), 400

    task_id = uuid.uuid4().hex[:10]
    queued_count = _discover_queue.qsize()
    purpose = (data.get("purpose") or "all").strip() or "all"
    _discover_queue.put(
        {"id": task_id, "task": task, "budget_s": budget, "max_new": max_new, "purpose": purpose}
    )
    _ensure_worker()
    with _current_lock:
        current = _discover_current
    return jsonify(
        {
            "queued": True,
            "task_id": task_id,
            "task": task,
            "position": queued_count + 1,
            "current": current,
            "queue_length": queued_count,
        }
    )


@app.get("/api/discover/status")
def discover_status():
    """Status of queued/running discovery tasks.

    ?task_id=<id>  -> {done, result?, position?, current?}
    (no param)     -> {current, queue_length, recent_results}
    """
    task_id = request.args.get("task_id", "").strip()
    if task_id:
        result = _discover_results.get(task_id)
        if result is not None:
            return jsonify({"done": True, "result": result})
        # still queued or running: report position
        items = list(_discover_queue.queue)
        position = next(
            (i + 1 for i, it in enumerate(items) if it["id"] == task_id), None
        )
        with _current_lock:
            current = _discover_current
        if current and current.get("task_id") == task_id:
            position = 0  # running right now
        return jsonify(
            {
                "done": False,
                "position": position,
                "current": current,
                "queue_length": _discover_queue.qsize(),
            }
        )
    with _current_lock:
        current = _discover_current
        recent = list(_discover_results.items())[-5:]
    return jsonify(
        {
            "current": current,
            "queue_length": _discover_queue.qsize(),
            "recent_results": [r for _, r in recent],
        }
    )


@app.get("/api/sources")
def list_sources():
    """Skill sources (websites/repos) tracked for discovery, with filtering."""
    sources = discover.load_sources()
    q = request.args.get("q", "").strip().lower()
    stype = request.args.get("type", "").strip()
    purpose = request.args.get("purpose", "").strip()
    enabled_only = request.args.get("enabled", "").strip()
    out = []
    for s in sources:
        if stype and s.get("type", "") != stype:
            continue
        if purpose and s.get("purpose", "skills") != purpose:
            continue
        if enabled_only == "1" and not s.get("enabled", True):
            continue
        if enabled_only == "0" and s.get("enabled", True):
            continue
        if q and q not in (s.get("name", "") + " " + s.get("url", "")).lower():
            continue
        out.append(s)
    return jsonify(out)


# --- workflows catalog ---


@app.get("/api/workflows")
def list_workflows():
    items = srv.list_workflows(request.args.get("category", "").strip() or None)
    q = request.args.get("q", "").strip().lower()
    if q:
        items = [i for i in items if q in (i.get("name", "") + " " + i.get("description", "")).lower()]
    return jsonify(items)


@app.get("/api/workflows/categories")
def workflow_categories():
    return jsonify(srv.list_workflow_categories())


@app.get("/api/workflows/<name>")
def workflow_detail(name: str):
    wf = srv.get_workflow(name)
    if wf is None:
        return jsonify({"error": "workflow not found"}), 404
    return jsonify(wf)


@app.route("/api/workflow-md/<name>", methods=["GET"])
@app.route("/api/workflows/<name>/md", methods=["GET"])
def workflow_md(name: str):
    """Return the MD file content for a workflow."""
    for item in srv._load_kind("workflows"):
        if item.get("name", "").lower() == name.lower():
            md_path = item.get("md_path", "")
            if md_path:
                full = BASE_DIR / md_path
                if full.is_file():
                    return Response(full.read_text(encoding="utf-8"), mimetype="text/plain")
            return jsonify({"error": "no MD file for this workflow"}), 404
    return jsonify({"error": "workflow not found"}), 404


@app.post("/api/workflows")
def create_workflow_api():
    data = request.get_json(silent=True) or {}
    task = (data.get("task") or "").strip()
    if not task:
        return jsonify({"error": "task is required"}), 400
    steps = data.get("steps")
    wf = srv.create_workflow(task, name=data.get("name"), steps=steps or None, save=True)
    return jsonify(wf)


# --- MCP servers catalog ---


@app.get("/api/mcpservers")
def list_mcp_servers():
    q = request.args.get("q", "").strip()
    items = srv.search_mcp_servers(
        q or None,
        platform=request.args.get("platform", "").strip() or None,
        ide=request.args.get("ide", "").strip() or None,
        category=request.args.get("category", "").strip() or None,
        limit=300,
    )
    if q:
        # substring filter (name/description/keywords) like the skills search
        ql = q.lower()
        exact = [
            i for i in items
            if ql in i.get("name", "").lower()
            or ql in i.get("description", "").lower()
            or any(ql in (k or "").lower() for k in i.get("keywords", []) or [])
            or ql in i.get("category", "").lower()
        ]
        if exact:
            items = exact
    return jsonify(items)


@app.post("/api/mcpservers")
def add_mcp_server_api():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "name is required"}), 400
    result = srv.add_mcp_server(
        name,
        (data.get("description") or "").strip(),
        source_url=(data.get("source_url") or "").strip(),
        install=(data.get("install") or "").strip(),
        platforms=data.get("platforms"),
        ides=data.get("ides"),
        category=(data.get("category") or "general").strip(),
        keywords=data.get("keywords"),
    )
    return jsonify(result)


@app.get("/api/mcpservers/<name>")
def mcp_server_detail(name: str):
    item = srv.get_mcp_server(name)
    if item is None:
        return jsonify({"error": "mcp server not found"}), 404
    return jsonify(item)


# --- agents catalog ---


@app.get("/api/agents")
def list_agents():
    q = request.args.get("q", "").strip()
    items = srv.search_agents(
        q or None,
        usage_area=request.args.get("usage_area", "").strip() or None,
        platform=request.args.get("platform", "").strip() or None,
        category=request.args.get("category", "").strip() or None,
        limit=300,
    )
    if q:
        ql = q.lower()
        exact = [
            i for i in items
            if ql in i.get("name", "").lower()
            or ql in i.get("description", "").lower()
            or any(ql in (k or "").lower() for k in i.get("keywords", []) or [])
            or any(ql in (u or "").lower() for u in i.get("usage_areas", []) or [])
            or ql in i.get("category", "").lower()
        ]
        if exact:
            items = exact
    return jsonify(items)


@app.post("/api/agents")
def add_agent_api():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "name is required"}), 400
    result = srv.add_agent(
        name,
        (data.get("description") or "").strip(),
        usage_areas=data.get("usage_areas"),
        platforms=data.get("platforms"),
        install=(data.get("install") or "").strip(),
        source_url=(data.get("source_url") or "").strip(),
        tutorial=(data.get("tutorial") or "").strip(),
        category=(data.get("category") or "cli-agent").strip(),
        keywords=data.get("keywords"),
    )
    return jsonify(result)


@app.get("/api/docs")
def list_docs_api():
    """List the docs catalog (documentation / reference pages)."""
    q = (request.args.get("q") or "").strip().lower()
    cat = (request.args.get("category") or "").strip().lower()
    items = srv._load_kind("docs")
    if q:
        items = [i for i in items if q in i.get("name", "").lower()
                 or q in (i.get("description") or "").lower()
                 or q in " ".join(i.get("keywords", [])).lower()]
    if cat:
        items = [i for i in items if i.get("category", "").lower() == cat]
    return jsonify(items)


@app.post("/api/docs")
def add_doc_api():
    """Manually register a documentation link (no download - link only)."""
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    url = (data.get("url") or "").strip()
    if not name or not url:
        return jsonify({"error": "name and url are required"}), 400
    items = srv._load_kind("docs")
    if any(i.get("name", "").lower() == name.lower() for i in items):
        return jsonify({"error": f"doc '{name}' already exists"}), 409
    entry = {
        "name": name,
        "description": (data.get("description") or "").strip() or f"Documentation reference: {url}",
        "category": (data.get("category") or "reference").strip(),
        "url": url,
        "keywords": data.get("keywords") or ["docs", "reference"],
    }
    items.append(entry)
    srv._save_kind("docs", items)
    srv._sync_kind("docs")
    srv.emit_event("doc_added", name=name, url=url)
    return jsonify({**entry, "added": True})


@app.delete("/api/docs/<path:name>")
def delete_doc_api(name: str):
    items = srv._load_kind("docs")
    remaining = [i for i in items if i.get("name", "").lower() != name.lower()]
    if len(remaining) == len(items):
        return jsonify({"error": "doc not found"}), 404
    srv._save_kind("docs", remaining)
    srv._sync_kind("docs")
    srv.emit_event("doc_removed", name=name)
    return jsonify({"removed": name})


@app.delete("/api/workflows/<name>")
def delete_workflow_api(name: str):
    items = srv._load_kind("workflows")
    remaining = [i for i in items if i.get("name", "").lower() != name.lower()]
    if len(remaining) == len(items):
        return jsonify({"error": "workflow not found"}), 404
    srv._save_kind("workflows", remaining)
    srv._sync_kind("workflows")
    srv.emit_event("workflow_deleted", name=name)
    return jsonify({"deleted": name, "remaining": len(remaining)})


@app.delete("/api/mcpservers/<name>")
def delete_mcp_server_api(name: str):
    items = srv._load_kind("mcpservers")
    remaining = [i for i in items if i.get("name", "").lower() != name.lower()]
    if len(remaining) == len(items):
        return jsonify({"error": "mcp server not found"}), 404
    srv._save_kind("mcpservers", remaining)
    srv._sync_kind("mcpservers")
    srv.emit_event("mcpserver_deleted", name=name)
    return jsonify({"deleted": name, "remaining": len(remaining)})


@app.delete("/api/agents/<name>")
def delete_agent_api(name: str):
    items = srv._load_kind("agents")
    remaining = [i for i in items if i.get("name", "").lower() != name.lower()]
    if len(remaining) == len(items):
        return jsonify({"error": "agent not found"}), 404
    srv._save_kind("agents", remaining)
    srv._sync_kind("agents")
    srv.emit_event("agent_deleted", name=name)
    return jsonify({"deleted": name, "remaining": len(remaining)})


@app.get("/api/agents/usage-areas")
def agent_usage_areas():
    areas = sorted({
        a for item in srv._load_kind("agents")
        for a in (item.get("usage_areas") or [])
    })
    return jsonify(areas)


@app.get("/api/agents/<name>")
def agent_detail(name: str):
    item = srv.get_agent(name)
    if item is None:
        return jsonify({"error": "agent not found"}), 404
    return jsonify(item)


@app.post("/api/sources")
def add_source_api():
    """Manually register a source for future discovery runs."""
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    url = (data.get("url") or "").strip()
    if not name or not url:
        return jsonify({"error": "name and url are required"}), 400
    stype = (data.get("type") or "marketplace").strip() or "marketplace"
    purpose = (data.get("purpose") or "skills").strip() or "skills"
    if purpose not in ("skills", "mcp", "agents"):
        return jsonify({"error": "purpose must be skills, mcp or agents"}), 400
    sources = discover.load_sources()
    if any(s["name"].lower() == name.lower() for s in sources):
        return jsonify({"error": f"source '{name}' already exists"}), 409
    added = discover.add_source(sources, name, url, stype, purpose=purpose)
    srv.emit_event("source_added_manual", name=name, url=url, type=stype, purpose=purpose)
    return jsonify({"added": added, "name": name, "purpose": purpose, "type": stype})


@app.get("/api/sources/types")
def source_types():
    """Distinct source types (github, gitlab, marketplace, ...)."""
    types = sorted({s.get("type", "unknown") for s in discover.load_sources()})
    return jsonify(types)


@app.post("/api/sources/<path:name>/toggle")
def toggle_source(name: str):
    """Enable/disable a tracked source."""
    sources = discover.load_sources()
    for s in sources:
        if s.get("name", "").lower() == name.lower():
            s["enabled"] = not s.get("enabled", True)
            discover.save_sources(sources)
            srv.emit_event("source_toggled", name=s["name"], enabled=s["enabled"])
            return jsonify({"name": s["name"], "enabled": s["enabled"]})
    return jsonify({"error": f"source '{name}' not found"}), 404


@app.delete("/api/sources/<path:name>")
def delete_source(name: str):
    """Remove a source from the tracking list."""
    sources = discover.load_sources()
    remaining = [s for s in sources if s.get("name", "").lower() != name.lower()]
    if len(remaining) == len(sources):
        return jsonify({"error": f"source '{name}' not found"}), 404
    discover.save_sources(remaining)
    srv.emit_event("source_removed", name=name)
    return jsonify({"removed": name, "remaining": len(remaining)})


@app.get("/api/stats")
def stats():
    """Cross-catalog statistics for the dashboard Stats tab."""
    from collections import Counter

    skills = srv._load_catalog()
    workflows = srv._load_kind("workflows")
    mcps = srv._load_kind("mcpservers")
    agents = srv._load_kind("agents")
    docs = srv._load_kind("docs")
    tools = srv._load_kind("tools")
    features = srv._load_kind("features")
    sources = discover.load_sources()

    def breakdown(items, field):
        c = Counter(str(i.get(field, "?") or "?") for i in items)
        return c.most_common(12)

    # discovery/research counters from events
    today = time.strftime("%Y-%m-%d")
    research_runs = research_added = discovery_runs = 0
    try:
        for line in srv.EVENTS_FILE.read_text(encoding="utf-8", errors="replace").splitlines()[-800:]:
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            stamp = time.strftime("%Y-%m-%d", time.localtime(ev.get("t", 0)))
            if stamp != today:
                continue
            if ev.get("kind") == "research_done":
                research_runs += 1
                research_added += len(ev.get("added") or [])
            elif ev.get("kind") == "discovery_done":
                discovery_runs += 1
    except OSError:
        pass

    platforms = sorted({p for i in mcps + agents for p in (i.get("platforms") or [])})
    ides = sorted({i for m in mcps for i in (m.get("ides") or [])})
    usage_areas = sorted({a for x in agents for a in (x.get("usage_areas") or [])})
    sources_purpose = dict(Counter(s.get("purpose", "skills") for s in sources))

    return jsonify(
        {
            "counts": {
                "skills": len(skills), "workflows": len(workflows),
                "mcp_servers": len(mcps), "agents": len(agents),
                "docs": len(docs), "tools": len(tools), "features": len(features),
                "sources": len(sources),
                "sources_by_purpose": sources_purpose,
            },
            "skills_by_category": breakdown(skills, "category"),
            "workflows_by_category": breakdown(workflows, "category"),
            "mcpservers_by_category": breakdown(mcps, "category"),
            "agents_by_category": breakdown(agents, "category"),
            "agents_by_usage_area": breakdown(agents, "usage_areas"),
            "docs_by_category": breakdown(docs, "category"),
            "tools_by_category": breakdown(tools, "category"),
            "features_by_category": breakdown(features, "category"),
            "platforms": platforms,
            "ides": ides,
            "usage_areas": usage_areas,
            "activity": {
                "research_runs_today": research_runs,
                "research_added_today": research_added,
                "discovery_runs_today": discovery_runs,
            },
        }
    )


# ---------------------------------------------------------------------------
# Live event feed (SSE over events.jsonl)
# ---------------------------------------------------------------------------


@app.post("/api/mcp/call")
def mcp_call():
    """Invoke any MCP tool server-side (Query tab Tool Runner)."""
    data = request.get_json(silent=True) or {}
    tool = (data.get("tool") or "").strip()
    args = data.get("args") or {}
    fn = getattr(srv, tool, None)
    if not callable(fn):
        # factory-registered tools live in the FastMCP registry, not the module
        try:
            import asyncio

            async def resolve():
                t = await srv.mcp.get_tool(tool)
                return t.fn if t else None

            fn = asyncio.run(resolve())
        except Exception:  # noqa: BLE001
            fn = None
    allowed = ("get_", "list_", "add_", "sync_", "status", "create_", "search_", "skill_", "similar_")
    if fn is None or not callable(fn) or not tool.startswith(allowed):
        return jsonify({"error": f"unknown tool '{tool}'"}), 400
    if not isinstance(args, dict):
        return jsonify({"error": "args must be a JSON object"}), 400
    t0 = time.time()
    try:
        result = fn(**args)
        return jsonify({"result": result, "tool": tool, "elapsed_ms": round((time.time() - t0) * 1000)})
    except TypeError as exc:
        return jsonify({"error": f"bad arguments for {tool}: {exc}"}), 400
    except Exception as exc:  # noqa: BLE001
        return jsonify({"error": str(exc)[:300]}), 500


@app.get("/api/events")
def events():
    def generate():
        offset = 0
        while True:
            try:
                size = srv.EVENTS_FILE.stat().st_size
                if size > offset:
                    with srv.EVENTS_FILE.open("r", encoding="utf-8", errors="replace") as fh:
                        fh.seek(offset)
                        lines = fh.readlines()
                        offset = fh.tell()
                    for line in lines:
                        line = line.strip()
                        if line:
                            yield f"data: {line}\n\n"
            except OSError:
                pass
            except Exception as exc:  # noqa: BLE001 - keep the feed alive
                print(f"events stream error: {exc}", file=sys.stderr)
            yield ": keep-alive\n\n"
            time.sleep(1)

    return Response(generate(), mimetype="text/event-stream")


# ---------------------------------------------------------------------------
# Incidents (admin continual-improvement tab - NOT for user agents)
# ---------------------------------------------------------------------------

INCIDENTS_FILE = BASE_DIR / "incidents.json"
_incidents_lock = threading.Lock()
_incidents_state = {"analyzing": False, "last_analyze": None, "last_result": None}


def _load_incidents() -> list[dict]:
    try:
        return json.loads(INCIDENTS_FILE.read_text(encoding="utf-8")).get("incidents", [])
    except (OSError, json.JSONDecodeError):
        return []


def _save_incidents(items: list[dict]) -> None:
    INCIDENTS_FILE.write_text(json.dumps({"incidents": items}, indent=1, ensure_ascii=False), encoding="utf-8")


def _problem_key(problem: str) -> str:
    return problem.lower().strip()[:120]


def _analyze_daily_activity() -> dict:
    """Scan events.jsonl (last 24h) for problems, LLM-research remediation +
    workaround for each, store as incidents (dedupe by problem)."""
    import collections

    cutoff = time.time() - 86400
    problems: dict[str, dict] = {}
    try:
        lines = srv.EVENTS_FILE.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        lines = []
    for line in lines[-2000:]:
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("t", 0) < cutoff:
            continue
        msg = ""
        if ev.get("kind") == "error":
            msg = str(ev.get("error") or ev.get("message") or "")
        else:
            for k in ("error", "message", "phase", "reason"):
                if ev.get(k):
                    msg = str(ev[k])
                    break
        if not msg or msg in ("ok", "OK", "None"):
            continue
        if not any(tok in msg.lower() for tok in ("error", "fail", "404", "500", "timeout", "exception", "refused", "invalid", "broken")):
            continue
        key = _problem_key(msg)
        p = problems.setdefault(key, {"count": 0, "samples": [], "first_t": ev.get("t", 0), "kind": ev.get("kind", "?")})
        p["count"] += 1
        if len(p["samples"]) < 3:
            p["samples"].append({k: str(v)[:120] for k, v in ev.items() if k in ("task", "tool", "phase", "action", "kind", "requirement", "intent") and v})

    ranked = sorted(problems.values(), key=lambda p: -p["count"])[:5]
    created = []
    existing = _load_incidents()
    existing_keys = {_problem_key(i["problem"]) for i in existing}
    for idx, p in enumerate(ranked):
        problem = (p["samples"][0].get("task") or p["samples"][0].get("phase") or p["samples"][0].get("tool") or p["samples"][0].get("action") or p["samples"][0].get("requirement") or p["samples"][0].get("intent") or p["kind"] or "unknown")[:200]
        if _problem_key(problem) in existing_keys:
            continue
        _incidents_state["last_result"] = {"problems_found": len(ranked), "created": len(created),
                                           "scanned_events": len(lines), "current": f"Investigating {idx + 1}/{len(ranked)}: {problem[:70]}"}
        obj = None
        try:
            detail = json.dumps(p["samples"], ensure_ascii=False)[:1200]
            remedy = srv._chat_completions(
                [
                    {
                        "role": "user",
                        "content": (
                            "You run a continual-improvement loop for an MCP skills server.\n"
                            f"PROBLEM (from daily activity events, {p['count']} occurrences, kind={p['kind']}):\n"
                            f"{problem}\nCONTEXT: {detail}\n\n"
                            'Return ONLY JSON: {"title": "<short title>", "category": '
                            '"<backend|frontend|infra|api|data|other>", "severity": "<high|medium|low>", '
                            '"investigation": "<what likely causes this>", '
                            '"workaround": "<immediate workaround to keep things running>", '
                            '"remediation": "<root-cause fix to implement>"}'
                        ),
                    }
                ],
                timeout=30, role="incident",
                max_tokens=900,
            )
            obj = srv._parse_json_object(remedy["choices"][0]["message"].get("content", ""))
        except Exception:  # noqa: BLE001 - DeepSeek down/limits: store with generic guidance
            pass
        if not isinstance(obj, dict):
            obj = {}
        inc = {
            "id": "inc-" + hashlib.sha1(problem.encode("utf-8")).hexdigest()[:8],
            "t": time.time(),
            "title": str(obj.get("title") or problem[:60]),
            "problem": problem,
            "category": str(obj.get("category") or "other"),
            "severity": str(obj.get("severity") or "medium"),
            "status": "open",
            "count": p["count"],
            "kind": p["kind"],
            "investigation": str(obj.get("investigation") or "Auto-detected from daily activity events."),
            "workaround": str(obj.get("workaround") or "Check the Live Log for the failing operation and retry; restart the dashboard if the API is unresponsive."),
            "remediation": str(obj.get("remediation") or "Investigate the event context above and fix the root cause."),
            "source": "auto",
        }
        existing.append(inc)
        created.append(inc)
    _save_incidents(existing)
    _incidents_state["last_result"] = {"problems_found": len(ranked), "created": len(created), "scanned_events": len(lines)}
    srv.emit_event("incidents_analyzed", problems_found=len(ranked), created=len(created))
    return {"problems_found": len(ranked), "created": created, "scanned_events": len(lines)}


@app.get("/api/incidents")
def incidents_list():
    status = (request.args.get("status") or "").strip()
    severity = (request.args.get("severity") or "").strip()
    items = _load_incidents()
    if status:
        items = [i for i in items if i.get("status") == status]
    if severity:
        items = [i for i in items if i.get("severity") == severity]
    return jsonify(items)


@app.post("/api/incidents")
def incidents_add():
    """Manually register an incident (admin)."""
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    problem = (data.get("problem") or title or "").strip()
    if not title and not problem:
        return jsonify({"error": "title or problem is required"}), 400
    inc = {
        "id": "inc-" + uuid.uuid4().hex[:8],
        "t": time.time(),
        "title": title or problem[:60],
        "problem": problem,
        "category": (data.get("category") or "other").strip(),
        "severity": (data.get("severity") or "medium").strip(),
        "status": "open",
        "count": 1,
        "kind": data.get("kind") or "manual",
        "investigation": (data.get("investigation") or "").strip(),
        "workaround": (data.get("workaround") or "").strip(),
        "remediation": (data.get("remediation") or "").strip(),
        "source": "manual",
    }
    with _incidents_lock:
        items = _load_incidents()
        items.append(inc)
        _save_incidents(items)
    srv.emit_event("incident_added", title=inc["title"][:120], severity=inc["severity"])
    return jsonify(inc)


@app.post("/api/incidents/analyze")
def incidents_analyze():
    """Run the daily-activity investigation in the background."""
    if _incidents_state["analyzing"]:
        return jsonify({"analyzing": True})
    _incidents_state["analyzing"] = True
    _incidents_state["last_result"] = None

    def worker():
        try:
            res = _analyze_daily_activity()
            _incidents_state["last_result"] = res
            _incidents_state["last_analyze"] = time.time()
        except Exception as exc:  # noqa: BLE001
            _incidents_state["last_result"] = {"error": str(exc)[:300]}
        finally:
            _incidents_state["analyzing"] = False

    threading.Thread(target=worker, daemon=True).start()
    return jsonify({"analyzing": True})


@app.get("/api/incidents/status")
def incidents_status():
    items = _load_incidents()
    counts = {"total": len(items),
              "open": sum(1 for i in items if i.get("status") == "open"),
              "resolved": sum(1 for i in items if i.get("status") == "resolved"),
              "high": sum(1 for i in items if i.get("severity") == "high")}
    return jsonify({**counts, "analyzing": _incidents_state["analyzing"],
                    "last_analyze": _incidents_state["last_analyze"],
                    "last_result": _incidents_state["last_result"]})


@app.post("/api/incidents/<inc_id>/resolve")
def incidents_resolve(inc_id: str):
    data = request.get_json(silent=True) or {}
    items = _load_incidents()
    for i in items:
        if i.get("id") == inc_id:
            i["status"] = "resolved"
            i["resolved_at"] = time.time()
            i["resolution"] = (data.get("resolution") or "").strip() or i.get("remediation", "")
            _save_incidents(items)
            srv.emit_event("incident_resolved", id=inc_id, title=i["title"][:120])
            return jsonify(i)
    return jsonify({"error": "incident not found"}), 404


# ---------------------------------------------------------------------------
# Tools catalog (free / open-source tools per skill - dashboard only)
# ---------------------------------------------------------------------------

TOOLS_FILE = BASE_DIR / "tools.json"


def _load_tools() -> list[dict]:
    try:
        return json.loads(TOOLS_FILE.read_text(encoding="utf-8")).get("tools", [])
    except (OSError, json.JSONDecodeError):
        return []


def _save_tools(items: list[dict]) -> None:
    TOOLS_FILE.write_text(json.dumps({"tools": items}, indent=1, ensure_ascii=False), encoding="utf-8")


@app.get("/api/tools")
def tools_list():
    q = (request.args.get("q") or "").strip().lower()
    cat = (request.args.get("category") or "").strip().lower()
    skill = (request.args.get("skill") or "").strip().lower()
    items = _load_tools()
    if q:
        items = [i for i in items if q in i.get("name", "").lower() or q in (i.get("description") or "").lower()
                 or q in (i.get("skill") or "").lower() or q in " ".join(i.get("keywords", [])).lower()]
    if cat:
        items = [i for i in items if i.get("category", "").lower() == cat]
    if skill:
        items = [i for i in items if i.get("skill", "").lower() == skill]
    return jsonify(items)


@app.get("/api/tools/categories")
def tools_categories():
    return jsonify(sorted({i.get("category", "other") for i in _load_tools()}))


@app.post("/api/tools")
def tools_add():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    url = (data.get("url") or "").strip()
    if not name or not url:
        return jsonify({"error": "name and url are required"}), 400
    items = _load_tools()
    if any(i.get("name", "").lower() == name.lower() for i in items):
        return jsonify({"error": f"tool '{name}' already exists"}), 409
    entry = {
        "name": name,
        "description": (data.get("description") or "").strip() or f"Free/open-source tool: {url}",
        "category": (data.get("category") or "other").strip(),
        "license": (data.get("license") or "open-source").strip(),
        "url": url,
        "skill": (data.get("skill") or "").strip(),
        "keywords": data.get("keywords") or [],
    }
    items.append(entry)
    _save_tools(items)
    return jsonify({**entry, "added": True})


@app.delete("/api/tools/<path:name>")
def tools_delete(name: str):
    items = _load_tools()
    remaining = [i for i in items if i.get("name", "").lower() != name.lower()]
    if len(remaining) == len(items):
        return jsonify({"error": "tool not found"}), 404
    _save_tools(remaining)
    return jsonify({"removed": name})


# ---------------------------------------------------------------------------
# Features catalog (software / platform / framework features dataset)
# ---------------------------------------------------------------------------

FEATURES_FILE = BASE_DIR / "features.json"


def _load_features() -> list[dict]:
    try:
        return json.loads(FEATURES_FILE.read_text(encoding="utf-8")).get("features", [])
    except (OSError, json.JSONDecodeError):
        return []


def _save_features(items: list[dict]) -> None:
    FEATURES_FILE.write_text(json.dumps({"features": items}, indent=1, ensure_ascii=False), encoding="utf-8")


@app.get("/api/features")
def features_list():
    q = (request.args.get("q") or "").strip().lower()
    cat = (request.args.get("category") or "").strip().lower()
    items = _load_features()
    if q:
        items = [i for i in items if q in i.get("name", "").lower()
                 or q in (i.get("description") or "").lower()
                 or q in (i.get("category") or "").lower()
                 or q in " ".join(i.get("keywords", [])).lower()]
    if cat:
        items = [i for i in items if i.get("category", "").lower() == cat]
    return jsonify(items)


@app.get("/api/features/categories")
def features_categories():
    return jsonify(sorted({i.get("category", "general") for i in _load_features()}))


@app.post("/api/features")
def features_add():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "name is required"}), 400
    items = _load_features()
    if any(i.get("name", "").lower() == name.lower() for i in items):
        return jsonify({"error": f"feature '{name}' already exists"}), 409
    entry = {
        "name": name,
        "description": (data.get("description") or "").strip() or f"Feature: {name}",
        "category": (data.get("category") or "general").strip(),
        "url": (data.get("url") or "").strip(),
        "keywords": data.get("keywords") or [],
    }
    items.append(entry)
    _save_features(items)
    try:
        srv._sync_kind("features")
    except Exception:  # noqa: BLE001
        pass
    srv.emit_event("feature_added", name=name, category=entry["category"])
    return jsonify({**entry, "added": True})


@app.delete("/api/features/<path:name>")
def features_delete(name: str):
    items = _load_features()
    remaining = [i for i in items if i.get("name", "").lower() != name.lower()]
    if len(remaining) == len(items):
        return jsonify({"error": "feature not found"}), 404
    _save_features(remaining)
    try:
        srv._sync_kind("features")
    except Exception:  # noqa: BLE001
        pass
    return jsonify({"removed": name})


@app.get("/api/events/latest")
def latest_events():
    """Last N events (for initial page load)."""
    n = int(request.args.get("n", 50))
    try:
        lines = srv.EVENTS_FILE.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        lines = []
    records = []
    for line in lines[-n:]:
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return jsonify(records)


if __name__ == "__main__":
    srv.emit_event("dashboard_start", pid=os.getpid())
    _start_sync_if_needed()
    print("MCP Skills Dashboard: http://127.0.0.1:8787", flush=True)
    app.run(host="127.0.0.1", port=8787, debug=False, threaded=True)

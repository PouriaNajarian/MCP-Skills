"""MCP Skills Server.

A FastMCP server that an agent calls to discover the right skills for its
current task. Every time the agent is about to start work, it asks this MCP
for a ranked list of relevant skills, then applies them.

Architecture
------------
- Vector DB: chromadb (persistent, HNSW, cosine). Search is ~30ms.
- Embeddings: OpenAI-compatible `/embeddings` API client, env-configurable
  (EMBED_BASE_URL / EMBED_API_KEY / EMBED_MODEL). The configured endpoint is
  probed at startup. NOTE: DeepSeek's API does not expose an embeddings
  endpoint (only deepseek-v4-flash / deepseek-v4-pro chat models), so with a
  DeepSeek key the server falls back to the built-in hashing embedder.
- Fallback embedder: pure-numpy hashing (character n-grams -> 512-dim), ~1s
  for the whole catalog, offline and deterministic.
- Accuracy boost: optional LLM re-ranking of the top vector hits via
  opencode's 'skill-ranker' subagent (DeepSeek free model).
- Sync: on startup (background thread) and via the sync_skills tool, new
  skills are embedded+added, changed skills re-embedded, removed skills
  deleted. Change detection uses a content hash stored in vector metadata.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
import math
import os
import re
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).parent
SKILLS_DIR = BASE_DIR / "skills"
DATA_FILE = BASE_DIR / "skills.json"
CHROMA_DIR = BASE_DIR / ".chroma"
CLAUDE_SKILLS_DIR = Path(os.path.expanduser("~/.claude/skills"))
OPENCODE_BIN = "opencode"

_STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "if", "then", "of", "to", "for",
    "with", "without", "on", "in", "at", "by", "from", "into", "about",
    "is", "are", "was", "were", "be", "been", "it", "its", "this", "that",
    "these", "those", "as", "do", "does", "did", "use", "using", "uses",
    "you", "your", "we", "our", "how", "what", "when", "where", "which",
    "who", "can", "will", "would", "should", "must", "very", "any", "all",
    "each", "both", "not", "no", "only", "work", "need", "want", "help",
    "please", "project", "something", "anything", "thing", "stuff", "just",
    "also", "like", "make", "made", "get", "got", "go", "going", "way",
    "ways", "well", "good", "great", "one", "two", "first", "second", "new",
}


def emit_event(kind: str, **data: Any) -> None:
    """Append an event to events.jsonl (shared with the dashboard)."""
    try:
        record = {"t": time.time(), "kind": kind, **data}
        with _events_lock:
            with EVENTS_FILE.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
    except OSError:
        pass


def _load_dotenv() -> None:
    """Load KEY=VALUE pairs from a .env file next to the server.

    MCP clients (e.g. the Python MCP SDK) spawn stdio servers with a filtered
    environment, so API keys must be read from a file. Existing environment
    variables take precedence.
    """
    env_file = BASE_DIR / ".env"
    if not env_file.is_file():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip("\"'")
        if key and key not in os.environ:
            os.environ[key] = value


def _load_windows_user_env() -> None:
    """Fallback: read API keys stored as persistent Windows environment
    variables (HKCU\\Environment + HKLM system env) when they are missing
    from the process env. This lets users keep keys in a 'safe place'
    (setx / System Properties) instead of .env."""
    import winreg  # noqa: PLC0415

    names = (
        "DEEPSEEK_API_KEY", "EMBED_API_KEY", "EMBED_BASE_URL", "EMBED_MODEL",
        "GOOGLE_CSE_KEY", "GOOGLE_CSE_ID", "SERPER_API_KEY",
        "TAVILY_API_KEY", "EXA_API_KEY", "BRAVE_API_KEY",
        "PERPLEXITY_API_KEY", "PERPLEXITY_MODEL", "FIRECRAWL_API_KEY",
        "REVIEWER_ENABLED", "REVIEWER_BASE_URL", "REVIEWER_API_KEY", "REVIEWER_MODEL",
        "OPENCODE_API_KEY", "OPENROUTER_API_KEY", "OPENROUTER_BASE_URL",
        "NINEROUTER_API_KEY", "Z_AI_API_KEY", "GEMINI-API-KEY", "OPENAI_API_KEY",
        "GROQ_API_KEY", "ANTHROPIC_API_KEY", "LLM_CUSTOM_API_KEY",
    )
    # HKCU (user env) WINS over whatever the process inherited from the
    # system env: keys set via setx land here and represent user intent
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as k:
            for name in names:
                try:
                    value, _ = winreg.QueryValueEx(k, name)
                    if value and os.environ.get(name) != str(value):
                        os.environ[name] = str(value)
                except OSError:
                    pass
    except OSError:
        pass
    # HKLM (system env) only fills gaps the process env never had
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"Environment") as k:
            for name in names:
                if os.environ.get(name):
                    continue
                try:
                    value, _ = winreg.QueryValueEx(k, name)
                    if value:
                        os.environ[name] = str(value)
                except OSError:
                    pass
    except OSError:
        pass


def _env_init() -> None:
    _load_dotenv()
    _load_windows_user_env()


_env_init()

EMBED_BASE_URL = os.environ.get("EMBED_BASE_URL", "https://api.deepseek.com/v1")
EMBED_API_KEY = os.environ.get("EMBED_API_KEY", os.environ.get("DEEPSEEK_API_KEY", ""))
EMBED_MODEL = os.environ.get("EMBED_MODEL", "deepseek-embedding")
EMBED_BATCH = int(os.environ.get("EMBED_BATCH", "64"))
EMBED_DIM = int(os.environ.get("EMBED_DIM", "512"))
IDF_FILE = BASE_DIR / "skills_idf.json"
EVENTS_FILE = BASE_DIR / "events.jsonl"
_events_lock = threading.Lock()

# --- LLM provider/model routing (per-role, editable from the dashboard) ---
LLM_CONFIG_FILE = BASE_DIR / "llm_config.json"

_LLM_PROVIDERS: dict[str, dict[str, Any]] = {
    "deepseek": {
        "label": "DeepSeek",
        "base_url": "https://api.deepseek.com/chat/completions",
        "key_env": "DEEPSEEK_API_KEY",
        "models": ["deepseek-v4-flash", "deepseek-chat", "deepseek-reasoner"],
    },
    "opencode": {
        "label": "OpenCode Go",
        "base_url": "https://opencode.ai/zen/go/v1/chat/completions",
        "key_env": "OPENCODE_API_KEY",
        "auth_id": "opencode-go",
        "models": [
            "deepseek-v4-pro",
            "deepseek-v4-flash",
            "kimi-k2.7-code",
            "qwen3.7-max",
            "kimi-k3",
            "mimo-v2.5",
            "grok-4.6",
        ],
    },
    "opencode-zen": {
        "label": "OpenCode Zen",
        "base_url": "https://opencode.ai/zen/v1/chat/completions",
        "key_env": "OPENCODE_API_KEY",
        "auth_id": "opencode",
        "models": [
            "deepseek-v4-pro",
            "deepseek-v4-flash",
            "glm-5.3",
            "glm-5.2",
            "glm-5.1",
            "glm-5",
        ],
    },
    "openrouter": {
        "label": "OpenRouter",
        "base_url": "https://openrouter.ai/api/v1/chat/completions",
        "key_env": "OPENROUTER_API_KEY",
        "models": [
            "openai/gpt-4o-mini",
            "anthropic/claude-3.5-sonnet",
            "anthropic/claude-3.7-sonnet",
            "deepseek/deepseek-chat-v3-0324:free",
        ],
    },
    "openai": {
        "label": "OpenAI",
        "base_url": "https://api.openai.com/v1/chat/completions",
        "key_env": "OPENAI_API_KEY",
        "models": ["gpt-4o", "gpt-4o-mini", "o3-mini"],
    },
    "ollama": {
        "label": "Ollama (local)",
        "base_url": "http://localhost:11434/v1/chat/completions",
        "key_env": "",
        "models": ["llama3.1", "qwen2.5:14b", "deepseek-r1:14b", "mistral"],
    },
    "omniroute": {
        "label": "OmniRoute (local)",
        "base_url": "http://localhost:20128/v1/chat/completions",
        "key_env": "OMNIROUTE_API_KEY",
        "models": [
            "auto",
            "deepseek-v4-flash",
            "gpt-4o-mini",
            "claude-sonnet-4",
            "glm-4.6",
            "qwen3.7-max",
        ],
    },
    "9router": {
        "label": "9Router (local)",
        "base_url": "http://localhost:20128/v1/chat/completions",
        "key_env": "9ROUTER_API_KEY",
        "models": ["auto", "gpt-4o-mini", "deepseek-v4-flash"],
    },
    "custom": {
        "label": "Custom (OpenAI-compatible)",
        "base_url": "",
        "key_env": "LLM_CUSTOM_API_KEY",
        "models": ["(set base URL below)"],
    },
}

_LLM_ROLES: list[str] = ["default", "rank", "advice", "research", "workflow", "reviewer", "incident"]
_LLM_ROLE_LABELS = {
    "default": "Default (everything else)",
    "rank": "Search / ranking LLM (vector+LLM fusion, corrective, batch)",
    "advice": "Task advice pipeline (parse, preprocess, postprocess, report)",
    "research": "Live research & discovery (planning, selection, skill writing)",
    "workflow": "Workflow composition (create_workflow)",
    "reviewer": "Final advice reviewer (_advice_review)",
    "incident": "Incident analysis (dashboard)",
}

# Agent CLIs installed on the machine -> their related models, mapped to an
# API provider the server can actually call (agent CLIs are not HTTP APIs).
_AGENT_CLIS: dict[str, dict[str, Any]] = {
    "opencode": {
        "label": "OpenCode (CLI)",
        "provider": "opencode",
        "cli": "opencode",
        "models": [
            "opencode/go",
            "opencode/zen",
            "opencode/deepseek-v4-flash-free",
            "opencode/deepseek-v4-pro",
            "opencode/gemini-2.5-flash",
        ],
    },
    "claude": {
        "label": "Claude Code (CLI)",
        "provider": "openrouter",
        "cli": "claude",
        "models": ["claude-3.5-sonnet", "claude-3.7-sonnet", "claude-opus-4"],
    },
    "codex": {
        "label": "Codex CLI",
        "provider": "openai",
        "cli": "codex",
        "models": ["gpt-4o", "gpt-4o-mini", "o3-mini"],
    },
    "cursor": {
        "label": "Cursor",
        "provider": "openai",
        "cli": "cursor",
        "models": ["gpt-4o", "gpt-4o-mini"],
    },
    "devin": {
        "label": "Devin CLI",
        "provider": "openai",
        "cli": "devin",
        "models": ["gpt-4o", "gpt-4o-mini"],
    },
    "gemini": {
        "label": "Gemini CLI",
        "provider": "openai",
        "cli": "gemini",
        "models": ["gpt-4o-mini"],
    },
    "aider": {
        "label": "Aider",
        "provider": "openai",
        "cli": "aider",
        "models": ["gpt-4o", "gpt-4o-mini"],
    },
    "windsurf": {
        "label": "Windsurf",
        "provider": "openai",
        "cli": "windsurf",
        "models": ["gpt-4o-mini"],
    },
}


# Where to set up each provider / get an API key (shown when a provider is
# unreachable so the user knows what to do).
_LLM_PROVIDER_SETUP: dict[str, dict[str, str]] = {
    "deepseek": {
        "homepage": "https://platform.deepseek.com",
        "hint": "Create an account, open API Keys, copy DEEPSEEK_API_KEY.",
    },
    "opencode": {
        "homepage": "https://opencode.ai/docs/zen",
        "hint": "Login with `opencode auth login` (opencode go) - the key is stored in opencode auth.",
    },
    "opencode-zen": {
        "homepage": "https://opencode.ai/docs/zen",
        "hint": "Login with `opencode auth login` (zen provider) or paste a zen API key into OPENCODE_API_KEY.",
    },
    "openrouter": {
        "homepage": "https://openrouter.ai/keys",
        "hint": "Create an API key on openrouter.ai/keys, set OPENROUTER_API_KEY.",
    },
    "openai": {
        "homepage": "https://platform.openai.com/api-keys",
        "hint": "Create an API key on platform.openai.com, set OPENAI_API_KEY.",
    },
    "ollama": {
        "homepage": "https://ollama.com",
        "hint": "Install Ollama and pull a model (ollama pull llama3.1) - no key needed.",
    },
    "omniroute": {
        "homepage": "https://omniroute.online",
        "hint": "Install + run locally (npm install -g omniroute), dashboard localhost:20128, connect providers; set OMNIROUTE_API_KEY.",
    },
    "9router": {
        "homepage": "https://9router.com",
        "hint": "Install + run locally (npm install -g 9router), dashboard localhost:20128/dashboard; set 9ROUTER_API_KEY.",
    },
}


def _detect_installed_agents() -> list[dict[str, Any]]:
    """Find AI agent CLIs installed on this machine (PATH scan + known config
    locations). Returns provider-style entries for the LLM tab."""
    import shutil

    _CONFIG_HINTS = {
        "claude": [Path.home() / ".claude"],
        "codex": [Path.home() / ".codex"],
        "opencode": [Path.home() / ".config" / "opencode"],
        "cursor": [Path.home() / ".cursor"],
        "devin": [Path.home() / ".config" / "devin"],
        "gemini": [Path.home() / ".gemini"],
        "aider": [Path.home() / ".aider.conf.yml"],
        "windsurf": [Path.home() / ".windsurf"],
    }
    found: list[dict[str, Any]] = []
    for key, meta in _AGENT_CLIS.items():
        cli = meta.get("cli", key)
        installed = shutil.which(cli) is not None
        if not installed:
            for cand in _CONFIG_HINTS.get(key, []):
                if cand.exists():
                    installed = True
                    break
        found.append({
            "name": key,
            "label": meta["label"],
            "provider": meta["provider"],
            "installed": installed,
            "models": meta["models"],
        })
    return found


_llm_config_cache: tuple[float, dict[str, Any]] | None = None


def _load_llm_models_catalog() -> dict[str, Any]:
    """Full supported-model catalog (with prices) fetched from models.dev and
    cached in llm_models.json. Refreshable via llm_models_refresh.py; the
    server auto-refreshes in the background when the file is >6h old."""
    try:
        return json.loads((BASE_DIR / "llm_models.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def _register_gateway_models() -> None:
    """Populate the opencode go/zen providers with the full model catalogs
    (plus the requested gpt/opus extras on the go gateway - the automatic
    fallback chain covers models a gateway rejects). The verified defaults
    stay first so probes/dropdowns default to models the account can use."""
    cat = _load_llm_models_catalog()
    go_models = cat.get("opencode-go", {}).get("models") or {}
    zen_models = cat.get("opencode", {}).get("models") or {}
    go = list(go_models.keys()) or _LLM_PROVIDERS["opencode"]["models"]
    zen = list(zen_models.keys()) or _LLM_PROVIDERS["opencode-zen"]["models"]
    extras = ["gpt-4o", "gpt-4o-mini", "o3-mini", "claude-opus-4-7", "claude-opus-5"]
    for extra in extras:
        if extra not in go:
            go = go + [extra]
    _ZEN_VERIFIED = ["deepseek-v4-pro", "deepseek-v4-flash", "glm-5.3", "glm-5.2", "glm-5.1", "glm-5"]
    _GO_VERIFIED = ["deepseek-v4-pro", "deepseek-v4-flash"]
    zen = _ZEN_VERIFIED + [m for m in zen if m not in _ZEN_VERIFIED]
    go = _GO_VERIFIED + [m for m in go if m not in _GO_VERIFIED]
    _LLM_PROVIDERS["opencode"]["models"] = go
    _LLM_PROVIDERS["opencode-zen"]["models"] = zen


def _refresh_gateway_models_async() -> None:
    """Background refresh of llm_models.json when it is stale (missing or
    older than 6h); updates the provider model lists when done."""
    try:
        path = BASE_DIR / "llm_models.json"
        stale = True
        if path.is_file():
            age = time.time() - path.stat().st_mtime
            stale = age > 6 * 3600
        if not stale:
            return
        import subprocess

        subprocess.Popen(
            [sys.executable, str(BASE_DIR / "llm_models_refresh.py")],
            cwd=str(BASE_DIR),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception as exc:  # noqa: BLE001
        print(f"gateway models refresh failed ({exc})", file=sys.stderr)


# (provider_key_in_catalog, provider_id_in_llm_models)
_LLM_MODEL_PRICE_SOURCE = {
    "opencode": "opencode-go",
    "opencode-zen": "opencode",
    "deepseek": "deepseek",
    "openai": "openai",
    "openrouter": "openrouter",
}


def _llm_model_prices(provider: str) -> dict[str, dict[str, Any]]:
    """{model: {price_in, price_out}} for a provider from the models.dev cache."""
    src = _LLM_MODEL_PRICE_SOURCE.get(provider)
    if not src:
        return {}
    cat = _load_llm_models_catalog()
    models = cat.get(src, {}).get("models") or {}
    out: dict[str, dict[str, Any]] = {}
    for mid, m in models.items():
        cost = m.get("cost") or {}
        if cost.get("input") is not None and cost.get("output") is not None:
            out[mid] = {"price_in": cost["input"], "price_out": cost["output"]}
    return out


# ---------------------------------------------------------------------------
# Live model discovery: fetch each provider's /models endpoint on page load
# so the LLM tab always offers the models that actually exist right now.
# ---------------------------------------------------------------------------

_llm_live_cache: dict[str, tuple[float, list[str]]] = {}
_llm_live_lock = threading.Lock()
_LLM_LIVE_TTL = 600.0  # 10 min


def _llm_models_url(provider: str) -> str:
    base = (_LLM_PROVIDERS.get(provider) or {}).get("base_url", "")
    if not base:
        return ""
    if base.endswith("/chat/completions"):
        return base[: -len("/chat/completions")] + "/models"
    return base.rstrip("/") + "/models"


def _llm_live_models(provider: str) -> list[str]:
    """Live model ids from the provider's OpenAI-compatible /models endpoint
    (cached 10 min). Returns [] when the provider has no key / is down."""
    with _llm_live_lock:
        cached = _llm_live_cache.get(provider)
        if cached and time.time() - cached[0] < _LLM_LIVE_TTL:
            return cached[1]
    p = _LLM_PROVIDERS.get(provider)
    if p is None or provider in ("custom", "offline"):
        return []
    url = _llm_models_url(provider)
    if not url:
        return []
    try:
        _, key, _ = _llm_resolve(provider, (p.get("models") or ["auto"])[0])
        if not key:
            return []
        req = urllib.request.Request(
            url,
            headers={"Authorization": f"Bearer {key}", "User-Agent": "opencode/1"},
        )
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace"))
        ids: list[str] = []
        for m in data.get("data") or []:
            mid = m.get("id")
            if mid and isinstance(mid, str) and mid.strip():
                ids.append(mid.strip())
        ids = sorted(set(ids))
        with _llm_live_lock:
            _llm_live_cache[provider] = (time.time(), ids)
        return ids
    except Exception as exc:  # noqa: BLE001
        print(f"live models fetch failed for {provider} ({exc})", file=sys.stderr)
        return []


def _llm_live_models_all() -> dict[str, dict[str, Any]]:
    """Live models for every provider (parallel, best-effort)."""
    import concurrent.futures

    names = [n for n in _LLM_PROVIDERS if n not in ("custom", "offline")]
    out: dict[str, dict[str, Any]] = {}

    def one(name: str):
        models = _llm_live_models(name)
        out[name] = {
            "models": models,
            "count": len(models),
            "static": list(_LLM_PROVIDERS.get(name, {}).get("models", []))[:12],
        }

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(one, names))
    return out


_register_gateway_models()
_refresh_gateway_models_async()

_EMBED_PROVIDERS: dict[str, dict[str, Any]] = {
    "offline": {
        "label": "Offline (built-in hashing)",
        "base_url": "",
        "key_env": "",
        "models": ["built-in-hashing-512"],
    },
    "openai": {
        "label": "OpenAI",
        "base_url": "https://api.openai.com/v1",
        "key_env": "OPENAI_API_KEY",
        "models": ["text-embedding-3-small", "text-embedding-3-large"],
    },
    "openrouter": {
        "label": "OpenRouter",
        "base_url": "https://openrouter.ai/api/v1",
        "key_env": "OPENROUTER_API_KEY",
        "models": ["openai/text-embedding-3-small", "google/gemini-embedding-001"],
    },
    "ollama": {
        "label": "Ollama (local)",
        "base_url": "http://localhost:11434/v1",
        "key_env": "",
        "models": ["nomic-embed-text", "bge-m3", "mxbai-embed-large"],
    },
    "custom": {
        "label": "Custom (OpenAI-compatible)",
        "base_url": "",
        "key_env": "LLM_CUSTOM_API_KEY",
        "models": ["text-embedding-3-small"],
    },
}


def _load_llm_config() -> dict[str, Any]:
    """Per-role LLM provider/model selection, written by the dashboard
    (llm_config.json). Re-read when the file changes on disk."""
    global _llm_config_cache
    try:
        mtime = LLM_CONFIG_FILE.stat().st_mtime
    except OSError:
        mtime = 0.0
    if _llm_config_cache is None or _llm_config_cache[0] != mtime:
        try:
            data = json.loads(LLM_CONFIG_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            data = {}
        _llm_config_cache = (mtime, data if isinstance(data, dict) else {})
    return _llm_config_cache[1]


def _opencode_auth_key(auth_id: str) -> str:
    """Read an API key from opencode's own auth store (used by the opencode
    go/zen gateways; opencode logs in via `opencode auth login`)."""
    try:
        path = Path.home() / ".local" / "share" / "opencode" / "auth.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        entry = data.get(auth_id) or {}
        if entry.get("type") == "api" and entry.get("key"):
            return str(entry["key"])
    except (OSError, json.JSONDecodeError):
        pass
    return ""


def _llm_route(role: str) -> tuple[str, str, str]:
    """Resolve (base_url, api_key, model) for a role from llm_config.json.

    The provider may be an API provider (deepseek/openai/openrouter/ollama/
    custom) or an installed agent CLI (opencode/claude/codex/...) whose models
    are served through its mapped API provider. Falls back to DeepSeek when
    the configured provider has no API key on this machine."""
    cfg = _load_llm_config()
    sel = (cfg.get("roles") or {}).get(role) or cfg.get("default") or {}
    # reviewer keeps its dedicated REVIEWER_* env override unless the dashboard
    # explicitly configured the reviewer role
    if role == "reviewer" and not (cfg.get("roles") or {}).get("reviewer") \
            and os.environ.get("REVIEWER_BASE_URL"):
        base = os.environ["REVIEWER_BASE_URL"].rstrip("/")
        if not base.endswith("/chat/completions"):
            base += "/chat/completions"
        key = os.environ.get("REVIEWER_API_KEY", "") or os.environ.get("DEEPSEEK_API_KEY", "")
        return base, key, os.environ.get("REVIEWER_MODEL", "deepseek-v4-flash")
    provider = str(sel.get("provider") or "opencode")
    model = str(sel.get("model") or "opencode/go")
    # agent CLI -> its mapped API provider (models kept as selected)
    if provider in _AGENT_CLIS:
        provider = str(_AGENT_CLIS[provider].get("provider") or "opencode")
    p = _LLM_PROVIDERS.get(provider)
    if p is None:
        p = _LLM_PROVIDERS["opencode"]
        provider = "opencode"
    base_url = p["base_url"]
    if provider == "custom":
        base_url = str((cfg.get("custom") or {}).get("base_url") or "").strip() or p["base_url"]
        model = str(sel.get("model") or (cfg.get("custom") or {}).get("model") or "gpt-4o-mini")
    key_env = p.get("key_env", "")
    ov = _provider_override(provider)
    if ov.get("key_env"):
        key_env = ov["key_env"]
    key = os.environ.get(key_env, "") if key_env else "local"
    if not key and p.get("auth_id") and not ov.get("no_auth"):
        key = _opencode_auth_key(p["auth_id"])
    # graceful fallback: no key for the chosen provider -> DeepSeek
    if not key and provider != "deepseek":
        dp = _LLM_PROVIDERS["deepseek"]
        if EMBED_API_KEY:
            return dp["base_url"], EMBED_API_KEY, "deepseek-v4-flash"
    if provider == "deepseek" and not key:
        key = EMBED_API_KEY
    return base_url, key, model


def _save_llm_config(data: dict[str, Any]) -> None:
    LLM_CONFIG_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    global _llm_config_cache
    _llm_config_cache = None
    _refresh_custom_providers()


def _refresh_custom_providers() -> None:
    """Merge user-added providers (llm_config.json custom_providers) into the
    provider registry so they appear everywhere (LLM tab, routing, health)."""
    cfg = _load_llm_config()
    for cp in cfg.get("custom_providers") or []:
        name = str(cp.get("name") or "").strip()
        if not name or name in ("deepseek", "opencode", "opencode-zen", "openrouter", "openai", "ollama", "custom"):
            continue
        _LLM_PROVIDERS[name] = {
            "label": str(cp.get("label") or name),
            "base_url": str(cp.get("base_url") or "").strip(),
            "key_env": str(cp.get("key_env") or "LLM_CUSTOM_API_KEY"),
            "models": [str(m) for m in (cp.get("models") or []) if str(m).strip()] or ["(enter model id)"],
        }


def _llm_key_status(provider: str) -> dict[str, Any]:
    """Where the API key for a provider comes from (never returns the value)."""
    p = _LLM_PROVIDERS.get(provider)
    if p is None:
        return {"provider": provider, "set": False, "source": None}
    key_env = p.get("key_env") or ""
    if key_env:
        v = os.environ.get(key_env)
        if v:
            return {"provider": provider, "set": True, "source": f"env:{key_env}", "key_env": key_env}
    if p.get("auth_id"):
        k = _opencode_auth_key(p["auth_id"])
        if k:
            return {"provider": provider, "set": True, "source": "opencode auth", "key_env": ""}
    return {"provider": provider, "set": False, "source": None, "key_env": key_env}


_refresh_custom_providers()


# ---------------------------------------------------------------------------
# LLM availability checks (LLM tab: test buttons, gray-out, best-available)
# ---------------------------------------------------------------------------

_llm_health_cache: dict[str, Any] = {"ts": 0.0, "data": {}}


def _llm_resolve(provider: str, model: str) -> tuple[str, str, str]:
    """Direct provider+model -> (base_url, key, model) without config roles."""
    if provider in _AGENT_CLIS:
        provider = str(_AGENT_CLIS[provider].get("provider") or provider)
    p = _LLM_PROVIDERS.get(provider)
    if p is None:
        raise ValueError(f"unknown LLM provider: {provider}")
    base = p["base_url"]
    ov = _provider_override(provider)
    key_env = ov.get("key_env") or p.get("key_env") or ""
    key = os.environ.get(key_env, "") if key_env else "local"
    if not key and p.get("auth_id") and not ov.get("no_auth"):
        key = _opencode_auth_key(p["auth_id"])
    if not key and provider == "deepseek":
        key = EMBED_API_KEY
    return base, key, model


def _provider_override(provider: str) -> dict[str, Any]:
    """Per-provider overrides from llm_config.json (e.g. a different key
    environment variable, or disabling the opencode auth fallback)."""
    return (_load_llm_config().get("provider_overrides") or {}).get(provider) or {}


def _probe_llm(provider: str, model: str, timeout: int = 25) -> dict[str, Any]:
    """One tiny completion to test a provider+model combination."""
    t0 = time.time()
    try:
        base, key, _ = _llm_resolve(provider, model)
        if not base or not key:
            return {"ok": False, "error": "no api key / base url", "latency_ms": 0}
        _post_json(
            base,
            key,
            {
                "model": model,
                "messages": [{"role": "user", "content": "Reply with the single word: ok"}],
                "max_tokens": 5,
                "temperature": 0,
            },
            timeout=timeout,
        )
        return {"ok": True, "latency_ms": round((time.time() - t0) * 1000)}
    except Exception as exc:  # noqa: BLE001
        return {
            "ok": False,
            "error": f"{type(exc).__name__}: {str(exc)[:100]}",
            "latency_ms": round((time.time() - t0) * 1000),
        }


def _llm_health_check(force: bool = False) -> dict[str, Any]:
    """Probe every provider with its cheapest model; cached for 10 minutes."""
    global _llm_health_cache
    now = time.time()
    if not force and _llm_health_cache["data"] and now - _llm_health_cache["ts"] < 600:
        return _llm_health_cache["data"]
    matrix = {
        "opencode": ["deepseek-v4-flash", "deepseek-v4-pro"],
        "opencode-zen": ["deepseek-v4-flash", "deepseek-v4-pro", "glm-5.3"],
        "deepseek": ["deepseek-v4-flash"],
        "openrouter": ["deepseek/deepseek-chat-v3-0324:free"],
        "openai": ["gpt-4o-mini"],
        "ollama": ["llama3.1"],
        "omniroute": ["deepseek-v4-flash"],
        "9router": ["auto"],
    }
    providers: dict[str, dict[str, Any]] = {}
    for provider, models in matrix.items():
        for model in models:
            r = _probe_llm(provider, model)
            providers[provider] = {
                "ok": bool(r["ok"]),
                "model": model,
                "error": r.get("error", ""),
                "latency_ms": r.get("latency_ms", 0),
                "setup": _LLM_PROVIDER_SETUP.get(provider) or {},
            }
            if r["ok"]:
                break
    best = next(
        ((p, v["model"]) for p, v in providers.items() if v["ok"]), None
    )
    result = {
        "providers": providers,
        "best": {"provider": best[0], "model": best[1]} if best else None,
        "ts": now,
    }
    _llm_health_cache = {"ts": now, "data": result}
    emit_event("llm_health", best=(f"{best[0]}/{best[1]}" if best else "none"))
    return result


def _llm_health_cached() -> dict[str, Any] | None:
    if _llm_health_cache["data"] and time.time() - _llm_health_cache["ts"] < 600:
        return _llm_health_cache["data"]
    return None

# --- multi-catalog (workflows / MCP servers / agents / docs) ---
CATALOG_FILES = {
    "workflows": BASE_DIR / "workflows.json",
    "mcpservers": BASE_DIR / "mcpservers.json",
    "agents": BASE_DIR / "agents.json",
    "docs": BASE_DIR / "docs.json",
    "tools": BASE_DIR / "tools.json",
    "features": BASE_DIR / "features.json",
}
CATALOG_KEY = {"workflows": "workflows", "mcpservers": "servers", "agents": "agents", "docs": "docs", "tools": "tools", "features": "features"}
_bm25_indexes: dict[str, "Bm25Index | None"] = {}

# chromadb and numpy are imported lazily (first use) so the server finishes
# its MCP handshake fast - important because MCP clients (opencode) impose
# a startup timeout before tools/list is exposed.

mcp = None
from fastmcp import FastMCP  # noqa: E402

mcp = FastMCP(
    "mcp-skills",
    instructions=(
        "Skill-discovery MCP. Every request first triggers live research "
        "(DeepSeek + GitHub search finds new relevant skills, writes and "
        "indexes them), then ranks with the requested method. Call "
        "get_skills_combined (or get_skills_vector for speed / get_skills_llm "
        "for semantics) with the task description. Call get_help() to see how "
        "to use this server, get_skill(name) for full instructions, "
        "list_all_skills to browse, add_skill to grow the catalog."
    ),
)

_collection: Any = None
_collections: dict[str, Any] = {}
_collection_lock = threading.RLock()
_sync_done = threading.Event()
_embedder: Any = None


# ---------------------------------------------------------------------------
# Catalog scanning
# ---------------------------------------------------------------------------


def _parse_frontmatter(text: str) -> dict[str, str]:
    """Extract frontmatter, handling folded/block descriptions (>-, |, >)."""
    meta: dict[str, str] = {}
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n?", text, re.DOTALL)
    if not match:
        return meta
    lines = match.group(1).splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if ":" not in line:
            i += 1
            continue
        key, _, rest = line.partition(":")
        key = key.strip().lower()
        value = rest.strip().strip("\"'")
        if key == "description" and value in ("|", "|-", ">", ">-"):
            parts: list[str] = []
            i += 1
            while i < len(lines) and (lines[i].startswith(" ") or lines[i].startswith("\t")):
                parts.append(lines[i].strip())
                i += 1
            if parts:
                meta[key] = " ".join(parts)
            continue
        if key in ("name", "description", "license"):
            meta[key] = value
        i += 1
    return meta


def _derive_category(name: str) -> str:
    """Group skills by their family prefix: 'claude-docx' -> 'claude',
    'ms-azure-cost' -> 'ms', 'stripe-*' -> 'stripe', 'graphify' -> 'graphify'."""
    if "-" in name:
        return name.split("-", 1)[0]
    return name


def _scan_skill_folder() -> list[dict[str, Any]]:
    skills: list[dict[str, Any]] = []
    if not SKILLS_DIR.is_dir():
        return skills
    for skill_md in sorted(SKILLS_DIR.rglob("SKILL.md")):
        parts = skill_md.relative_to(SKILLS_DIR).parts
        if any(p.startswith(".") for p in parts):
            continue
        meta = _parse_frontmatter(skill_md.read_text(encoding="utf-8", errors="replace"))
        name = meta.get("name") or skill_md.parent.name
        description = meta.get("description") or f"Skill at {skill_md.parent}"
        try:
            added_at = dt.datetime.fromtimestamp(skill_md.stat().st_ctime).isoformat(
                timespec="seconds"
            )
        except OSError:
            added_at = None
        skills.append(
            {
                "name": name,
                "category": _derive_category(name),
                "description": description,
                "keywords": [],
                "when_to_use": description,
                "example_task": "",
                "source": str(skill_md.relative_to(BASE_DIR)),
                "added_at": added_at,
            }
        )
    return skills


def _load_manual_entries() -> list[dict[str, Any]]:
    try:
        with DATA_FILE.open("r", encoding="utf-8") as fh:
            return json.load(fh).get("skills", [])
    except (OSError, json.JSONDecodeError):
        return []


_catalog_cache: list[dict[str, Any]] | None = None
_catalog_cache_key: tuple[float, float] | None = None


def _catalog_mtime_key() -> tuple[float, float]:
    try:
        return (SKILLS_DIR.stat().st_mtime, DATA_FILE.stat().st_mtime)
    except OSError:
        return (0.0, 0.0)


def _load_catalog() -> list[dict[str, Any]]:
    """Cached catalog; auto-refreshes when the skills folder changes on disk
    (e.g. while the discovery pipeline is writing new skills) and is
    explicitly refreshed by every sync."""
    global _catalog_cache, _catalog_cache_key
    key = _catalog_mtime_key()
    if _catalog_cache is None or key != _catalog_cache_key:
        _catalog_cache = _scan_catalog_uncached()
        _catalog_cache_key = key
    return _catalog_cache


def _scan_catalog_uncached() -> list[dict[str, Any]]:
    merged: dict[str, dict[str, Any]] = {}
    for skill in _scan_skill_folder() + _load_manual_entries():
        name = skill.get("name", "")
        if name and name not in merged:
            merged[name] = skill
    return list(merged.values())


def _content_hash(skill: dict[str, Any]) -> str:
    payload = "|".join(
        str(skill.get(k, ""))
        for k in ("name", "category", "description", "keywords", "when_to_use", "source")
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _embedding_text(skill: dict[str, Any]) -> str:
    """Text used for embedding: name + first 200 chars of the description.

    Long enough to capture phrase signals, short enough to avoid diluting
    the vector with rare terms (empirically the best trade-off).
    """
    return f"{skill.get('name', '')}. {skill.get('description', '')[:200]}"


# ---------------------------------------------------------------------------
# Embedders
# ---------------------------------------------------------------------------


def _post_json(url: str, key: str, payload: dict[str, Any], timeout: int = 60) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "User-Agent": "opencode/1",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


class ApiEmbedder:
    """OpenAI-compatible /embeddings client (batched)."""

    def __init__(self, base_url: str, api_key: str, model: str):
        self.url = base_url.rstrip("/") + "/embeddings"
        self.api_key = api_key
        self.model = model

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for i in range(0, len(texts), EMBED_BATCH):
            chunk = texts[i : i + EMBED_BATCH]
            data = _post_json(
                self.url,
                self.api_key,
                {"model": self.model, "input": chunk},
            )
            vectors.extend(item["embedding"] for item in data["data"])
        return vectors


class HashEmbedder:
    """Offline fallback: character n-gram hashing into a dense vector.

    Features are weighted by corpus IDF so discriminative terms (e.g.
    'stripe', 'terraform') dominate over ubiquitous substrings ('ent',
    'men'). Vectors are L2-normalized.
    """

    def __init__(self, dim: int = EMBED_DIM, n_min: int = 3, n_max: int = 3, idf_cap: float = 6.0):
        self.dim = dim
        self.n_min = n_min
        self.n_max = n_max
        self.idf_cap = idf_cap
        self.idf: dict[str, float] = {}
        self.idf_default = 1.0

    def _features(self, text: str) -> list[str]:
        text = text.lower()
        words = re.findall(r"[a-z0-9]+", text)
        words = [w for w in words if w not in _STOPWORDS and len(w) >= 3]
        feats: list[str] = []
        for i, word in enumerate(words):
            feats.append(word)
            if len(word) >= 5:
                feats.append(word[:4])
            if i > 0:
                feats.append(f"{words[i-1]} {word}")  # phrase feature
            for size in range(self.n_min, min(self.n_max, len(word)) + 1):
                for j in range(len(word) - size + 1):
                    feats.append(word[j : j + size])
        return feats

    def fit(self, texts: list[str]) -> None:
        """Compute capped IDF weights over the corpus."""
        n = len(texts)
        df: dict[str, int] = {}
        for text in texts:
            for feat in set(self._features(text)):
                df[feat] = df.get(feat, 0) + 1
        raw = {feat: math.log(1.0 + n / (1.0 + count)) for feat, count in df.items()}
        self.idf = {feat: min(value, self.idf_cap) for feat, value in raw.items()}
        self.idf_default = min(math.log(1.0 + n), self.idf_cap)

    def load_idf(self, path: Path | None = None) -> None:
        target = path or IDF_FILE
        try:
            data = json.loads(target.read_text(encoding="utf-8"))
            self.idf = {str(k): float(v) for k, v in data.get("idf", {}).items()}
            self.idf_default = float(data.get("default", 1.0))
        except (OSError, json.JSONDecodeError, ValueError):
            self.idf = {}
            self.idf_default = 1.0

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        import numpy as np

        vectors = np.zeros((len(texts), self.dim), dtype=np.float32)
        for row, text in enumerate(texts):
            counts: dict[int, float] = {}
            for feat in self._features(text):
                h = int(hashlib.md5(feat.encode("utf-8")).hexdigest(), 16) % self.dim
                weight = self.idf.get(feat, self.idf_default)
                counts[h] = counts.get(h, 0.0) + weight
            if counts:
                for h, c in counts.items():
                    vectors[row, h] = c
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        vectors /= norms
        return [v.tolist() for v in vectors]


def _create_embedder() -> Any:
    """Resolve the embedder from llm_config.json ('embedding' section) or the
    legacy EMBED_* env vars. Offline hashing is the silent default - the API
    probe only runs when an embedding provider is explicitly configured."""
    cfg = _load_llm_config()
    sel = cfg.get("embedding") or {}
    provider = str(sel.get("provider") or "")
    if not provider and os.environ.get("EMBED_BASE_URL") and EMBED_API_KEY:
        provider, sel = "custom", {"model": EMBED_MODEL}
    if not provider or provider in ("offline", "hashing"):
        embedder = HashEmbedder()
        embedder.load_idf()
        emit_event(
            "embedder", mode="hashing",
            reason="offline hashing (no embedding provider configured)" if not provider
            else "offline selected in llm_config",
        )
        return embedder
    p = _EMBED_PROVIDERS.get(provider)
    if p is None:
        embedder = HashEmbedder()
        embedder.load_idf()
        emit_event("embedder", mode="hashing", reason=f"unknown embedding provider {provider}")
        return embedder
    model = str(sel.get("model") or p["models"][0])
    base = p["base_url"]
    key = os.environ.get(p["key_env"], "") if p.get("key_env") else "local"
    if provider == "custom":
        base = str((cfg.get("embedding_custom") or {}).get("base_url") or "").strip() or base
        model = str(sel.get("model") or (cfg.get("embedding_custom") or {}).get("model") or "text-embedding-3-small")
        key = key or EMBED_API_KEY
    if not base or not key:
        embedder = HashEmbedder()
        embedder.load_idf()
        emit_event("embedder", mode="hashing", reason=f"{provider} missing base url or api key")
        return embedder
    try:
        t0 = time.time()
        _post_json(
            base.rstrip("/") + "/embeddings",
            key,
            {"model": model, "input": ["probe"]},
            timeout=30,
        )
        print(
            f"Embedding via API: {model} @ {base} ({(time.time()-t0)*1000:.0f}ms probe)",
            file=sys.stderr,
        )
        emit_event("embedder", mode="api", model=model, url=base)
        return ApiEmbedder(base, key, model)
    except Exception as exc:  # noqa: BLE001
        print(
            f"Embedding API probe failed ({exc}); using built-in hashing embedder (offline).",
            file=sys.stderr,
        )
        embedder = HashEmbedder()
        embedder.load_idf()
        emit_event("embedder", mode="hashing", reason=str(exc)[:120])
        return embedder


def _get_embedder() -> Any:
    global _embedder
    if _embedder is None:
        _embedder = _create_embedder()
    return _embedder


# ---------------------------------------------------------------------------
# BM25 index (hybrid re-ranking)
# ---------------------------------------------------------------------------

_BM25_K1 = 1.5
_BM25_B = 0.75
_BM25_POOL = 50


class Bm25Index:
    """Word-level BM25 statistics over the catalog, built at sync time.

    Used to re-rank the vector cosine top pool: hybrid = 0.6*cosine +
    0.4*bm25/max_bm25.
    """

    def __init__(self, texts: list[str], names: list[str]):
        self.doc_features: dict[str, list[str]] = {}
        self.idf: dict[str, float] = {}
        self.dl: dict[str, int] = {}
        self.avgdl = 1.0
        n = max(len(texts), 1)
        df: dict[str, int] = {}
        for text, name in zip(texts, names):
            feats = [
                w
                for w in HashEmbedder._features(HashEmbedder(), text)
                if len(w) >= 4
            ][:80]
            # boost skill-name words, but only for compound names - single-word
            # names like 'brand', 'slides' or 'design' are too generic and
            # would otherwise hijack unrelated queries
            name_parts = name.replace("-", " ").split()
            if len(name_parts) >= 2:
                for nw in name_parts:
                    if len(nw) >= 4:
                        feats.append(nw)
                        feats.append(nw)
            self.doc_features[name] = feats
            self.dl[name] = len(feats)
            for f in set(feats):
                df[f] = df.get(f, 0) + 1
        self.avgdl = float(sum(self.dl.values()) / n)
        self.idf = {f: math.log(1.0 + (n - d + 0.5) / (d + 0.5)) for f, d in df.items()}
        self._default_idf = math.log(1.0 + n)

    def score(self, query_features: list[str], name: str) -> float:
        feats = self.doc_features.get(name, [])
        if not feats:
            return 0.0
        dl = self.dl.get(name, 1)
        denom = self.avgdl or 1.0
        total = 0.0
        for f in query_features:
            tf = feats.count(f)
            if tf:
                w = self.idf.get(f, self._default_idf)
                if " " in f:
                    w *= 2.0  # phrase matches are much stronger signals
                total += w * (tf * (_BM25_K1 + 1)) / (
                    tf + _BM25_K1 * (1 - _BM25_B + _BM25_B * dl / denom)
                )
        return total


_bm25_index: Bm25Index | None = None


# ---------------------------------------------------------------------------
# Vector DB
# ---------------------------------------------------------------------------


_chroma_client: Any = None
_client_lock = threading.Lock()


def _get_client() -> Any:
    """Single shared chroma PersistentClient (chroma is NOT safe for
    concurrent client construction - two clients racing startup hang or
    crash with RustBindingsAPI errors)."""
    global _chroma_client
    if _chroma_client is None:
        with _client_lock:
            if _chroma_client is None:
                from chromadb import PersistentClient  # lazy: fast startup

                _chroma_client = PersistentClient(path=str(CHROMA_DIR))
    return _chroma_client


def _get_collection(name: str = "skills") -> Any:
    global _collection
    if name == "skills" and _collection is not None:
        return _collection
    if name != "skills" and name in _collections:
        return _collections[name]
    col = _get_client().get_or_create_collection(name, metadata={"hnsw:space": "cosine"})
    if name == "skills":
        _collection = col
    else:
        _collections[name] = col
    return col


def _sync_db() -> dict[str, Any]:
    """Index the skills folder into the vector DB.

    New skills are embedded and added, changed skills re-embedded, and skills
    that were removed from the folder are deleted from the index.
    """
    with _collection_lock:
        return _sync_db_locked()


def _chunked_upsert(col, ids, embeddings, documents, metadatas, batch: int = 2000) -> None:
    """chroma raises above ~5461 rows per call; chunk large upserts."""
    for i in range(0, len(ids), batch):
        col.upsert(
            ids=ids[i : i + batch],
            embeddings=embeddings[i : i + batch] if embeddings is not None else None,
            documents=documents[i : i + batch] if documents is not None else None,
            metadatas=metadatas[i : i + batch] if metadatas is not None else None,
        )


def _chunked_delete(col, ids, batch: int = 2000) -> None:
    for i in range(0, len(ids), batch):
        col.delete(ids=ids[i : i + batch])


def _sync_db_locked() -> dict[str, Any]:
    global _catalog_cache, _catalog_cache_key, _bm25_index
    col = _get_collection()
    catalog = _scan_catalog_uncached()
    _catalog_cache = catalog
    _catalog_cache_key = _catalog_mtime_key()
    scan_hashes = {s["name"]: _content_hash(s) for s in catalog}
    existing = col.get(include=["metadatas"]) or {}
    db_hashes = {
        id_: (meta or {}).get("hash", "")
        for id_, meta in zip(existing.get("ids", []), existing.get("metadatas", []))
    }

    to_add = [s for s in catalog if s["name"] not in db_hashes]
    to_update = [
        s for s in catalog
        if s["name"] in db_hashes and db_hashes[s["name"]] != scan_hashes[s["name"]]
    ]
    to_delete = [name for name in db_hashes if name not in scan_hashes]

    embedder = _get_embedder()
    corpus_hash = hashlib.sha256(
        "\n".join(_embedding_text(s) for s in catalog).encode("utf-8")
    ).hexdigest()
    full_reindex = False
    if isinstance(embedder, HashEmbedder):
        try:
            stored_corpus = json.loads(IDF_FILE.read_text(encoding="utf-8")).get("corpus_hash", "")
        except (OSError, json.JSONDecodeError, AttributeError):
            stored_corpus = ""
        if stored_corpus != corpus_hash:
            embedder.fit([_embedding_text(s) for s in catalog])
            IDF_FILE.write_text(
                json.dumps(
                    {
                        "corpus_hash": corpus_hash,
                        "idf": embedder.idf,
                        "default": embedder.idf_default,
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            full_reindex = True

    to_embed = catalog if full_reindex else to_add + to_update
    texts = [_embedding_text(s) for s in to_embed]
    if texts:
        vectors = embedder.embed_batch(texts)
        ids = [s["name"] for s in to_embed]
        docs = [s["description"] for s in to_embed]
        metas = [
            {
                "hash": scan_hashes[s["name"]],
                "category": s.get("category", ""),
                "source": s.get("source", ""),
            }
            for s in to_embed
        ]
        _chunked_upsert(col, ids, vectors, docs, metas)

        if to_delete:
            _chunked_delete(col, to_delete)

    try:
        _bm25_index = Bm25Index(
            [_embedding_text(s) for s in catalog],
            [s["name"] for s in catalog],
        )
    except Exception as exc:  # noqa: BLE001 - BM25 is an enhancement
        print(f"BM25 index build failed ({exc}); using cosine only", file=sys.stderr)
        _bm25_index = None
    _sync_done.set()
    stats = {
        "total": len(catalog),
        "added": len(to_add),
        "updated": len(to_update),
        "removed": len(to_delete),
        "reindexed": len(to_embed) if full_reindex else 0,
        "unchanged": len(catalog) - len(to_add) - len(to_update),
    }
    emit_event("sync", **stats)
    return stats


def _ensure_synced() -> None:
    if not _sync_done.is_set():
        _sync_done.set()  # one light check per process, never a full re-index
        try:
            with _collection_lock:
                if _get_collection("skills").count() == 0:
                    _sync_db_locked()
        except Exception as exc:  # noqa: BLE001
            print(f"ensure-synced failed: {exc}", file=sys.stderr)


# ---------------------------------------------------------------------------
# Multi-catalog: workflows / MCP servers / AI agents
# ---------------------------------------------------------------------------


def _load_kind(kind: str) -> list[dict[str, Any]]:
    if kind == "skills":
        return _load_catalog()
    try:
        data = json.loads(CATALOG_FILES[kind].read_text(encoding="utf-8"))
        return data.get(CATALOG_KEY[kind], [])
    except (OSError, json.JSONDecodeError):
        return []


def _save_kind(kind: str, items: list[dict[str, Any]]) -> None:
    CATALOG_FILES[kind].write_text(
        json.dumps({CATALOG_KEY[kind]: items}, indent=1, ensure_ascii=False),
        encoding="utf-8",
    )


def _kind_text(kind: str, item: dict[str, Any]) -> str:
    parts = [
        item.get("name", ""),
        item.get("description", ""),
        item.get("category", ""),
        " ".join(item.get("keywords", []) or []),
    ]
    if kind == "workflows":
        for step in item.get("steps", []) or []:
            parts.append(str(step.get("skill", "")))
            parts.append(str(step.get("instruction", "")))
    else:
        parts.append(" ".join(item.get("platforms", []) or []))
        parts.append(" ".join(item.get("ides", []) or []))
        parts.append(" ".join(item.get("usage_areas", []) or []))
    return ". ".join(p for p in parts if p)


def _kind_idf_file(kind: str) -> Path:
    return BASE_DIR / f"{kind}_idf.json"


def _sync_kind(kind: str) -> dict[str, Any]:
    """Index one catalog kind (workflows/mcpservers/agents) into chroma
    (serialized against search via _collection_lock - chroma is not
    thread-safe for concurrent PersistentClient creation)."""
    with _collection_lock:
        return _sync_kind_locked(kind)


def _sync_kind_locked(kind: str) -> dict[str, Any]:
    items = _load_kind(kind)
    # dedupe by name: two sources can resolve to the same slug (e.g. a repo
    # and its fork) - chroma upsert would raise DuplicateIDError
    uniq: dict[str, dict[str, Any]] = {}
    for i in items:
        uniq.setdefault(i.get("name", "").lower(), i)
    items = list(uniq.values())
    col = _get_collection(kind)
    hashes = {i["name"]: _content_hash(i) for i in items}
    existing = col.get(include=["metadatas"]) or {}
    db = {
        id_: (meta or {}).get("hash", "")
        for id_, meta in zip(existing.get("ids", []), existing.get("metadatas", []))
    }
    to_add = [i for i in items if i["name"] not in db]
    to_update = [
        i for i in items
        if i["name"] in db and db[i["name"]] != hashes[i["name"]]
    ]
    to_delete = [n for n in db if n not in hashes]

    texts = [_kind_text(kind, i) for i in items]
    corpus_hash = hashlib.sha256("\n".join(texts).encode("utf-8")).hexdigest()
    embedder = HashEmbedder()
    full_reindex = False
    try:
        stored = json.loads(_kind_idf_file(kind).read_text(encoding="utf-8")).get("corpus_hash", "")
    except (OSError, json.JSONDecodeError, AttributeError):
        stored = ""
    if stored != corpus_hash:
        embedder.fit(texts)
        _kind_idf_file(kind).write_text(
            json.dumps({"corpus_hash": corpus_hash, "idf": embedder.idf, "default": embedder.idf_default},
                       ensure_ascii=False),
            encoding="utf-8",
        )
        full_reindex = True
    else:
        embedder.load_idf(_kind_idf_file(kind))

    to_embed = items if full_reindex else to_add + to_update
    if to_embed:
        vectors = embedder.embed_batch([_kind_text(kind, i) for i in to_embed])
        _chunked_upsert(
            col,
            ids=[i["name"] for i in to_embed],
            embeddings=vectors,
            documents=[i.get("description", "") for i in to_embed],
            metadatas=[
                {"hash": hashes[i["name"]], "category": i.get("category", ""), "kind": kind}
                for i in to_embed
            ],
        )
    if to_delete:
        _chunked_delete(col, to_delete)
    _bm25_indexes[kind] = Bm25Index(texts, [i["name"] for i in items])
    return {"kind": kind, "total": len(items), "added": len(to_add),
            "updated": len(to_update), "removed": len(to_delete)}


def _sync_all_kinds() -> dict[str, Any]:
    return {kind: _sync_kind(kind) for kind in CATALOG_FILES}


def _references_for(kind: str, item: dict[str, Any]) -> list[dict[str, Any]]:
    """Sources an agent can read for a catalog item: files on disk, MCP
    resources, repo/docs URLs, install commands. Skills return their SKILL.md
    path; other catalogs return the catalog file + any linked sources so the
    agent can fetch enough data."""
    name = item.get("name", "")
    refs: list[dict[str, Any]] = []
    if kind == "skills":
        p = SKILLS_DIR / name / "SKILL.md"
        refs.append({
            "type": "skill_file", "name": name,
            "path": str(p) if p.exists() else None,
            "resource": f"mcp-skills://skills/{name}",
            "hint": "Read this SKILL.md for the full instructions",
        })
    elif kind == "workflows":
        md_path = item.get("md_path") or ""
        if md_path:
            md_full = BASE_DIR / md_path
            refs.append({
                "type": "workflow_md", "name": name,
                "path": str(md_full) if md_full.exists() else None,
                "relative_path": md_path,
                "hint": "Read the full workflow MD file with steps, quality gates and agent usage",
            })
        refs.append({"type": "catalog_file", "name": name, "path": str(CATALOG_FILES["workflows"])})
        for st in (item.get("steps") or [])[:10]:
            sname = st.get("skill") if isinstance(st, dict) else None
            if not sname:
                continue
            sp = SKILLS_DIR / sname / "SKILL.md"
            refs.append({
                "type": "skill", "name": sname,
                "path": str(sp) if sp.exists() else None,
                "resource": f"mcp-skills://skills/{sname}",
                "instruction": (st.get("instruction") or "")[:160],
                "hint": f"Read the skill used by step {st.get('step', '?')}",
            })
    elif kind == "mcpservers":
        if item.get("source_url"):
            refs.append({"type": "repo", "url": item["source_url"], "hint": "Read the repo README / docs"})
        if item.get("install"):
            refs.append({"type": "install", "command": item["install"]})
        refs.append({"type": "catalog_file", "name": name, "path": str(CATALOG_FILES["mcpservers"])})
    elif kind == "agents":
        if item.get("source_url"):
            refs.append({"type": "repo", "url": item["source_url"], "hint": "Read the repo README / docs"})
        if item.get("tutorial"):
            refs.append({"type": "docs", "url": item["tutorial"], "hint": "Official docs / tutorial"})
        if item.get("install"):
            refs.append({"type": "install", "command": item["install"]})
        refs.append({"type": "catalog_file", "name": name, "path": str(CATALOG_FILES["agents"])})
    elif kind == "docs":
        if item.get("url"):
            refs.append({"type": "web", "url": item["url"], "hint": "The documentation page itself"})
        refs.append({"type": "catalog_file", "name": name, "path": str(CATALOG_FILES["docs"])})
    elif kind == "features":
        if item.get("url"):
            refs.append({"type": "web", "url": item["url"], "hint": "Feature spec / docs"})
        refs.append({"type": "catalog_file", "name": name, "path": str(CATALOG_FILES["features"])})
    elif kind == "tools":
        if item.get("url"):
            refs.append({"type": "web", "url": item["url"], "hint": "Official site / source repository"})
        if item.get("skill"):
            refs.append({"type": "skill", "name": item["skill"],
                         "resource": f"mcp-skills://skills/{item['skill']}",
                         "hint": "Related skill that uses this tool"})
        refs.append({"type": "catalog_file", "name": name, "path": str(CATALOG_FILES["tools"])})
    return refs


def _with_refs(kind: str, item: dict[str, Any]) -> dict[str, Any]:
    out = dict(item)
    out["references"] = _references_for(kind, item)
    return out


def _search_kind(kind: str, task: str, limit: int) -> list[tuple[dict[str, Any], float]]:
    """Vector + BM25 hybrid search over one catalog kind (contention-retried)."""
    for attempt in range(3):
        try:
            return [(_with_refs(kind, item), score) for item, score in _search_kind_once(kind, task, limit)]
        except Exception as exc:  # noqa: BLE001
            if attempt == 2:
                print(f"search {kind} failed: {str(exc)[:120]}", file=sys.stderr)
                return []
            time.sleep(0.6)
    return []


def _search_kind_once(kind: str, task: str, limit: int) -> list[tuple[dict[str, Any], float]]:
    with _collection_lock:
        col = _get_collection(kind)
        embedder = HashEmbedder()
        embedder.load_idf(_kind_idf_file(kind))
        task = _expand_query(_clean_task(task))
        query_vec = embedder.embed_batch([task])[0]
        pool = max(_BM25_POOL, limit)
        res = col.query(query_embeddings=[query_vec], n_results=pool) or {}
        ids = (res.get("ids") or [[]])[0]
        distances = (res.get("distances") or [[]])[0]
        query_features = [
            w for w in HashEmbedder._features(HashEmbedder(), task) if len(w) >= 4
        ]
        bm25 = _bm25_indexes.get(kind)
        bm25_scores = [bm25.score(query_features, name) if bm25 else 0.0 for name in ids]
        bm25_max = max(bm25_scores) if bm25_scores else 1.0
        if bm25_max <= 0:
            bm25_max = 1.0
        scored = []
        for i, (name, dist) in enumerate(zip(ids, distances)):
            cosine = max(0.0, 1.0 - dist)
            hybrid = 0.6 * cosine + 0.4 * bm25_scores[i] / bm25_max
            scored.append((name, round(hybrid, 4)))
    by_name = {i["name"]: i for i in _load_kind(kind)}
    return [
        (by_name[name], score)
        for name, score in sorted(scored, key=lambda x: x[1], reverse=True)[:limit]
        if name in by_name
    ]


def _item_matches(item: dict[str, Any], **filters: str) -> bool:
    field_map = {"platform": "platforms", "ide": "ides", "usage_area": "usage_areas"}
    for field, value in filters.items():
        if not value:
            continue
        actual = item.get(field_map.get(field, field))
        vals = actual if isinstance(actual, list) else ([actual] if actual else [])
        if not any(str(v).lower() == value.lower() for v in vals):
            return False
    return True


def _parse_picks(content: str, limit: int) -> list[dict]:
    """Parse a JSON array of picks from an LLM answer (fence/trailing-comma tolerant)."""
    fenced = re.search(r"```(?:json)?\s*(.*?)\s*```", content, re.DOTALL)
    if fenced:
        content = fenced.group(1)
    start, end = content.find("["), content.rfind("]")
    if start == -1 or end == -1:
        raise RuntimeError(f"no array in answer: {content[:120]}")
    body = content[start : end + 1]
    body = re.sub(r",\s*([}\]])", r"\1", body)
    picks = json.loads(body)
    return [p for p in picks if isinstance(p, dict)][: max(limit * 2, 12)]


def _rank_kind_llm(
    kind: str, task: str, items: list[dict[str, Any]], limit: int
) -> list[dict[str, Any]]:
    """DeepSeek semantic ranking over one catalog kind (workflows/mcpservers/agents)."""
    if not items:
        return []
    compact = [
        {"name": i["name"], "description": i["description"][:60]} for i in items[:80]
    ]
    prompt = (
        "TASK: " + task
        + "\n\nCATALOG (" + kind + "): "
        + json.dumps(compact, ensure_ascii=False)
        + f"\n\nReturn the {limit} most relevant items as a JSON array of "
        '{"name": "...", "reason": "..."} - use EXACT names from the catalog. '
        "ONLY the JSON array, no markdown."
    )
    content = ""
    try:
        data = _chat_completions([{"role": "user", "content": prompt}], timeout=25, max_tokens=4000, role="rank")
        content = data["choices"][0]["message"].get("content", "")
        picks = _parse_picks(content, limit)
    except Exception as exc:  # noqa: BLE001
        try:
            # retry once with a stricter prompt (DeepSeek often truncates the array)
            data = _chat_completions(
                [
                    {"role": "user", "content": prompt},
                    {"role": "assistant", "content": content[:400] or "[]"},
                    {"role": "user", "content": "That was invalid or empty. Reply with ONLY a valid JSON array of "
                     f"{limit} objects like [{{\"name\": \"...\", \"reason\": \"...\"}}]."},
                ],
                timeout=25, max_tokens=4000, role="rank",
            )
            content = data["choices"][0]["message"].get("content", "")
            picks = _parse_picks(content, limit)
        except Exception as exc2:  # noqa: BLE001
            print(f"{kind} LLM ranking failed ({exc2}); returning vector-only", file=sys.stderr)
            return [
                {**_with_refs(kind, item), "relevance": round(score, 3), "ranking": "vector",
                 "engines": ["vector"], "fallback": f"llm unavailable: {str(exc)[:80]}"}
                for item, score in _search_kind(kind, task, limit)
            ]
    by_name = {i["name"].lower(): i for i in items}
    reasons = {str(p.get("name", "")).lower(): str(p.get("reason", "")) for p in picks if isinstance(p, dict)}
    ranked = []
    for p in picks:
        if not isinstance(p, dict) or not p.get("name"):
            continue
        item = by_name.get(str(p["name"]).lower())
        if item:
            ranked.append({**_with_refs(kind, item), "relevance": 1.0, "ranking": "llm",
                           "engines": ["llm"], "llm_reason": reasons.get(str(p["name"]).lower(), "")})
        if len(ranked) >= limit:
            break
    return ranked


def _rank_kind_combined(
    kind: str, task: str, limit: int
) -> list[dict[str, Any]]:
    """Combined ranking over one catalog kind: vector candidates + LLM picks fused."""
    items = _load_kind(kind)
    vector = _search_kind(kind, task, limit=max(limit * 4, 12))
    llm = _rank_kind_llm(kind, task, items, max(limit * 2, 6))
    fused = _fuse(vector, llm, limit)
    for entry in fused:
        entry["ranking"] = "combined"
    return fused


def _rank_kind_llm_batch(
    kind: str, task_list: list[str], limit: int
) -> dict[str, list[dict[str, Any]]]:
    """One LLM call ranking MANY tasks against one catalog kind."""
    items = _load_kind(kind)
    compact_items = [
        {"name": i["name"], "description": i["description"][:40]} for i in items[:60]
    ]
    tasks_compact = [
        {"index": i, "task": task_list[i][:120]} for i in range(len(task_list))
    ]
    prompt = (
        f"You rank items from the {kind} catalog for multiple tasks.\n"
        "CATALOG (JSON): " + json.dumps(compact_items, ensure_ascii=False) + "\n\n"
        "TASKS:\n" + json.dumps(tasks_compact, ensure_ascii=False) + "\n\n"
        f"For EACH task return the {limit} most relevant items "
        "(EXACT catalog names).\n"
        'Return ONLY JSON: {"results": [{"index": 0, "final": [{"name": "...", '
        '"reason": "..."}]}]}'
    )
    try:
        data = _chat_completions(
            [{"role": "user", "content": prompt}], timeout=90, max_tokens=8000, role="rank"
        )
        obj = _parse_json_object(data["choices"][0]["message"].get("content", ""))
        results_raw = obj.get("results", [])
    except Exception as exc:  # noqa: BLE001
        print(f"{kind} batch LLM failed ({exc}); returning vector-only", file=sys.stderr)
        results_raw = []

    by_name = {i["name"].lower(): i for i in items}
    out: dict[str, list[dict[str, Any]]] = {}
    for task in task_list:
        out[task] = [
            {**_with_refs(kind, by_name[item["name"].lower()]), "relevance": round(score, 3),
             "ranking": "vector", "engines": ["vector"]}
            for item, score in _search_kind(kind, task, limit)
            if item["name"].lower() in by_name
        ]
    for raw in results_raw:
        if not isinstance(raw, dict) or "index" not in raw:
            continue
        idx = int(raw.get("index", -1))
        if not (0 <= idx < len(task_list)):
            continue
        task = task_list[idx]
        reasons = {}
        picks = []
        for f in raw.get("final", []):
            if not isinstance(f, dict) or not f.get("name"):
                continue
            item = by_name.get(str(f["name"]).lower())
            if item:
                picks.append(item)
                reasons[item["name"].lower()] = str(f.get("reason", ""))
        if picks:
            out[task] = [
                {**_with_refs(kind, item), "relevance": 1.0, "ranking": "llm", "engines": ["llm"],
                 "llm_reason": reasons.get(item["name"].lower(), "")}
                for item in picks[:limit]
            ]
    return out


def _register_catalog_tool_family(kind: str) -> None:
    """Add the full vector / llm / combined / for_task / batch tool family
    for one catalog kind (workflows, mcpservers, agents) - parity with skills."""
    from fastmcp.tools import Tool  # noqa: PLC0415

    def vector(task: str, *, limit: int = 5):
        return [
            {**item, "relevance": round(score, 3), "ranking": "vector",
             "engines": ["vector"], "catalog": kind}
            for item, score in _search_kind(kind, task, limit)
        ]

    def llm(task: str, *, limit: int = 5):
        return _rank_kind_llm(kind, task, _load_kind(kind), limit)

    def combined(task: str, *, limit: int = 5):
        return _rank_kind_combined(kind, task, limit)

    def for_task(task: str, *, limit: int = 5, use_llm: bool = False):
        return llm(task, limit=limit) if use_llm else vector(task, limit=limit)

    def batch(tasks: list[str], *, limit: int = 2):
        tasks = [t for t in (tasks or []) if (t or "").strip()][:15]
        if not tasks:
            return []
        ranked = _rank_kind_llm_batch(kind, tasks, limit)
        return [{"task": t, "skills": ranked.get(t, [])} for t in tasks]

    specs = [
        (vector, "vector", f"Vector-only ranking over the {kind} catalog (fast, ~10ms). Prefer get_{kind}_combined for best quality."),
        (llm, "llm", f"DeepSeek semantic ranking over the {kind} catalog (~10-30s, with reasons). Prefer get_{kind}_combined unless you need pure-LLM picks."),
        (combined, "combined", f"BEST DEFAULT ranking over the {kind} catalog: vector candidates + DeepSeek picks fused (reciprocal-rank, ~10-30s). Use this variant first."),
        (for_task, "for_task", f"Rank the {kind} catalog for a task (wrapper: use_llm=False -> vector, True -> llm)."),
        (batch, "batch", f"Rank the {kind} catalog for MANY tasks (up to 15) in one batched DeepSeek call."),
    ]
    # workflows already ships its own get_workflows_for_task decorator tool;
    # registering a duplicate corrupts the FastMCP component registry.
    if kind == "workflows":
        specs = [s for s in specs if s[1] != "for_task"]
    for fn, suffix, description in specs:
        tool = Tool.from_function(fn, name=f"get_{kind}_{suffix}", description=description)
        mcp.add_tool(tool)
        globals()[f"get_{kind}_{suffix}"] = tool.fn  # dashboard getattr() resolution


for _kind in ("workflows", "mcpservers", "agents", "docs", "tools", "features"):
    _register_catalog_tool_family(_kind)


# ---------------------------------------------------------------------------
# Query expansion (brand/abbreviation synonyms)
# ---------------------------------------------------------------------------

_QUERY_SYNONYMS = {
    "powerpoint": "pptx",
    "excel": "xlsx",
    "spreadsheet": "xlsx",
    "machinelearning": "ml",
    "auth": "authentication",
    "e2e": "end to end testing",
    "rest": "api rest",
    "k8s": "kubernetes",
    "shopping cart": "ecommerce commerce shop checkout cart",
    "webhook": "webhook api events callbacks integration",
    "idempotent": "idempotent payments api retries",
    "optimistic": "optimistic ui updates state",
    "debounce": "debouncing input search throttle",
    "landing page": "landing page marketing hero conversion",
    "kanban": "kanban board drag drop tasks",
    "multi tenant": "multi tenant saas schema isolation",
    "rate limit": "rate limiting throttling middleware",
    "rag": "retrieval augmented generation embeddings vector",
    "llm": "llm language model prompt",
    "deep learning": "deep learning neural network training",
    "ci cd": "ci cd pipeline github actions",
    "infra": "infrastructure terraform iac cloud",
    "monitoring": "monitoring observability metrics alerting",
    "docker": "docker container containerize",
    "mobile app": "mobile app react native expo ios android",
    "cross platform": "cross platform mobile desktop",
    "fine tune": "fine tuning peft lora model training",
    "finetune": "fine tuning peft lora model training",
    "unit test": "unit tests test driven testing",
    "expo": "expo react native mobile app",
    "mysql": "mysql sql database",
    "postgres": "postgresql sql database",
    "wordpress": "wordpress cms php",
    "stripe": "stripe payments checkout",
    "chatgpt": "openai gpt chat completions",
    "terraform": "terraform iac infrastructure",
}


def _expand_query(task: str) -> str:
    """Expand brand/abbreviation/phrase terms in a query to corpus vocabulary."""
    low = task.lower()
    expanded = task
    for key, syn in _QUERY_SYNONYMS.items():
        if " " in key:
            if key in low:
                expanded = expanded.replace(key, syn)
        else:
            expanded = re.sub(rf"\b{key}\b", syn, expanded, flags=re.IGNORECASE)
    return expanded


# ---------------------------------------------------------------------------
# Retrieval
# ---------------------------------------------------------------------------


def _clean_task(task: str) -> str:
    """Remove query noise that corrupts lexical ranking: file paths, URLs,
    drive letters, version pins. The vector/BM25 engines match on words, so
    path fragments like 'd:\\projects\\games\\snake' or 'C:/Users/...' inject
    generic tokens ('projects', 'games', 'users') that rank unrelated skills.
    """
    cleaned = re.sub(r"[a-zA-Z]:[\\/][^\s,;]+", " ", task)
    cleaned = re.sub(r"https?://[^\s,;]+", " ", cleaned)
    cleaned = re.sub(r"[\\/][a-zA-Z0-9_.-]+[\\/]", " ", cleaned)
    cleaned = re.sub(r"[^\w\s.-]", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned or task


def _vector_search(task: str, limit: int) -> list[tuple[dict[str, Any], float]]:
    _ensure_synced()
    task = _clean_task(task)
    task = _expand_query(task)
    with _collection_lock:
        col = _get_collection()
        query_vec = _get_embedder().embed_batch([task])[0]
        pool = max(_BM25_POOL, limit)
        res = col.query(query_embeddings=[query_vec], n_results=pool) or {}
        ids = (res.get("ids") or [[]])[0]
        distances = (res.get("distances") or [[]])[0]
        metas = (res.get("metadatas") or [[]])[0]
        docs = (res.get("documents") or [[]])[0]

        query_features = [
            w
            for w in HashEmbedder._features(HashEmbedder(), task)
            if len(w) >= 4
        ]
        bm25 = _bm25_index
        bm25_scores = []
        for name in ids:
            if bm25 is not None:
                bm25_scores.append(bm25.score(query_features, name))
            else:
                bm25_scores.append(0.0)
        bm25_max = max(bm25_scores) if bm25_scores else 0.0
        if bm25_max <= 0:
            bm25_max = 1.0

        scored: list[tuple[str, float, dict[str, Any], str]] = []
        for name, dist, meta, doc in zip(ids, distances, metas, docs):
            cosine = max(0.0, 1.0 - dist)
            hybrid = 0.6 * cosine + 0.4 * bm25_scores[len(scored)] / bm25_max
            scored.append((name, round(hybrid, 4), meta or {}, doc or ""))

    catalog = {s["name"]: s for s in _load_catalog()}
    results: list[tuple[dict[str, Any], float]] = []
    for name, hybrid, meta, doc in sorted(scored, key=lambda x: x[1], reverse=True)[:limit]:
        skill = catalog.get(name)
        if skill is None:
            skill = {
                "name": name,
                "category": meta.get("category", ""),
                "description": doc,
                "keywords": [],
                "when_to_use": "",
                "example_task": "",
            }
        results.append((skill, hybrid))
    return results


def _chat_completions(
    messages: list[dict[str, str]],
    timeout: int = 120,
    max_tokens: int = 3000,
    role: str = "default",
) -> dict[str, Any]:
    """OpenAI-compatible chat completion routed per role (llm_config.json:
    provider + model per role, e.g. opencode/go or deepseek-v4-flash).

    If the configured provider fails (bad key / unknown model / endpoint
    down), falls back to DeepSeek once so the system never hard-fails."""
    base_url, key, model = _llm_route(role)
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0,
        "max_tokens": max_tokens,
    }
    try:
        return _post_json(base_url, key, payload, timeout=timeout)
    except Exception as exc:  # noqa: BLE001
        # 1) best-known healthy provider (LLM tab health check)
        health = _llm_health_cached()
        if health and health.get("best"):
            hp, hm = health["best"]["provider"], health["best"]["model"]
            if hp != provider or hm != model:
                try:
                    fb_base, fb_key, _ = _llm_resolve(hp, hm)
                    if fb_base and fb_key:
                        payload["model"] = hm
                        return _post_json(fb_base, fb_key, payload, timeout=timeout)
                except Exception:  # noqa: BLE001
                    pass
        # 2) DeepSeek as the classic fallback
        dp = _LLM_PROVIDERS["deepseek"]
        if base_url == dp["base_url"] or not EMBED_API_KEY:
            raise
        print(
            f"LLM provider failed ({type(exc).__name__}: {str(exc)[:120]}); "
            "falling back to DeepSeek",
            file=sys.stderr,
        )
        emit_event("llm_fallback", role=role, error=str(exc)[:120])
        payload["model"] = "deepseek-v4-flash"
        return _post_json(dp["base_url"], EMBED_API_KEY, payload, timeout=timeout)


def _rank_llm_deepseek(task: str, catalog: list[dict[str, Any]], limit: int) -> list[str]:
    """Rank the FULL catalog semantically via the DeepSeek API."""
    compact = [
        {"name": s["name"], "description": s["description"][:80]}
        for s in catalog
    ]
    prompt = (
        "TASK: "
        + task
        + "\n\nSKILL CATALOG (JSON): "
        + json.dumps(compact, ensure_ascii=False)
        + f"\n\nReturn the {limit} most relevant skill names as a JSON array of "
        '{"name": "...", "reason": "..."} objects. ONLY the JSON array, no markdown.'
    )

    def parse(content: str) -> list[tuple[str, str]]:
        fenced = re.search(r"```(?:json)?\s*(.*?)\s*```", content, re.DOTALL)
        if fenced:
            content = fenced.group(1)
        start, end = content.find("["), content.rfind("]")
        if start == -1 or end == -1:
            raise RuntimeError(f"no JSON array in answer: {content[:200]}")
        items = json.loads(content[start : end + 1])
        return [
            (str(item["name"]), str(item.get("reason", "")))
            for item in items
            if isinstance(item, dict) and item.get("name")
        ]

    data = _chat_completions([{"role": "user", "content": prompt}], role="rank")
    content = data["choices"][0]["message"].get("content", "")
    try:
        return parse(content)
    except Exception:  # noqa: BLE001 - retry once with a stricter prompt
        data = _chat_completions(
            [
                {"role": "user", "content": prompt},
                {
                    "role": "assistant",
                    "content": content[:500] or "[]",
                },
                {
                    "role": "user",
                    "content": "That was invalid. Reply with ONLY a valid JSON array "
                    f'of {limit} objects like [{{"name": "...", "reason": "..."}}].',
                },
            ]
        )
        return parse(data["choices"][0]["message"].get("content", ""))


def _rank_llm_subagent(task: str, catalog: list[dict[str, Any]], limit: int) -> list[tuple[str, str]]:
    """Fallback: rank candidates via opencode's skill-ranker subagent (free model)."""
    compact = [
        {
            "name": s["name"],
            "description": s["description"][:120],
            "category": s.get("category", ""),
        }
        for s in catalog[:5]
    ]
    prompt = (
        "TASK: "
        + task
        + "\n\nSKILL CATALOG (JSON): "
        + json.dumps(compact, ensure_ascii=False)
        + f"\n\nYou MUST pick ONLY from the provided catalog. Return the {limit} "
        "most relevant skill names as a JSON array of "
        '{"name": "...", "reason": "..."} objects. ONLY valid JSON, no markdown.'
    )
    env = dict(os.environ)
    env["OPENCODE_DISABLE_PROJECT_CONFIG"] = "1"
    result = subprocess.run(
        [OPENCODE_BIN, "run", "--agent", "skill-ranker", "--format", "default", prompt],
        capture_output=True,
        text=True,
        timeout=60,
        env=env,
        encoding="utf-8",
        errors="replace",
    )
    output = (result.stdout or "").strip()
    if not output:
        raise RuntimeError(f"opencode produced no output: {result.stderr[:200]}")
    fenced = re.search(r"```(?:json)?\s*(.*?)\s*```", output, re.DOTALL)
    if fenced:
        output = fenced.group(1)
    start, end = output.find("["), output.rfind("]")
    if start == -1 or end == -1:
        raise RuntimeError(f"no JSON array in output: {output[:200]}")
    items = json.loads(output[start : end + 1])
    return [
        (str(item["name"]), str(item.get("reason", "")))
        for item in items
        if isinstance(item, dict) and item.get("name")
    ]


def _rank_llm(task: str, catalog: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
    """Semantic ranking of the full catalog, DeepSeek API first, subagent fallback."""
    picks: list[tuple[str, str]] = []
    if EMBED_API_KEY:
        picks = _rank_llm_deepseek(task, catalog, limit)
    else:
        picks = _rank_llm_subagent(task, catalog, limit)
    by_name = {s["name"].lower(): s for s in catalog}
    ranked = []
    for name, reason in picks:
        skill = by_name.get(name.lower())
        if skill:
            ranked.append(
                {
                    **skill,
                    "relevance": 1.0,
                    "ranking": "llm",
                    "llm_reason": reason or "",
                }
            )
        if len(ranked) >= limit:
            break
    return ranked


# ---------------------------------------------------------------------------
# Live research (triggered by every skill request)
# ---------------------------------------------------------------------------

RESEARCH_ENABLED = os.environ.get("RESEARCH_ENABLED", "1").lower() not in ("0", "false", "no")
RESEARCH_COOLDOWN = float(os.environ.get("RESEARCH_COOLDOWN", "300"))
RESEARCH_BUDGET = float(os.environ.get("RESEARCH_BUDGET", "25"))
RESEARCH_MAX_NEW = int(os.environ.get("RESEARCH_MAX_NEW", "4"))

_research_lock = threading.Lock()
_research_last_at = 0.0


def _research_for_task(task: str, force: bool = False) -> dict:
    """Run the live research pipeline for a task (budget guarded).

    force=True (used by get_skills_combined) bypasses the cooldown so every
    combined request triggers discovery; a running research is still
    single-flight (a concurrent call skips with a 'busy' event).
    """
    global _research_last_at
    if not RESEARCH_ENABLED:
        return {"skipped": "disabled"}
    now = time.time()
    if not force and now - _research_last_at < RESEARCH_COOLDOWN:
        emit_event(
            "research_skipped",
            task=task[:200],
            reason="cooldown",
            cooldown_s=round(RESEARCH_COOLDOWN),
        )
        return {"skipped": "cooldown"}
    if not _research_lock.acquire(blocking=False):
        emit_event("research_skipped", task=task[:200], reason="busy")
        return {"skipped": "busy"}
    try:
        import discover  # lazy import avoids circular dependency

        result = discover.research_task(
            task,
            budget_s=RESEARCH_BUDGET,
            max_new=RESEARCH_MAX_NEW,
        )
        _research_last_at = time.time()
        return result
    except Exception as exc:  # noqa: BLE001
        emit_event("research_error", task=task[:200], error=str(exc)[:200])
        return {"skipped": "error", "error": str(exc)[:150]}
    finally:
        _research_lock.release()


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------

_RRF_K = 60


def _fuse(
    vector: list[tuple[dict[str, Any], float]],
    llm: list[dict[str, Any]],
    limit: int,
) -> list[dict[str, Any]]:
    """Reciprocal-rank fusion of vector and LLM rankings.

    Each skill scores sum(1 / (K + rank)) per engine that ranked it, so a
    skill found by both engines (even mid-ranked) beats one found by a
    single engine. Returns the top `limit` skills tagged with which engines
    matched and the LLM's reason (if any).
    """
    rrf: dict[str, float] = {}
    engines: dict[str, list[str]] = {}
    for rank, (skill, _score) in enumerate(vector):
        name = skill["name"]
        rrf[name] = rrf.get(name, 0.0) + 1.0 / (_RRF_K + rank + 1)
        engines.setdefault(name, []).append("vector")
    for rank, entry in enumerate(llm):
        name = entry["name"]
        rrf[name] = rrf.get(name, 0.0) + 1.0 / (_RRF_K + rank + 1)
        engines.setdefault(name, []).append("llm")

    vector_by_name = {s["name"]: s for s, _ in vector}
    llm_reasons = {e["name"]: e.get("llm_reason", "") for e in llm}
    merged: list[dict[str, Any]] = []
    for name, score in sorted(rrf.items(), key=lambda kv: kv[1], reverse=True):
        skill = vector_by_name.get(name) or next(
            (e for e in llm if e["name"] == name), None
        )
        if not skill:
            continue
        merged.append(
            {
                **skill,
                "relevance": round(score, 4),
                "ranking": "combined",
                "engines": engines.get(name, []),
                "llm_reason": llm_reasons.get(name, ""),
            }
        )
        if len(merged) >= limit:
            break
    return merged


@mcp.tool()
def get_skills_vector(
    task: str,
    *,
    limit: int = 5,
) -> list[dict[str, Any]]:
    """Rank skills for a task using ONLY the local index (vector DB + BM25).

    Fast (~10ms): chromadb cosine top-50 pool re-ranked with word-level BM25.
    Good lexical recall; misses purely semantic matches that the LLM finds.
    Prefer get_skills_combined for best quality.

    Args:
        task: Natural-language description of the task the agent must do.
        limit: Maximum number of skills to return (default 5).
    """
    _research_for_task(task)
    results = [
        {**_with_refs("skills", skill), "relevance": score, "ranking": "vector", "engines": ["vector"]}
        for skill, score in _vector_search(task, limit)
    ]
    emit_event(
        "query",
        task=task[:200],
        limit=limit,
        use_llm=False,
        mode="vector",
        results=[s["name"] for s in results],
    )
    return results


@mcp.tool()
def get_skills_llm(
    task: str,
    *,
    limit: int = 5,
) -> list[dict[str, Any]]:
    """Rank skills for a task using ONLY the DeepSeek API semantic ranker.

    Slower (~10-30s): the full catalog is sent to deepseek-v4-flash which
    returns the most semantically relevant skills with reasons. Falls back
    to the opencode skill-ranker subagent if no API key, then to the local
    index on failure. Prefer get_skills_combined unless you need pure-LLM
    picks.

    Args:
        task: Natural-language description of the task the agent must do.
        limit: Maximum number of skills to return (default 5).
    """
    _research_for_task(task)
    try:
        ranked = _rank_llm(task, _load_catalog(), limit)
    except Exception as exc:  # noqa: BLE001
        print(f"LLM ranking failed ({exc}), returning vector results", file=sys.stderr)
        ranked = []
    if not ranked:
        ranked = get_skills_vector(task, limit=limit)
    ranked = [_with_refs("skills", r) for r in ranked]
    emit_event(
        "query",
        task=task[:200],
        limit=limit,
        use_llm=True,
        mode="llm",
        results=[s["name"] for s in ranked],
    )
    return ranked


def _parse_json_object(content: str) -> dict:
    """Extract the first JSON object from an LLM answer (fence/trailing-comma tolerant)."""
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", content, re.DOTALL)
    if fenced:
        content = fenced.group(1)
    start, end = content.find("{"), content.rfind("}")
    if start == -1 or end == -1:
        raise RuntimeError(f"no JSON object in answer: {content[:150]}")
    body = content[start : end + 1]
    body = re.sub(r",\s*([}\]])", r"\1", body)  # strip trailing commas
    return json.loads(body)


def _rank_llm_corrective(
    task: str,
    vector: list[tuple[dict[str, Any], float]],
    catalog: list[dict[str, Any]],
    limit: int,
) -> list[dict[str, Any]]:
    """Corrective ranking: the LLM validates the vector candidates AND picks
    its own candidates, then returns one final list.

    The vector results are INJECTED into the prompt so DeepSeek can
    distinguish related vs unrelated local-index hits (corrective phase) and
    supplement them with its own semantic picks from the full catalog.
    """
    vector_compact = [
        {
            "name": s["name"],
            "description": s["description"][:80],
            "category": s.get("category", ""),
            "vector_score": round(score, 3),
        }
        for s, score in vector[:12]
    ]
    catalog_compact = [
        {"name": s["name"], "description": s["description"][:40]}
        for s in catalog
    ]
    prompt = (
        "TASK: "
        + task
        + "\n\nVECTOR CANDIDATES from the local index (may contain noise): "
        + json.dumps(vector_compact, ensure_ascii=False)
        + "\n\nFULL CATALOG: "
        + json.dumps(catalog_compact, ensure_ascii=False)
        + "\n\n1) For EVERY vector candidate, decide if it is genuinely related "
        'to the task: {"name": "...", "related": true|false, "reason": "..."}.\n'
        "2) Then choose the FINAL best skills overall: the related vector "
        "candidates you keep plus your own best picks from the FULL CATALOG.\n"
        f'Return ONLY JSON: {{"vector_validation": [...], "final": [{{"name": "...", "reason": "..."}} x {limit}]}}'
    )
    def _call() -> dict:
        data = _chat_completions(
            [{"role": "user", "content": prompt}], timeout=45, max_tokens=6000, role="rank"
        )
        content = data["choices"][0]["message"].get("content", "")
        obj = _parse_json_object(content)
        if not obj.get("final"):
            raise RuntimeError("empty final list")
        return obj

    try:
        obj = _call()
    except Exception:  # noqa: BLE001 - one retry, then RRF fallback
        try:
            obj = _call()
        except Exception as exc:  # noqa: BLE001
            print(f"corrective ranking failed ({exc}); falling back to RRF fusion", file=sys.stderr)
            llm = _rank_llm(task, catalog, limit)
            return _fuse(vector, llm, limit)

    validation = {
        str(v.get("name", "")).lower(): v
        for v in obj.get("vector_validation", [])
        if isinstance(v, dict) and v.get("name")
    }
    vector_names = {s["name"] for s, _ in vector}
    by_name = {s["name"].lower(): s for s in catalog}
    final_names = [str(f["name"]) for f in obj.get("final", []) if isinstance(f, dict)]
    reasons = {
        str(f.get("name", "")).lower(): str(f.get("reason", ""))
        for f in obj.get("final", [])
        if isinstance(f, dict)
    }

    results: list[dict[str, Any]] = []
    for name in final_names:
        skill = by_name.get(name.lower())
        if not skill:
            continue
        in_vector = skill["name"] in vector_names
        val = validation.get(name.lower(), {})
        results.append(
            {
                **skill,
                "relevance": 1.0,
                "ranking": "combined",
                "engines": ["vector", "llm"] if in_vector else ["llm"],
                "corrected": bool(in_vector and not val.get("related", True)),
                "llm_reason": reasons.get(name.lower(), val.get("reason", "")),
            }
        )
        if len(results) >= limit:
            break
    return results


@mcp.tool()
def get_skills_combined(
    task: str,
    *,
    limit: int = 5,
) -> list[dict[str, Any]]:
    """Return INTEGRATED skills: research + vector + DeepSeek corrective ranking.

    BEST DEFAULT for skill ranking. Prefer this over get_skills_vector /
    get_skills_llm:

    1. ALWAYS runs live discovery for the task (new skills are found, written
       and indexed before ranking).
    2. The local index (vector + BM25) produces candidate hits.
    3. Those candidates are INJECTED into DeepSeek, which validates each one
       (corrective phase: related or noise), keeps the related ones and adds
       its own semantic picks from the full catalog.
    4. The final list is returned, tagged with engines used, whether a vector
       hit was corrected away, and the LLM reason.

    Args:
        task: Natural-language description of the task the agent must do.
        limit: Maximum number of skills to return (default 5).
    """
    _research_for_task(task, force=True)  # discovery runs on EVERY combined call
    pool = max(limit * 4, 12)
    vector = _vector_search(task, pool)
    try:
        ranked = _rank_llm_corrective(task, vector, _load_catalog(), limit)
    except Exception as exc:  # noqa: BLE001
        print(f"corrective combined failed ({exc}); falling back to RRF", file=sys.stderr)
        try:
            llm = _rank_llm(task, _load_catalog(), max(limit * 2, 6))
        except Exception:  # noqa: BLE001
            llm = []
        ranked = _fuse(vector, llm, limit)
    ranked = [_with_refs("skills", r) for r in ranked]
    emit_event(
        "query",
        task=task[:200],
        limit=limit,
        use_llm=True,
        mode="combined",
        results=[s["name"] for s in ranked],
    )
    return ranked


def _rank_llm_corrective_batch(
    task_list: list[str],
    vector_map: dict[str, list[tuple[dict[str, Any], float]]],
    catalog: list[dict[str, Any]],
    limit: int,
) -> dict[str, list[dict[str, Any]]]:
    """One corrective LLM call for MANY tasks (same logic as the single-task
    corrective ranker: vector candidates injected for validation + LLM picks).

    Returns {task: [ranked skill dicts]}.
    """
    tasks_compact = [
        {"index": i, "task": task_list[i][:120],
         "vector": [
             {"name": s["name"], "description": s["description"][:40],
              "category": s.get("category", ""), "score": round(sc, 2)}
             for s, sc in vector_map.get(task_list[i], [])[:5]
         ]}
        for i in range(len(task_list))
    ]
    catalog_compact = [
        {"name": s["name"], "description": s["description"][:20]} for s in catalog
    ]
    prompt = (
        "You rank agent skills for multiple tasks.\n"
        "FULL CATALOG (JSON): " + json.dumps(catalog_compact, ensure_ascii=False) + "\n\n"
        "TASKS with local-index vector candidates (may contain noise):\n"
        + json.dumps(tasks_compact, ensure_ascii=False)
        + "\n\nFor EACH task: validate each vector candidate (related: true/false) and "
        f"choose the FINAL best {limit} skills (keep related vector candidates + your "
        "own picks from the FULL CATALOG).\n"
        'Return ONLY JSON: {"results": [{"index": 0, "validation": [{"name": "...", '
        f'"related": true, "reason": "..."}}], "final": [{{"name": "...", "reason": "..."}}]}}]'
    )
    def _call() -> dict:
        data = _chat_completions(
            [{"role": "user", "content": prompt}], timeout=90, max_tokens=12000, role="rank"
        )
        content = data["choices"][0]["message"].get("content", "")
        obj = _parse_json_object(content)
        if not obj.get("results"):
            raise RuntimeError("empty results list")
        return obj

    try:
        obj = _call()
        results_raw = obj.get("results", [])
    except Exception as exc:  # noqa: BLE001 - one retry, then vector-only fallback
        try:
            obj = _call()
            results_raw = obj.get("results", [])
        except Exception as exc2:  # noqa: BLE001
            print(f"batch corrective failed ({exc2}); returning vector-only", file=sys.stderr)
            results_raw = []

    by_name = {s["name"].lower(): s for s in catalog}
    out: dict[str, list[dict[str, Any]]] = {}
    for task in task_list:
        vec = vector_map.get(task, [])
        out[task] = [
            {
                **skill,
                "relevance": round(score, 3),
                "ranking": "combined",
                "engines": ["vector"],
            }
            for skill, score in vec[:limit]
        ]
    for raw in results_raw:
        if not isinstance(raw, dict) or "index" not in raw:
            continue
        idx = int(raw.get("index", -1))
        if not (0 <= idx < len(task_list)):
            continue
        task = task_list[idx]
        vector_names = {s["name"] for s, _ in vector_map.get(task, [])}
        validation = {
            str(v.get("name", "")).lower(): v
            for v in raw.get("validation", [])
            if isinstance(v, dict) and v.get("name")
        }
        final_names = [str(f["name"]) for f in raw.get("final", []) if isinstance(f, dict)]
        reasons = {
            str(f.get("name", "")).lower(): str(f.get("reason", ""))
            for f in raw.get("final", [])
            if isinstance(f, dict)
        }
        results: list[dict[str, Any]] = []
        for name in final_names:
            skill = by_name.get(name.lower())
            if not skill:
                continue
            in_vector = skill["name"] in vector_names
            val = validation.get(name.lower(), {})
            results.append(
                {
                    **skill,
                    "relevance": 1.0,
                    "ranking": "combined",
                    "engines": ["vector", "llm"] if in_vector else ["llm"],
                    "corrected": bool(in_vector and not val.get("related", True)),
                    "llm_reason": reasons.get(name.lower(), val.get("reason", "")),
                }
            )
            if len(results) >= limit:
                break
        out[task] = results
    return out


@mcp.tool()
def get_skills_batch(
    tasks: list[str],
    *,
    limit: int = 3,
) -> list[dict[str, Any]]:
    """Rank skills for MANY tasks in one call (batched corrective ranking).

    Same pipeline as get_skills_combined (vector candidates injected into
    DeepSeek for corrective validation + its own picks) but all tasks share a
    single LLM call, making large-scale evaluation fast.

    Args:
        tasks: List of task descriptions (max ~15).
        limit: Maximum number of skills to return per task (default 3).
    """
    tasks = [t for t in (tasks or []) if (t or "").strip()][:8]
    if not tasks:
        return []
    vector_map = {t: _vector_search(t, limit=8) for t in tasks}
    ranked = _rank_llm_corrective_batch(tasks, vector_map, _load_catalog(), limit)
    results = []
    for t in tasks:
        results.append(
            {
                "task": t,
                "skills": [_with_refs("skills", sk) for sk in ranked.get(t, [])],
            }
        )
    emit_event(
        "query",
        task=f"[batch {len(tasks)} tasks]",
        limit=limit,
        use_llm=True,
        mode="combined-batch",
        results=[len(ranked.get(t, [])) for t in tasks],
    )
    return results


@mcp.tool()
def get_workflows_for_task(
    task: str,
    *,
    limit: int = 5,
    use_llm: bool = False,
) -> list[dict[str, Any]]:
    """Find the most relevant skill-usage WORKFLOWS for a task.

    Workflows are reusable plans that combine skills with LLM instructions
    step by step. Use when the agent wants a guided multi-skill procedure
    rather than a flat list of skills. use_llm=True adds DeepSeek semantic
    ranking (with reasons); combined = vector + LLM fused.

    Args:
        task: Natural-language description of the requirement.
        limit: Maximum workflows to return (default 5).
        use_llm: Use DeepSeek semantic ranking (True) or vector only (False).
    """
    if use_llm:
        return _rank_kind_combined("workflows", task, limit)
    return [
        {**item, "relevance": score, "ranking": "vector"}
        for item, score in _search_kind("workflows", task, limit)
    ]


@mcp.tool()
def get_workflow(name: str) -> dict[str, Any] | None:
    """Return a full workflow by name (steps, skills used, instructions, references)."""
    for item in _load_kind("workflows"):
        if item.get("name", "").lower() == name.lower():
            return _with_refs("workflows", item)
    return None


@mcp.tool()
def list_workflows(category: str | None = None) -> list[dict[str, Any]]:
    """List workflows, optionally filtered by category."""
    items = _load_kind("workflows")
    if category:
        items = [i for i in items if str(i.get("category", "")).lower() == category.lower()]
    return [_with_refs("workflows", i) for i in items]


@mcp.tool()
def list_workflow_categories() -> list[str]:
    """Distinct workflow categories."""
    return sorted({i.get("category", "general") for i in _load_kind("workflows")})


@mcp.tool()
def create_workflow(
    task: str,
    *,
    name: str | None = None,
    steps: list[str] | None = None,
    save: bool = True,
) -> dict[str, Any]:
    """Create a tailored workflow for a specific requirement.

    If `steps` is given they are stored as-is (each: "step text").
    Otherwise the LLM composes a workflow by grounding on the best matching
    skills (via the combined ranker) - name, description, category, and
    ordered steps that reference skills + LLM instructions. The workflow is
    saved to the workflows catalog + vector DB when save=True, so future
    tasks can retrieve it.

    Args:
        task: The requirement the workflow is for.
        name: Optional workflow name (slug); auto-generated if omitted.
        steps: Optional list of step instructions (skill-guided).
        save: Persist + index the workflow (default True).
    """
    if steps:
        items = _load_kind("workflows")
        wf_name = (name or task)[:60].lower().replace(" ", "-").replace("/", "-")
        wf = {
            "name": wf_name,
            "category": "custom",
            "description": f"Custom workflow for: {task}",
            "keywords": [w for w in re.findall(r"[a-z0-9]{4,}", task.lower())][:8],
            "steps": [{"step": str(i + 1), "skill": "", "instruction": s} for i, s in enumerate(steps)],
        }
        if save:
            items.append(wf)
            _save_kind("workflows", items)
            _sync_kind("workflows")
        return wf

    # LLM-composed workflow grounded in the best skills for the task
    skills = get_skills_combined(task, limit=5)
    skill_lines = [
        {"name": s["name"], "description": s["description"][:100]}
        for s in skills
    ]
    prompt = (
        "TASK: " + task
        + "\n\nTOP SKILLS: " + json.dumps(skill_lines, ensure_ascii=False)
        + "\n\nCompose a reusable WORKFLOW: a step-by-step plan that combines "
        "these skills with LLM usage instructions. Return ONLY JSON:\n"
        '{"name": "kebab-slug", "description": "one sentence", '
        '"category": "general", "keywords": ["a","b"], '
        '"steps": [{"step": "1", "skill": "skill-name-or-empty", '
        '"instruction": "what to do with the LLM/skill"}]}'
        " - 4 to 7 steps, each instruction concrete and actionable."
    )
    try:
        data = _chat_completions([{"role": "user", "content": prompt}], timeout=45, max_tokens=4000, role="workflow")
        obj = _parse_json_object(data["choices"][0]["message"].get("content", ""))
        wf = {
            "name": _sanitize_name_workflow(obj.get("name") or task),
            "description": str(obj.get("description", ""))[:300],
            "category": str(obj.get("category", "general"))[:40],
            "keywords": [str(k) for k in obj.get("keywords", [])][:10],
            "steps": obj.get("steps", [])[:7],
        }
    except Exception as exc:  # noqa: BLE001
        wf = {
            "name": _sanitize_name_workflow(task),
            "description": f"Workflow for: {task}",
            "category": "general",
            "keywords": [],
            "steps": [{"step": "1", "skill": "", "instruction": task}],
        }
    if save:
        items = _load_kind("workflows")
        items = [i for i in items if i["name"] != wf["name"]]
        items.append(wf)
        _save_kind("workflows", items)
        _sync_kind("workflows")
        emit_event("workflow_created", name=wf["name"], task=task[:150])
    return _with_refs("workflows", wf)


def _sanitize_name_workflow(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60]
    return slug or "workflow"


@mcp.tool()
def search_mcp_servers(
    query: str | None = None,
    *,
    platform: str | None = None,
    ide: str | None = None,
    category: str | None = None,
    limit: int = 10,
    use_llm: bool = False,
) -> list[dict[str, Any]]:
    """Search the MCP server catalog (install guides, platforms, IDEs).

    Includes well-known MCP servers with their install command, source URL,
    supported platforms (windows/linux/mac) and IDEs (opencode, claude,
    cursor, devin, cline...). Filter by platform, IDE, or category.
    use_llm=True adds DeepSeek semantic ranking (combined = vector + LLM).

    Args:
        query: Free-text search (vector similarity over the catalog).
        platform: Filter by platform, e.g. 'windows'.
        ide: Filter by IDE/agent, e.g. 'opencode'.
        category: Filter by category, e.g. 'database'.
        limit: Maximum results (default 10).
        use_llm: Use DeepSeek semantic ranking (True) or vector only (False).
    """
    if use_llm and query:
        items = _rank_kind_combined("mcpservers", query, max(limit * 3, 10))
    else:
        items = [_with_refs("mcpservers", i) for i in _load_kind("mcpservers")]
        if query:
            items = [item for item, _ in _search_kind("mcpservers", query, max(limit * 3, 10))]
    filtered = [
        item for item in items
        if _item_matches(item, platform=platform or "", ide=ide or "", category=category or "")
    ]
    return filtered[:limit]


@mcp.tool()
def get_mcp_server(name: str) -> dict[str, Any] | None:
    """Full detail of an MCP server (install, platforms, IDEs, source, references)."""
    for item in _load_kind("mcpservers"):
        if item.get("name", "").lower() == name.lower():
            return _with_refs("mcpservers", item)
    return None


@mcp.tool()
def add_mcp_server(
    name: str,
    description: str,
    *,
    source_url: str = "",
    install: str = "",
    platforms: list[str] | None = None,
    ides: list[str] | None = None,
    category: str = "general",
    keywords: list[str] | None = None,
) -> dict[str, Any]:
    """Add an MCP server to the catalog.

    It is indexed for search AND its source URL is added to the tracked
    sources list (purpose 'mcp') so discovery can check it regularly.

    Args:
        name: Server name (slug).
        description: What it does.
        source_url: Repository/website URL.
        install: Install command (npx/uvx/pip/docker).
        platforms: ['windows','linux','mac'].
        ides: Supported agents/IDEs (opencode, claude, cursor, devin...).
        category: e.g. 'database', 'browser', 'cloud'.
        keywords: Search keywords.
    """
    items = _load_kind("mcpservers")
    if any(i["name"].lower() == name.lower() for i in items):
        return {"error": f"MCP server '{name}' already exists", "added": False}
    entry = {
        "name": name,
        "category": category,
        "description": description,
        "source_url": source_url,
        "install": install,
        "platforms": platforms or ["windows", "linux", "mac"],
        "ides": ides or ["opencode", "claude", "cursor"],
        "keywords": keywords or [],
    }
    items.append(entry)
    _save_kind("mcpservers", items)
    _sync_kind("mcpservers")
    if source_url:
        try:
            import discover  # noqa: PLC0415

            sources = discover.load_sources()
            discover.add_source(sources, name, source_url, "marketplace", purpose="mcp")
        except Exception:  # noqa: BLE001
            pass
    emit_event("mcpserver_added", name=name, category=category)
    return {**entry, "added": True}


@mcp.tool()
def search_agents(
    query: str | None = None,
    *,
    usage_area: str | None = None,
    platform: str | None = None,
    category: str | None = None,
    limit: int = 10,
    use_llm: bool = False,
) -> list[dict[str, Any]]:
    """Search the AI agent / IDE catalog (coding, video, audio, design...).

    Includes CLI agents, IDEs, extensions, platforms, and visual tools
    (e.g. ComfyUI for video/image/audio) with install commands, tutorials,
    and related skills. Filter by usage area (coding, video, audio, image,
    design, automation, agents, chat, local-llm, rag...), platform, or
    category. use_llm=True adds DeepSeek semantic ranking (combined).

    Args:
        query: Free-text search.
        usage_area: Filter by usage area, e.g. 'video' or 'coding'.
        platform: Filter by platform, e.g. 'windows'.
        category: Filter by category, e.g. 'cli-agent' or 'visual-tool'.
        limit: Maximum results (default 10).
        use_llm: Use DeepSeek semantic ranking (True) or vector only (False).
    """
    if use_llm and query:
        items = _rank_kind_combined("agents", query, max(limit * 3, 10))
    else:
        items = [_with_refs("agents", i) for i in _load_kind("agents")]
        if query:
            items = [item for item, _ in _search_kind("agents", query, max(limit * 3, 10))]
    filtered = [
        item for item in items
        if _item_matches(item, platform=platform or "", category=category or "")
        and (not usage_area or any(
            str(u).lower() == usage_area.lower() for u in (item.get("usage_areas") or [])))
    ]
    return filtered[:limit]


@mcp.tool()
def get_agent(name: str) -> dict[str, Any] | None:
    """Full detail of an AI agent / IDE (install, tutorials, usage areas, references)."""
    for item in _load_kind("agents"):
        if item.get("name", "").lower() == name.lower():
            return _with_refs("agents", item)
    return None


@mcp.tool()
def add_agent(
    name: str,
    description: str,
    *,
    usage_areas: list[str] | None = None,
    platforms: list[str] | None = None,
    install: str = "",
    source_url: str = "",
    tutorial: str = "",
    category: str = "cli-agent",
    keywords: list[str] | None = None,
) -> dict[str, Any]:
    """Add an AI agent / IDE to the catalog (with install + tutorial links).

    The source URL is added to the tracked sources list (purpose 'agents').

    Args:
        name: Agent/IDE name (slug).
        description: What it is and what it is for.
        usage_areas: e.g. ['coding'], ['video','image'], ['agents'].
        platforms: Supported platforms.
        install: Install command or download instructions.
        source_url: Website/repository URL.
        tutorial: Documentation/tutorial URL.
        category: e.g. 'cli-agent', 'ide', 'visual-tool', 'platform'.
        keywords: Search keywords.
    """
    items = _load_kind("agents")
    if any(i["name"].lower() == name.lower() for i in items):
        return {"error": f"Agent '{name}' already exists", "added": False}
    entry = {
        "name": name,
        "category": category,
        "description": description,
        "usage_areas": usage_areas or ["coding"],
        "platforms": platforms or ["windows", "linux", "mac"],
        "install": install,
        "source_url": source_url,
        "tutorial": tutorial,
        "keywords": keywords or [],
    }
    items.append(entry)
    _save_kind("agents", items)
    _sync_kind("agents")
    if source_url:
        try:
            import discover  # noqa: PLC0415

            sources = discover.load_sources()
            discover.add_source(sources, name, source_url, "marketplace", purpose="agents")
        except Exception:  # noqa: BLE001
            pass
    emit_event("agent_added", name=name, category=category, usage_areas=usage_areas or [])
    return {**entry, "added": True}


@mcp.tool()
def get_skills_for_task(
    task: str,
    *,
    limit: int = 5,
    use_llm: bool = False,
) -> list[dict[str, Any]]:
    """Return the most relevant skills for a task (backwards-compatible).

    use_llm=False: local index only (see get_skills_vector, ~10ms).
    use_llm=True: DeepSeek semantic ranking (see get_skills_llm, ~10-30s).

    For the best of both worlds call get_skills_combined instead.

    Args:
        task: Natural-language description of the task the agent must do.
        limit: Maximum number of skills to return (default 5).
        use_llm: Use DeepSeek semantic ranking instead of the local index.
    """
    if use_llm:
        return get_skills_llm(task, limit=limit)
    return get_skills_vector(task, limit=limit)


@mcp.tool()
def list_all_skills(category: str | None = None) -> list[dict[str, Any]]:
    """List every skill in the catalog, optionally filtered by category."""
    skills = _load_catalog()
    if category:
        skills = [s for s in skills if s.get("category", "").lower() == category.lower()]
    return [_with_refs("skills", s) for s in skills]


@mcp.tool()
def get_skill(name: str) -> dict[str, Any] | None:
    """Return the full detail of a single skill by exact name.

    Includes the complete SKILL.md content in 'file_content' so agents can
    read the skill's full instructions through the MCP without touching the
    filesystem.

    Args:
        name: Exact skill name, e.g. 'pygame-game-development'.
    """
    for skill in _load_catalog():
        if skill.get("name", "").lower() == name.lower():
            content = ""
            source = skill.get("source", "")
            if source:
                path = BASE_DIR / source
                if path.is_file():
                    content = path.read_text(encoding="utf-8", errors="replace")
            return {**_with_refs("skills", skill), "file_content": content}
    return None


@mcp.tool()
def list_categories() -> list[str]:
    """List the distinct categories present in the skill catalog."""
    return sorted({s.get("category", "uncategorized") for s in _load_catalog()})


@mcp.tool()
def add_skill(
    name: str,
    description: str,
    *,
    category: str = "general",
) -> dict[str, Any]:
    """Add a new skill.

    Creates skills/<name>/SKILL.md in this project AND registers it in
    ~/.claude/skills so opencode loads it after restart. The vector DB is
    synced immediately.

    Args:
        name: Unique skill name (slug, e.g. 'async-error-handling').
        description: One-line description of what the skill teaches.
        category: Grouping tag (e.g. 'engineering', 'research', 'security').
    """
    existing = {s["name"].lower() for s in _load_catalog()}
    if name.lower() in existing:
        return {"error": f"Skill '{name}' already exists.", "added": False}

    frontmatter = (
        "---\n"
        f"name: {name}\n"
        f"description: {description}\n"
        "---\n"
    )
    written = []
    for target in (SKILLS_DIR, CLAUDE_SKILLS_DIR):
        try:
            folder = target / name
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "SKILL.md").write_text(frontmatter, encoding="utf-8")
            written.append(str(folder))
        except OSError as exc:
            print(f"Could not write to {target}: {exc}", file=sys.stderr)

    stats = _sync_db()
    emit_event("skill_added", name=name, description=description[:120], category=category)
    return {
        "name": name,
        "description": description,
        "category": category,
        "added": True,
        "written_to": written,
        "sync": stats,
    }


_ADVICE_DEADLINE_S = 140  # hard cap: degrade remaining categories to vector after this

# Final reviewer step for task advice (polish/optimize the report before it
# reaches the user agent). Point REVIEWER_BASE_URL/API_KEY/MODEL at any
# OpenAI-compatible API (e.g. Claude Opus 5) - defaults to DeepSeek.
REVIEWER_ENABLED = os.environ.get("REVIEWER_ENABLED", "1").lower() not in ("0", "false", "no")
REVIEWER_BASE_URL = os.environ.get("REVIEWER_BASE_URL", "https://api.deepseek.com")
REVIEWER_API_KEY = os.environ.get("REVIEWER_API_KEY", "") or os.environ.get("DEEPSEEK_API_KEY", "")
REVIEWER_MODEL = os.environ.get("REVIEWER_MODEL", "deepseek-v4-flash")


def _advice_preprocess(requirement: str) -> dict[str, Any]:
    """LLM pre-processing: requirement -> intent + per-catalog search queries."""
    fallback = {
        "intent": requirement,
        "queries": {k: [requirement] for k in ("skills", "workflows", "mcpservers", "agents", "docs", "tools", "features")},
    }
    prompt = (
        "You are a task-intent analyst for an AI coding agent.\n"
        "REQUIREMENT: " + requirement + "\n\n"
        'Return ONLY JSON: {"intent": "<one line: what the user wants>", '
        '"queries": {"skills": ["<1-2 short search phrases>"], '
        '"workflows": ["<1-2 phrases>"], "mcpservers": ["<1-2 phrases>"], '
        '"agents": ["<1-2 phrases>"], "docs": ["<1-2 phrases>"], '
        '"tools": ["<1-2 phrases>"], "features": ["<1-2 phrases>"]}}. Each phrase '
        "is 5-12 words, optimized for semantic catalog search (skills = how-to "
        "knowledge, workflows = reusable step plans, mcpservers = tools/servers "
        "to connect, agents = AI agents/IDEs/platforms, docs = official "
        "documentation / reference pages, tools = free/open-source software tools)."
    )
    try:
        data = _chat_completions([{"role": "user", "content": prompt}], timeout=25, max_tokens=1200, role="advice")
        obj = _parse_json_object(data["choices"][0]["message"].get("content", ""))
        out = {"intent": str(obj.get("intent") or requirement), "queries": {}}
        for kind in ("skills", "workflows", "mcpservers", "agents", "docs", "tools", "features"):
            raw = (obj.get("queries", {}) or {}).get(kind, []) or []
            qs = [str(q).strip() for q in raw if str(q).strip()]
            out["queries"][kind] = qs[:2] or [requirement]
        return out
    except Exception as exc:  # noqa: BLE001
        print(f"advice preprocess failed ({exc}); using raw requirement", file=sys.stderr)
        return fallback


def _advice_postprocess(
    requirement: str, intent: str, categories: dict[str, list[dict[str, Any]]]
) -> dict[str, Any]:
    """LLM post-processing: catalog hits -> concrete advice for the agent."""
    compact = {
        kind: [{"name": i["name"], "description": i["description"][:90]} for i in items]
        for kind, items in categories.items()
    }
    prompt = (
        "You give implementation advice to an AI coding agent.\n"
        "REQUIREMENT: " + requirement + "\nINTENT: " + intent + "\n\n"
        "TOP MATCHES PER CATALOG (JSON): " + json.dumps(compact, ensure_ascii=False) + "\n\n"
        'Return ONLY JSON: {"summary": "<2-3 sentence plan>", '
        '"recommended": {"skills": ["<EXACT names>"], "workflow": "<name or null>", '
        '"mcpserver": "<name or null>", "agent": "<name or null>", '
        '"docs": ["<EXACT doc names>"], "tools": ["<EXACT tool names>"], '
        '"features": ["<EXACT feature names>"]}, '
        '"plan": [{"phase": "<phase name>", "actions": ["<action>", ...]} ...2-4 phases], '
        '"steps": ["<step>", ...3-6], "cautions": ["<caution>", ...0-3]}. '
        "Use EXACT catalog names; use null / empty array when a category adds nothing. "
        "The plan must be ordered phases (e.g. Setup, Implement, Verify)."
    )

    def fallback() -> dict[str, Any]:
        top = {}
        for kind, items in categories.items():
            top[kind] = [i["name"] for i in items[:2]]
        steps = []
        if top.get("skills"):
            steps.append("Load the top skills: " + ", ".join(top["skills"][:3]))
        if top.get("workflows"):
            steps.append("Follow the workflow: " + top["workflows"][0])
        if top.get("mcpservers"):
            steps.append("Connect / install the MCP server: " + top["mcpservers"][0])
        if top.get("agents"):
            steps.append("Use the agent/platform: " + top["agents"][0])
        if top.get("docs"):
            steps.append("Consult the documentation: " + ", ".join(top["docs"][:2]))
        if top.get("tools"):
            steps.append("Use the open-source tools: " + ", ".join(top["tools"][:2]))
        if top.get("features"):
            steps.append("Include the features: " + ", ".join(top["features"][:2]))
        steps.append("Implement, then verify before completing.")
        return {
            "summary": f"Apply the recommended skills, workflow and tools for: {requirement}",
            "recommended": {
                "skills": top.get("skills", []),
                "workflow": (top.get("workflows") or [None])[0],
                "mcpserver": (top.get("mcpservers") or [None])[0],
                "agent": (top.get("agents") or [None])[0],
                "docs": top.get("docs", []),
                "tools": top.get("tools", []),
                "features": top.get("features", []),
            },
            "plan": [
                {"phase": "Setup", "actions": [s for s in steps[:2]]},
                {"phase": "Implement", "actions": [s for s in steps[2:4]]},
                {"phase": "Verify", "actions": [s for s in steps[4:]]},
            ],
            "steps": steps, "cautions": [],
        }

    try:
        data = _chat_completions([{"role": "user", "content": prompt}], timeout=25, max_tokens=2000, role="advice")
        obj = _parse_json_object(data["choices"][0]["message"].get("content", ""))
        rec = obj.get("recommended", {}) or {}
        steps = [str(s) for s in obj.get("steps", []) if str(s).strip()]
        cautions = [str(c) for c in obj.get("cautions", []) if str(c).strip()]
        plan_raw = obj.get("plan") or []
        plan = [
            {"phase": str(ph.get("phase") or f"Phase {i + 1}"),
             "actions": [str(a) for a in (ph.get("actions") or []) if str(a).strip()]}
            for i, ph in enumerate(plan_raw)
            if isinstance(ph, dict)
        ]
        if not plan:
            plan = [{"phase": "Implementation", "actions": steps or ["Implement, then verify."]}]
        if not steps:
            raise RuntimeError("no steps")
        return {
            "summary": str(obj.get("summary") or requirement),
            "recommended": {
                "skills": [str(s) for s in rec.get("skills", []) if str(s).strip()],
                "workflow": rec.get("workflow") or None,
                "mcpserver": rec.get("mcpserver") or None,
                "agent": rec.get("agent") or None,
                "docs": [str(s) for s in rec.get("docs", []) if str(s).strip()],
                "tools": [str(s) for s in rec.get("tools", []) if str(s).strip()],
                "features": [str(s) for s in rec.get("features", []) if str(s).strip()],
            },
            "plan": plan,
            "steps": steps,
            "cautions": cautions,
        }
    except Exception as exc:  # noqa: BLE001
        print(f"advice postprocess failed ({exc}); using generic advice", file=sys.stderr)
        return fallback()


@mcp.tool()
def _advice_review(requirement: str, advice: dict[str, Any]) -> dict[str, Any]:
    """Final reviewer: polish + optimize the task-advice report with the
    configured reviewer model (REVIEWER_MODEL, default DeepSeek; point it at
    Claude Opus 5 etc. via REVIEWER_BASE_URL/API_KEY/MODEL). The schema is
    preserved; on any failure the original report is returned unchanged."""
    if not REVIEWER_ENABLED or not REVIEWER_API_KEY:
        return advice
    prompt = (
        "You are the FINAL REVIEWER for a full-catalog advice report produced "
        "by the MCP Skills server. Polish and optimize the report so an AI "
        "coding agent can act on it immediately.\n\n"
        "REQUIREMENT: " + requirement + "\n\n"
        "ADVICE REPORT (JSON): " + json.dumps(advice, ensure_ascii=False) + "\n\n"
        "Rules:\n"
        "- Keep the EXACT same JSON schema (summary, recommended, plan, steps, "
        "cautions, references, how_to_read, recommended_workflow).\n"
        "- Use EXACT catalog names from the report - never invent new ones.\n"
        "- Sharpen the summary to be concrete and actionable.\n"
        "- Reorder/merge steps and plan phases for the best execution order "
        "(3-6 steps, 2-4 phases).\n"
        "- Keep cautions concise and high-value (max 4).\n"
        "- Do not add recommendations that are not in the report.\n"
        'Respond with ONLY the polished JSON, no markdown.'
    )
    try:
        data = _chat_completions([{"role": "user", "content": prompt}], timeout=45, max_tokens=3000, role="reviewer")
        content = data["choices"][0]["message"].get("content", "")
        polished = _parse_json_object(content)
        if isinstance(polished, dict) and polished.get("summary") and polished.get("steps"):
            return polished
        print("advice reviewer returned incomplete JSON; keeping original", file=sys.stderr)
    except Exception as exc:  # noqa: BLE001
        print(f"advice reviewer failed ({exc}); keeping original", file=sys.stderr)
    return advice


@mcp.tool()
def sync_skills() -> dict[str, Any]:
    """Re-index everything: skills + workflows + MCP servers + agents.

    New items are embedded+added, changed items re-embedded, removed items
    deleted (content-hash detection), for every catalog kind.
    """
    stats = _sync_db()
    for kind_result in _sync_all_kinds().values():
        stats[f"{kind_result['kind']}:added"] = kind_result["added"]
        stats[f"{kind_result['kind']}:updated"] = kind_result["updated"]
        stats[f"{kind_result['kind']}:removed"] = kind_result["removed"]
    emit_event("sync_all", **{k: v for k, v in stats.items() if isinstance(v, (int, float, str))})
    return stats


@mcp.tool()
def get_related_docs(task: str, *, limit: int = 5) -> list[dict[str, Any]]:
    """Find documentation / reference pages relevant to a task.

    Combined ranking over the docs catalog (vector + DeepSeek fused). Each hit
    has name, description, category, keywords and the docs url - use the url
    when you need the actual documentation page.
    """
    return _rank_kind_combined("docs", task, limit)


@mcp.tool()
def get_system_mcp_status() -> dict[str, Any]:
    """Live status of the MCP servers INSTALLED on this machine, read from the
    local agent-mcp-orchestrator dashboard (default http://127.0.0.1:8790,
    override with ORCHESTRATOR_DASHBOARD_URL).

    Returns ONLY installed servers (HTTP/SSE services, frontends, stdio
    servers agents spawn) - the installable catalog is deliberately NOT
    included, so an agent never mistakes a catalog entry for a running
    service. Call this to know which MCP servers are actually available
    locally before using them in the advice plan.
    """
    base = os.environ.get("ORCHESTRATOR_DASHBOARD_URL", "http://127.0.0.1:8790").rstrip("/")
    url = base + "/api/servers"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "opencode/1"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        return {
            "error": f"agent-mcp-orchestrator dashboard unreachable at {url}: {exc}",
            "installed": [],
        }
    installed: list[dict[str, Any]] = []
    for group in ("http", "frontends", "stdio"):
        for s in (data.get(group) or []) if isinstance(data, dict) else []:
            installed.append(
                {
                    "group": group,
                    "name": s.get("name"),
                    "status": s.get("status", "unknown"),
                    "port": s.get("port"),
                    "transport": s.get("protocol") or s.get("transport") or group,
                    "url": s.get("url", ""),
                }
            )
    emit_event("system_mcp_status", installed=len(installed))
    return {
        "source": "agent-mcp-orchestrator (local)",
        "installed": installed,
        "count": len(installed),
        "note": "Only servers installed on this machine are listed; the installable catalog is excluded by design.",
    }


# ---------------------------------------------------------------------------
# Generalized plan report (attached to every get_task_advice result)
# ---------------------------------------------------------------------------

_SECTION_SPECS: list[tuple[str, str, list[str]]] = [
    ("executive_summary", "Executive Summary", ["skills", "workflows"]),
    ("goals", "Goals & Success Criteria", ["features", "workflows"]),
    ("constraints", "Core Engineering Constraints", ["skills", "docs"]),
    ("architecture", "Target Architecture & Stack", ["mcpservers", "agents", "skills"]),
    ("repo", "Repository / Monorepo Strategy", ["workflows", "docs"]),
    ("domains", "Functional Domain Decomposition", ["features", "skills"]),
    ("data", "Data Architecture & Schema", ["skills", "docs"]),
    ("api", "API Methodology", ["skills"]),
    ("frontend", "Frontend / UI Methodology", ["skills"]),
    ("agent_model", "Agent-MCP Operating Model", ["agents", "mcpservers"]),
    ("system_mcp", "System MCP Discovery (agent-mcp-orchestrator)", []),
    ("knowledge", "Knowledge / Memory Model", ["tools", "skills"]),
    ("project_knowledge", "Project Knowledge Persistence & Re-Advice Loop", []),
    ("lifecycle", "Full Development Lifecycle", ["workflows"]),
    ("testing", "Testing Strategy", ["skills", "tools"]),
    ("deployment", "Deployment & Environments", ["skills", "mcpservers"]),
    ("phases", "Implementation Phases", ["workflows"]),
    ("backlog", "Master Backlog / TODOs", ["workflows"]),
    ("done", "Definition of Done", ["workflows", "skills"]),
    ("risks", "Risks & Mitigations", ["skills"]),
    ("checklist", "First Execution Checklist", ["workflows", "skills"]),
]

_ITEM_READERS = {
    "skills": lambda name: f'get_skill("{name}")',
    "workflows": lambda name: f'get_workflow("{name}")',
    "mcpservers": lambda name: f'get_mcp_server("{name}")',
    "agents": lambda name: f'get_agent("{name}")',
    "docs": lambda name: f'get_related_docs("{name}")',
    "tools": lambda name: f'get_tools_combined("{name}")',
    "features": lambda name: f'get_features_combined("{name}")',
}

# how many hits get_task_advice returns per catalog (user asked for richer
# advice: e.g. rank 20 skills, and more MCP candidates to choose from)
_ADVICE_CATALOG_LIMITS = {
    "skills": 20,
    "workflows": 12,
    "mcpservers": 15,
    "agents": 12,
    "docs": 10,
    "tools": 10,
    "features": 10,
}

# ---------------------------------------------------------------------------
# Permanent advice cache: every full task-advice report is stored with its
# prompt (vectorized with the stable hashing embedder) so later tasks get
# 'similar past advice' - cached prompts + full advice summaries + the LLM
# that produced them + cosine similarity to the new prompt.
# ---------------------------------------------------------------------------

ADVICE_CACHE_ENABLED = os.environ.get("ADVICE_CACHE_ENABLED", "1").lower() not in ("0", "false", "no")
ADVICE_CACHE_DIR = BASE_DIR / "advice_cache"


def _advice_cache_embedder() -> "HashEmbedder":
    """Stable, corpus-independent vectors for cache similarity (default
    IDF weights - deterministic across restarts and index changes)."""
    return HashEmbedder()


def _advice_cache_search(prompt: str, k: int = 3) -> list[dict[str, Any]]:
    if not ADVICE_CACHE_ENABLED:
        return []
    try:
        col = _get_collection("advice_cache")
        if col.count() == 0:
            return []
        emb = _advice_cache_embedder()
        vec = emb.embed_batch([prompt[:500]])[0]
        res = col.query(query_embeddings=[vec], n_results=min(k, col.count()),
                        include=["metadatas", "documents", "distances"])
        out: list[dict[str, Any]] = []
        metas = (res.get("metadatas") or [[]])[0]
        docs = (res.get("documents") or [[]])[0]
        dists = (res.get("distances") or [[]])[0]
        for i, meta in enumerate(metas):
            meta = meta or {}
            dist = dists[i] if i < len(dists) else 0.0
            out.append({
                "id": meta.get("id", ""),
                "prompt": (docs[i] if i < len(docs) else meta.get("prompt", ""))[:300],
                "requirement": meta.get("requirement", "")[:200],
                "advice_summary": meta.get("advice_summary", "")[:400],
                "llm": meta.get("llm", ""),
                "elapsed_s": meta.get("elapsed_s", 0),
                "cached_at": meta.get("ts", 0),
                "similarity": round(max(0.0, 1.0 - dist), 4),
            })
        return out
    except Exception as exc:  # noqa: BLE001
        print(f"advice cache search failed ({exc})", file=sys.stderr)
        return []


def _advice_cache_store(prompt: str, result: dict[str, Any]) -> None:
    if not ADVICE_CACHE_ENABLED:
        return
    try:
        col = _get_collection("advice_cache")
        emb = _advice_cache_embedder()
        vec = emb.embed_batch([prompt[:500]])[0]
        advice = result.get("advice") or {}
        cache_id = hashlib.sha1(prompt[:500].encode("utf-8")).hexdigest()[:16]
        meta = {
            "id": cache_id,
            "prompt": prompt[:500],
            "requirement": str(result.get("requirement") or "")[:300],
            "advice_summary": str(advice.get("summary") or "")[:600],
            "llm": _llm_route("advice")[2],
            "elapsed_s": float(result.get("elapsed_s") or 0),
            "ts": time.time(),
        }
        col.upsert(
            ids=[cache_id],
            embeddings=[vec],
            documents=[prompt[:400]],
            metadatas=[meta],
        )
        # persist the FULL report so agents can retrieve it later
        try:
            ADVICE_CACHE_DIR.mkdir(parents=True, exist_ok=True)
            (ADVICE_CACHE_DIR / f"{cache_id}.json").write_text(
                json.dumps(
                    {
                        "id": cache_id,
                        "prompt": prompt[:500],
                        "llm": meta["llm"],
                        "elapsed_s": meta["elapsed_s"],
                        "cached_at": meta["ts"],
                        "result": result,
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
        except OSError as exc:  # noqa: BLE001
            print(f"advice cache file write failed ({exc})", file=sys.stderr)
        emit_event("advice_cache_stored", prompt=prompt[:80], llm=meta["llm"])
    except Exception as exc:  # noqa: BLE001
        print(f"advice cache store failed ({exc})", file=sys.stderr)


@mcp.tool()
def get_advice_cache(task: str = "", *, advice_id: str = "", limit: int = 3) -> dict[str, Any]:
    """Retrieve FULL previous task-advice reports from the permanent cache.

    Every get_task_advice run is stored (prompt vectorized + full report on
    disk). Use this to reuse a past plan instead of recomputing:

    - get_advice_cache(task="<similar task>") -> the most similar cached
      reports with cosine similarity and the COMPLETE stored result
      (advice, categories, how_to_read, combined_ranking, report,
      past_advice) plus the LLM that produced them.
    - get_advice_cache(advice_id="<id>") -> one exact report (ids are shown
      in every advice's past_advice block and in list_advice_cache).

    Args:
        task: task description to match against cached prompts (vector search).
        advice_id: exact cache id to fetch (overrides task search).
        limit: max matches to return (default 3).
    """
    try:
        matches = []
        if advice_id:
            entry = _advice_cache_load(advice_id)
            if entry:
                matches.append(entry)
        elif (task or "").strip():
            for hit in _advice_cache_search(task, k=max(1, min(limit, 10))):
                entry = _advice_cache_load(hit.get("id", ""))
                if entry:
                    entry["similarity"] = hit.get("similarity")
                    matches.append(entry)
                else:
                    matches.append(hit)
        if not matches:
            return {"count": 0, "matches": [],
                    "hint": "No cached advice yet. Run get_task_advice(task) first - every run is cached automatically."}
        return {"count": len(matches), "matches": matches}
    except Exception as exc:  # noqa: BLE001
        return {"error": f"advice cache read failed: {exc}", "count": 0, "matches": []}


def _advice_cache_load(advice_id: str) -> dict[str, Any] | None:
    """Load one full cached advice report from disk."""
    try:
        path = ADVICE_CACHE_DIR / f"{advice_id}.json"
        if not path.is_file():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "id": data.get("id", advice_id),
            "prompt": data.get("prompt", ""),
            "llm": data.get("llm", ""),
            "elapsed_s": data.get("elapsed_s", 0),
            "cached_at": data.get("cached_at", 0),
            "result": data.get("result") or {},
        }
    except (OSError, json.JSONDecodeError):
        return None


@mcp.tool()
def list_advice_cache(limit: int = 10) -> dict[str, Any]:
    """List recent cached task-advice reports (newest first, with ids you can
    pass to get_advice_cache(advice_id=...))."""
    try:
        entries = []
        if ADVICE_CACHE_DIR.is_dir():
            for path in sorted(ADVICE_CACHE_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)[: max(1, min(limit, 50))]:
                try:
                    data = json.loads(path.read_text(encoding="utf-8"))
                    entries.append({
                        "id": data.get("id", path.stem),
                        "prompt": (data.get("prompt") or "")[:200],
                        "llm": data.get("llm", ""),
                        "elapsed_s": data.get("elapsed_s", 0),
                        "cached_at": data.get("cached_at", 0),
                    })
                except (OSError, json.JSONDecodeError):
                    continue
        return {"count": len(entries), "entries": entries}
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc), "count": 0, "entries": []}


def _build_plan_report(
    requirement: str, categories: dict[str, list[dict[str, Any]]], advice: dict[str, Any]
) -> list[dict[str, Any]]:
    """Generalized methodology report (professional project-plan style).

    Every section carries:
    - content: task-specific, LLM-written (falls back to advice-derived text)
    - functions: the exact MCP calls the agent should make in that section,
      computed in code (get_*_combined for the section's catalogs + the item
      readers for its top hits)
    - hits: the actual combined-ranking results already run for this advice
    """
    sections: dict[str, str] = {}
    try:
        compact = {k: [i["name"] for i in items[:3]] for k, items in categories.items()}
        prompt = (
            "You write a generalized engineering methodology report for an AI "
            "coding agent, modeled after a professional project plan.\n"
            "REQUIREMENT: " + requirement + "\n"
            "TOP CATALOG HITS (already combined-ranked): "
            + json.dumps(compact, ensure_ascii=False) + "\n"
            "ADVICE SUMMARY: " + str(advice.get("summary") or "") + "\n"
            "PLAN PHASES: " + json.dumps(advice.get("plan") or [], ensure_ascii=False) + "\n"
            "STEPS: " + json.dumps(advice.get("steps") or [], ensure_ascii=False) + "\n"
            "CAUTIONS: " + json.dumps(advice.get("cautions") or [], ensure_ascii=False) + "\n\n"
            "For EACH section below write 1-4 concise, imperative sentences "
            "specific to this task (name the concrete stack/services/domains "
            "from the hits; no generic filler). "
            "For the system_mcp section, describe how the agent must use the "
            "locally-running agent-mcp-orchestrator MCP (get_mcp_status, "
            "list_mcp_servers, get_server_info, get_server_logs, "
            "get_open_incidents) to discover every MCP server on the system "
            "and wire the suitable ones into the other sections of this report. "
            'Return ONLY JSON: {"sections": [{"id": "<id>", "content": "<text>"}, ...]} '
            "in the given order. IDs: "
            + ", ".join(sid for sid, _, _ in _SECTION_SPECS) + "."
        )
        data = _chat_completions(
            [{"role": "user", "content": prompt}], timeout=50, max_tokens=4000, role="advice"
        )
        obj = _parse_json_object(data["choices"][0]["message"].get("content", ""))
        for sec in obj.get("sections") or []:
            if isinstance(sec, dict) and sec.get("id") and sec.get("content"):
                sections[str(sec["id"])] = str(sec["content"])[:900]
    except Exception as exc:  # noqa: BLE001
        print(f"plan report LLM failed ({exc}); using advice-derived content", file=sys.stderr)

    def _fallback_content(kinds: list[str]) -> str:
        parts = []
        for k in kinds:
            names = [i["name"] for i in (categories.get(k) or [])[:3]]
            if names:
                parts.append(f"Use the top-ranked {k}: {', '.join(names)}.")
        if not parts:
            parts.append("See the advice plan and steps for the concrete actions.")
        return " ".join(parts)

    plan_phases = " ".join(
        f"{ph.get('phase') or ''}: {'; '.join(ph.get('actions') or [])}"
        for ph in (advice.get("plan") or [])
    )
    step_text = " ".join(advice.get("steps") or [])
    caution_text = " ".join(advice.get("cautions") or [])
    defaults = {
        "executive_summary": advice.get("summary") or requirement,
        "goals": _fallback_content(["features", "workflows"]),
        "constraints": caution_text or _fallback_content(["skills", "docs"]),
        "architecture": _fallback_content(["mcpservers", "agents", "skills"]),
        "repo": _fallback_content(["workflows", "docs"]),
        "domains": _fallback_content(["features", "skills"]),
        "data": _fallback_content(["skills", "docs"]),
        "api": _fallback_content(["skills"]),
        "frontend": _fallback_content(["skills"]),
        "agent_model": _fallback_content(["agents", "mcpservers"]),
        "system_mcp": (
            "The agent-mcp-orchestrator MCP is running locally. Call its tools "
            "to discover every MCP server on this system and connect the "
            "suitable ones where the sections above need them: "
            "get_mcp_status() for live status, list_mcp_servers(filter) for "
            "all known servers (transport, port, install, agent hints), "
            "get_server_info(name) for how to connect one, "
            "get_server_logs(server) for health, get_open_incidents() for "
            "known problems."
        ),
        "knowledge": _fallback_content(["tools", "skills"]),
        "project_knowledge": (
            "Persist EVERYTHING this advice produced into the working project "
            "so later sessions can use it without re-asking: save every skill "
            "you load (get_skill) under .mcp-skills/skills/<name>/SKILL.md, "
            "workflows under .mcp-skills/workflows/<name>.md, MCP server and "
            "agent details under .mcp-skills/mcpservers/ and "
            ".mcp-skills/agents/, docs under .mcp-skills/docs/, and this full "
            "advice (report + categories + how_to_read) under "
            ".mcp-skills/advice/<date>-<slug>.json. Write/update AGENTS.md at "
            "the project root with a manifest of every saved item plus the "
            "execution plan. After EACH step completes, report back to the "
            "mcp-skills server (get_task_advice with the updated status) and "
            "apply the refreshed advice before continuing."
        ),
        "lifecycle": step_text or _fallback_content(["workflows"]),
        "testing": _fallback_content(["skills", "tools"]),
        "deployment": _fallback_content(["skills", "mcpservers"]),
        "phases": plan_phases or _fallback_content(["workflows"]),
        "backlog": step_text or _fallback_content(["workflows"]),
        "done": "Implement, verify locally (lint/typecheck/tests), deploy a preview, "
        "smoke-test the deployed version, then record evidence before declaring done.",
        "risks": caution_text or _fallback_content(["skills"]),
        "checklist": step_text or _fallback_content(["workflows", "skills"]),
    }

    report: list[dict[str, Any]] = []
    for sid, title, kinds in _SECTION_SPECS:
        if sid == "system_mcp":
            # Locally-running companion MCP: every MCP server on the system.
            report.append(
                {
                    "id": sid,
                    "title": title,
                    "content": sections.get(sid) or defaults["system_mcp"],
                    "functions": [
                        "get_mcp_status()",
                        'list_mcp_servers(filter="")',
                        'get_server_info(name="<server-name>")',
                        'get_server_logs(server="<server-name>", limit=20)',
                        "get_open_incidents()",
                    ],
                    "hits": [{"catalog": "system", "name": "agent-mcp-orchestrator"}],
                }
            )
            continue
        if sid == "project_knowledge":
            report.append(
                {
                    "id": sid,
                    "title": title,
                    "content": sections.get(sid) or defaults["project_knowledge"],
                    "functions": [
                        "get_skill(name) -> save to .mcp-skills/skills/<name>/SKILL.md",
                        "get_workflow(name) -> save to .mcp-skills/workflows/<name>.md",
                        "get_mcp_server(name) -> save to .mcp-skills/mcpservers/<name>.json",
                        "get_agent(name) -> save to .mcp-skills/agents/<name>.json",
                        "save advice.report + categories + how_to_read -> .mcp-skills/advice/<date>-<slug>.json",
                        "write/update AGENTS.md (project root) with the manifest + plan",
                        "after each step: get_task_advice(updated status) -> apply refreshed advice",
                    ],
                    "hits": [{"catalog": "project", "name": "AGENTS.md"}],
                }
            )
            continue
        content = sections.get(sid) or defaults.get(sid) or _fallback_content(kinds)
        fns: list[str] = []
        hits: list[dict[str, str]] = []
        for k in kinds:
            fns.append(f"get_{k}_combined(task)")
            for item in (categories.get(k) or [])[:2]:
                name = item["name"]
                hits.append({"catalog": k, "name": name})
                fns.append(_ITEM_READERS[k](name))
        if not fns:
            fns.append("get_help('workflow')")
        report.append(
            {
                "id": sid,
                "title": title,
                "content": content,
                "functions": fns,
                "hits": hits,
            }
        )
    return report


@mcp.tool()
def get_task_advice(prompt: str, *, limit: int = 3, progress_cb: Any = None) -> dict[str, Any]:
    """Turn ANY user prompt into full-catalog advice (one-call advisor).

    USE THIS FIRST for any new task. DeepSeek preprocesses the raw prompt into
    a clean requirement (intent, constraints, focus areas), then runs COMBINED
    ranking (vector + LLM) across ALL catalogs (skills, workflows, MCP servers,
    agents, docs, tools, features) and post-processes the hits into concrete
    advice: which skills to load, which workflow to follow, which MCP
    server/agent to use, in what order, and what to watch out for. The reply
    includes the parsed prompt, per-catalog hits, a plan (summary, recommended
    items, ordered steps, cautions) and - for every recommendation -
    references/links the agent can read for details (how_to_read).

    To refine ONE catalog after the advice, use its get_*_combined variant
    (e.g. get_skills_combined, get_workflows_combined) - the best default per
    catalog.

    The reply also carries advice.report: a generalized methodology report
    (20 sections, professional project-plan style). Every section lists the
    exact MCP functions to call (get_*_combined per catalog + item readers
    for the top hits) and the actual combined-ranked hits for that section -
    so the agent can act section by section without re-ranking. One section
    ('System MCP Discovery') points at the locally-running
    agent-mcp-orchestrator MCP (get_mcp_status / list_mcp_servers /
    get_server_info / get_server_logs / get_open_incidents) to discover
    every MCP server on the system.
    """
    prompt = (prompt or "").strip()
    if not prompt:
        return {"error": "prompt is required"}
    t0 = time.time()
    past_advice = _advice_cache_search(prompt)

    # 1. Parse the raw prompt into a clean requirement.
    parsed = {"requirement": prompt, "intent": "", "constraints": [], "focus": []}
    try:
        data = _chat_completions(
            [{
                "role": "user",
                "content": (
                    "You extract an actionable requirement from a raw user prompt.\n"
                    "USER PROMPT: " + prompt + "\n\n"
                    'Return ONLY JSON: {"requirement": "<clean 1-2 sentence task>", '
                    '"intent": "<one line goal>", "constraints": ["<tech/context limits>"], '
                    '"focus": ["<key areas: e.g. backend, security, performance>"]}'
                ),
            }],
            timeout=25, max_tokens=700, role="advice",
        )
        obj = _parse_json_object(data["choices"][0]["message"].get("content", ""))
        parsed = {
            "requirement": str(obj.get("requirement") or prompt)[:400],
            "intent": str(obj.get("intent") or ""),
            "constraints": [str(c) for c in (obj.get("constraints") or []) if str(c).strip()][:5],
            "focus": [str(f) for f in (obj.get("focus") or []) if str(f).strip()][:5],
        }
    except Exception as exc:  # noqa: BLE001
        print(f"task_advice preprocess failed ({exc}); using raw prompt", file=sys.stderr)
    requirement = parsed["requirement"]

    # 2. Full-catalog pipeline: preprocess intent -> combined ranking per
    #    catalog -> postprocess into a plan -> final review.
    if progress_cb:
        progress_cb(f"preprocessing requirement (LLM: {_llm_route('advice')[2]})")
    intent_obj = _advice_preprocess(requirement)
    categories: dict[str, list[dict[str, Any]]] = {}
    kinds = ("skills", "workflows", "mcpservers", "agents", "docs", "tools", "features")

    def _rank_one(kind: str) -> list[dict[str, Any]]:
        queries = intent_obj.get("queries", {}).get(kind) or [requirement]
        merged: list[dict[str, Any]] = []
        seen: set[str] = set()
        per_kind_limit = max(limit, _ADVICE_CATALOG_LIMITS.get(kind, limit))
        for q in queries[:2]:
            try:
                # after the deadline, degrade to vector-only (fast, no LLM)
                if time.time() - t0 > _ADVICE_DEADLINE_S:
                    for item, score in _search_kind(kind, q, per_kind_limit):
                        if item["name"] not in seen:
                            seen.add(item["name"])
                            merged.append({**item, "relevance": round(score, 3),
                                           "ranking": "vector", "engines": ["vector"]})
                    continue
                if progress_cb:
                    progress_cb(f"combined ranking: {kind} (vector + LLM: {_llm_route('advice')[2]})")
                for item in _rank_kind_combined(kind, q, per_kind_limit):
                    if item["name"] not in seen:
                        seen.add(item["name"])
                        item["query_used"] = q
                        merged.append(item)
            except Exception as exc:  # noqa: BLE001
                print(f"advice combined {kind} failed ({exc})", file=sys.stderr)
        return merged[:per_kind_limit]

    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = {pool.submit(_rank_one, k): k for k in kinds}
        for fut in as_completed(futures):
            kind = futures[fut]
            try:
                categories[kind] = fut.result()
            except Exception as exc:  # noqa: BLE001
                print(f"advice {kind} worker failed ({exc})", file=sys.stderr)
                categories[kind] = []

    # MCP section: free / self-hostable servers first (install command or a
    # downloadable GitHub repo -> run as stdio), remote/paid services after,
    # each annotated so the agent knows how to run it without re-ranking.
    for item in categories.get("mcpservers") or []:
        inst = (item.get("install") or "").strip()
        src = (item.get("source_url") or "").strip()
        if inst:
            item["self_host"] = True
            item["run_hint"] = f"install & run: {inst}"
        elif src.startswith("https://github.com/"):
            item["self_host"] = True
            item["run_hint"] = f"free: download repo and run (stdio) - {src}"
        else:
            item["self_host"] = False
            item["run_hint"] = f"remote/paid service - see get_mcp_server('{item['name']}')"
    categories["mcpservers"] = sorted(
        categories["mcpservers"],
        key=lambda i: (not bool(i.get("self_host")), -(i.get("relevance") or 0.0)),
    )
    if progress_cb:
        progress_cb(f"writing final advice (LLM: {_llm_route('advice')[2]})")
    advice = _advice_postprocess(requirement, intent_obj.get("intent", ""), categories)
    if progress_cb:
        progress_cb("final review (polishing report)")
    advice = _advice_review(requirement, advice)
    advice["references"] = {
        kind: [r for item in items for r in (item.get("references") or [])]
        for kind, items in categories.items()
    }
    rec_wf = (advice.get("recommended") or {}).get("workflow")
    for wf in categories.get("workflows") or []:
        if wf.get("name") == rec_wf:
            advice["recommended_workflow"] = {
                "name": wf.get("name"), "category": wf.get("category"),
                "steps": wf.get("steps", []),
                "md_path": wf.get("md_path", ""),
            }
            break
    advice["workflow_md_paths"] = {
        wf["name"]: wf.get("md_path", "")
        for wf in categories.get("workflows", [])
        if wf.get("md_path")
    }
    advice["how_to_read"] = {
        "skills": [f'get_skill("{i["name"]}")' for i in categories["skills"][:8]],
        "workflows": [
            {"tool": f'get_workflow("{i["name"]}")', "md_path": i.get("md_path", "")}
            for i in categories["workflows"][:5]
        ],
        "mcpservers": [f'get_mcp_server("{i["name"]}")' for i in categories["mcpservers"][:5]],
        "agents": [f'get_agent("{i["name"]}")' for i in categories["agents"][:3]],
        "docs": [i.get("url", f'get_related_docs("{i["name"]}")') for i in categories["docs"][:3]],
        "tools": [i.get("url", f'get_tools_combined("{i["name"]}")') for i in categories["tools"][:3]],
        "features": [i.get("url", f'get_features_combined("{i["name"]}")') for i in categories["features"][:3]],
    }
    advice["combined_ranking"] = {
        "skills": "get_skills_combined(task)",
        "workflows": "get_workflows_combined(task)",
        "mcpservers": "get_mcpservers_combined(task)",
        "agents": "get_agents_combined(task)",
        "docs": "get_docs_combined(task)",
        "tools": "get_tools_combined(task)",
        "features": "get_features_combined(task)",
    }
    advice["report"] = _build_plan_report(requirement, categories, advice)
    # coverage signal: when catalogs return weak/irrelevant hits, tell the
    # agent to run live research FIRST instead of acting on bad matches
    coverage: dict[str, float] = {}
    weak: list[str] = []
    for kind in ("skills", "workflows", "mcpservers", "agents", "docs", "tools"):
        items = categories.get(kind) or []
        top = max((float(i.get("relevance") or 0) for i in items[:3]), default=0.0)
        coverage[kind] = round(top, 3)
        if not items or top < 0.35:
            weak.append(kind)
    advice["coverage"] = coverage
    if weak:
        advice["research_needed"] = True
        advice["research"] = {
            "tool": f'discover_all("{requirement[:120]}")',
            "also": [
                'search_mcp_servers(query="<key tool>")',
                'search_agents(query="<key tool>")',
                "web search the official repos/docs for exact URLs and install commands",
            ],
            "weak_catalogs": weak,
            "note": (
                f"Catalog coverage is weak for this task ({', '.join(weak)}) - "
                "the ranked hits may be irrelevant. Run live research first, "
                "then re-run get_task_advice."
            ),
        }
        steps = list(advice.get("steps") or [])
        steps.append(
            f"Live research first: catalog coverage is weak ({', '.join(weak)}). "
            f"Run discover_all('{requirement[:100]}') and web-search the official "
            "repos, then re-run get_task_advice."
        )
        advice["steps"] = steps[-6:]
    else:
        advice["research_needed"] = False
    # persistence + re-advice loop: agents must save what they loaded into
    # the working project and report back after every step
    steps = list(advice.get("steps") or [])
    steps.append(
        "PERSIST everything into the working project: save every skill/workflow/MCP/agent/docs "
        "you load under .mcp-skills/ (skills/, workflows/, mcpservers/, agents/, docs/) plus this "
        "full advice under .mcp-skills/advice/, and write/update AGENTS.md at the project root "
        "with the manifest + this plan so later sessions can develop without re-asking."
    )
    steps.append(
        "REPORT BACK after each step: call get_task_advice with the updated status (what you did, "
        "what changed), save the refreshed advice into .mcp-skills/advice/, then continue - never "
        "run multiple steps without re-checking."
    )
    advice["steps"] = steps[-6:]
    emit_event(
        "task_advice", prompt=prompt[:80], requirement=requirement[:80],
        intent=intent_obj.get("intent", "")[:80],
        report_sections=len(advice["report"]),
        **{f"{k}_hits": len(v) for k, v in categories.items()},
    )
    result = {
        "original_prompt": prompt,
        "parsed": parsed,
        "requirement": requirement,
        "intent": intent_obj.get("intent", ""),
        "categories": categories,
        "advice": advice,
        "past_advice": past_advice,
        "elapsed_s": round(time.time() - t0, 1),
    }
    _advice_cache_store(prompt, result)
    return result


@mcp.tool()
def discover_all(requirement: str, *, budget_s: float = 60.0, max_new: int = 4) -> dict[str, Any]:
    """Discover EVERYTHING from the web for a requirement.

    Runs the live research pipeline with category-aware GitHub/web queries so
    one call can grow ALL catalogs: skills (written + indexed), MCP servers,
    AI agents, documentation links and open-source tools (link-only entries,
    no download). Returns what was found per category so the agent can use the
    new items immediately.

    Args:
        requirement: what the user agent wants to find (e.g. "kusto database",
            "browser automation", "crypto exchange features").
        budget_s: max seconds for the research pass (default 60).
        max_new: max new skills ingested (default 4).
    """
    requirement = (requirement or "").strip()
    if not requirement:
        return {"error": "requirement is required"}
    try:
        import discover  # lazy import avoids circular dependency
    except Exception as exc:  # noqa: BLE001
        return {"error": f"discovery unavailable: {exc}"}
    t0 = time.time()
    result = discover.research_task(
        requirement,
        budget_s=budget_s,
        max_new=max_new,
    )
    summary = {
        "requirement": requirement,
        "skills_added": [a["name"] for a in result.get("added", [])],
        "mcpservers_found": result.get("mcp_found", []),
        "agents_found": result.get("agent_found", []),
        "docs_found": result.get("docs_found", []),
        "tools_found": result.get("tools_found", []),
        "sources_checked": result.get("sources_checked", 0),
        "elapsed_s": round(time.time() - t0, 1),
        "detail": result,
    }
    emit_event("discover_all", requirement=requirement[:120],
               skills=len(summary["skills_added"]), mcpservers=len(summary["mcpservers_found"]),
               agents=len(summary["agents_found"]), docs=len(summary["docs_found"]),
               tools=len(summary["tools_found"]))
    return summary


@mcp.tool()
def sync_workflows() -> dict[str, Any]:
    """Re-index ONLY the workflows catalog into the vector DB (add/update/remove by content hash)."""
    stats = _sync_kind("workflows")
    emit_event("sync_kind",
               **{k: v for k, v in stats.items() if k != "kind" and isinstance(v, (int, float, str))})
    return stats


@mcp.tool()
def sync_mcpservers() -> dict[str, Any]:
    """Re-index ONLY the MCP servers catalog into the vector DB (add/update/remove by content hash)."""
    stats = _sync_kind("mcpservers")
    emit_event("sync_kind",
               **{k: v for k, v in stats.items() if k != "kind" and isinstance(v, (int, float, str))})
    return stats


@mcp.tool()
def sync_agents() -> dict[str, Any]:
    """Re-index ONLY the agents catalog into the vector DB (add/update/remove by content hash)."""
    stats = _sync_kind("agents")
    emit_event("sync_kind",
               **{k: v for k, v in stats.items() if k != "kind" and isinstance(v, (int, float, str))})
    return stats


@mcp.tool()
def sync_docs() -> dict[str, Any]:
    """Re-index ONLY the docs catalog into the vector DB (add/update/remove by content hash)."""
    stats = _sync_kind("docs")
    emit_event("sync_kind",
               **{k: v for k, v in stats.items() if k != "kind" and isinstance(v, (int, float, str))})
    return stats


@mcp.tool()
def sync_tools() -> dict[str, Any]:
    """Re-index ONLY the tools catalog into the vector DB (add/update/remove by content hash)."""
    stats = _sync_kind("tools")
    emit_event("sync_kind",
               **{k: v for k, v in stats.items() if k != "kind" and isinstance(v, (int, float, str))})
    return stats


@mcp.tool()
def status() -> dict[str, Any]:
    """Report the active embedder and index health."""
    embedder = _get_embedder()
    with _collection_lock:
        try:
            count = _get_collection().count()
        except Exception:  # noqa: BLE001
            count = 0
    return {
        "embedder": type(embedder).__name__,
        "embedder_api_url": getattr(embedder, "url", None),
        "embedder_model": getattr(embedder, "model", None),
        "indexed_skills": count,
        "catalog_size": len(_load_catalog()),
        "workflows": len(_load_kind("workflows")),
        "mcp_servers": len(_load_kind("mcpservers")),
        "agents": len(_load_kind("agents")),
        "docs": len(_load_kind("docs")),
        "tools": len(_load_kind("tools")),
        "features": len(_load_kind("features")),
        "chroma_dir": str(CHROMA_DIR),
    }


_USAGE_GUIDE = """# MCP Skills Server - Usage Guide

## What it does
Before an agent starts any task, it asks this server which skills, workflows,
MCP servers, AI agents, docs, tools or product features apply. Seven catalogs
(680+ skills, 50+ workflows, 60 MCP servers, 45+ agents, 55+ docs, 60+ tools,
110+ features) are vector-indexed; every catalog is ranked by three engines
(vector, LLM, combined) and get_task_advice turns a raw prompt into a
complete, ready-to-execute plan.

## Task advice - START HERE (one-call workflow)
get_task_advice(prompt, limit=3) - ONE call for any new task:
1. DeepSeek parses the raw prompt into a clean requirement (intent,
   constraints, focus areas).
2. Combined ranking (vector + LLM) runs on ALL seven catalogs.
3. DeepSeek post-processes the hits into a plan: summary, recommended
   {skills, workflow, mcpserver, agent, docs, tools, features}, phased plan
   (Setup -> Implement -> Verify), ordered steps, cautions, references
   (skill file paths, docs/tool URLs, install commands) and how_to_read
   (the exact MCP calls to fetch full details).
4. Follow how_to_read: get_skill(name) -> full SKILL.md, get_workflow(name)
   -> ordered steps, get_mcp_server(name)/get_agent(name) -> install +
   usage guides; open the docs/tool URLs in references.
5. Apply the plan phase by phase, heed the cautions, then verify before
   completion.
6. Refine ONE catalog after the advice: use its COMBINED variant -
   get_skills_combined / get_workflows_combined / get_mcpservers_combined /
   get_agents_combined (also get_docs_combined / get_tools_combined /
   get_features_combined) - the BEST DEFAULT per catalog (vector + DeepSeek
   fused).

## Recommended agent workflow
1. Receive a task from the user.
2. Call get_task_advice(task) - full-catalog guidance in one call.
3. Read advice.how_to_read and follow the exact calls (get_skill /
   get_workflow / get_mcp_server / get_agent).
4. Apply the recommended workflow + skills + MCP server/agent, implement
   per the plan phases, then verify before completion.
5. Need a fresh single-catalog search? Call the catalog's combined variant
   first (get_skills_combined / get_workflows_combined / ...) - it is the
   best default per catalog.
6. Make it reusable: create_workflow(task) saves the plan; reuse it later
   with get_workflows_for_task(task).
7. PERSIST into the working project: save every loaded skill/workflow/MCP/
   agent/docs under .mcp-skills/ (skills/, workflows/, mcpservers/, agents/,
   docs/, advice/) and write/update AGENTS.md at the project root with the
   manifest + plan. After EACH step, report back (get_task_advice with the
   updated status) and apply the refreshed advice before continuing.

## Project knowledge persistence & re-advice loop
Every get_task_advice report includes a 'Project Knowledge Persistence &
Re-Advice Loop' section and two mandatory steps:
1. Save all retrieved knowledge into the working project in separate
   folders (.mcp-skills/skills|workflows|mcpservers|agents|docs|advice) and
   keep an AGENTS.md at the project root as the manifest.
2. After completing each step, call get_task_advice again with the updated
   status, persist the refreshed advice, and continue. This keeps the plan
   fresh and grows the project's local knowledge with every session.

## System MCP discovery (companion MCP)
A separate agent-mcp-orchestrator MCP runs locally on this machine. Use its
tools to see EVERY MCP server on the system and connect the suitable ones
where the advice needs them:
- get_mcp_status() - live status of all servers (HTTP/SSE, frontends, stdio,
  remote)
- list_mcp_servers(filter) - every known MCP server with transport, port,
  install command and agent hints
- get_server_info(name) - connect/install instructions for one server
- get_server_logs(server, limit) - recent logs / health of a server
- get_open_incidents() - known open problems across servers
The task-advice report includes a 'System MCP Discovery
(agent-mcp-orchestrator)' section that points here.

## Live research
Every skills request (get_skills_vector / get_skills_llm / get_skills_combined)
FIRST runs a live research pass (unless disabled or within the cooldown):
- DeepSeek plans the search (GitHub queries, candidate repos, web URLs)
- GitHub search API + web fetches gather candidate SKILL.md files
- DeepSeek selects the most relevant candidates
- New skills are written to skills/ + ~/.claude/skills, synced, vectorized
  and indexed, THEN the requested ranking runs - so fresh discoveries
  participate in the results. MCP servers and AI agents are auto-discovered
  from the same web pass.
Settings: RESEARCH_ENABLED, RESEARCH_COOLDOWN (s, default 300),
RESEARCH_BUDGET (s, default 25), RESEARCH_MAX_NEW (default 4).

## Core tools (63)
- get_task_advice(prompt, limit=3) - FULL-CATALOG advisor (use this first):
  parses the raw prompt, then runs combined ranking on every catalog and
  returns a plan with steps, cautions, references and how_to_read.
- get_skills_combined(task, limit=5)  - BEST DEFAULT for one catalog: vector
  index AND DeepSeek fused (reciprocal-rank fusion). ~10-30s.
- get_skills_vector(task, limit=5)    - fast local ranking (chroma + BM25), ~10ms.
- get_skills_llm(task, limit=5)       - DeepSeek semantic ranking with reasons.
- get_skills_batch(tasks, limit=2)    - one call ranks up to 15 tasks.
- get_workflows_* / get_mcpservers_* / get_agents_* / get_docs_* / get_tools_*
  / get_features_* - same five variations (vector/llm/combined/for_task/batch)
  for the other six catalogs. The COMBINED variant is the best default for
  every catalog.

Combined variants per catalog (use these first):
  skills     -> get_skills_combined(task)
  workflows  -> get_workflows_combined(task)
  mcpservers -> get_mcpservers_combined(task)
  agents     -> get_agents_combined(task)
  docs       -> get_docs_combined(task)
  tools      -> get_tools_combined(task)
  features   -> get_features_combined(task)
- get_skill(name) / get_workflow(name) / get_mcp_server(name) / get_agent(name)
  - full instructions + references for one item.
- get_related_docs(task, limit) - combined ranking over the docs catalog.
- search_mcp_servers(...), search_agents(...) - filterable catalog search.
- list_all_skills(category), list_categories(), list_workflows(),
  list_workflow_categories(), similar_skills(name), skill_health(name).
- add_skill(...), create_workflow(task, ...), add_mcp_server(...),
  add_agent(...) - grow the catalogs (auto-indexed).
- sync_skills() (all) / sync_workflows() / sync_mcpservers() / sync_agents()
  / sync_docs() / sync_tools() (one catalog) - re-index the vector DBs.
- discover_all(requirement, budget_s, max_new) - live web research grows
  ALL catalogs at once.
- status() - index health, embedder info, per-catalog counts.
- get_help(topic) - this guide (topics: overview, advice, workflow, rankers,
  tools, or a tool name).

## When to use which ranker
- New task / full picture: get_task_advice
- Default / best quality per catalog: get_*_combined
- Speed-critical or many queries: get_*_vector / get_*_batch
- Ambiguous / semantic tasks (e.g. brand names, vague wording): get_*_llm
"""


@mcp.tool()
def get_help(topic: str = "overview") -> str:
    """Get usage guidance for this MCP server.

    Use when the agent is unsure how to use the mcp-skills server or wants to
    know its tools, the recommended workflow, or when to use each ranking
    engine.

    Args:
        topic: 'overview' (default), 'advice' (the get_task_advice one-call
            workflow), 'workflow', 'rankers', 'tools', or a tool name like
            'get_skills_combined'.
    """
    topic = (topic or "overview").strip().lower()
    if topic in ("overview", "help", "usage"):
        return _USAGE_GUIDE
    if topic in ("advice", "advisor", "task advice", "task_advice"):
        return _USAGE_GUIDE.split("## Task advice - START HERE (one-call workflow)")[1].split("## Recommended agent workflow")[0]
    if topic in ("workflow", "flow", "agent"):
        return _USAGE_GUIDE.split("## Recommended agent workflow")[1].split("## Live research")[0]
    if topic in ("rankers", "ranking", "engines"):
        return _USAGE_GUIDE.split("## When to use which ranker")[1]
    if topic in ("tools", "functions"):
        return _USAGE_GUIDE.split("## Core tools (63)")[1].split("## When to use")[0]
    # topic is a tool name: explain that tool
    guide = _USAGE_GUIDE
    for tool_name in (
        "get_skills_combined",
        "get_skills_vector",
        "get_skills_llm",
        "get_skill",
        "list_all_skills",
        "list_categories",
        "add_skill",
        "sync_skills",
        "status",
        "get_help",
    ):
        if topic == tool_name:
            lines = [
                ln.strip()
                for ln in guide.splitlines()
                if tool_name in ln and "- " in ln and ln.strip().startswith("-")
            ]
            if lines:
                return f"{tool_name}\n{lines[0].split('- ', 1)[1]}"
            return f"See the Core tools section of the usage guide for {tool_name}."
    return _USAGE_GUIDE


@mcp.prompt("skill-discovery")
def skill_discovery_prompt() -> str:
    """Guide an agent through discovering skills for its current task."""
    return (
        "You have access to the mcp-skills server. Before starting the user's "
        "task, discover which skills, workflows, MCP servers and agents apply:\n"
        "1. Call get_task_advice(prompt) with the raw task - ONE call returns "
        "combined-ranked hits from ALL catalogs plus an ordered plan, steps, "
        "cautions, references and how_to_read (the exact follow-up calls).\n"
        "2. Follow how_to_read: call get_skill(name) for full instructions, "
        "get_workflow(name) for the workflow steps, and get_mcp_server(name) / "
        "get_agent(name) for install guides.\n"
        "3. Discover the MCP servers running on this system via the local "
        "agent-mcp-orchestrator MCP: get_mcp_status() / "
        "list_mcp_servers(filter) / get_server_info(name) - and connect the "
        "ones the task needs.\n"
        "4. Apply the instructions to the task, then verify before completion.\n"
        "5. PERSIST: save every skill/workflow/MCP/agent/docs you loaded into "
        "the working project under .mcp-skills/ and write/update AGENTS.md at "
        "the project root. After each step, report back to this server "
        "(get_task_advice with updated status) and apply the refreshed advice "
        "before continuing.\n"
        "Single catalog only? Use get_skills_combined(task) (or "
        "get_workflows_combined / get_mcpservers_combined / get_agents_combined). "
        "Unsure how to use the server? Call get_help()."
    )


@mcp.tool()
def similar_skills(
    name: str,
    *,
    limit: int = 5,
) -> list[dict[str, Any]]:
    """Find skills related to a given skill using vector similarity.

    Use when an agent found a skill and wants to discover its neighbors
    (e.g. to combine related skills, or to check for duplicates).

    Args:
        name: The name of the skill to compare against.
        limit: Maximum number of related skills to return (default 5).
    """
    catalog = _load_catalog()
    target = next((s for s in catalog if s["name"].lower() == name.lower()), None)
    if target is None:
        return [{"error": f"skill '{name}' not found"}]
    query = _embedding_text(target)
    results = _vector_search(query, limit + 1)
    related = [
        {
            **skill,
            "relevance": round(score, 4),
            "ranking": "similar",
            "engines": ["vector"],
        }
        for skill, score in results
        if skill["name"].lower() != name.lower()
    ]
    return related[:limit]


_health_cache: dict[str, Any] | None = None
_health_cache_at: float = 0.0


@mcp.tool()
def skill_health() -> dict[str, Any]:
    """Report catalog health: broken entries, duplicates, category coverage.

    Use when checking data quality or before/after running discovery.
    """
    global _health_cache, _health_cache_at
    now = time.time()
    if _health_cache is not None and now - _health_cache_at < 300:
        return _health_cache
    catalog = _load_catalog()
    missing_name = [s["name"] for s in catalog if not (s.get("name") or "").strip()]
    bad_desc = [
        s["name"]
        for s in catalog
        if not (s.get("description") or "").strip()
        or len((s.get("description") or "").strip()) < 20
    ]
    from collections import Counter

    cats = Counter(s.get("category", "?") for s in catalog)
    near_dup = []
    # precompute non-empty token sets once (descriptions >= 80 chars with at
    # least one [a-z0-9]{4,} token); skip everything else
    indexed = []
    for s in catalog:
        desc = (s.get("description") or "").lower()
        toks = set(re.findall(r"[a-z0-9]{4,}", desc)) if len(desc) >= 80 else None
        if toks:
            indexed.append((s["name"], toks))
    for i in range(len(indexed)):
        name_a, ta = indexed[i]
        for j in range(i + 1, len(indexed)):
            name_b, tb = indexed[j]
            if len(ta & tb) / min(len(ta), len(tb)) >= 0.9:
                near_dup.append((name_a, name_b))
    result = {
        "total": len(catalog),
        "missing_name": missing_name,
        "short_descriptions": bad_desc,
        "near_duplicate_pairs": near_dup[:20],
        "near_duplicate_count": len(near_dup),
        "categories": dict(cats.most_common()),
        "indexed": status()["indexed_skills"],
    }
    _health_cache = result
    _health_cache_at = time.time()
    return result


@mcp.resource("mcp-skills://skills")
def skills_resource() -> str:
    """List every skill in the catalog as a resource."""
    import json as _json

    return _json.dumps(
        [{"name": s["name"], "category": s.get("category", "")} for s in _load_catalog()],
        ensure_ascii=False,
    )


@mcp.resource("mcp-skills://skills/{name}")
def skill_resource(name: str) -> str:
    """Read the full SKILL.md content of a skill as a resource."""
    skill = next(
        (s for s in _load_catalog() if s["name"].lower() == name.lower()), None
    )
    if skill is None:
        return f"Skill '{name}' not found."
    source = skill.get("source", "")
    if source:
        path = BASE_DIR / source
        if path.is_file():
            return path.read_text(encoding="utf-8", errors="replace")
    return f"{skill['name']}\n{skill['description']}"


@mcp.resource("mcp-skills://help")
def help_resource() -> str:
    """Usage guide for the MCP Skills server (agents can read this resource)."""
    return _USAGE_GUIDE


def _sanitize_proxy_env() -> None:
    """Remove proxy env vars httpx/chroma cannot parse (e.g. socks4://).

    FastMCP's startup version check and chroma both use httpx; an unsupported
    proxy scheme (like 'socks4://...' from some VPN clients) makes them raise
    ValueError and crash the server at startup.
    """
    for key in ("http_proxy", "https_proxy", "all_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
        value = os.environ.get(key)
        if value and value.lower().startswith(("socks4", "socks5")):
            os.environ.pop(key, None)


_sanitize_proxy_env()


def _startup_sync() -> None:
    # Deliberately touches NO chroma state: creating the PersistentClient in a
    # background thread races the first tool call in the same process and can
    # hang for ~60s (chroma rust bindings init). The first search/sync call
    # initializes the client under _client_lock via _ensure_synced instead.
    try:
        import time as _t

        _t.sleep(1.0)
    finally:
        _sync_done.set()

if __name__ == "__main__":
    emit_event("server_start", mode="stdio", pid=os.getpid())
    if not SKILLS_DIR.is_dir():
        print(
            f"WARNING: skills folder not found at {SKILLS_DIR} - catalog will be empty.",
            file=sys.stderr,
        )
    # Eager chroma init with a watchdog: creating the PersistentClient can
    # take 30-60s in a fresh process (rust bindings init). Doing it HERE (once,
    # synchronously) removes the random first-call hangs; if it exceeds the
    # budget we continue and let the first tool call initialize lazily.
    import threading as _th

    _init_result: dict = {}

    def _warm_chroma() -> None:
        try:
            _init_result["ok"] = bool(_get_client())
        except Exception as exc:  # noqa: BLE001
            _init_result["err"] = str(exc)[:200]

    _warm = _th.Thread(target=_warm_chroma, daemon=True)
    _warm.start()
    _warm.join(timeout=45)
    if "ok" not in _init_result:
        print("chroma init slow (>45s); will initialize lazily on first use", file=sys.stderr)
    elif "err" in _init_result:
        print(f"chroma init failed: {_init_result['err']}", file=sys.stderr)

    threading.Thread(target=_startup_sync, daemon=True).start()

    # optional HTTP transport: python mcp_skills_server.py --http
    if "--http" in sys.argv:
        host = "127.0.0.1"
        port = 8788
        for flag, val in (("--host", host), ("--port", str(port))):
            if flag in sys.argv:
                idx = sys.argv.index(flag)
                if idx + 1 < len(sys.argv):
                    val = sys.argv[idx + 1]
                    if flag == "--host":
                        host = val
                    else:
                        port = int(val)
        emit_event("server_start", mode="http", host=host, port=port)
        print(f"MCP Skills server over HTTP: http://{host}:{port}/mcp", flush=True)
        mcp.run(
            transport="streamable-http",
            host=host,
            port=port,
            show_banner=False,
        )
    else:
        mcp.run(show_banner=False)  # banner does an httpx version check that can crash

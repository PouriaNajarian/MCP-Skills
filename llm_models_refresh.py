"""Fetch/refresh the supported-model catalog (with prices) for the opencode
gateways from models.dev. Run at startup or via 'python llm_models_refresh.py'.
Falls back to the existing llm_models.json on any failure."""
import json
import sys
import time
import urllib.request

PATH = r"D:\Projects\MCP Skills\llm_models.json"

PROVIDER_IDS = ["opencode-go", "opencode", "deepseek", "openai", "anthropic", "openrouter"]


def main():
    req = urllib.request.Request("https://models.dev/api.json", headers={"User-Agent": "opencode/1"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            data = json.loads(r.read())
    except Exception as exc:  # noqa: BLE001
        print(f"models.dev fetch failed ({exc}); keeping existing file", file=sys.stderr)
        return 1
    out = {"refreshed_at": time.time()}
    for pid in PROVIDER_IDS:
        p = data.get(pid) or {}
        models = {}
        for mid, m in (p.get("models") or {}).items():
            cost = m.get("cost") or {}
            models[mid] = {
                "name": m.get("name", mid),
                "cost": {
                    "input": cost.get("input"),
                    "output": cost.get("output"),
                },
            }
        out[pid] = {
            "name": p.get("name", pid),
            "api": p.get("api", ""),
            "models": models,
        }
    json.dump(out, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    total = sum(len(v.get("models", {})) for v in out.values() if isinstance(v, dict))
    print(f"saved llm_models.json: {total} models across {len(out)-1} providers")
    return 0


if __name__ == "__main__":
    sys.exit(main())

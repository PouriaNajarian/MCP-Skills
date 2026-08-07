"""Batched 1000-task eval: get_skills_batch + batched DeepSeek judge + RL loop.

Usage:
    python evals1000.py            # run all (resume-safe)
    python evals1000.py judge      # judge unscored tasks only
    python evals1000.py rerun 0042,0055   # re-run specific task ids
    python evals1000.py summary    # print current results
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

# research is exercised separately; the 1000-task sweep tests the ranker
os.environ.setdefault("RESEARCH_ENABLED", "0")

import mcp_skills_server as srv  # noqa: E402

TASKS_FILE = BASE_DIR / "eval1000_tasks.json"
RESULTS_FILE = BASE_DIR / "eval1000_results.json"
BATCH = 5
JUDGE_BATCH = 20


def load_tasks() -> list[dict]:
    return json.loads(TASKS_FILE.read_text(encoding="utf-8"))


def run_all(resume: bool = True) -> list[dict]:
    tasks = load_tasks()
    results: list[dict] = []
    done = set()
    if resume and RESULTS_FILE.exists():
        results = json.loads(RESULTS_FILE.read_text(encoding="utf-8"))
        done = {r["id"] for r in results}

    todo = [t for t in tasks if t["id"] not in done]
    print(f"total {len(tasks)} | done {len(done)} | todo {len(todo)}", flush=True)
    for i in range(0, len(todo), BATCH):
        chunk = todo[i : i + BATCH]
        t0 = time.time()
        try:
            batch = srv.get_skills_batch([c["task"] for c in chunk], limit=3)
            by_task = {b["task"]: b["skills"] for b in batch}
            for c in chunk:
                skills = by_task.get(c["task"], [])
                results.append(
                    {
                        "id": c["id"],
                        "domain": c["domain"],
                        "task": c["task"],
                        "top": [
                            {"name": s["name"], "engines": s.get("engines", []),
                             "reason": (s.get("llm_reason") or "")[:100]}
                            for s in skills[:3]
                        ],
                        "elapsed_s": round((time.time() - t0) / len(chunk), 1),
                    }
                )
        except Exception as exc:  # noqa: BLE001
            for c in chunk:
                results.append({"id": c["id"], "domain": c["domain"], "task": c["task"],
                                "top": [], "error": str(exc)[:120]})
        RESULTS_FILE.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
        if (i // BATCH) % 5 == 0:
            scored = [r for r in results if "score" in r]
            print(f"  {len(results)}/{len(tasks)} done | scored {len(scored)}", flush=True)
    return results


def judge(results: list[dict]) -> list[dict]:
    todo = [r for r in results if "score" not in r and r.get("top")]
    print(f"judging {len(todo)} tasks...", flush=True)
    for i in range(0, len(todo), JUDGE_BATCH):
        chunk = todo[i : i + JUDGE_BATCH]
        prompt = (
            "Rate how relevant each task's suggested skills are "
            "(0.0 none relevant, 1.0 perfect). Domain-generic skills are VALID "
            "(claude-docx for any Word task, eng-ci-cd for pipelines). "
            "Return ONLY JSON: [{\"id\": \"...\", \"score\": 0.0, \"note\": \"...\"}]\n\n"
            + json.dumps(
                [{"id": r["id"], "task": r["task"],
                  "skills": [t["name"] for t in r["top"]]} for r in chunk],
                ensure_ascii=False,
            )
        )
        def judge_batch():
            data = srv._chat_completions(
                [{"role": "user", "content": prompt}], timeout=60, max_tokens=6000
            )
            content = data["choices"][0]["message"].get("content", "")
            start, end = content.find("["), content.rfind("]")
            if start == -1 or end == -1:
                raise RuntimeError("no array")
            return json.loads(content[start : end + 1])
        try:
            items = judge_batch()
        except Exception:  # noqa: BLE001 - one retry
            try:
                items = judge_batch()
            except Exception as exc:  # noqa: BLE001
                print(f"  judge batch failed: {str(exc)[:100]}", flush=True)
                items = []
        scores = {str(it.get("id")): float(it.get("score", 0.0)) for it in items if isinstance(it, dict)}
        for r in results:
            if r["id"] in scores:
                r["score"] = scores[r["id"]]
        RESULTS_FILE.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
        time.sleep(1)
    return results


def summary(results: list[dict]) -> None:
    scored = [r for r in results if "score" in r]
    n = len(scored)
    if not n:
        print("no scores yet")
        return
    avg = sum(r["score"] for r in scored) / n
    fails = [r for r in scored if r["score"] < 0.5]
    from collections import Counter, defaultdict

    dom = defaultdict(list)
    for r in scored:
        dom[r["domain"]].append(r["score"])
    print(f"\n=== {n} scored | avg {avg:.3f} | fails {len(fails)} ({100*len(fails)/n:.1f}%) ===")
    print("weakest domains:", sorted(
        ((d, sum(v) / len(v), len(v)) for d, v in dom.items()), key=lambda x: x[1])[:6])
    for r in sorted(fails, key=lambda x: x["score"])[:15]:
        print(f"  {r['score']:.2f} {r['id']} [{r['domain']}]: {[t['name'] for t in r['top']]}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "judge":
        results = json.loads(RESULTS_FILE.read_text(encoding="utf-8"))
        judge(results)
        summary(results)
    elif mode == "summary":
        results = json.loads(RESULTS_FILE.read_text(encoding="utf-8"))
        summary(results)
    elif mode == "rerun-failed":
        results = json.loads(RESULTS_FILE.read_text(encoding="utf-8"))
        failed = [r for r in results if not r.get("top") or not any(
            "llm" in (t.get("engines") or []) for t in r["top"])]
        ids = {r["id"] for r in failed}
        print(f"re-running {len(ids)} tasks that lack LLM ranking", flush=True)
        results = [r for r in results if r["id"] not in ids]
        RESULTS_FILE.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
        results = run_all()
        judge(results)
        summary(results)
    elif mode == "rerun":
        ids = {x.strip() for x in sys.argv[2].split(",")}
        results = json.loads(RESULTS_FILE.read_text(encoding="utf-8"))
        results = [r for r in results if r["id"] not in ids]
        RESULTS_FILE.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
        results = run_all()
        judge(results)
        summary(results)
    else:
        results = run_all()
        judge(results)
        summary(results)

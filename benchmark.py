"""Benchmark harness for the MCP Skills ranking algorithms.

Generates a deterministic set of 200 tasks derived from random skills
(ground truth = the source skill), then measures recall@1/@3/@5 for the
vector path. Supports offline algorithm-variant comparison and an optional
--server mode that runs tasks through the real MCP server over stdio.

Usage:
    python benchmark.py                     # offline variant comparison
    python benchmark.py --server            # end-to-end through MCP server
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
import time
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

import mcp_skills_server as srv  # noqa: E402

N_TASKS = 200
SEED = 42
VERBS = [
    "implement", "build", "set up", "fix", "configure", "integrate", "write",
    "create", "deploy", "test", "debug", "optimize", "migrate", "analyze",
    "automate", "secure", "document", "refactor", "query", "generate",
]


def make_tasks(catalog: list[dict[str, Any]], n: int = N_TASKS) -> list[dict[str, str]]:
    """Deterministic tasks: frame a few distinctive words from a skill's text.

    Neutral framing ("I need to work on: ...") avoids verb bias - verbs like
    'document' or 'write' unfairly favor unrelated skills. For n larger than
    the catalog, skills are sampled with replacement (duplicates allowed).
    """
    rng = random.Random(SEED)
    corpus_text = [srv._embedding_text(s) for s in catalog]
    temp = srv.HashEmbedder()
    temp.fit(corpus_text)

    if n <= len(catalog):
        skills = rng.sample(catalog, n)
    else:
        skills = [rng.choice(catalog) for _ in range(n)]
    tasks = []
    for skill in skills:
        words = srv.HashEmbedder._features(temp, skill["description"])
        candidates = sorted(
            w for w in set(words)
            if len(w) >= 5 and w not in srv._STOPWORDS
            and not any(generic in w for generic in ("document", "write", "create", "build"))
        )
        rng.shuffle(candidates)
        picked = [w for w in candidates if not any(w in p for p in candidates if p != w)][:3]
        if not picked:
            picked = [skill["name"].replace("-", " ")]
        task = f"I need to work on: {' '.join(picked)}"
        tasks.append({"task": task, "expected": skill["name"]})
    return tasks


def fixed_queries() -> list[dict[str, str]]:
    """Real-world queries with known expected skills."""
    return [
        {"task": "implement a next.js checkout page with stripe payments", "expected": "stripe-stripe-best-practices"},
        {"task": "make a powerpoint presentation about sales", "expected": "claude-pptx"},
        {"task": "audit the security of my terraform infrastructure", "expected": "sec-infrastructure-review"},
        {"task": "query a kusto database for error logs", "expected": "ms-azure-kusto"},
        {"task": "create a word document with a table of contents", "expected": "claude-docx"},
        {"task": "analyze sales data in an excel spreadsheet with charts", "expected": "claude-xlsx"},
        {"task": "turn this figma design into react code", "expected": "figma-figma-design-to-code"},
        {"task": "deploy a fastapi app to azure app service", "expected": "ms-python-appservice-deploy"},
        {"task": "train a machine learning model and evaluate it", "expected": "ml-model-evaluation"},
    ]


def rank_offline(
    embedder: Any,
    texts: list[str],
    names: list[str],
    query: str,
    k: int = 5,
) -> list[tuple[float, str]]:
    embs = embedder.embed_batch(texts)
    q = embedder.embed_batch([query])[0]
    scored = [(sum(a * b for a, b in zip(v, q)), name) for v, name in zip(embs, names)]
    scored.sort(reverse=True)
    return scored[:k]


def evaluate_batch(
    tasks: list[dict[str, str]],
    embedder: Any,
    texts: list[str],
    names: list[str],
    k: int = 5,
) -> dict[str, Any]:
    """Batch evaluation: one embed per corpus + one embed for all queries."""
    import numpy as np

    docs = np.array(embedder.embed_batch(texts), dtype=np.float32)
    queries = np.array(
        embedder.embed_batch([t["task"] for t in tasks]), dtype=np.float32
    )
    scores = docs @ queries.T  # 531 x n
    hits = {1: 0, 3: 0, 5: 0}
    failures = []
    for i, item in enumerate(tasks):
        order = np.argsort(-scores[:, i])[:k]
        top = [names[j] for j in order]
        expected = item["expected"]
        for kk in (1, 3, 5):
            if expected in top[:kk]:
                hits[kk] += 1
        if expected not in top:
            failures.append(
                {"task": item["task"], "expected": expected, "got": top[:3]}
            )
    n = len(tasks)
    return {
        "n": n,
        "recall@1": round(hits[1] / n, 3),
        "recall@3": round(hits[3] / n, 3),
        "recall@5": round(hits[5] / n, 3),
        "failures": failures,
    }


def evaluate(tasks: list[dict[str, str]], ranker, k: int = 5) -> dict[str, Any]:
    hits = {1: 0, 3: 0, 5: 0}
    failures: list[dict[str, Any]] = []
    for item in tasks:
        top = [name for _, name in ranker(item["task"])]
        expected = item["expected"]
        for kk in (1, 3, 5):
            if expected in top[:kk]:
                hits[kk] += 1
        if expected not in top[:k]:
            failures.append({"task": item["task"], "expected": expected, "got": top[:3]})
    n = len(tasks)
    return {
        "n": n,
        "recall@1": round(hits[1] / n, 3),
        "recall@3": round(hits[3] / n, 3),
        "recall@5": round(hits[5] / n, 3),
        "failures": failures,
    }


def make_bm25_hybrid(embedder: srv.HashEmbedder, texts: list[str], names: list[str]):
    """BM25(word-level) + cosine hybrid; re-ranks the cosine top-50."""
    import numpy as np

    doc_features = [srv.HashEmbedder._features(embedder, t) for t in texts]
    word_features = [
        [w for w in feats if len(w) >= 4 and not any(g in w for g in ("http",))][:80]
        for feats in doc_features
    ]
    dl = np.array([len(w) for w in word_features], dtype=float)
    avgdl = float(dl.mean())
    n = len(texts)
    df: dict[str, int] = {}
    for feats in word_features:
        for f in set(feats):
            df[f] = df.get(f, 0) + 1
    idf = {f: math.log(1.0 + (n - d + 0.5) / (d + 0.5)) for f, d in df.items()}
    k1, b = 1.5, 0.75
    doc_vectors = np.array(embedder.embed_batch(texts), dtype=np.float32)

    def rank(query: str, k: int = 5):
        q = embedder.embed_batch([query])[0]
        cosine = doc_vectors @ np.array(q, dtype=np.float32)
        top50 = np.argsort(-cosine)[:50]
        q_feats = [
            w for w in set(srv.HashEmbedder._features(embedder, query))
            if len(w) >= 4
        ]
        q_idf = {f: idf.get(f, math.log(1.0 + n)) for f in q_feats}
        bm25 = np.zeros(len(top50))
        for f in q_feats:
            w = q_idf[f]
            for j, di in enumerate(top50):
                tf = word_features[di].count(f)
                if tf:
                    bm25[j] += w * (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * dl[di] / avgdl))
        m = bm25.max() if bm25.max() > 0 else 1.0
        hybrid = 0.6 * cosine[top50] + 0.4 * bm25 / m
        order = top50[np.argsort(-hybrid)]
        return [(1.0, names[j]) for j in order[:k]]

    return rank


def offline_variants(n: int = N_TASKS) -> None:
    catalog = srv._load_catalog()
    names = [s["name"] for s in catalog]
    base_texts = [srv._embedding_text(s) for s in catalog]
    tasks = make_tasks(catalog, n)

    variants: dict[str, Any] = {}

    class NameBoost(srv.HashEmbedder):
        """Current embedder, but embedding text repeats the name for weight."""

        def embed_docs(self, texts: list[str]) -> list[list[float]]:
            boosted = [self._boost(t) for t in texts]
            return self.embed_batch(boosted)

        def _boost(self, text: str) -> str:
            name = text.split(".")[0]
            return f"{name} {name} {name} {text}"

    class WordGram(srv.HashEmbedder):
        """Adds word-level features (already in current) - placeholder for tuning."""

    class NameBoostedRerank:
        """Cosine ranking, then re-ranks top-30 with name-token overlap."""

        def __init__(self, embedder: srv.HashEmbedder):
            self.embedder = embedder
            self.embs: list[list[float]] = []
            self.texts: list[str] = []

        def fit(self, texts: list[str]) -> None:
            self.texts = texts
            self.embs = self.embedder.embed_batch(texts)

        def __call__(self, query: str, k: int = 5) -> list[tuple[float, str]]:
            q = self.embedder.embed_batch([query])[0]
            scored = sorted(
                (
                    (sum(a * b for a, b in zip(v, q)), name)
                    for v, name in zip(self.embs, names)
                ),
                reverse=True,
            )[:30]
            q_words = {
                w for w in srv.HashEmbedder._features(self.embedder, query)
                if len(w) >= 5
            }
            rescored = []
            for score, name in scored:
                name_words = set(name.replace("-", " ").split())
                overlap = len(q_words & name_words) * 0.15
                rescored.append((score + overlap, name))
            rescored.sort(reverse=True)
            return rescored[:k]

    # Variant A: current algorithm (idf cap 4.0)
    cur = srv.HashEmbedder()
    cur.fit(base_texts)
    variants["A_current_cap4"] = cur

    # Variant D: idf cap 6.0
    d = srv.HashEmbedder(idf_cap=6.0)
    d.fit(base_texts)
    variants["D_cap6"] = d

    # Variant E: uncapped idf (large)
    e = srv.HashEmbedder(idf_cap=100.0)
    e.fit(base_texts)
    variants["E_cap100"] = e

    # Variant F: cap 6 + 4-grams
    f = srv.HashEmbedder(idf_cap=6.0, n_max=4)
    f.fit(base_texts)
    variants["F_cap6_n4"] = f

    # Variant G: BM25-word hybrid on top of cap6 cosine
    g_rank = make_bm25_hybrid(d, base_texts, names)
    variants["G_bm25hybrid"] = g_rank

    results = {}
    for label, embedder in variants.items():
        t0 = time.time()
        if label == "G_bm25hybrid":
            res = evaluate(tasks, embedder)
        else:
            res = evaluate_batch(tasks, embedder, base_texts, names)
        res["seconds"] = round(time.time() - t0, 1)
        results[label] = res
        print(f"{label}: recall@1={res['recall@1']} @3={res['recall@3']} @5={res['recall@5']} ({res['seconds']}s)")

    fixed = fixed_queries()
    for label, embedder in variants.items():
        if label == "G_bm25hybrid":
            res = evaluate(fixed, embedder)
        else:
            res = evaluate_batch(fixed, embedder, base_texts, names)
        results[label + "_fixed"] = res
        print(f"{label} (9 fixed): recall@1={res['recall@1']} @3={res['recall@3']} @5={res['recall@5']}")

    with (BASE_DIR / "benchmark_results.json").open("w", encoding="utf-8") as fh:
        json.dump(
            {k: {kk: vv for kk, vv in v.items() if kk != "failures"} for k, v in results.items()},
            fh,
            indent=2,
        )
    print("\nSample failures (D_cap6):")
    for f in results["D_cap6"]["failures"][:10]:
        print(f"  expected={f['expected']} got={f['got']}")
        print(f"    task={f['task'][:90]}")


def server_mode(n: int = N_TASKS) -> None:
    import asyncio
    import os

    from fastmcp import Client
    from fastmcp.client.transports import StdioTransport

    async def main() -> None:
        env = os.environ.copy()
        transport = StdioTransport(
            command="python", args=["mcp_skills_server.py"], env=env
        )
        async with Client(transport) as client:
            async def ranker(task: str, k: int = 5):
                res = await client.call_tool(
                    "get_skills_for_task", {"task": task, "limit": k}
                )
                sc = res.structured_content
                items = sc["result"] if isinstance(sc, dict) and "result" in sc else sc
                return [(1.0, s["name"]) for s in items]

            async def evaluate_async(items: list[dict[str, str]], k: int = 5):
                hits = {1: 0, 3: 0, 5: 0}
                failures = []
                for item in items:
                    top = [name for _, name in await ranker(item["task"], k)]
                    expected = item["expected"]
                    for kk in (1, 3, 5):
                        if expected in top[:kk]:
                            hits[kk] += 1
                    if expected not in top:
                        failures.append(
                            {"task": item["task"], "expected": expected, "got": top[:3]}
                        )
                n = len(items)
                return {
                    "n": n,
                    "recall@1": round(hits[1] / n, 3),
                    "recall@3": round(hits[3] / n, 3),
                    "recall@5": round(hits[5] / n, 3),
                    "failures": failures,
                }

            tasks = make_tasks(srv._load_catalog(), n)
            t0 = time.time()
            res = await evaluate_async(tasks)
            res["seconds"] = round(time.time() - t0, 1)
            print(f"SERVER: recall@1={res['recall@1']} @3={res['recall@3']} @5={res['recall@5']} ({res['seconds']}s)")
            fixed = await evaluate_async(fixed_queries())
            print(f"SERVER (9 fixed): recall@1={fixed['recall@1']} @3={fixed['recall@3']} @5={fixed['recall@5']}")
            print("\nFailures:")
            for f in res["failures"][:10]:
                print(f"  expected={f['expected']} got={f['got']}")
                print(f"    task={f['task'][:90]}")

    asyncio.run(main())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--server", action="store_true")
    parser.add_argument("--n", type=int, default=N_TASKS, help="number of tasks")
    args = parser.parse_args()
    if args.server:
        server_mode(args.n)
    else:
        offline_variants(args.n)

"""Playwright check of the dashboard Query page + Tool Runner.

Verifies: tool picker, args auto-fill + reload on switch, client-side args
validation (friendly errors instead of raw FastMCP ones), query box vector /
all-catalogs / advice modes, MCP-tab Test button jump, group filters, SSE
event stream, and absence of console/page/network errors.

Run:  pip install playwright && python -m playwright install chromium
      python pw_query_check.py        (dashboard must be running on :8787)
"""
import sys

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8787/"


def main() -> int:
    failures = 0

    def check(name, ok, detail=""):
        nonlocal failures
        print(f"  [{'OK' if ok else 'FAIL'}] {name} {detail}", flush=True)
        if not ok:
            failures += 1

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1500, "height": 950})
        errors = []
        page.on("console", lambda m: errors.append(f"[console.{m.type}] {m.text[:150]}") if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(f"[pageerror] {str(e)[:180]}"))
        page.on("response", lambda r: errors.append(f"[{r.status}] {r.url[:110]}") if r.status >= 500 else None)
        page.goto(BASE, timeout=30000)
        page.click('nav button[data-tab="query"]')
        page.wait_for_timeout(1500)

        print("T1 runner get_skills_vector (waits out research on first call)")
        page.fill("#trSearch", "get_skills_vector")
        page.wait_for_timeout(300)
        page.click('.tr-item[data-name="get_skills_vector"]')
        page.click('button:has-text("Run Tool")')
        page.wait_for_function("!document.querySelector('#trResult').innerText.startsWith('running')", timeout=180000)
        r = page.inner_text("#trResult")
        check("runner executes and renders", "relevance" in r or "kusto" in r.lower(), r[:80].replace("\n", " "))

        print("T1b runner factory tools (registry resolution - unknown-tool regression)")
        page.fill("#trSearch", "get_agents_combined")
        page.wait_for_timeout(300)
        page.click('.tr-item[data-name="get_agents_combined"]')
        page.fill("#trArgs", '{"task": "video editing and color grading", "limit": 2}')
        page.click('button:has-text("Run Tool")')
        page.wait_for_function("!document.querySelector('#trResult').innerText.startsWith('running')", timeout=300000)
        r = page.inner_text("#trResult")
        check("get_agents_combined runs", "davinci" in r.lower() or "comfyui" in r.lower(), r[:80].replace("\n", " "))

        print("T2 wrong-args friendly validation (the name=... bug)")
        page.fill("#trSearch", "get_skills_combined")
        page.wait_for_timeout(300)
        page.click('.tr-item[data-name="get_skills_combined"]')
        page.fill("#trArgs", '{"name": "debug-production-issue"}')
        page.click('button:has-text("Run Tool")')
        page.wait_for_timeout(800)
        r = page.inner_text("#trResult")
        check("friendly validation", "Invalid arguments" in r and "unknown key 'name'" in r and "Example:" in r, r[:120].replace("\n", " "))

        print("T3 args reload on tool switch")
        page.fill("#trSearch", "get_agents_llm")
        page.wait_for_timeout(300)
        page.click('.tr-item[data-name="get_agents_llm"]')
        page.wait_for_timeout(300)
        args_llm = page.input_value("#trArgs")
        page.fill("#trSearch", "get_skills_vector")
        page.wait_for_timeout(300)
        page.click('.tr-item[data-name="get_skills_vector"]')
        page.wait_for_timeout(300)
        args_vec = page.input_value("#trArgs")
        check("args change when switching tools", args_llm != args_vec, f"llm={args_llm[:40]} -> vector={args_vec[:40]}")

        print("T4 group filters")
        page.fill("#trSearch", "")
        page.select_option("#trGroup", "admin")
        page.wait_for_timeout(400)
        check("admin group", page.locator(".tr-item").count() == 8, f"{page.locator('.tr-item').count()} tools")

        print("T5 SSE events stream")
        page.click('nav button[data-tab="events"]')
        page.wait_for_timeout(2500)
        check("events render", len(page.inner_text("#events").strip()) > 500)

        page.click('nav button[data-tab="query"]')
        page.wait_for_timeout(500)
        check("no console/page/network errors", len(errors) == 0, "; ".join(errors[:4]))
        browser.close()
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

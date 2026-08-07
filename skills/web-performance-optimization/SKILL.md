---
name: web-performance-optimization
description: Web performance optimization for Next.js + Hono + Cloudflare applications using Lighthouse auditing. Covers Core Web Vitals (LCP, FID, CLS), performance budgets, unused JavaScript detection, resour...
---

# Skill: Performance Optimization

## Used By
- [[qa-lead]]
- [[frontend-dev]]
- [[code-reviewer]]
- [[test-engineer]]
- [[tech-writer]]

## Description
Web performance optimization for Next.js + Hono + Cloudflare applications using Lighthouse auditing. Covers Core Web Vitals (LCP, FID, CLS), performance budgets, unused JavaScript detection, resource analysis, and Cloudflare edge optimization.

## Key Areas
- Core Web Vitals optimization (LCP, FID, CLS, INP)
- Lighthouse auditing and score interpretation
- Performance budgets and threshold monitoring
- Unused JavaScript detection and elimination
- Resource analysis (images, fonts, scripts, stylesheets)
- Next.js Image component and font optimization
- Server Component streaming and selective hydration
- Cloudflare edge caching and CDN optimization
- Bundle size analysis and code splitting
- Mobile vs desktop performance comparison
- PWA readiness and offline support

## MCP Tools
- [[mcp-lighthouse]] — Performance, accessibility, SEO, and PWA audits
- [[mcp-chrome-devtools]] — Performance profiling and network inspection
- [[mcp-context7]] — Up-to-date Next.js performance documentation
- [[mcp-nextjs-devtools]] — Live dev server performance introspection
- [[mcp-filesystem]] — Read and write optimization changes

## Methodology
1. Run full Lighthouse audit via `run_audit` for baseline scores
2. Get Core Web Vitals via `get_core_web_vitals` for specific metrics
3. Find unused JavaScript via `find_unused_javascript`
4. Analyze resources via `analyze_resources` for heavy assets
5. Get LCP optimization opportunities via `get_lcp_opportunities`
6. Check performance budget via `check_performance_budget`
7. Compare mobile vs desktop via `compare_mobile_desktop`
8. Implement optimizations (image optimization, code splitting, caching)
9. Re-run audit to verify improvements
10. Document performance benchmarks in deployment report

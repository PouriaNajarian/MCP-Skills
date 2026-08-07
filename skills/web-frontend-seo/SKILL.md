---
name: web-frontend-seo
description: Search Engine Optimization for Next.js applications on Cloudflare Pages. Covers technical SEO, structured data, meta tags, sitemaps, Core Web Vitals as ranking signals, AI-crawler policies, and sem...
---

# Skill: Frontend SEO

## Used By
- [[frontend-dev]]
- [[tech-lead]]
- [[code-reviewer]]
- [[tech-writer]]
- [[qa-lead]]

## Description
Search Engine Optimization for Next.js applications on Cloudflare Pages. Covers technical SEO, structured data, meta tags, sitemaps, Core Web Vitals as ranking signals, AI-crawler policies, and semantic HTML architecture that benefits both search engines and accessibility.

## Key Areas
- **Technical SEO**: Next.js Metadata API, generateMetadata, OpenGraph, Twitter Cards
- **Structured Data**: JSON-LD schema.org markup for articles, products, FAQs, breadcrumbs
- **Sitemaps & Robots**: Dynamic sitemap.xml generation, robots.txt with AI-crawler directives
- **Core Web Vitals as Ranking Signals**: LCP, FID, CLS, INP — Google's page experience update
- **Semantic HTML Architecture**: Single H1, ordered headings, alt text, descriptive links
- **AI-Crawler Policy**: llms.txt, robots.txt rules for GPTBot, ClaudeBot, Google-Extended
- **URL Architecture**: Clean URLs, canonical tags, redirect chains, 301 vs 302
- **Performance & SEO Overlap**: Lazy loading with alt text, image optimization, font loading
- **International SEO**: hreflang tags, localized sitemaps, Cloudflare geo routing
- **Next.js App Router SEO**: `metadata` export, `generateStaticParams`, ISR for fresh content
- **Open Graph & Social**: OG images via `next/og`, dynamic social card generation
- **Mobile-First Indexing**: Responsive design, viewport meta, mobile-friendly test

## MCP Tools
- [[mcp-lighthouse]] — SEO audit and score
- [[mcp-nextjs-devtools]] — Live metadata and route inspection
- [[mcp-context7]] — Up-to-date Next.js SEO documentation
- [[mcp-brave-search]] — Research latest SEO best practices and algorithm updates
- [[mcp-filesystem]] — Read and write SEO-related files

## Methodology
1. Research current SEO best practices via Brave Search (algorithm updates, new requirements)
2. Run Lighthouse SEO audit via `get_seo_analysis` for baseline scores
3. Implement Next.js Metadata API (`export const metadata` or `generateMetadata`)
4. Add JSON-LD structured data for page type (Article, Product, FAQ, BreadcrumbList)
5. Generate dynamic sitemap.xml via Next.js App Router `sitemap.ts`
6. Configure robots.txt with AI-crawler directives (GPTBot, ClaudeBot, Google-Extended)
7. Create llms.txt for AI agent context
8. Implement canonical URLs and hreflang for international pages
9. Generate dynamic OG images via `next/og` ImageResponse
10. Verify semantic HTML structure (single H1, ordered headings, alt text)
11. Re-run Lighthouse SEO audit to verify improvements
12. Document SEO implementation in deployment report

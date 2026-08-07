---
name: web-ui-component-development
description: shadcn/ui + Tailwind CSS component development for Next.js applications. Covers component selection, installation, customization, accessibility, and responsive design patterns using the shadcn/ui c...
---

# Skill: UI Component Development

## Used By
- [[frontend-dev]]
- [[tech-lead]]
- [[code-reviewer]]
- [[qa-lead]]

## Description
shadcn/ui + Tailwind CSS component development for Next.js applications. Covers component selection, installation, customization, accessibility, and responsive design patterns using the shadcn/ui component library.

## Key Areas
- shadcn/ui component selection and installation
- Tailwind CSS utility patterns and responsive design
- Component composition and slot patterns
- Dark mode and theme customization
- Accessibility (ARIA, keyboard navigation, focus management)
- Server Component vs Client Component boundaries for UI
- Form components with React Hook Form + Zod validation
- Data tables, dialogs, and complex interaction patterns
- Design system consistency and token management

## MCP Tools
- [[mcp-shadcn-ui]] — Component documentation, installation, usage examples
- [[mcp-context7]] — Up-to-date Tailwind CSS and React documentation
- [[mcp-nextjs-devtools]] — Live component introspection
- [[mcp-filesystem]] — Read and write component files
- [[mcp-playwright]] — Visual verification of components

## Methodology
1. Search shadcn/ui components via `search_components` for the use case
2. Get component details and examples via `get_component_details`
3. Install component via `npx shadcn-ui@latest add <component>`
4. Customize with Tailwind CSS utilities and CSS variables
5. Ensure Server/Client Component boundary is correct (`"use client"` only when needed)
6. Verify accessibility with keyboard navigation and ARIA attributes
7. Test responsive behavior with Playwright across breakpoints
8. Validate against Lighthouse accessibility audit

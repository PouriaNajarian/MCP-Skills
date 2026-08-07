---
name: web-frontend-regulations
description: Frontend legal compliance and accessibility regulations for web applications serving EU and US markets. Covers WCAG 2.2 AA, European Accessibility Act (EAA), ADA Title II, GDPR cookie consent, BFSG...
---

# Skill: Frontend Regulations & Compliance

## Used By
- [[frontend-dev]]
- [[tech-lead]]
- [[code-reviewer]]
- [[qa-lead]]
- [[test-engineer]]
- [[tech-writer]]

## Description
Frontend legal compliance and accessibility regulations for web applications serving EU and US markets. Covers WCAG 2.2 AA, European Accessibility Act (EAA), ADA Title II, GDPR cookie consent, BFSG, privacy-by-design UI patterns, and regulatory audit preparation.

## Key Areas

### Accessibility Regulations
- **WCAG 2.2 AA**: Current legal standard — 50 success criteria across POUR principles
- **European Accessibility Act (EAA)**: Enforced June 28, 2025 — any business serving EU customers
- **ADA Title II (US)**: Deadline April 24, 2026 (50k+ population), April 26, 2027 (<50k)
- **BFSG (Germany)**: Barrierefreie-Informationstechnik-Verordnung — German federal accessibility law
- **WCAG 3.0 (upcoming)**: 2027-2028, outcome-based scoring (Bronze/Silver/Gold)
- **POUR Principles**: Perceivable, Operable, Understandable, Robust
- **Focus indicators**: WCAG 2.2 minimum 24x24 CSS pixel touch targets
- **Keyboard navigation**: Full keyboard operability, no traps, visible focus
- **Screen reader compatibility**: NVDA, VoiceOver, JAWS, TalkBack
- **Color contrast**: 4.5:1 normal text, 3:1 large text (WCAG AA)
- **Reduced motion**: `prefers-reduced-motion` media query support

### Privacy & Cookie Regulations
- **GDPR Cookie Consent**: No pre-checked boxes, explicit opt-in, granular consent categories
- **Consent logs**: Record user consent choices, timestamps, and versions
- **Cookie banner patterns**: Dismissible, non-intrusive, equal weight for Accept/Reject
- **Privacy policy linkage**: Footer link on every page
- **Data subject rights UI**: Access, rectification, erasure, portability request interfaces
- **TDDDG/DDG (Germany)**: Telekommunikation-Digitale-Dienste-Datenschutz-Gesetz

### Security Headers & CSP
- **Content Security Policy (CSP)**: Script-src, style-src, img-src directives
- **Security headers**: X-Frame-Options, X-Content-Type-Options, Referrer-Policy
- **HTTPS enforcement**: HSTS headers, Cloudflare SSL/TLS settings
- **Subresource Integrity (SRI)**: Hash verification for third-party scripts

### AI-Crawler Compliance
- **robots.txt AI directives**: GPTBot, ClaudeBot, Google-Extended, CCBot
- **llms.txt**: AI agent context file
- **Data licensing**: Explicit terms for AI training use

## MCP Tools
- [[mcp-lighthouse]] — Accessibility score and detailed audit
- [[mcp-playwright]] — Keyboard navigation and visual compliance testing
- [[mcp-chrome-devtools]] — DOM inspection, accessibility tree, CSP validation
- [[mcp-shadcn-ui]] — Accessible component patterns (WAI-ARIA compliant)
- [[mcp-brave-search]] — Research latest regulatory updates and compliance requirements
- [[mcp-context7]] — Up-to-date WCAG and accessibility documentation

## Methodology
1. Research current regulations via Brave Search (EAA, ADA, WCAG updates)
2. Run Lighthouse accessibility audit via `get_accessibility_score`
3. Verify keyboard navigation with Playwright (Tab, Shift+Tab, Enter, Escape, Arrow keys)
4. Check color contrast ratios meet WCAG AA (4.5:1 normal, 3:1 large text)
5. Verify semantic HTML structure (landmarks, headings, alt text, ARIA)
6. Audit cookie consent implementation (no pre-checked, granular categories, consent log)
7. Validate CSP and security headers via Chrome DevTools
8. Test with screen reader if available (NVDA/VoiceOver)
9. Verify `prefers-reduced-motion` support
10. Check privacy policy linkage from every page footer
11. Implement fixes for failed criteria
12. Re-run audit to verify compliance
13. Document compliance status in quality report with regulation references

## Compliance Checklist (Pre-Launch)

### WCAG 2.2 AA
- [ ] Single H1 per page, ordered headings (no skipped levels)
- [ ] Alt text on all informative images
- [ ] Keyboard navigable — all interactive elements reachable
- [ ] Visible focus indicator on all interactive elements
- [ ] Color contrast 4.5:1 (normal) / 3:1 (large text)
- [ ] Form labels associated with inputs
- [ ] Error messages programmatically associated
- [ ] 24x24 CSS pixel minimum touch targets
- [ ] `lang` attribute on `<html>`
- [ ] Skip-to-content link present
- [ ] `prefers-reduced-motion` respected

### GDPR / Privacy
- [ ] Cookie consent banner (no pre-checked, granular, equal weight Accept/Reject)
- [ ] Consent log recording user choices
- [ ] Privacy policy linked from footer on every page
- [ ] Data subject request interface (access, erasure, portability)
- [ ] No tracking scripts before consent

### Security Headers
- [ ] Content-Security-Policy header
- [ ] X-Frame-Options: DENY or SAMEORIGIN
- [ ] X-Content-Type-Options: nosniff
- [ ] Referrer-Policy: strict-origin-when-cross-origin
- [ ] Strict-Transport-Security (HSTS)
- [ ] Permissions-Policy for sensitive APIs

### AI-Crawler Policy
- [ ] robots.txt with AI-crawler directives
- [ ] llms.txt for AI agent context
- [ ] Explicit data licensing terms

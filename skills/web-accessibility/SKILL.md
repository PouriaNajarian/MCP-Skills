---
name: web-accessibility
description: Web accessibility (a11y) testing and compliance for Next.js applications. Covers WCAG 2.2 compliance, ARIA patterns, keyboard navigation, screen reader compatibility, color contrast, and automated ...
---

# Skill: Accessibility

## Used By
- [[qa-lead]]
- [[frontend-dev]]
- [[code-reviewer]]
- [[test-engineer]]

## Description
Web accessibility (a11y) testing and compliance for Next.js applications. Covers WCAG 2.2 compliance, ARIA patterns, keyboard navigation, screen reader compatibility, color contrast, and automated + manual accessibility auditing.

## Key Areas
- WCAG 2.2 AA/AAA compliance criteria
- ARIA roles, states, and properties
- Keyboard navigation and focus management
- Screen reader testing (NVDA, VoiceOver, JAWS)
- Color contrast and visual accessibility
- Semantic HTML and landmark regions
- Form accessibility (labels, errors, instructions)
- Accessible dialogs and modal focus trapping
- Accessible data tables and complex widgets
- Reduced motion and user preferences
- Lighthouse accessibility audit interpretation
- axe-core integration for automated testing

## MCP Tools
- [[mcp-lighthouse]] — Accessibility score and detailed audit
- [[mcp-playwright]] — Keyboard navigation and visual testing
- [[mcp-chrome-devtools]] — DOM inspection and accessibility tree
- [[mcp-shadcn-ui]] — Accessible component patterns (shadcn/ui follows WAI-ARIA)
- [[mcp-context7]] — Up-to-date accessibility documentation

## Methodology
1. Run Lighthouse accessibility audit via `get_accessibility_score`
2. Review failed checks and recommendations
3. Verify keyboard navigation with Playwright (Tab, Shift+Tab, Enter, Escape)
4. Check ARIA attributes and semantic HTML structure
5. Verify color contrast ratios meet WCAG AA (4.5:1 normal, 3:1 large)
6. Test with screen reader if available (NVDA/VoiceOver)
7. Check shadcn/ui components follow WAI-ARIA patterns via `get_component_details`
8. Implement fixes for failed criteria
9. Re-run audit to verify compliance
10. Document accessibility compliance in quality report

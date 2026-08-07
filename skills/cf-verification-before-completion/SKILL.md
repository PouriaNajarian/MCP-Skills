---
name: cf-verification-before-completion
description: Use when about to claim work is complete, fixed, or passing, before committing or creating PRs. Requires running verification commands and confirming output before declaring success.
---

# Verification Before Completion (Cloudflare)

> Source: [mcpservers.org/agent-skills/cloudflare/verification-before-completion](https://mcpservers.org/agent-skills/cloudflare/verification-before-completion)
> Author: Cloudflare (official)

## Description
Use when about to claim work is complete, fixed, or passing, before committing or creating PRs. Requires running verification commands and confirming output before declaring success.

## Key Checks
- Run test suite and confirm all tests pass
- Run linter and confirm no errors
- Run type checker and confirm no type errors
- Verify build succeeds
- Check for console errors or warnings
- Verify deployment if applicable
- Confirm no regressions in existing functionality

## When to Use
- Before claiming work is complete
- Before committing changes
- Before creating a PR
- Before marking a task as done

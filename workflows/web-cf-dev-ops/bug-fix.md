---
description: Root cause analysis and bug fix with regression testing and verification
---
# Bug Fix

Root cause analysis and bug fix with regression testing and verification. Ensures bugs are fixed at the root cause, not just the symptom, and that regression tests prevent recurrence.

## Steps

1. **Research known issues** — Search for known issues, CVEs, and fixes related to the bug. Compare findings against existing skills and MCP definitions. Update framework artifacts if a better approach is found.

2. **Identify root cause** — Trace the real flow end to end. Identify the root cause, not just the symptom. Define fix plan targeting root cause. Identify all affected callers and components.

3. **Implement fix** — Fix the frontend if needed. Fix the backend if needed. Ensure the fix targets the root cause, not just the symptom. Check all affected callers for the same issue.

4. **Write regression tests** — Create regression tests that reproduce the original bug. Verify the tests fail without the fix and pass with the fix. Add edge case tests for related scenarios.

5. **Verify fix** — Run regression tests and confirm they pass. Run existing test suite to check for side effects. Verify no new regressions introduced. Test the fix in a preview environment if applicable.

6. **Review** — Verify root cause was addressed (not just symptom). Confirm all affected callers were checked. Review fix for correctness and completeness.

7. **Document** — Compile bug fix report with root cause analysis, fix description, and regression tests. Update knowledge base with lessons learned.

## Quality Gates

- [ ] Root cause identified (not just symptom)
- [ ] Fix targets root cause
- [ ] All affected callers checked
- [ ] Regression tests created and passing
- [ ] No new regressions introduced
- [ ] Verification approved
- [ ] Bug fix report documented

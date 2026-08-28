---
description: Verify ponytail output token reduction is active via AGENTS.md rules
---
# Verify Ponytail (Output Token Reduction)

> Checks that the ponytail rules from `AGENTS.md` are being followed by all agents.

## Steps

1. Read the ponytail rules
```powershell
Get-Content "AGENTS.md"
```

2. Verify agent definition files reference ponytail
```powershell
Select-String -Path "agents\**\*.md" -Pattern "AGENTS.md|ponytail|lazy senior" | Format-Table Path, LineNumber, Line -AutoSize
```

3. Verify AGENT_PROTOCOL.md references ponytail
```powershell
Select-String -Path "AGENT_PROTOCOL.md" -Pattern "ponytail|AGENTS.md|output token" | Format-Table LineNumber, Line -AutoSize
```

## What to Check

- [ ] `AGENTS.md` exists and contains the ponytail ladder
- [ ] All agent files say `Mandatory: Before executing, follow .devin/skills/web-research`
- [ ] `AGENT_PROTOCOL.md` §3 references ponytail for output token reduction
- [ ] Agent prompts in `scripts/orchestrate.ps1` reference `AGENTS.md`

## Result

If all checks pass, the ponytail output token reduction is active. Agents should produce ~54% less code output while maintaining quality.

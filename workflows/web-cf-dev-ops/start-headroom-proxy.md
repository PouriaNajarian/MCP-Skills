---
description: Start headroom proxy for input token reduction before LLM calls
---
# Start Headroom Proxy (Input Token Reduction)

> Starts the headroom proxy to compress prompts 20-95% before sending to the LLM API.

## Prerequisites
- Headroom installed in `.headroom-venv/`
- If not installed, create the venv and install headroom first

## Steps

1. Check if headroom is installed
```powershell
Test-Path ".headroom-venv\Scripts\headroom.exe"
```

2. If not installed, create the virtual environment
```powershell
python -m venv .headroom-venv
.\.headroom-venv\Scripts\Activate.ps1
pip install headroom
deactivate
```

3. Start the headroom proxy
```powershell
.\.headroom-venv\Scripts\headroom.exe mcp serve
```

4. Verify the proxy is running
```powershell
curl http://localhost:8787/v1/models
```

## Configuration

The headroom MCP server is configured in `.windsurf/mcp-config.json`:
```json
{
  "headroom": {
    "command": ".headroom-venv\\Scripts\\headroom.exe",
    "args": ["mcp", "serve"],
    "env": {
      "HEADROOM_OUTPUT_SHAPER": "1"
    }
  }
}
```

## Result

The headroom proxy is now running and will compress prompts before forwarding to the LLM API. All agents that route through headroom will benefit from 20-95% input token reduction.

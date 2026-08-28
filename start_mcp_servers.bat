@echo off
REM ============================================================
REM  MCP Servers Startup Script
REM  Starts: MCP Skills, Playwright, WinRemote, File System
REM  Place this in Windows Startup folder for auto-start
REM ============================================================

set MCP_SKILLS_DIR=D:\Projects\MCP Skills
set ALLOWED_DIRS=D:\Projects,D:\Users

echo Starting MCP Servers...

REM --- MCP Skills Server (HTTP mode on port 8788) ---
start "MCP-Skills-Server" /min cmd /k "cd /d "%MCP_SKILLS_DIR%" && python mcp_skills_server.py --http --host 127.0.0.1 --port 8788"

REM --- Playwright MCP (SSE mode on port 8910) ---
start "Playwright-MCP" /min cmd /k "npx -y @playwright/mcp@latest --browser chromium --port 8910"

REM --- WinRemote MCP (HTTP mode on port 8920) ---
start "WinRemote-MCP" /min cmd /k "pip install -q winremote-mcp 2>nul & python -m winremote_mcp --transport streamable-http --host 127.0.0.1 --port 8920"

REM --- File System MCP (SSE mode on port 8930) ---
start "FileSystem-MCP" /min cmd /k "npx -y @modelcontextprotocol/server-filesystem %ALLOWED_DIRS% --port 8930"

echo.
echo All MCP servers started:
echo   MCP Skills:    http://127.0.0.1:8788/mcp
echo   Playwright:    http://127.0.0.1:8910/sse
echo   WinRemote:     http://127.0.0.1:8920/mcp
echo   File System:   http://127.0.0.1:8930/sse
echo.
echo Close this window. MCP servers run in their own minimized windows.
timeout /t 5 /nobreak >nul

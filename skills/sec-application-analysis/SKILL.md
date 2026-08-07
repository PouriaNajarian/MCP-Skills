---
name: sec-application-analysis
description: Security assessment of desktop, mobile, and embedded application behavior including data flows and local storage.
---

# Skill: Application Analysis

## Used By
- [[application-analysis]]

## Description
Security assessment of desktop, mobile, and embedded application behavior including data flows and local storage.

## Key Areas
- Application behavior mapping and feature inventory
- Sensitive data flow tracing (input, processing, storage, output)
- Local storage analysis (SQLite, SharedPreferences, Keychain, Registry)
- Inter-process communication (IPC) security
- Intent and deep link analysis (Android)
- URL scheme and custom protocol handling (iOS/macOS)
- Runtime permission analysis
- Code signing and integrity verification
- Anti-debugging and anti-tamper mechanism assessment
- Application sandbox and containerization review

## Methodology
1. Map all application features and entry points
2. Trace sensitive data through the application lifecycle
3. Analyze local storage for sensitive data persistence
4. Test IPC and inter-app communication vectors
5. Document findings with data flow diagrams

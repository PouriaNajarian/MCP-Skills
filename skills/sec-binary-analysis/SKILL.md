---
name: sec-binary-analysis
description: Static and dynamic analysis of compiled binaries and firmware to understand structure, identify libraries, and discover vulnerabilities.
---

# Skill: Binary Analysis

## Used By
- [[binary-analysis]]

## Description
Static and dynamic analysis of compiled binaries and firmware to understand structure, identify libraries, and discover vulnerabilities.

## Key Areas
- Executable format analysis (PE, ELF, Mach-O)
- Disassembly and decompilation (Ghidra, IDA, radare2)
- String extraction and analysis
- Import/export table analysis
- Library and dependency identification
- Packer and obfuscation detection
- Control flow graph construction
- Function identification and naming
- Memory layout and protection analysis (ASLR, DEP, stack canaries)
- Fuzzing target identification in binaries

## Methodology
1. Identify binary format and architecture
2. Extract strings, imports, and metadata
3. Perform disassembly and decompilation
4. Map executable structure and key functions
5. Identify embedded libraries and dependencies
6. Document observations and potential vulnerability indicators

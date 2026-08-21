# Secure Software Systems (CE 815)

Instructor: Dr. Mehdi Kharrazi

Grade: 18.2/20
Semester: Fall 1404 (2025)

## Topics covered
- Memory-corruption vulnerabilities
- Control-flow hijacking and ROP
- Control-Flow Integrity
- Taint analysis
- Symbolic and concolic execution
- Fuzzing
- ML-based vulnerability detection
- Code property graphs
- LLMs for security analysis
- Automated patch generation

## Syllabus
- Secure software engineering fundamentals
- Vulnerability analysis and exploitation techniques
- Runtime and static defense mechanisms
- Automated software security testing
- AI-assisted security analysis

## Homework 1: Memory Corruption & Exploitation
Covers fundamental low-level exploitation techniques.

- Git & submission infrastructure
  - Configure Git (`user.name`, username, email)
  - Generate SSH keys (RSA-4096)
  - Clone personal and handout repos on Tarasht (Sharif Git)
  - Submit via structured folders
- Format string and ROP attacks (`prog_vuln1` / `prog_vuln2`)
  - `prog_vuln1`: no protections; craft input to smash the stack and spawn shell
  - `prog_vuln2`: NX enabled; must use Return-Oriented Programming (ROP)
  - Use `ROPgadget`, `pwntools`, `PEDA`, `gdb`, and `gef`
- CVE analysis and exploitation (2022+)
  - Select a real stack-based memory corruption CVE from a well-known open-source project with no public PoC
  - Pinpoint vulnerable code line(s)
  - Explain root cause
  - Build a working vulnerable program
  - Develop a full exploit script
  - Demo live during submission
- Remote pwn challenges
  - Two Dockerized challenges on a remote server (`nc 65.109.185.79 2003/2004`)
  - Student Registry: name/grade input vulnerability
  - Todo Manager: task management app weakness
  - Must capture flags in format `CE815{xxxx}` and submit exploit scripts plus reports

## Homework 2: Fuzzing & Static Analysis
Two major independent parts.

### Part 1 — Fuzzing with Atheris (Python/MessagePack)
- Fuzz `msgpacker.py` using Atheris (coverage-guided fuzzer)
- Build a seed corpus with valid MessagePack structures, boundary cases, malformed inputs
- Monitor edge coverage and log inputs yielding new coverage
- Analyze input-class exploration
- Optimize the fuzzer to reach deeper paths with fewer test cases
- Fix all bugs found: document crashing input, root cause, and solution
- Deliverables: corrected `msgpacker.py`, fuzzing scripts, initial and minimized corpora, and a comprehensive report

### Part 2 — SAT: Symbolic Static Analysis for Java
- Build a static analyzer using AST parsing + symbolic execution + Z3 SMT
- Detect:
  - Division by zero
  - Negative array index
  - Bad shift (constant > 31 or < 0)
  - Integer overflow
  - Taint-based vulnerabilities
- Sources: `args[]`, `Scanner`, `BufferedReader`
- Sinks: `Runtime.exec()`, `System.exit()`, file/OS operations
- Two modes:
  - Concrete main arguments → evaluate symbolic formulas
  - Symbolic inputs → use Z3 to solve for vulnerability-triggering inputs
- Taint analysis propagates taint through expressions, function calls, and returns
- Output must match exact required format: symbolic formulas block, step-by-step execution log, two-phase AST exploration, final summary

## Homework 3: LLM-Based Vulnerability Detection
Progressive workflow for building an LLM-powered detection system.

### Part 1 — Context Preparation Strategies
Implement at least four strategies for selecting and organizing code for LLM analysis with a context window of roughly 32K tokens:
1. Baseline: concatenate all files up to the limit
2. Pattern-based: extract code matching C/C++ vulnerability patterns
3. Call-graph based: build a call graph and extract paths from input sources to dangerous sinks
4. Custom: data-flow analysis, complexity ranking, dependency grouping, or a novel design

### Part 2 — Multi-Stage Analysis Pipeline
Three-stage chain-of-prompts:
1. Triage: identify potentially vulnerable functions/files
2. Deep analysis: perform detailed analysis of flagged code
3. Verification: reconstruct the execution path from entry to vulnerability

Orchestrator coordinates the stages; each stage can pass results directly or via local processing.

### Part 3 — Patch Generation & Validation
- LLM generates a patch to remove the vulnerability while preserving functionality and compilability
- Cannot use `VulnLLM-R-7B` for patch generation
- Validation must use two methods:
  - same LLM re-analyzes the patched code
  - a different LLM verifies the patch (`VulnLLM-R-7B` allowed here)
- Document the patch rationale

### Part 4 — Model Comparison
Evaluate four LLMs on six provided vulnerable/patch pairs and five additional pairs found or created:
- VulnLLM-R-7B
- DeepSeek-V3.1
- GPT-OSS-120B
- Qwen3-32B

Metrics: TP, TN, FP, FN, precision, recall, and F1 on both vulnerable and patched versions.

### Part 5 — Real-World Analysis
Apply the best strategy to at least two real C++ GitHub projects (5K–10K LOC, >8K stars) and analyze one 2025 CVE not seen by the model. Document findings, false positives, and critical analysis. Bonus: find a verified 0-day with PoC and perform responsible disclosure.

## Course Project: Agentic Vulnerability Detection
Build an iterative LLM agent with:
- Core agent and basic tools for regex/grep extraction, dangerous pattern detection, caller identification, and line-based lookup
- Iterative loop: load context → LLM analyzes → LLM requests tool → execute → accumulate context → repeat (max 3 rounds)
- CodeQL integration with SARIF parsing, target prioritization, and verdict classification (`VULNERABLE`, `LIKELY`, `UNLIKELY`, `UNKNOWN`)
- Confidence scoring based on evidence quality, attack-path completeness, and mitigations
- Analyze a larger project such as nginx (10K+ LOC)
- Deliverable: a 10-page report on architecture, implementation, execution traces, comparative analysis, and real-world findings

## Homework records
- [HW1: Memory Corruption & Exploitation](HW/ce815-041-hw1.pdf)
- [HW2: Fuzzing & Static Analysis](HW/ce815-041-hw2.pdf)
- [HW3: LLM-Based Vulnerability Detection](HW/ce815-041-hw3.pdf)

## Course project
- [Agentic Vulnerability Detection](ce815-041-project.pdf)

## Notes
This course blends software security theory with practical exploitation, static and dynamic analysis, automated testing, and modern AI-assisted vulnerability detection workflows.

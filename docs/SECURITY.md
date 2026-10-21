# VISION — Security Architecture & Threat Model

VISION is built with strict defensive programming principles designed to process untrusted third-party code and integrate multi-provider AI credentials safely.

---

## 1. Threat Model Overview

VISION operates under the assumption that:
1. User-supplied repositories and ZIP archives may contain malicious code, path traversal payloads, symlink attacks, or infinite execution loops.
2. User-provided AI API credentials must be protected against theft, memory dumps, frontend exfiltration, and unauthorized logging.
3. Autonomous AI agents could hallucinate disruptive changes, exceed budget limits, or enter cyclic infinite loops without strict deterministic controls.

---

## 2. Credential Encryption & Data Protection

### Server-Side AES-256 Fernet Encryption
- AI provider keys (OpenAI, Anthropic Claude, Google Gemini) are encrypted before writing to SQLite using the Fernet symmetric encryption standard (AES-128-CBC with HMAC-SHA256 authenticated encryption).
- The encryption key is sourced from `VISION_SECRET_KEY` in `backend/.env`.
- Decryption occurs in-memory strictly at the point of making an HTTPS request to the respective provider.

### Masking & Log Redaction
- Plaintext API keys are **never returned** over the REST API or transmitted to the frontend.
- API keys are masked deterministically: `sk-proj-abc123456789` $\rightarrow$ `sk-...6789`.
- A global regex sanitization filter intercepts all outgoing backend log messages, automatically masking tokens, bearer headers, and credit card numbers.

---

## 3. Sandboxed Isolated Execution Policy

### Zero-Host Execution Guarantee
Untrusted repository code is **strictly forbidden** from executing on the host developer workstation. If Docker is unavailable or stopped:
- VISION immediately halts execution with an infrastructure error.
- Untrusted scripts are never executed via host `subprocess` or `os.system`.

### Docker Container Constraints
When executing pytest or test suites, the sandbox runner enforces:
- `--network none`: Container network stack is completely disabled, preventing outbound data exfiltration, reverse shells, or remote resource fetches.
- `--memory 512m`: Memory capped at 512 megabytes to prevent RAM exhaustion / denial of service.
- `--cpus 1.0`: CPU utilization restricted to 1 core to prevent host starvation.
- `--pids-limit 100`: Process count limited to 100 to prevent fork bombs.
- Non-root user: Container processes run under unprivileged UID `1000:1000` (`sandboxuser`).
- Safety Timeout: Executions are hard-terminated if they exceed 45 seconds.

---

## 4. Archive Ingestion & Repository Defense

### Zip Slip & Decompression Bomb Protection (`archive_validator.py`)
- **Directory Traversal**: Validates every archive entry to ensure the resolved target path strictly resides within the designated extraction directory. Paths with `../` or root paths are rejected.
- **Decompression Bombs**: Enforces a strict quota of maximum 50 megabytes uncompressed size and a maximum of 500 files per archive.
- **Symlink & Hardlink Prevention**: Rejects archives containing symlinks or hardlinks to prevent reading sensitive host files (`/etc/passwd`, Windows registry).

### Git SSRF Defense (`git_validator.py`)
When cloning repositories from a remote URL:
- Enforces `https://` protocol only (rejects `file://`, `ssh://`, `git://`).
- Resolves the hostname and validates the destination IP against blacklisted ranges:
  - Loopback (`127.0.0.0/8`, `::1`)
  - Private subnets (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`)
  - Cloud Instance Metadata Service (`169.254.169.254`)
  - Link-local and broadcast addresses

---

## 5. Controller Safety & Resource Bounding

### Hard 3-Attempt Limit
The autonomous debugging state machine enforces a non-negotiable limit of 3 patch attempts per job.
- Attempt counter is stored in the relational database.
- Transitioning to Attempt 4 is blocked at the model layer and controller layer.
- If attempt 3 fails, the job transitions definitively to `UNRESOLVED` and prompts for human review.

### DAG Validation & Loop Prevention
Multi-AI workflows are validated via Kahn's topological sort algorithm before execution begins. Any circular references or cyclic dependencies cause immediate rejection with pinpointed cycle paths.

### Verified-Only Memory Policy
Patches that fail sandbox testing or remain unverified are strictly quarantined and never indexed in the semantic knowledge bank. Only fixes with an explicit exit code 0 and passing test results can be saved into verified memory.

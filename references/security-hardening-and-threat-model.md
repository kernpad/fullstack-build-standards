# Security Hardening & Threat Model Standards

Read this reference **before** writing authentication, authorization, file I/O,
shell/system execution, uploads/archives, outbound HTTP/webhooks, database
query UIs, plugin sandboxes, or container orchestration code.

---

## 1. Quick Threat Model (`THREAT-MODEL.md`)

For any high-risk module, draft 10 lines before coding:
- **Assets**: Credentials, user data, host root privileges, audit integrity, uptime.
- **Trust boundaries**: Browser ↔ API, API ↔ DB, Unprivileged process ↔ Privileged helper, Control plane ↔ Remote agent, Host ↔ Container/Plugin.
- **Top 3 abuse paths**: e.g., path traversal to `/etc/shadow`, SSRF to cloud metadata `169.254.169.254`, CSRF/Origin hijack of Web PTY.
- **Preventive controls & tests**: Exact invariant + unit test proving the attack fails.

## 2. Non-Negotiable Code Red Lines

1. **Zero shell-string execution**: Never call `sh -c`, `bash -c`, `cmd /c`, `os.system`, or string-concatenated command lines. Always pass executable path + explicit argv array, validate arguments against allowlists, and enforce execution timeouts.
2. **Privilege separation**: Never run web-facing servers as `root`. Route strictly typed, allowlisted elevated operations over a local Unix socket protected by filesystem permissions and peer UID checks (`SO_PEERCRED`).
3. **Filesystem confinement**:
   - Use Go 1.24+ `os.Root` (or canonical path + symlink-resolution containment) for every user-facing file read/write/delete/rename.
   - Reject `..`, null bytes, symlink escapes, and device/system directories in bulk operations.
   - Archive extraction: enforce **Zip Slip** target checks + **Zip Bomb** compression-ratio, entry-count, and total-byte caps.
   - File downloads: always set `Content-Disposition: attachment` + `X-Content-Type-Options: nosniff` so uploaded HTML/SVG cannot execute XSS on the app origin.
4. **Injection prevention**:
   - Parameterized SQL only (never interpolate user strings into queries).
   - For SQL/DB admin UIs: default to **read-only transactions**, enforce query timeouts + row caps, block destructive DDL/unscoped `DELETE`/`UPDATE` behind explicit confirmation, and restrict database user host origins (`127.0.0.1` preferred).
   - Escape all HTML output; avoid `dangerouslySetInnerHTML` / `innerHTML` with untrusted input.
5. **SSRF & DNS Rebinding protection**:
   - Validate outbound user-configured URLs (webhooks, Git sources, image registries, health probes): allow `http`/`https` only, resolve DNS right before connect, dial the resolved IP directly while rejecting loopback (`127.0.0.0/8`, `::1`), RFC1918 private ranges, link-local (`169.254.169.254`), and multicast unless explicitly allowlisted by an owner.

## 3. Auth, Sessions, Authorization & Browser Defenses

- **Passwords**: Hash with Argon2id (or bcrypt cost ≥ 12). Zero default/hardcoded passwords; use one-time Setup Tokens with short TTL (`15m`) on Day-0.
- **Constant-time verification**: Prevent username/token timing enumeration using constant-time compares and dummy hashes when user is missing.
- **MFA & Sessions**: Support WebAuthn/Passkey or TOTP + recovery codes. Cookies: `HttpOnly`, `Secure`, `SameSite=Strict`. Provide active session list + force-revoke + new-device notice.
- **Step-up confirmation (`Sudo Mode`)**: Short-lived ticket (`5m`) + typed name confirmation for irreversible deletes, privilege escalation, key exports, or plugin installs.
- **Browser headers & WebSockets**: Strict `Content-Security-Policy` (no loose `unsafe-inline` scripts), `X-Frame-Options: DENY`, `Referrer-Policy`, `HSTS` (only after HTTPS verification to avoid self-lockout), and strict `Origin` checks on WebSocket upgrades (Web PTY / live logs).
- **Authorization**: Default-deny static RBAC matrix (`owner` / `operator` / `viewer`) checked server-side on every endpoint — never rely on hiding UI buttons.
- **Reverse-proxy hygiene**: Honor `X-Forwarded-For` / real-IP headers **only** from explicitly configured `trusted_proxies`. Protect against open redirects and reverse-proxy loops.

## 4. Secrets, Audit & Supply Chain

- **Secrets Vault**: Encrypt stored credentials with AEAD (`XChaCha20-Poly1305` or `AES-256-GCM`) with `key_version` rotation and encrypted offline recovery key backup. Expose **write-only** `vault://key` references — never return raw secrets to the UI after save.
- **Secret Redactor**: Run every log line, error response, diagnostic bundle, and terminal-hint summary through a central redaction pipeline (tokens, API keys, DSN passwords, PEM private keys, `Authorization` headers).
- **Tamper-evident audit log**: Append security-relevant mutations to a `SHA-256` hash-chained audit table (`seq`, `prev_hash`, `curr_hash`, `actor`, `action`, `change_note`). Verify chain integrity in tests and cold archives.
- **Container & Plugin isolation**:
  - Block `--privileged`, `--network=host`, and mounting `/`, `/etc`, or raw `docker.sock` unless explicitly overridden by `owner` + step-up auth. Default to Non-Root, `127.0.0.1` bindings, `mem_limit`, `pids_limit`, and `stop_grace_period`.
  - Sandbox third-party plugins (WASM memory/timeout limits or gRPC cgroups isolation + declared capability manifest + Ed25519 signature + Kill-Switch).
- **Supply chain**: Pin dependencies with lockfiles, generate CycloneDX SBOM & SHA-256 checksums for releases, sign binaries (Cosign/Ed25519), and keep `SECURITY.md` clear.
- **Never commit credentials**: Before committing, scan diffs for tokens (`AQ.`, `ghp_`, `sk-`, `AKIA`, `BEGIN PRIVATE KEY`), `.env`, and key files.

# Architecture, Backend, API & Operations Standards

Read this reference when structuring a repository, writing backend services,
defining API/RPC contracts, designing databases, building async jobs, or adding
observability and deployment pipelines.

---

## 1. Repository & Modular Architecture

- **Lean Core + Extensions**: Keep the default runtime small and fast (explicit memory/binary budgets). Push heavy, rarely used, or high-attack-surface capabilities into optional plugins/suites (`0 MB` uninstalled footprint, isolated runtime, clean uninstall preserving user data).
- **Clean boundaries / SPI drivers**: Abstract swappable infrastructure behind narrow interfaces (e.g., `GatewayDriver`, `ContainerDriver`, `NodeRouter`, `storage.Repository`). Avoid premature abstraction when only one concrete implementation will ever exist.
- **Single-responsibility layering**:
  - `cmd/` — thin entrypoints & flag/signal wiring only
  - `internal/core/` — cross-cutting invariants (auth, rbac, vault, audit, jobs, redactor)
  - `internal/modules/<domain>/` — cohesive vertical-slice business modules
  - `internal/storage/` — repository interfaces, migrations, generated SQL (`sqlc`)
  - `proto/` or `api/` — contract source of truth
  - `web/` — isolated frontend app with generated typed API client
- **Clean-room IP & License hygiene**: Enforce an explicit dependency license allowlist (Apache-2.0, MIT, BSD, ISC) in CI. Flag copyleft incompatibilities before adding packages.

## 2. API & Contract-First Design

- Define schemas **first** (Protobuf/ConnectRPC, OpenAPI, or Zod/JSON Schema) and generate client/server stubs so frontend and backend never drift.
- **Structured error codes**: Return stable machine codes (`ERR_CONFLICT_ETAG`, `ERR_PATH_OUTSIDE_ROOT`, `ERR_VALIDATION_FAILED`) plus human-safe context and optional `remediation` hints — never leak raw stack traces or secret values.
- **Idempotency**: Require `request_id` on mutating/long-running endpoints to prevent double-click duplicate side effects.
- **Optimistic concurrency**: Use `ETag` / revision tokens when editing shared config files or resources to detect external drift before overwriting.
- **Strict validation & pagination**: Validate lengths, ranges, enums, URL schemes, and bounded page limits (`default 50`, `max 500`) on every boundary.
- **Time & units**: Store timestamps in UTC RFC 3339; convert to explicit node/user timezone at presentation edges. Declare timezones explicitly for scheduled jobs/cron previews.

## 3. Data Storage, Backups & Migrations

- **Forward-only numbered migrations** (`0001_init.sql`, `0002_*.sql`) tested on both fresh databases and existing populated schemas.
- **SQLite production settings** (when embedded): Pure Go WAL mode (`modernc.org/sqlite`), `busy_timeout`, `foreign_keys = ON`, single-writer queue or batched writes (e.g., 60s flush for metrics), automatic downsampling, **disk-full circuit breaker**, and `VACUUM INTO` consistent snapshots.
- **Scaling escape hatch**: Keep SQL behind a narrow `Repository` interface so larger deployments can swap to PostgreSQL cleanly without rewriting domain logic.
- **Backup & Restore realism**:
  - Backups are unverified until restored in a sandbox (`PRAGMA integrity_check` / row-count smoke).
  - Pre-check disk headroom (≥ 2× archive/DB size) and major version compatibility before restore.
  - Provide dry-run / selective restore and GFS retention with explicit **Pin** protection on manual snapshots.
  - Distinguish engine capabilities truthfully (e.g., Redis/Valkey uses RDB/AOF snapshots, not SQL dump restore).

## 4. Async Jobs, Streaming & System Reliability

- **Long tasks** (> ~500ms I/O, installs, builds, backups, certs) must run via a **persistent job state machine** (`pending → running → succeeded | failed | canceled`) with per-resource locks, cancellation, retry safety, and streaming logs.
- **Backpressure**: Bound ring buffers and SSE/WebSocket queues so noisy logs or slow browsers never OOM the server.
- **Atomic file writes**: Write temp file in the same directory → `fsync` file → `rename` → `fsync` directory. Keep a rollback snapshot before mutating critical configs; validate syntax (`nginx -t`, `caddy validate`, `sshd -t`) before reload.
- **Dead Man's Switch for lockout-prone ops**: Firewall, SSH, panel domain/HTTPS/port, and IP allowlist changes auto-rollback after `60s` unless explicitly confirmed.
- **Graceful shutdown**: Honor `SIGTERM`/`SIGINT`, drain HTTP/RPC requests, flush buffered metrics, close DB cleanly, and support systemd `Type=notify` (`READY=1`) when running as a daemon.
- **Demo / Safe Mode**: For complex tools, consider an in-memory `--demo` sandbox mode and a read-only `Safe Mode` recovery startup flag.

## 5. Observability & Performance Budgets

- Structured JSON logs with correlation IDs (`request_id` / `job_id`), passed through a central **Secret Redactor** before stdout/disk emission.
- Expose lightweight `/healthz` (liveness) and `/readyz` (DB/dependencies) endpoints.
- Track explicit budgets in CI: binary size, idle RSS memory, build time, and frontend bundle size (split heavy editors/charts lazily).
- Alert hygiene: include deduplication/aggregation window (`15–30s`), flapping suppression, quiet hours (P0 override), and deep links straight to the affected resource.

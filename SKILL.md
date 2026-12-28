---
name: fullstack-build-standards
description: >-
  End-to-end engineering, UI design, security, testing, and release standard for
  AI agents building websites, web applications, APIs, dashboards, and full-stack
  software. Use when planning, scaffolding, designing UI/UX, implementing
  frontend or backend modules, hardening security, running verification/E2E
  audits, or preparing a project for production release.
---

# Full-Stack Build Standards（全能软件与网站生成标准）

An end-to-end, phase-gated engineering methodology synthesized from open-source
agent skill standards (`agentskills.io`, `anthropics/skills`,
`addyosmani/agent-skills`, `obra/superpowers`, `vercel-labs/agent-skills`,
`trailofbits/skills`, and `cloudflare/security-audit-skill`).

Follow the **7 Gates** sequentially for non-trivial software. For small edits,
apply only the relevant gate and still run Gate 6 (Verification).

---

## Core Workflow: 7 Phase Gates

### Gate 1 — Clarify & Spec Lock（需求澄清与规格锁死）
1. Identify **who it is for**, the **core problem**, and the **explicit Not-Doing list** (trade-offs prevent scope creep).
2. When requirements are ambiguous, ask focused questions **one cluster at a time**, attaching a concrete recommended guess instead of vague open-ended prompts. Treat "whatever you think" as delegation to propose two concrete options, not silent approval.
3. Inspect existing repo docs, `DESIGN.md`, `adr/`, schemas, and toolchain versions before inventing new conventions.
4. Record architectural choices with trade-offs as short **ADRs** and lock a concise vertical-slice build plan (`Wave 0 → N`). Every slice must compile, run, and pass checks independently.

### Gate 2 — Architecture & Contract Design（架构与契约设计）
- Define strict boundaries before coding: data models, API contracts (Protobuf/ConnectRPC, OpenAPI, or typed RPC), error-code enums (with remediation hints), auth/RBAC matrix, and driver/SPI interfaces for swappable backends.
- Prefer modular **Lean Core + On-Demand Extensions/Suites** over monolithic bloat.
- Enforce **clean-room originality** and explicit license allowlists (Apache-2.0, MIT, BSD, ISC). Never copy code, assets, or proprietary phrasing.
- For backend/API, storage, migrations, async jobs, and observability patterns, read [references/architecture-backend-and-api.md](./references/architecture-backend-and-api.md).

### Gate 3 — Design System & Anti-AI-Slop UI Plan（视觉契约与界面设计）
- Check for an existing `DESIGN.md` / token file first. If present, **treat its tokens as fixed material** rather than overriding them. If absent on a multi-page UI, create `DESIGN.md` before writing UI code.
- Plan in two passes before coding: **4–6 named semantic color roles** (dark + light if dual-theme), **typography scale & roles**, **layout ASCII wireframe**, **alignment rules**, and **one product-specific differentiator**.
- Refuse generic AI-slop defaults (unprompted purple/pink gradients, glowing neon cards, cookie-cutter centered bento grids, fake stock hype). Match density and tone to the domain.
- Read [references/frontend-design-and-ux.md](./references/frontend-design-and-ux.md) before authoring HTML/CSS/React/Tailwind components, prototypes, or microcopy.

### Gate 4 — Threat Model & Security-by-Default（威胁建模与安全左移）
- Never bolt security on after launch. For auth, file I/O, shell/system ops, networking, uploads, webhooks, or user-supplied URLs/SQL, read [references/security-hardening-and-threat-model.md](./references/security-hardening-and-threat-model.md) **before writing code**.
- Non-negotiable red lines:
  - Zero shell-string interpolation (`sh -c`, `bash -c`, `eval`, template-built SQL).
  - Non-root runtime + least-privilege separation for elevated operations.
  - Strict path confinement (`os.Root` / canonical containment), upload/archive zip-slip & bomb guards, download `attachment` + `nosniff`.
  - Secrets are write-only (`vault://` references), redacted from logs/toasts/errors, never hardcoded or printed.
  - Auth defaults: Argon2id/bcrypt, constant-time compare, `HttpOnly + SameSite=Strict`, CSRF/Origin checks, rate limiting, and explicit confirmation/Sudo step-up for irreversible destructive actions.

### Gate 5 — Vertical-Slice Implementation & TDD（垂直切片实现与简化）
1. Write **failing focused tests** (inputs/outputs and security invariants, not implementation internals) before or alongside logic — Red → Green → Refactor.
2. Build **real interactive controls** — zero dead buttons, fake placeholders posing as working features, or broken routes. Clearly mark simulated/mock actions in prototypes.
3. Match UX microcopy end-to-end: plain verbs, same action label from button → toast, errors explain *what happened* + *how to fix it*, empty states invite the next action.
4. Simplify after green: comprehension speed over clever one-liners, kill speculative abstractions, avoid 50+ line multi-responsibility functions, nested ternaries, and boolean-flag parameter soup. Keep diffs tightly scoped.

### Gate 6 — Automated Verification & Visual Audit（验证闭环与实景审查）
Never claim "done" or "fixed" without fresh verification output from this session.
1. Run the bundled audit helper on the workspace:
   `python3 scripts/audit_project.py --root .` (add `--strict-offline` when zero external CDN is required, `--proto path/to/file.html` for HTML prototypes).
2. Run stack checks (e.g., `go test -race ./...`, `go vet`, `tsc --noEmit`, linter, unit/integration tests, license/SBOM checks, `make build`).
3. For **web apps and UI prototypes**, execute **expected-result browser verification** (Playwright / headless Chrome / Chrome DevTools MCP):
   - Assert expected DOM/state changes *after* actions (not just clicking + taking a screenshot).
   - Inspect **1440×900 desktop** (both dark & light themes if supported) AND **390×844 mobile**, verifying first-screen visibility, zero overflow/clipping, alignment (including table header alignment), WCAG AA contrast, and zero console/network errors.
   - Read screenshots directly before reporting completion; fix every visual defect you spot.
4. For full test anti-patterns, simplification rubric, and release checklist, read [references/testing-verification-and-release.md](./references/testing-verification-and-release.md).

### Gate 7 — Documentation Sync, Git Hygiene & Release Readiness（文档同步与交付）
- Sync README, feature matrix, ADRs, API docs, and screenshots whenever behavior changes. Remove temporary scratch files.
- Keep Git commits atomic and descriptive (`feat:`, `fix:`, `docs:`, `ui:`, `sec:`). **Never `git push` or run destructive commands without explicit user confirmation.**
- Verify rollback path, backup/restore dry-run, migration safety, health endpoint, and binary/memory baseline before tagging a release.

---

## Common Rationalizations vs. Reality（防偷懒护栏）

| Rationalization (Model Trap) | Reality |
| :--- | :--- |
| "I'll just skip planning — the task is obvious." | Written plans and a Not-Doing list expose hidden coupling, edge cases, and security gaps before rework starts. |
| "Let me add a quick helper abstraction for later." | Speculative abstractions add indirection with zero present value. Build for current requirements cleanly. |
| "I'll fix contrast/mobile/security in a polish pass." | Late fixes miss structural bugs (layout overflow, `sh -c`, root coupling, plaintext secrets). Bake them in per gate. |
| "The HTML/build succeeded so the UI works." | Always render in a real browser, assert expected state after interaction, and visually inspect the screenshot. |
| "I already read those docs earlier, no need to re-verify." | Run fresh checks and read actual command output/logs before declaring completion. |
| "Just one tiny `bash -c` / hardcoded token for convenience." | Never compromise hard security boundaries; use argv arrays, `os.Root`, env/vault refs, and allowlisted RPCs. |

---

## Progressive Reference Map（按需加载）

Load **only** the reference matching the active task to keep context sharp:

- **UI / CSS / React / Prototypes / Copy / A11y**: Read [references/frontend-design-and-ux.md](./references/frontend-design-and-ux.md)
- **Architecture / Go / Node / APIs / DB / Jobs / Observability**: Read [references/architecture-backend-and-api.md](./references/architecture-backend-and-api.md)
- **Auth / Secrets / File I/O / Containers / OWASP / Threat Model**: Read [references/security-hardening-and-threat-model.md](./references/security-hardening-and-threat-model.md)
- **TDD / Code Simplification / Playwright E2E / CI / Release DoD**: Read [references/testing-verification-and-release.md](./references/testing-verification-and-release.md)
- **Executable Baseline Audit Script**: Run [scripts/audit_project.py](./scripts/audit_project.py)

# fullstack-build-standards

An all-in-one, phase-gated **Agent Skill (`SKILL.md`)** for AI coding agents building websites, web applications, APIs, dashboards, and full-stack software.

遵循 [agentskills.io](https://agentskills.io/specification) 开放规范，采用**精简主控 `SKILL.md`（97 行）+ 渐进式 `references/` 按需手册 + 零依赖 `scripts/audit_project.py` 自动审计脚本**结构，覆盖从需求澄清到发布验收的全生命周期。

- **License**: Apache-2.0
- **Format**: Open Agent Skills (`SKILL.md` + `references/` + `scripts/`)

---

## What's Inside

```text
fullstack-build-standards/
├── SKILL.md                                         # 7 phase-gated workflow + anti-rationalization table
├── references/
│   ├── frontend-design-and-ux.md                    # DESIGN.md, anti-AI-slop, WCAG AA, responsive, UX copy, React/TS
│   ├── architecture-backend-and-api.md              # Lean Core + SPI, API contracts, SQLite/Postgres, jobs, observability
│   ├── security-hardening-and-threat-model.md       # Threat model, zero shell -c, os.Root, SSRF, Auth/MFA, Vault, Audit
│   └── testing-verification-and-release.md          # TDD loop, simplification rubric, expected-result E2E, Release DoD
├── scripts/
│   └── audit_project.py                             # Zero-dependency link / Mermaid / secret / shell / prototype auditor
├── LICENSE
└── README.md
```

## The 7 Phase Gates

1. **Gate 1 — Clarify & Spec Lock**：明确目标用户、核心问题与 **Not-Doing 清单**，锁定 ADR 与纵向波次计划。
2. **Gate 2 — Architecture & Contract Design**：轻量内核 + 按需扩展、SPI 驱动抽象、契约先行（Protobuf/OpenAPI）、Clean-Room 合规与许可证白名单。
3. **Gate 3 — Design System & Anti-AI-Slop UI Plan**：复用或先生成 `DESIGN.md`；两步式视觉规划（语义色板 / 字体 / ASCII 线框 / 对齐 / 差异点），拒绝廉价紫光霓虹与死按钮。
4. **Gate 4 — Threat Model & Security-by-Default**：前置威胁模型，禁 `sh -c`/`bash -c`、非特权分离、`os.Root`、Zip Slip/Bomb、下载 XSS 头、SSRF/DNS Rebinding 防护、Write-Only `vault://` 与统一脱敏。
5. **Gate 5 — Vertical-Slice Implementation & TDD**：Red → Green → Refactor、真实可交互控件、文案动宾一致、代码简化（去推测性抽象、短函数、拒深层三元）。
6. **Gate 6 — Automated Verification & Visual Audit**：运行 `audit_project.py` + 栈单测/构建 + 无头浏览器/Playwright **预期结果断言**（1440×900 暗/浅双主题 + 390×844 移动端实景截图核对）。
7. **Gate 7 — Documentation Sync, Git Hygiene & Release Readiness**：文档与截图同步、原子提交、不擅自 `git push`、迁移/备份演练与回滚方案就绪。

---

## Installation

### Antigravity (Project-local)
```bash
git clone https://github.com/kernpad/fullstack-build-standards.git .agents/skills/fullstack-build-standards
```

### Antigravity (Global)
```bash
git clone https://github.com/kernpad/fullstack-build-standards.git ~/.gemini/config/skills/fullstack-build-standards
```

### Skills CLI (`skills.sh`) / Multi-Agent
```bash
npx skills add kernpad/fullstack-build-standards
```

### Gemini CLI
```bash
gemini skills install https://github.com/kernpad/fullstack-build-standards.git
```

---

## Running the Bundled Audit Script

Zero external dependencies (Python 3.10+; `node` optional for inline prototype JS syntax check):

```bash
python3 scripts/audit_project.py --root .
python3 scripts/audit_project.py --root . --proto docs/prototypes/index.html --strict-offline
```

Checks:
- Broken relative Markdown links
- Mermaid header types and disallowed HTML tags (`<br/>`)
- Potential leaked secrets (`AQ.`, `ghp_`, `sk-`, `AKIA`, PEM private key blocks)
- Dangerous shell execution calls (`exec.Command("sh", "-c", ...)`, `os.system`, `subprocess(..., shell=True)`)
- Optional HTML prototype inline JS syntax (`node --check`), scoped CSS (`:root {` warning), and external CDN URLs (`--strict-offline`)

---

## Credits & Open-Source Inspiration

Synthesized with gratitude from open agent-skill specifications and engineering practices:

- [agentskills.io](https://agentskills.io/specification) — Open `SKILL.md` specification & progressive disclosure best practices
- [anthropics/skills](https://github.com/anthropics/skills) — `frontend-design` / `skill-creator` / `webapp-testing` ideas
- [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) — Production-grade engineering skills & anti-rationalization tables
- [obra/superpowers](https://github.com/obra/superpowers) — Composable software development workflow methodology
- [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) & [vercel-labs/skills](https://github.com/vercel-labs/skills) — Open agent skills ecosystem
- [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) & [trailofbits/skills](https://github.com/trailofbits/skills) — Threat modeling & security audit practices
- [mattpocock/skills](https://github.com/mattpocock/skills) & [mgechev/skills-best-practices](https://github.com/mgechev/skills-best-practices) — Practical engineering discipline & skill structure

## License

Licensed under the [Apache License 2.0](./LICENSE).

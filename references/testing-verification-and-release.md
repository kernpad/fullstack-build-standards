# Testing, Verification, Simplification & Release Standards

Read this reference during implementation, refactoring, QA, visual auditing,
and pre-release sign-off.

---

## 1. TDD Loop & Test Anti-Patterns

Use **Red → Green → Refactor** for non-trivial logic, parsers, validators,
security guards, and bug fixes (write a failing reproducer test first when
fixing a bug).

| Anti-Pattern | Problem | Fix |
| :--- | :--- | :--- |
| Testing implementation details | Breaks on safe refactors | Assert public inputs, outputs, and observable state |
| Flaky timing/order-dependent tests | Destroys CI trust | Use deterministic clocks, temp dirs, isolated state |
| Testing third-party libraries | Wastes suite runtime | Test only your own behavior and boundary integration |
| Unreviewed snapshot abuse | Hides real regressions | Keep snapshots tiny or assert specific properties |
| Happy-path-only coverage | Misses attacks & edges | Always test invalid input, empty state, auth denial, conflict (`ETag`), and rollback |

## 2. Code Simplification Rubric (Post-Green Refactor)

- **Comprehension speed over line count**: A clear 6-line `if/else` or `switch` beats a clever nested ternary.
- **Kill bloat**: Split 50+ line multi-responsibility functions, replace boolean flag soup (`doThing(true, false, true)`) with options structs/objects, extract repeated conditionals into well-named predicates, and delete unused/speculative abstractions.
- **Stay scoped**: Never refactor unrelated files in the same task/commit.
- **Preserve intent comments**: Keep comments explaining *why* (invariants, workarounds, security rationale); remove comments that merely restate the code.

## 3. Expected-Result Browser & Visual Verification

For **every** web app, landing page, dashboard, or HTML prototype:
1. Run syntax & static checks first (`node --check`, `tsc --noEmit`, linter, `python3 scripts/audit_project.py --root .`).
2. Load the live app/file in Playwright, headless Chrome, or Chrome DevTools MCP.
3. **Assert expected results after every tested action** (do NOT stop at clicking and taking a screenshot):
   - Submit a form → assert the confirmation message / new row appears in DOM.
   - Switch tab/filter/theme → assert active state, content change, and contrast tokens update.
   - Trigger blocked/error case → assert error banner + remediation appear cleanly.
   - Check console errors (`0` uncaught exceptions / hydration errors) and failed network requests (`0` unexpected 4xx/5xx, `0` external CDN requests if offline-first).
4. **Visual inspection checklist** (open and inspect the actual PNG screenshots):
   - **1440×900 desktop** (dark + light themes if dual-theme, plus split pane / collapsed sidebar states if supported).
   - **390×844 mobile**: primary CTA & core status visible on the first screen, zero horizontal overflow, readable touch targets.
   - Check text truncation, clipped inputs, wrapped command lines, misaligned table headers (`th.text-right`), overlapping badges, and inconsistent button spacing.
   - Fix every visual defect immediately, re-capture, and re-inspect.
5. Note on script injection for temporary HTML screenshots: always use `rsplit("</body>", 1)` instead of `replace("</body>", ...)` so literal `</body>` inside JS string mocks is never corrupted.

## 4. Verification Before Completion Gate

Run fresh commands matching the stack and read their full exit status/summary:
- **Docs & Repo**: `audit_project.py` (broken links, Mermaid syntax, secret leaks, shell-exec scan).
- **Go**: `go vet ./...`, `go test -race ./...`, static banned-pattern scan (`sh -c`/`bash -c`), license check, `make build` producing runnable binary.
- **TS/Web**: `tsc --noEmit`, linter, unit tests, production build (`vite build`), Playwright smoke E2E.
- **Live check**: Start server / binary cleanly and verify `/healthz` returns `200`, inspect real RSS memory if budgeted, stop temporary servers cleanly.

## 5. Git Hygiene & Release Definition of Done (DoD)

- **Atomic commits**: Group logically (`docs:`, `ui:`, `feat:`, `fix:`, `sec:`, `test:`). Never stage scratch files, build artifacts, secrets, or `.env`.
- **Ask before pushing**: Commit locally unless the user explicitly instructs `git push` or opens a PR.
- **Pre-release checklist**:
  - [ ] All security red-line tests green (zero `sh -c`, path traversal, SSRF, XSS headers, redactor, auth/CSRF).
  - [ ] License allowlist & SBOM / SHA-256 checksums generated.
  - [ ] Both desktop & mobile + dark/light screenshots verified with zero console errors.
  - [ ] Database migration tested fresh + upgrade; backup/restore dry-run verified.
  - [ ] Rollback path documented (A/B upgrade probe, snapshot revert, or safe uninstall preserving user data).
  - [ ] README, feature matrix, ADRs, and screenshots match the actual committed code.

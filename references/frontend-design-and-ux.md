# Frontend Design, UX & Craft Standards

Read this reference before designing or implementing any UI, web page,
dashboard, design token file, prototype, or component library.

---

## 1. Two-Pass Design Workflow & `DESIGN.md` Contract

1. **Check existing design system first**:
   - If `DESIGN.md` or design tokens already exist, treat them as **fixed material**. Express distinctiveness through information architecture, clarity, and micro-interaction polish — do not randomly invent new colors or fonts.
   - If no `DESIGN.md` exists on a multi-page product or app, draft one before coding components.
2. **Two-pass plan (write briefly before coding)**:
   - **Color**: 4–6 named semantic roles (`bg`, `surface`, `border`, `text`, `muted`, `accent`, plus semantic `ok`/`warn`/`danger`). Provide dark and light values if dual-theme.
   - **Typography**: Max 2–3 font families (UI sans + monospace for IDs/code/IPs/metrics). Enforce `tabular-nums` for changing numbers, ports, sizes, timestamps, and KPIs.
   - **Layout**: Sketch a brief ASCII wireframe, primary navigation pattern, density level (dense console vs spacious editorial), and alignment rules (left-aligned prose, right-aligned numeric/action columns in tables).
   - **Differentiator**: Name the single memorable workflow or visual signature grounded in the product's domain (e.g., docked persistent split terminal, inline diff preview, clean command palette).

## 2. Anti-AI-Slop Rules

- **Do NOT default to**: unprompted purple/indigo gradients on dark backgrounds, glowing neon borders/shadows, glassmorphism everywhere, oversized hero banners on operational dashboards, identical icon+title+paragraph bento grids, or stock marketing buzzwords.
- **Icon restraint**: Use crisp single-stroke SVG icons (`lucide` style, consistent `stroke-width`). Prefer compact icon buttons with `title` + `aria-label` (e.g., moon/sun theme toggle, sidebar collapse toggle) over verbose top-bar text buttons when the control is universal.
- **Navigation discipline**:
  - Group sidebar items cleanly (short 2–4 character labels in Chinese; avoid awkward stacked `X 与 Y` / `视图与编排` wording).
  - Support collapsible `240px ↔ 64px` icon-only sidebar with hover tooltips for power users on constrained screens.
  - Use **progressive disclosure**: keep primary toolbars calm (max 3–4 main actions) and fold rare actions behind `⋯ More` menus or tabs.
- **Table precision**: Explicitly match header alignment with cell alignment (e.g., `.text-right` on `th` as well as `td` for action/numeric columns).

## 3. Accessibility, Contrast & Responsive Baselines

- **WCAG AA contrast**: Minimum `4.5:1` for body text, `3:1` for large text and UI boundaries in **both** dark and light themes.
- **Minimum readable text**: Never ship sub-`12px` body/meta text (use `12px` floor for labels/badges/table headers).
- **Focus & keyboard**: Visible `:focus-visible` outlines, logical tab order, Escape closes modals/drawers, `⌘K`/`Ctrl+K` command palette where appropriate, `?` shortcut cheat sheet on complex consoles.
- **No dead controls**: Every visible button, switch, filter, tab, and link must execute a real handler or route. Never use unimplemented `#` stubs in production; label mock behavior honestly in prototypes.
- **Responsive targets**: Verify both **1440×900 desktop** (including split panes if present) and **390×844 mobile**. Key primary actions must stay visible above the fold on the first screen without clipping.
- **Offline / Zero-CDN option**: For self-hosted, internal, or security-sensitive panels, self-host fonts/icons/JS/CSS (`go:embed` / Vite bundle) with **zero** external CDN dependencies.

## 4. UX Microcopy & State Design

- **User-centric language**: Name controls after what the user achieves ("Notifications", not "Webhook Config").
- **Action-name continuity**: Keep active verbs identical end-to-end (button `Save changes` → toast `Saved changes`; button `Publish` → toast `Published`).
- **Actionable errors**: State *what happened*, *why* (if known), and *what to do next* (ideally a one-click remediation button). Never use vague apologies ("Oops, something went wrong").
- **Honest empty states**: Explain why the list is empty and offer the single primary CTA to populate it.
- **Dangerous actions**: Require typed resource-name confirmation (or step-up Sudo confirmation) for irreversible deletes; never bury destructive red buttons next to safe primary actions without separation.
- **Unsaved changes guard**: Warn before navigating away from dirty forms/editors; preserve in-progress edits on session re-auth where possible.
- **Privacy / Demo awareness**: Mask write-only secrets, support optional Redact Mode for screenshots/support, and tag environments (`PROD` / `STAGING` / `LAB`).

## 5. React / TypeScript / Tailwind Performance Standards

- Enable TypeScript `strict: true` (zero casual `any` in domain boundaries).
- **Real i18n from Day 1**: Use typed message catalogs (`zh-CN` / `en-US`) paired with backend error-code enums rather than scattering hardcoded strings across components.
- **Error Boundaries**: Wrap route panes and embedded editors so one widget crash never white-screens the whole shell.
- **Virtualization & backpressure**: Virtualize large directories/logs (`> 500–5,000` rows), cap live log buffers, and enforce file-size guards (`> 5 MB` stream/read-only fallback) in code editors.
- **Background tab throttling**: Pause/slow polling & WebSocket chart redraws when `document.hidden === true` to save battery and VPS CPU.
- **Motion restraint**: Purposeful micro-transitions (`150–200ms` easing) honoring `prefers-reduced-motion`; avoid distracting perpetual animations.
- **No accidental `:root` leaks in embedded prototypes**: Scope theme tokens cleanly (`[data-theme="dark"]` / `[data-theme="light"]`) so artifacts and webviews render identically across hosts.
- **State/URL sync**: Mirror active views, tabs, and filters into URL hash/query params for deep linking and reload persistence.

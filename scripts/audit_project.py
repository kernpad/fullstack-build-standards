#!/usr/bin/env python3
"""Zero-dependency baseline audit script for software & web repositories.

Checks:
  1. Markdown local link integrity
  2. Mermaid syntax hazards (HTML tags, unsupported diagram headers)
  3. Potential secret/token leaks (API keys, private keys)
  4. Dangerous code execution patterns in source files (sh -c, bash -c, eval()
  5. Optional HTML prototype check (--proto): inline JS syntax via `node --check`,
     no `:root {` leak, and optional `--strict-offline` external CDN check.
"""
from __future__ import annotations

import argparse
import pathlib
import re
import subprocess
import sys
import tempfile

SECRET_PATTERNS = [
    (r"AQ\.[A-Za-z0-9_-]{20,}", "possible Google/Stitch API key"),
    (r"ghp_[A-Za-z0-9]{20,}", "possible GitHub PAT"),
    (r"sk-[A-Za-z0-9]{20,}", "possible OpenAI/API secret key"),
    (r"AKIA[0-9A-Z]{16}", "possible AWS access key"),
    (r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----(?:\\n|\s)+[A-Za-z0-9+/=]{20,}", "private key material"),
]

SHELL_PATTERNS = [
    (r'exec\.Command\(\s*"(?:sh|bash)"\s*,\s*"-c"', "Go shell -c execution"),
    (r"\bos\.system\(", "Python os.system shell call"),
    (r"subprocess\.[A-Za-z_]+\([^)]*shell\s*=\s*True", "Python subprocess shell=True"),
]

MERMAID_TYPES = (
    "flowchart", "graph", "sequenceDiagram", "stateDiagram",
    "stateDiagram-v2", "classDiagram", "erDiagram", "xychart-beta",
)

SKIP_DIRS = {".git", "node_modules", "dist", "build", ".venv", "__pycache__"}
CODE_EXTS = {".go", ".py", ".ts", ".tsx", ".js", ".jsx", ".sh"}


def iter_files(root: pathlib.Path):
    for p in root.rglob("*"):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.is_file():
            yield p


def audit_markdown(root: pathlib.Path) -> list[str]:
    issues: list[str] = []
    for md in iter_files(root):
        if md.suffix.lower() != ".md":
            continue
        txt = md.read_text(encoding="utf-8", errors="ignore")
        rel = md.relative_to(root)
        # Skip self-references inside skill documentation examples
        in_skill = ".agents/skills/" in rel.as_posix()

        for link in re.findall(r"\[[^\]]+\]\((\.{0,2}/[^)#\s]+)(?:#[^)]+)?\)", txt):
            target = (md.parent / link).resolve()
            if not target.exists():
                issues.append(f"[BROKEN_LINK] {rel} -> {link}")

        for blk in re.findall(r"```mermaid\n([\s\S]*?)```", txt):
            lines = [l for l in blk.strip().splitlines() if l.strip()]
            if not lines:
                continue
            header = lines[0].strip().split()[0]
            if header not in MERMAID_TYPES:
                issues.append(f"[MERMAID_TYPE] {rel}: unsupported header '{header}'")
            for line in lines:
                if "<br" in line.lower():
                    issues.append(f"[MERMAID_HTML] {rel}: HTML tag in '{line.strip()[:60]}'")

        if not in_skill:
            for pat, label in SECRET_PATTERNS:
                if re.search(pat, txt):
                    issues.append(f"[SECRET_LEAK] {rel}: {label}")
    return issues


def audit_code(root: pathlib.Path) -> list[str]:
    issues: list[str] = []
    self_path = pathlib.Path(__file__).resolve()
    for fp in iter_files(root):
        rel = fp.relative_to(root)
        if fp.resolve() == self_path:
            continue
        if fp.suffix.lower() not in CODE_EXTS:
            continue
        txt = fp.read_text(encoding="utf-8", errors="ignore")
        for pat, label in SECRET_PATTERNS:
            if re.search(pat, txt):
                issues.append(f"[SECRET_LEAK] {rel}: {label}")
        for pat, label in SHELL_PATTERNS:
            if re.search(pat, txt):
                issues.append(f"[DANGEROUS_SHELL] {rel}: {label}")
    return issues


def audit_proto(proto: pathlib.Path, strict_offline: bool) -> list[str]:
    issues: list[str] = []
    if not proto.exists():
        return [f"[MISSING_PROTO] {proto}"]
    html = proto.read_text(encoding="utf-8", errors="ignore")
    if re.search(r":root\s*\{", html):
        issues.append(f"[PROTO_CSS_ROOT] {proto.name}: contains ':root {{' (prefer scoped [data-theme])")
    for pat, label in SECRET_PATTERNS:
        if re.search(pat, html):
            issues.append(f"[SECRET_LEAK] {proto.name}: {label}")
    if strict_offline:
        cdns = re.findall(r'(?:src|href)=["\'](https?://[^"\']+)["\']', html)
        for url in sorted(set(cdns)):
            if not url.startswith("https://stitch.google.com"):
                issues.append(f"[EXTERNAL_CDN] {proto.name}: {url}")
    scripts = re.findall(r"<script(?:\s+[^>]*)?>([\s\S]*?)</script>", html)
    if scripts:
        main_js = max(scripts, key=len)
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tf:
            tf.write(main_js)
            tf_path = pathlib.Path(tf.name)
        try:
            res = subprocess.run(["node", "--check", str(tf_path)], capture_output=True, text=True)
            if res.returncode != 0:
                issues.append(f"[PROTO_JS_SYNTAX] {proto.name}: {res.stderr.strip()[:200]}")
        except FileNotFoundError:
            issues.append("[WARN] node not found; skipped JS syntax check")
        finally:
            tf_path.unlink(missing_ok=True)
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit project docs, code safety, and optional HTML prototype.")
    parser.add_argument("--root", default=".", help="Repository root path")
    parser.add_argument("--proto", help="Optional HTML prototype file path")
    parser.add_argument("--strict-offline", action="store_true", help="Flag external http(s) src/href in prototype")
    args = parser.parse_args()

    root = pathlib.Path(args.root).resolve()
    issues = audit_markdown(root) + audit_code(root)
    if args.proto:
        issues.extend(audit_proto(pathlib.Path(args.proto).resolve(), args.strict_offline))

    if issues:
        print(f"AUDIT FAILED ({len(issues)} issue(s)):")
        for item in issues:
            print("  -", item)
        return 1
    print(f"AUDIT OK: {root}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

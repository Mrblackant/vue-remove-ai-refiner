#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path

IGNORE_DIRS = {"node_modules", "dist", "coverage", ".git", ".idea", ".vscode", "build", "scripts"}
TARGET_SUFFIXES = {".vue", ".js", ".ts", ".jsx", ".tsx"}
GENERIC_NAMES = {"data", "list", "item", "info", "obj", "res", "result", "temp", "flag"}


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""


def file_role(path: Path) -> tuple[str, int]:
    as_posix = path.as_posix()
    if "/src/views/" in as_posix or "/src/pages/" in as_posix:
        return "business-core", 0
    if "/src/components/" in as_posix:
        return "business-ui", 1
    if "/src/store/" in as_posix or "/src/stores/" in as_posix:
        return "business-state", 1
    if "/src/api/" in as_posix:
        return "business-api", 2
    if "/src/composables/" in as_posix or "/src/utils/" in as_posix:
        return "generic-shared", 2
    return "infra-ignore", 3


def iter_target_files(root: Path):
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in IGNORE_DIRS for part in path.parts):
            continue
        if path.suffix not in TARGET_SUFFIXES:
            continue
        role, priority = file_role(path)
        if role == "infra-ignore":
            continue
        yield path, role, priority


def analyze_text(text: str) -> dict:
    issues = []
    generic_hits = sorted(set(re.findall(r"\b(?:data|list|item|info|obj|res|result|temp|flag)\b", text)))
    if generic_hits:
        issues.append(f"generic naming candidates: {', '.join(generic_hits[:8])}")
    if len(re.findall(r"\bif\b", text)) >= 6 and text.count("else") >= 2:
        issues.append("control flow may be too nested or branch-heavy")
    if len(re.findall(r"\bwatch\b", text)) >= 2:
        issues.append("multiple watch blocks; check side-effect clarity")
    if any(len(line) > 140 for line in text.splitlines()):
        issues.append("contains long lines or dense inline expressions")
    comment_lines = [line for line in text.splitlines() if line.strip().startswith("//") or line.strip().startswith("/*")]
    if len(comment_lines) >= 8:
        issues.append("comment density is high; review for low-value comments")
    if re.search(r'v-if=\"[^\"]{40,}\"', text):
        issues.append("template has long inline v-if expression")
    if re.search(r'@[a-zA-Z]+\s*=\"[^\"]{40,}\"', text):
        issues.append("template has long inline event expression")
    if re.search(r"\btry\s*\{", text) and len(re.findall(r"\btry\s*\{", text)) >= 3:
        issues.append("repeated try/catch blocks may be overly template-like")
    return {"issues": issues}


def risk_level(role: str, text: str) -> str:
    if role == "business-core" and ("watch" in text or "<template" in text):
        return "high"
    if role in {"business-state", "business-ui"}:
        return "medium"
    return "low"


def suggested_actions(role: str, text: str) -> list[str]:
    actions = []
    if re.search(r"\b(?:data|list|item|info|obj|res|result|temp|flag)\b", text):
        actions.append("rename generic local identifiers to business-specific names where scope is clear")
    if re.search(r'v-if=\"[^\"]{40,}\"', text):
        actions.append("move long template conditions into named computed values or local booleans")
    if len(re.findall(r"\bif\b", text)) >= 6:
        actions.append("introduce guard clauses or named conditions to reduce visual nesting")
    if len(re.findall(r"\bwatch\b", text)) >= 2:
        actions.append("separate watch side effects from data derivation and check whether some logic belongs in computed values")
    if len([line for line in text.splitlines() if line.strip().startswith("//")]) >= 8:
        actions.append("remove comments that restate code and keep only business-context comments")
    if role == "business-core":
        actions.append("keep page flow intact while grouping code by stage: prepare, validate, request, update, notify")
    if role == "business-ui":
        actions.append("keep rendering structure intact while simplifying inline handlers and status-display expressions")
    if not actions:
        actions.append("apply a light readability pass only; keep this file low priority")
    return actions[:6]


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    plans = []
    for path, role, priority in iter_target_files(root):
        text = read_text(path)
        analysis = analyze_text(text)
        plans.append({
            "path": str(path.relative_to(root)),
            "role": role,
            "priority": priority,
            "risk": risk_level(role, text),
            "issues": analysis["issues"],
            "actions": suggested_actions(role, text),
            "validation": [
                "render the page or component",
                "exercise main interactions without changing behavior",
                "verify request parameters and state updates still match expectations",
            ],
        })
    plans.sort(key=lambda item: (item["priority"], item["path"]))
    print(json.dumps(plans, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

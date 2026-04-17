#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path

IGNORE_DIRS = {"node_modules", "dist", "coverage", ".git", ".idea", ".vscode", "build", "scripts"}
TARGET_SUFFIXES = {".vue", ".js", ".ts", ".jsx", ".tsx"}


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    totals = {
        "files": 0,
        "long_v_if_expressions": 0,
        "generic_name_hits": 0,
        "watch_mentions": 0,
        "dense_comment_files": 0,
    }
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in IGNORE_DIRS for part in path.parts):
            continue
        if path.suffix not in TARGET_SUFFIXES:
            continue
        text = read_text(path)
        totals["files"] += 1
        totals["long_v_if_expressions"] += len(re.findall(r'v-if=\"[^\"]{40,}\"', text))
        totals["generic_name_hits"] += len(re.findall(r"\b(?:data|list|item|info|obj|res|result|temp|flag)\b", text))
        totals["watch_mentions"] += len(re.findall(r"\bwatch\b", text))
        comment_lines = [line for line in text.splitlines() if line.strip().startswith("//") or line.strip().startswith("/*")]
        if len(comment_lines) >= 8:
            totals["dense_comment_files"] += 1
    print(json.dumps(totals, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

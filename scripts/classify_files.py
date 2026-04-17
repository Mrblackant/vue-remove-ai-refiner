#!/usr/bin/env python3
import json
import sys
from pathlib import Path

IGNORE_DIRS = {"node_modules", "dist", "coverage", ".git", ".idea", ".vscode", "build", "scripts"}
TARGET_SUFFIXES = {".vue", ".js", ".ts", ".jsx", ".tsx"}


def classify_path(path: Path) -> tuple[str, int]:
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


def iter_files(root: Path):
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in IGNORE_DIRS for part in path.parts):
            continue
        if path.suffix not in TARGET_SUFFIXES:
            continue
        yield path


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    items = []
    for path in iter_files(root):
        role, priority = classify_path(path)
        if role == "infra-ignore":
            continue
        items.append({
            "path": str(path.relative_to(root)),
            "role": role,
            "priority": priority,
            "size": path.stat().st_size,
        })
    items.sort(key=lambda item: (item["priority"], item["path"]))
    print(json.dumps(items, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

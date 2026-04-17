#!/usr/bin/env python3
import argparse
import difflib
import json
import re
from pathlib import Path

IGNORE_DIRS = {"node_modules", "dist", "coverage", ".git", ".idea", ".vscode", "build", "scripts"}
TARGET_SUFFIXES = {".vue", ".js", ".ts", ".jsx", ".tsx"}

REPLACEMENTS = {
    " res ": " response ",
    " item ": " entry ",
}


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def iter_targets(root: Path):
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in IGNORE_DIRS for part in path.parts):
            continue
        if path.suffix not in TARGET_SUFFIXES:
            continue
        yield path


def transform_text(text: str) -> tuple[str, list[str]]:
    original = text
    changes = []

    new_text = re.sub(r"//\s*(get|fetch|load|submit|handle)\b.*", "", text)
    if new_text != text:
        changes.append("removed likely low-value line comments that only describe obvious actions")
        text = new_text

    new_text = re.sub(r"\n{3,}", "\n\n", text)
    if new_text != text:
        changes.append("collapsed excessive blank lines")
        text = new_text

    lines = []
    long_condition_re = re.compile(r"(?P<indent>\s*)(const\s+)(?P<name>[a-zA-Z_$][\w$]*)(\s*=\s*)(?P<expr>[^;]{90,});")
    for line in text.splitlines():
        m = long_condition_re.match(line)
        if m and ("&&" in m.group("expr") or "||" in m.group("expr")):
            expr = m.group("expr").strip()
            wrapped = f"{m.group('indent')}const {m.group('name')} = (\n{m.group('indent')}  {expr}\n{m.group('indent')});"
            lines.append(wrapped)
            changes.append(f"wrapped dense condition for `{m.group('name')}` onto multiple lines")
        else:
            lines.append(line)
    text = "\n".join(lines)

    return text, changes


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--mode", choices=["write", "patch"], default="patch")
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()

    root = Path(args.root).resolve()
    changes = []
    patch_chunks = []

    for idx, path in enumerate(iter_targets(root)):
        if idx >= args.limit:
            break
        before = read_text(path)
        after, file_changes = transform_text(before)
        if after == before:
            continue
        rel = str(path.relative_to(root))
        if args.mode == "write":
            path.write_text(after, encoding="utf-8")
        else:
            diff = difflib.unified_diff(
                before.splitlines(keepends=True),
                after.splitlines(keepends=True),
                fromfile=rel,
                tofile=rel,
            )
            patch_chunks.append("".join(diff))
        changes.append({"path": rel, "changes": file_changes})

    output = {"mode": args.mode, "changed_files": changes}
    if args.mode == "patch":
        output["patch"] = "\n".join(patch_chunks)
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

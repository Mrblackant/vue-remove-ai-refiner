#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""


def detect(root: Path) -> dict:
    package_json = root / "package.json"
    pkg = {}
    if package_json.exists():
        try:
            pkg = json.loads(read_text(package_json))
        except Exception:
            pkg = {}

    deps = {}
    deps.update(pkg.get("dependencies", {}))
    deps.update(pkg.get("devDependencies", {}))

    vue_version = "unknown"
    if "vue" in deps:
        value = str(deps["vue"])
        if value.startswith("^2") or value.startswith("~2") or value.startswith("2"):
            vue_version = "vue2"
        elif value.startswith("^3") or value.startswith("~3") or value.startswith("3"):
            vue_version = "vue3"
        else:
            vue_version = value

    stack = {
        "vue": vue_version,
        "typescript": (root / "tsconfig.json").exists() or any(root.rglob("*.ts")),
        "build": "vite" if (root / "vite.config.ts").exists() or (root / "vite.config.js").exists() else "webpack/vue-cli" if (root / "vue.config.js").exists() else "unknown",
        "state": "pinia" if "pinia" in deps else "vuex" if "vuex" in deps else "unknown",
        "ui_libs": sorted([name for name in deps if re.search(r"element|vant|ant-design-vue|naive-ui|view-design|vuetify", name)]),
        "api_style": "unknown",
    }

    sample_vue_files = list(root.rglob("*.vue"))[:30]
    composition_hits = 0
    options_hits = 0
    script_setup_hits = 0
    for file_path in sample_vue_files:
        text = read_text(file_path)
        if "<script setup" in text:
            script_setup_hits += 1
            composition_hits += 1
        if re.search(r"\bsetup\s*\(", text):
            composition_hits += 1
        if re.search(r"\bdata\s*\(|\bcomputed\s*:\s*\{|\bmethods\s*:\s*\{", text):
            options_hits += 1

    if script_setup_hits:
        stack["api_style"] = "script-setup"
    elif composition_hits and not options_hits:
        stack["api_style"] = "composition-api"
    elif options_hits and not composition_hits:
        stack["api_style"] = "options-api"
    elif composition_hits and options_hits:
        stack["api_style"] = "mixed"

    return stack


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    print(json.dumps(detect(root), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

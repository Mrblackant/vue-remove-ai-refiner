#!/usr/bin/env python3
import json, os, re, sys
from pathlib import Path

def read_text(path):
    try:
        return Path(path).read_text(encoding='utf-8', errors='ignore')
    except Exception:
        return ''

def detect(root):
    root = Path(root)
    package = read_text(root / 'package.json')
    deps_text = package.lower()
    vue_version = 'unknown'
    if '"vue":' in deps_text:
        m = re.search(r'"vue"\s*:\s*"([^"]+)"', package)
        if m:
            vue_version = m.group(1)
    language = 'ts' if list(root.rglob('*.ts')) else 'js'
    api_style = 'mixed'
    vue_files = list(root.rglob('*.vue'))[:80]
    sample = '\n'.join(read_text(p) for p in vue_files[:20])
    has_setup = '<script setup' in sample or 'setup()' in sample
    has_data = re.search(r'\bdata\s*\(', sample) is not None or 'computed:' in sample or 'methods:' in sample
    if has_setup and not has_data:
        api_style = 'composition'
    elif has_data and not has_setup:
        api_style = 'options'
    elif has_setup or has_data:
        api_style = 'mixed'
    state = 'pinia' if 'pinia' in deps_text else ('vuex' if 'vuex' in deps_text else 'unknown')
    build = 'vite' if 'vite' in deps_text or (root / 'vite.config.ts').exists() or (root / 'vite.config.js').exists() else ('webpack/vue-cli' if 'webpack' in deps_text or (root / 'vue.config.js').exists() else 'unknown')
    ui = []
    for lib in ['element-plus','element-ui','ant-design-vue','vant','naive-ui']:
        if lib in deps_text:
            ui.append(lib)
    return {
        'root': str(root),
        'vue_version': vue_version,
        'language': language,
        'api_style': api_style,
        'state_management': state,
        'build_tool': build,
        'ui_libraries': ui,
    }

if __name__ == '__main__':
    roots = sys.argv[1:] or ['.']
    print(json.dumps([detect(r) for r in roots], ensure_ascii=False, indent=2))

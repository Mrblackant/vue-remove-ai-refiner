#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable

EXTS = {'.vue', '.js', '.ts', '.css', '.scss'}
IGNORE = {'node_modules', 'dist', 'coverage', 'build', 'scripts', '.git', '.style-profile'}
PRIORITY_DIRS = [
    'src/views', 'src/pages', 'src/components', 'src/composables',
    'src/store', 'src/stores', 'src/api', 'src/utils', 'src/styles'
]
GENERIC_NAMES = {'data', 'list', 'info', 'item', 'obj', 'res', 'temp', 'result'}


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding='utf-8', errors='ignore')
    except Exception:
        return ''


def normalize(path: Path) -> str:
    return str(path).replace('\\', '/')


def is_candidate(path: Path) -> bool:
    return path.is_file() and path.suffix in EXTS and not any(part in IGNORE for part in path.parts)


def iter_files(root: Path) -> Iterable[Path]:
    for path in root.rglob('*'):
        if is_candidate(path):
            yield path


def block_order(vue_text: str) -> str:
    tags = []
    for tag in ('template', 'script', 'style'):
        idx = vue_text.find(f'<{tag}')
        if idx >= 0:
            tags.append((tag, idx))
    return '>'.join(name for name, _ in sorted(tags, key=lambda x: x[1])) or 'unknown'


def count_scss_nesting(src: str) -> str:
    depth = 0
    max_depth = 0
    for ch in src:
        if ch == '{':
            depth += 1
            max_depth = max(max_depth, depth)
        elif ch == '}':
            depth = max(0, depth - 1)
    if max_depth >= 4:
        return 'deep'
    if max_depth >= 2:
        return 'medium'
    return 'shallow'


def sample_weight(rel: str) -> int:
    return 2 if any(rel.startswith(prefix) for prefix in PRIORITY_DIRS) else 1


def analyze_file(path: Path, root: Path, counts: dict[str, Counter], examples: dict[str, list[str]]) -> None:
    rel = normalize(path.relative_to(root))
    src = read_text(path)
    weight = sample_weight(rel)
    suffix = path.suffix

    counts['extensions'][suffix] += weight
    counts['weighted_roots'][normalize(root)] += 1

    if len(examples['sample_files']) < 20:
        examples['sample_files'].append(f'{normalize(root)}::{rel}')

    if suffix == '.vue':
        counts['vue_block_order'][block_order(src)] += weight
        counts['vue_scoped_style']['scoped' if '<style scoped' in src else 'not_scoped'] += weight
        counts['template_inline_event']['long_inline' if re.search(r'@\w+="[^"]{35,}"', src) else 'short_or_named'] += weight
        counts['template_complex_condition']['complex' if re.search(r'v-(?:if|show)="[^"]*(?:&&|\|\|)[^"]*(?:&&|\|\|)', src) else 'simple'] += weight
        counts['script_api']['composition' if ('<script setup' in src or 'setup()' in src) else ('options' if ('methods:' in src or 'computed:' in src or 'data()' in src) else 'unknown')] += weight

    if suffix in {'.js', '.ts', '.vue'}:
        single_quotes = src.count("'")
        double_quotes = src.count('"')
        counts['quotes']['single' if single_quotes >= double_quotes else 'double'] += weight
        counts['guard_clause']['uses_guard' if re.search(r'if\s*\([^\)]*\)\s*return\b', src) else 'no_guard'] += weight
        counts['comments']['sparse' if src.count('//') + src.count('/*') < 3 else 'commented'] += weight
        bool_vars = re.findall(r'\b(?:const|let|var)\s+((?:is|has|can|should)[A-Z_]\w*)', src)
        counts['boolean_prefixes']['semantic' if bool_vars else 'unclear_or_none'] += weight
        generic_hits = re.findall(r'\b(?:const|let|var|function)\s+([A-Za-z_$][\w$]*)', src)
        generic_count = sum(1 for name in generic_hits if name in GENERIC_NAMES)
        counts['generic_names']['generic' if generic_count >= 2 else 'specific'] += weight
        counts['function_density']['many_small_functions' if len(re.findall(r'\bfunction\b|=>', src)) >= 8 else 'balanced_or_linear'] += weight

    if suffix in {'.css', '.scss', '.vue'}:
        counts['style_nesting'][count_scss_nesting(src)] += weight
        counts['style_state_class']['has_state' if re.search(r'\.(?:is|has)-[\w-]+', src) else 'no_state'] += weight
        counts['style_bem']['bem_like' if re.search(r'__[\w-]+|--[\w-]+', src) else 'non_bem_or_mixed'] += weight


def top_items(counter: Counter, n: int = 3) -> list[tuple[str, int]]:
    return counter.most_common(n)


def summarize(profile: dict) -> str:
    lines = [
        '# Style Profile',
        '',
        '## 样本概览',
        f"- 样本项目数：{len(profile['sample_roots'])}",
        f"- 分析文件数：{profile['file_count']}",
        '',
        '## 风格摘要',
    ]
    for key in [
        'vue_block_order', 'script_api', 'template_complex_condition', 'template_inline_event',
        'generic_names', 'guard_clause', 'comments', 'style_nesting', 'style_state_class', 'style_bem'
    ]:
        values = profile['dimensions'].get(key, {})
        if not values:
            continue
        top = ', '.join(f'{name}({count})' for name, count in top_items(Counter(values), 3))
        lines.append(f'- {key}: {top}')
    lines.extend([
        '',
        '## 代表性样本文件',
        *[f'- {item}' for item in profile.get('examples', {}).get('sample_files', [])],
        '',
        '## 使用建议',
        '- 优先把该 profile 作为“表达风格与组织偏好”的来源，而不是代码模板。',
        '- 当目标项目技术栈不同，优先迁移命名、模板薄化、注释密度和样式组织习惯。',
    ])
    return '\n'.join(lines)


def build_profile(roots: list[Path]) -> dict:
    counts: dict[str, Counter] = defaultdict(Counter)
    examples: dict[str, list[str]] = defaultdict(list)
    file_count = 0
    for root in roots:
        for path in iter_files(root):
            file_count += 1
            analyze_file(path, root, counts, examples)
    return {
        'sample_roots': [normalize(root) for root in roots],
        'file_count': file_count,
        'dimensions': {k: dict(v) for k, v in counts.items()},
        'examples': dict(examples),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description='Learn a reusable handwritten style profile from one or more Vue projects.')
    parser.add_argument('roots', nargs='+')
    parser.add_argument('--output-dir', default='.style-profile')
    args = parser.parse_args()

    roots = [Path(item).resolve() for item in args.roots]
    profile = build_profile(roots)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / 'style-profile.json').write_text(json.dumps(profile, ensure_ascii=False, indent=2), encoding='utf-8')
    (out_dir / 'style-profile.md').write_text(summarize(profile), encoding='utf-8')
    print(json.dumps({
        'json': str(out_dir / 'style-profile.json'),
        'md': str(out_dir / 'style-profile.md'),
        'file_count': profile['file_count'],
    }, ensure_ascii=False))


if __name__ == '__main__':
    main()

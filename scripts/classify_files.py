#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable

EXTS = {'.vue', '.js', '.ts', '.css', '.scss'}
IGNORE_PARTS = {
    'node_modules', 'dist', 'coverage', 'build', 'scripts', '.git', '.idea', '.vscode', '.style-profile'
}
HIGH_SIGNAL_DIRS = [
    'src/views', 'src/pages', 'src/components', 'src/composables',
    'src/store', 'src/stores', 'src/api', 'src/utils', 'src/styles'
]


def normalize(path: Path) -> str:
    return str(path).replace('\\', '/')


def should_ignore(path: Path) -> bool:
    return any(part in IGNORE_PARTS for part in path.parts)


def infer_role(rel: str, suffix: str) -> tuple[str, list[str], int]:
    reasons: list[str] = []
    score = 0
    role = 'generic-shared'

    if any(token in rel for token in ('/views/', '/pages/')) and suffix == '.vue':
        role = 'business-ui'
        reasons.append('page-level vue file')
        score += 5
    elif '/components/' in rel and suffix == '.vue':
        role = 'business-ui'
        reasons.append('component vue file')
        score += 4
    elif any(token in rel for token in ('/store/', '/stores/')):
        role = 'business-state'
        reasons.append('state management file')
        score += 4
    elif '/api/' in rel:
        role = 'business-api'
        reasons.append('api-layer file')
        score += 3
    elif any(token in rel for token in ('/utils/', '/composables/')):
        role = 'business-core'
        reasons.append('business helper/composable')
        score += 3
    elif suffix in {'.css', '.scss'} or '/styles/' in rel:
        role = 'business-style'
        reasons.append('style file')
        score += 2

    if any(rel.startswith(prefix) or f'/{prefix}/' in rel for prefix in HIGH_SIGNAL_DIRS):
        reasons.append('inside high-signal business directory')
        score += 2

    if suffix == '.vue':
        score += 2
    elif suffix in {'.js', '.ts'}:
        score += 1

    return role, reasons, score


def priority_for(role: str, score: int) -> str:
    if role == 'business-ui' and score >= 7:
        return 'P0'
    if role in {'business-ui', 'business-state'} and score >= 5:
        return 'P1'
    if role in {'business-api', 'business-core', 'business-style'}:
        return 'P2'
    return 'P3'


def classify_paths(root: Path) -> list[dict]:
    items: list[dict] = []
    for path in root.rglob('*'):
        if not path.is_file() or path.suffix not in EXTS or should_ignore(path):
            continue
        rel = normalize(path.relative_to(root))
        role, reasons, score = infer_role('/' + rel + '/', path.suffix)
        items.append({
            'path': rel,
            'suffix': path.suffix,
            'role': role,
            'priority': priority_for(role, score),
            'score': score,
            'reasons': reasons,
        })
    items.sort(key=lambda x: (x['priority'], -x['score'], x['path']))
    return items


def main() -> None:
    parser = argparse.ArgumentParser(description='Classify likely business-code files in a Vue project.')
    parser.add_argument('root', nargs='?', default='.')
    parser.add_argument('--output', default='classified.json')
    args = parser.parse_args()

    root = Path(args.root).resolve()
    items = classify_paths(root)
    out = Path(args.output)
    out.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'output': str(out), 'count': len(items)}, ensure_ascii=False))


if __name__ == '__main__':
    main()

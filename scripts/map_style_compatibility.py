#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


def top_key(d: dict[str, int], default: str = 'unknown') -> str:
    if not d:
        return default
    return Counter(d).most_common(1)[0][0]


def report_markdown(report: dict) -> str:
    lines = ['# Compatibility Report', '']
    lines.append(f"- compatibility level: {report['compatibility_level']}")
    lines.append(f"- learned api style: {report['learned_api_style']}")
    lines.append(f"- target api style: {report['target_api_style']}")
    lines.append(f"- target language: {report['target_language']}")
    lines.append('')
    lines.append('## Transfer guidance')
    for item in report['notes']:
        lines.append(f'- {item}')
    lines.append('')
    lines.append('## Safe-to-transfer focus')
    for item in report['safe_to_transfer']:
        lines.append(f'- {item}')
    lines.append('')
    lines.append('## Transfer with care')
    for item in report['transfer_with_care']:
        lines.append(f'- {item}')
    return '\n'.join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description='Map compatibility between learned style profile and target project stack.')
    parser.add_argument('profile_json')
    parser.add_argument('target_stack_json')
    parser.add_argument('--output-dir', default='.style-profile')
    args = parser.parse_args()

    profile = json.loads(Path(args.profile_json).read_text(encoding='utf-8'))
    target = json.loads(Path(args.target_stack_json).read_text(encoding='utf-8'))
    if isinstance(target, list):
        target = target[0]

    learned_api = top_key(profile.get('dimensions', {}).get('script_api', {}))
    target_api = target.get('api_style', 'unknown')
    target_language = target.get('language', 'unknown')

    level = 'high'
    notes: list[str] = []
    safe = [
        '命名风格', '模板薄化策略', '注释密度', '样式分组方式', '局部条件组织方式'
    ]
    care = [
        'watch / computed / lifecycle 的具体落点',
        'setup 或 methods 的组织顺序',
        '状态管理层的具体调用方式',
    ]

    if learned_api != 'unknown' and target_api not in {'mixed', learned_api}:
        level = 'medium'
        notes.append('样本项目与目标项目的 API 风格不同。优先迁移表达层与组织偏好，不做字面结构照搬。')
    else:
        notes.append('样本项目与目标项目的 API 风格接近，可较高强度迁移组织与表达风格。')

    if target_language == 'ts':
        notes.append('目标项目为 TypeScript，必须保留或补齐必要类型，不可为了贴近 JS 样本而去掉类型。')
        level = 'medium' if level == 'high' else level

    report = {
        'compatibility_level': level,
        'learned_api_style': learned_api,
        'target_api_style': target_api,
        'target_language': target_language,
        'notes': notes,
        'safe_to_transfer': safe,
        'transfer_with_care': care,
    }
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / 'compatibility.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    (out_dir / 'compatibility-report.md').write_text(report_markdown(report), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

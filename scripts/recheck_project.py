#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


def score_text(src: str) -> dict:
    return {
        'long_inline_events': len(re.findall(r'@\w+="[^"]{35,}"', src)),
        'complex_conditions': len(re.findall(r'v-(?:if|show)="[^"]*(?:&&|\|\|)[^"]*(?:&&|\|\|)', src)),
        'generic_names': len(re.findall(r'\b(?:const|let|var)\s+(?:data|list|info|res|temp)\b', src)),
        'tutorial_comments': len(re.findall(r'//.*(?:TODO: add actual|placeholder)', src, flags=re.IGNORECASE)),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description='Recheck project style fit and manual validation points.')
    parser.add_argument('root', nargs='?', default='.')
    parser.add_argument('--output', default='style-driven-recheck.md')
    args = parser.parse_args()

    root = Path(args.root)
    summary = {'files_checked': 0, 'signals': {'long_inline_events': 0, 'complex_conditions': 0, 'generic_names': 0, 'tutorial_comments': 0}}
    suspect_files: list[str] = []

    for path in root.rglob('*'):
        if not path.is_file() or path.suffix not in {'.vue', '.js', '.ts', '.css', '.scss'}:
            continue
        if any(part in {'node_modules', 'dist', '.git', 'build'} for part in path.parts):
            continue
        src = path.read_text(encoding='utf-8', errors='ignore')
        metrics = score_text(src)
        summary['files_checked'] += 1
        for key, value in metrics.items():
            summary['signals'][key] += value
        if any(value > 0 for value in metrics.values()):
            suspect_files.append(str(path))

    lines = [
        '# Style-Driven Recheck',
        '',
        '## 总体情况',
        f"- 检查文件数：{summary['files_checked']}",
        f"- 长内联事件数量：{summary['signals']['long_inline_events']}",
        f"- 复杂模板条件数量：{summary['signals']['complex_conditions']}",
        f"- 泛化命名声明数量：{summary['signals']['generic_names']}",
        f"- 教程式注释信号数量：{summary['signals']['tutorial_comments']}",
        '',
        '## 建议人工验证点',
        '- 页面打开、查询、重置、提交主流程',
        '- props / emits 是否保持一致',
        '- watch / computed / lifecycle 是否按预期触发',
        '- 请求参数与错误提示是否保持不变',
        '',
        '## 需要优先人工复审的文件',
    ]
    for item in suspect_files[:30]:
        lines.append(f'- {item}')

    Path(args.output).write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

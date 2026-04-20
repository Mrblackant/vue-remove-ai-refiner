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


def build_rules(profile: dict) -> dict:
    dims = profile.get('dimensions', {})
    strong: list[str] = []
    medium: list[str] = []
    weak: list[str] = []
    anti: list[str] = []

    if top_key(dims.get('template_complex_condition', {})) == 'simple':
        strong.append('模板尽量保持薄，复杂显示条件优先下沉到 script 中的具名表达式。')
    if top_key(dims.get('template_inline_event', {})) == 'short_or_named':
        strong.append('模板中的事件处理优先使用具名函数或较短表达式，避免过长内联事件。')
    if top_key(dims.get('generic_names', {})) == 'specific':
        strong.append('变量、函数和局部状态优先使用业务语义命名，避免 data、list、info、res、temp 这类占位式命名。')
        anti.append('不要在改造后引入成组的空泛命名。')
    if top_key(dims.get('guard_clause', {})) == 'uses_guard':
        medium.append('适度使用 guard clause，把异常分支和提前返回放在主流程前面。')
    if top_key(dims.get('comments', {})) == 'sparse':
        medium.append('保持较低注释密度，仅在业务约束、兼容原因和非直观行为处保留注释。')
        anti.append('避免教程式或复述代码的注释。')
    if top_key(dims.get('boolean_prefixes', {})) == 'semantic':
        medium.append('布尔值命名优先使用 is / has / can / should 等语义前缀。')
    block_order = top_key(dims.get('vue_block_order', {}))
    if block_order != 'unknown':
        weak.append(f'.vue 文件块顺序优先贴近样本主流顺序：{block_order}。')
    api_style = top_key(dims.get('script_api', {}))
    if api_style != 'unknown':
        weak.append(f'组件内部组织尽量贴近样本的主流 API 风格：{api_style}。')
    style_nesting = top_key(dims.get('style_nesting', {}))
    if style_nesting == 'shallow':
        strong.append('CSS/SCSS 优先保持浅层嵌套，按容器 -> 区块 -> 元素 -> 状态组织。')
    elif style_nesting == 'medium':
        medium.append('CSS/SCSS 保持适度嵌套，不为了整齐过度打平或过度嵌套。')
    if top_key(dims.get('style_state_class', {})) == 'has_state':
        weak.append('在已有文件本身使用状态类时，可优先延续 is-xxx / has-xxx 这类状态类命名。')
    if top_key(dims.get('style_bem', {})) == 'bem_like':
        weak.append('若当前文件已偏 BEM 风格，则沿用该风格；不要强制转换整个项目。')

    anti.extend([
        '不要为了模仿样本风格而重写业务逻辑、交互流程或接口协议。',
        '不要因为追求统一而做框架级重构或目录迁移。',
        '不要把样本中的偶发性脏代码、兼容 hack 或低质量历史包袱当成风格继承。',
    ])

    return {
        'strong_rules': strong,
        'medium_rules': medium,
        'weak_preferences': weak,
        'anti_patterns': anti,
        'derived_from': {
            'sample_roots': profile.get('sample_roots', []),
            'file_count': profile.get('file_count', 0),
        }
    }


def to_markdown(rules: dict) -> str:
    lines = ['# Rewrite Rules', '']
    sections = [
        ('strong_rules', '强规则'),
        ('medium_rules', '中规则'),
        ('weak_preferences', '弱偏好'),
        ('anti_patterns', '禁忌模式'),
    ]
    for key, title in sections:
        lines.append(f'## {title}')
        for item in rules.get(key, []):
            lines.append(f'- {item}')
        lines.append('')
    return '\n'.join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description='Build rewrite rules from a learned style profile.')
    parser.add_argument('profile_json', nargs='?', default='.style-profile/style-profile.json')
    args = parser.parse_args()

    profile_path = Path(args.profile_json)
    profile = json.loads(profile_path.read_text(encoding='utf-8'))
    rules = build_rules(profile)
    out_dir = profile_path.parent
    (out_dir / 'rewrite-rules.json').write_text(json.dumps(rules, ensure_ascii=False, indent=2), encoding='utf-8')
    (out_dir / 'rewrite-rules.md').write_text(to_markdown(rules), encoding='utf-8')
    print(json.dumps({'json': str(out_dir / 'rewrite-rules.json'), 'md': str(out_dir / 'rewrite-rules.md')}, ensure_ascii=False))


if __name__ == '__main__':
    main()

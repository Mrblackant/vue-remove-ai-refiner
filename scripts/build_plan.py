#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


def load_json(path: str) -> object:
    return json.loads(Path(path).read_text(encoding='utf-8'))


def infer_issues(item: dict) -> list[str]:
    issues = ['命名清晰度', '局部结构可读性']
    if item['suffix'] == '.vue':
        issues.extend(['模板表达复杂度', '响应式逻辑组织'])
    if item['suffix'] in {'.css', '.scss'}:
        issues.extend(['样式分组顺序', '嵌套层级控制'])
    if item['role'] == 'business-state':
        issues.append('状态流与副作用边界')
    if item['role'] == 'business-api':
        issues.append('请求参数组装与错误处理表达')
    return issues


def applicable_rules(rules: dict, suffix: str) -> list[str]:
    result = list(rules.get('strong_rules', [])[:3])
    result.extend(rules.get('medium_rules', [])[:2])
    if suffix in {'.css', '.scss'}:
        result.extend([x for x in rules.get('weak_preferences', []) if '样式' in x or '状态类' in x][:2])
    elif suffix == '.vue':
        result.extend(rules.get('weak_preferences', [])[:2])
    return result[:5]


def rewrite_actions(item: dict, compatibility: dict) -> list[str]:
    actions = [
        '仅在不改变行为的前提下，整理命名、局部组织和表达顺序。',
        '将过长或重复出现的条件判断改造成更易读的具名表达式。',
    ]
    if item['suffix'] == '.vue':
        actions.extend([
            '把模板中的长条件和长内联事件优先下沉到 script 中。',
            '保持当前 API 风格不变，仅调整同一风格内部的组织与命名。',
        ])
    if item['suffix'] in {'.css', '.scss'}:
        actions.extend([
            '按容器 -> 区块 -> 元素 -> 状态的顺序重排样式块。',
            '将样式嵌套控制到与样本主流风格接近的层级。',
        ])
    if compatibility['compatibility_level'] != 'high':
        actions.append('遇到 API 风格差异时，只迁移表达与命名风格，不照搬结构顺序。')
    return actions


def risk_level(item: dict) -> str:
    return {'P0': 'high', 'P1': 'medium', 'P2': 'medium', 'P3': 'low'}.get(item['priority'], 'medium')


def validation_points(item: dict) -> list[str]:
    points = ['打开页面并检查渲染', '验证关键交互和请求参数不变']
    if item['suffix'] == '.vue':
        points.extend(['检查条件渲染结果', '检查 watch/computed/lifecycle 触发行为'])
    if item['suffix'] in {'.css', '.scss'}:
        points.append('检查样式显示、状态样式和响应式布局')
    return points


def markdown_report(classified: list[dict], rules: dict, compatibility: dict) -> str:
    lines = ['# 风格驱动改造计划', '', '## 项目概览']
    lines.append(f"- 兼容等级：{compatibility['compatibility_level']}")
    lines.append(f"- 样本 API 风格：{compatibility['learned_api_style']}")
    lines.append(f"- 目标 API 风格：{compatibility['target_api_style']}")
    lines.append('')
    lines.append('## 优先级汇总')
    for p in ['P0', 'P1', 'P2', 'P3']:
        lines.append(f"- {p}: {sum(1 for item in classified if item['priority'] == p)}")
    lines.append('')
    lines.append('## 分文件实施计划')

    for item in classified:
        lines.append(f"### {item['path']}")
        lines.append(f"- 文件角色：{item['role']}")
        lines.append(f"- 优先级：{item['priority']}")
        lines.append(f"- 风险等级：{risk_level(item)}")
        lines.append(f"- 纳入原因：{'; '.join(item['reasons']) or '业务候选文件'}")
        lines.append(f"- 当前问题：{'；'.join(infer_issues(item))}")
        lines.append('- 可应用的个人风格规则：')
        for rule in applicable_rules(rules, item['suffix']):
            lines.append(f'  - {rule}')
        lines.append(f"- 不直接迁移的规则：{'遇到技术栈差异时，不做字面结构照搬。' if compatibility['compatibility_level'] != 'high' else '无明显限制'}")
        lines.append('- 具体改造动作：')
        for action in rewrite_actions(item, compatibility):
            lines.append(f'  - {action}')
        lines.append('- 风格拟合目标：在保留当前项目技术栈习惯的前提下，更贴近历史手写项目的表达与组织方式。')
        lines.append('- 验证建议：')
        for point in validation_points(item):
            lines.append(f'  - {point}')
        lines.append('')

    lines.extend([
        '## 全局建议',
        '- 高风险文件优先 patch。',
        '- 先处理 P0 / P1，再逐步扩展到 P2。',
        '- 改造后必须做一次 style-fit + 逻辑安全复检。',
    ])
    return '\n'.join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description='Build a style-driven per-file implementation plan.')
    parser.add_argument('classified_json', nargs='?', default='classified.json')
    parser.add_argument('rewrite_rules_json', nargs='?', default='.style-profile/rewrite-rules.json')
    parser.add_argument('compatibility_json', nargs='?', default='.style-profile/compatibility.json')
    parser.add_argument('--output-md', default='style-driven-plan.md')
    parser.add_argument('--output-json', default='style-driven-plan.json')
    args = parser.parse_args()

    classified = load_json(args.classified_json)
    rules = load_json(args.rewrite_rules_json)
    compatibility = load_json(args.compatibility_json)

    md = markdown_report(classified, rules, compatibility)
    Path(args.output_md).write_text(md, encoding='utf-8')
    Path(args.output_json).write_text(json.dumps({
        'classified': classified,
        'rules_summary': {
            'strong': len(rules.get('strong_rules', [])),
            'medium': len(rules.get('medium_rules', [])),
            'weak': len(rules.get('weak_preferences', [])),
        },
        'compatibility': compatibility,
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'md': args.output_md, 'json': args.output_json, 'count': len(classified)}, ensure_ascii=False))


if __name__ == '__main__':
    main()

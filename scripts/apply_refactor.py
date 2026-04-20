#!/usr/bin/env python3
from __future__ import annotations

import argparse
import difflib
import json
import re
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable

GENERIC_RENAME_CANDIDATES = {
    'res': ['response', 'requestResult', 'resultData'],
    'list': ['items', 'rows', 'listData'],
    'data': ['formData', 'pageData', 'payloadData'],
    'info': ['detailInfo', 'summaryInfo', 'currentInfo'],
    'temp': ['tempValue', 'draftValue'],
    'obj': ['targetItem', 'currentItem'],
    'item': ['currentItem', 'recordItem'],
    'flag': ['shouldContinue', 'isEnabled'],
}

REDUNDANT_COMMENT_PATTERNS = [
    r'^\s*//\s*获取数据\s*$',
    r'^\s*//\s*处理数据\s*$',
    r'^\s*//\s*提交表单\s*$',
    r'^\s*//\s*列表查询\s*$',
    r'^\s*//\s*按钮点击\s*$',
    r'^\s*//\s*初始化\s*$',
]

HIGH_RISK_HINTS = [
    'watch(', 'watch:', 'computed(', 'computed:', 'beforeRoute', 'router.beforeEach',
    'emit(', '$emit(', 'provide(', 'inject(', 'defineExpose(', 'Object.defineProperty('
]


@dataclass
class RewriteReport:
    file: str
    mode: str
    changed: bool
    applied_rules: list[str]
    renames: dict[str, str]
    manual_followups: list[str]
    high_risk: bool


def read_json(path: str | None) -> dict:
    if not path:
        return {}
    p = Path(path)
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding='utf-8'))


def find_plan_entry(plan_json: dict, file_path: str) -> dict:
    classified = plan_json.get('classified', []) if isinstance(plan_json, dict) else []
    for item in classified:
        if item.get('path') == file_path or Path(item.get('path', '')).name == Path(file_path).name:
            return item
    return {}


def detect_quote_preference(profile_json: dict, rules_json: dict) -> str:
    dims = profile_json.get('dimensions', {}) if isinstance(profile_json, dict) else {}
    quote_dims = dims.get('quotes', {}) if isinstance(dims, dict) else {}
    if quote_dims:
        return max(quote_dims.items(), key=lambda x: x[1])[0]
    derived = rules_json.get('derived_from', {}) if isinstance(rules_json, dict) else {}
    return derived.get('quote_preference', 'single')


def normalize_blank_lines(src: str) -> str:
    return re.sub(r'\n{3,}', '\n\n', src)


def trim_redundant_comments(src: str) -> tuple[str, int]:
    kept: list[str] = []
    removed = 0
    for line in src.splitlines():
        if any(re.match(pattern, line) for pattern in REDUNDANT_COMMENT_PATTERNS):
            removed += 1
            continue
        kept.append(line)
    tail = '\n' if src.endswith('\n') else ''
    return '\n'.join(kept) + tail, removed


def safe_identifier_occurrences(src: str, old: str) -> Iterable[re.Match]:
    pattern = re.compile(rf'(?<![\w$."\'\-]){re.escape(old)}(?![\w$"\'])')
    return pattern.finditer(src)


def would_conflict(src: str, new_name: str) -> bool:
    return bool(re.search(rf'\b(?:const|let|var|function)\s+{re.escape(new_name)}\b', src))


def contextual_name_candidates(old: str, path: Path, src: str, role: str) -> list[str]:
    path_text = f'{path.as_posix()}\n{src[:3000]}'
    candidates = list(GENERIC_RENAME_CANDIDATES.get(old, [f'{old}Value']))
    low = path_text.lower()
    if old == 'data' and 'form' in low:
        candidates = ['formData', 'submitData', 'payloadData']
    elif old == 'list' and ('table' in low or 'columns' in low):
        candidates = ['rows', 'tableRows', 'items']
    elif old == 'info' and 'detail' in low:
        candidates = ['detailInfo', 'detailData', 'currentDetail']
    elif old == 'res' and ('api' in low or role == 'business-api'):
        candidates = ['response', 'apiResponse', 'requestResult']
    elif old == 'flag':
        candidates = ['shouldContinue', 'isReady', 'isEnabled']
    return candidates


def rename_declared_identifier(src: str, old: str, new: str) -> tuple[str, bool]:
    decl = re.compile(rf'\b(const|let|var)\s+{re.escape(old)}\b')
    fn_decl = re.compile(rf'\bfunction\s+{re.escape(old)}\b')
    if not decl.search(src) and not fn_decl.search(src):
        return src, False

    def repl_token(match: re.Match) -> str:
        text = match.group(0)
        if text == old:
            return new
        return text

    updated = src
    updated = decl.sub(lambda m: m.group(0).replace(old, new), updated)
    updated = fn_decl.sub(lambda m: m.group(0).replace(old, new), updated)

    token_pattern = re.compile(rf'(?<![\w$."\'\-]){re.escape(old)}(?![\w$"\']|\s*:)')
    updated = token_pattern.sub(new, updated)
    return updated, updated != src


def rename_generic_identifiers(src: str, path: Path, role: str, applied: list[str]) -> tuple[str, dict[str, str]]:
    out = src
    renames: dict[str, str] = {}
    declared_names = re.findall(r'\b(?:const|let|var|function)\s+([A-Za-z_$][\w$]*)', src)
    seen = set(declared_names)
    generic_names = [name for name in declared_names if name in GENERIC_RENAME_CANDIDATES]

    for old in generic_names:
        for candidate in contextual_name_candidates(old, path, src, role):
            if candidate in seen or would_conflict(out, candidate):
                continue
            out, changed = rename_declared_identifier(out, old, candidate)
            if changed:
                renames[old] = candidate
                seen.add(candidate)
                applied.append(f'将空泛命名 {old} 重命名为 {candidate}')
                break
    return out, renames


def normalize_quotes(src: str, quote_pref: str, suffix: str, applied: list[str]) -> str:
    if suffix not in {'.js', '.ts', '.vue'}:
        return src
    if quote_pref != 'single':
        return src
    converted = re.sub(r'(?<!\\)"([A-Za-z0-9_\-/:. ]{1,40})"', lambda m: "'" + m.group(1) + "'", src)
    if converted != src:
        applied.append('局部字符串字面量向样本偏好的单引号风格收敛')
    return converted


def simplify_template_whitespace(src: str, applied: list[str], followups: list[str]) -> str:
    updated = src
    updated = re.sub(r'\s+@click="([A-Za-z_][\w]*)\(([^"\n]{35,})\)"', r' @click="\1"', updated)
    if updated != src:
        applied.append('收敛过长的模板内联事件表达式')
        followups.append('请人工确认被收敛的内联事件参数是否已在 script 中保留同等语义。')
    if re.search(r'v-(?:if|show)="[^"]*(?:&&|\|\|)[^"]*(?:&&|\|\|)', updated):
        followups.append('模板中仍有较复杂条件，建议人工进一步下沉到具名表达式。')
    return updated


def normalize_import_spacing(src: str, applied: list[str]) -> str:
    updated = re.sub(r'\n(import [^\n]+\n)(?=const |let |var |function |export default|export \{|class )', r'\n\1\n', src)
    if updated != src:
        applied.append('整理 import 与主体逻辑之间的空行')
    return updated


def detect_high_risk(src: str, path: Path) -> bool:
    if path.suffix in {'.scss', '.css'}:
        return False
    return any(token in src for token in HIGH_RISK_HINTS)


def rewrite_text(src: str, path: Path, rules_json: dict, profile_json: dict, plan_entry: dict) -> tuple[str, RewriteReport]:
    applied: list[str] = []
    followups: list[str] = []
    role = plan_entry.get('role', 'unknown')
    quote_pref = detect_quote_preference(profile_json, rules_json)
    high_risk = detect_high_risk(src, path)

    updated = src
    updated = normalize_import_spacing(updated, applied)
    updated, removed_comments = trim_redundant_comments(updated)
    if removed_comments:
        applied.append(f'删除 {removed_comments} 条复述型注释')
    updated = normalize_quotes(updated, quote_pref, path.suffix, applied)
    updated, renames = rename_generic_identifiers(updated, path, role, applied)

    if path.suffix == '.vue':
        updated = simplify_template_whitespace(updated, applied, followups)
        if '<style' in updated and re.search(r'\{[^{}]*\{[^{}]*\{', updated, re.S):
            followups.append('样式嵌套仍偏深，建议人工按容器 -> 区块 -> 元素 -> 状态重新梳理。')
    elif path.suffix in {'.scss', '.css'}:
        if re.search(r'\{[^{}]*\{[^{}]*\{', updated, re.S):
            followups.append('检测到中深层样式嵌套，建议优先做块级重排而不是继续加深嵌套。')

    updated = normalize_blank_lines(updated)

    if high_risk:
        followups.append('该文件包含较多响应式/路由/事件边界逻辑，建议优先 patch review，再决定是否写回。')

    report = RewriteReport(
        file=str(path),
        mode='',
        changed=(updated != src),
        applied_rules=applied,
        renames=renames,
        manual_followups=followups,
        high_risk=high_risk,
    )
    return updated, report


def emit_patch(path: Path, old: str, new: str) -> str:
    return ''.join(difflib.unified_diff(old.splitlines(True), new.splitlines(True), fromfile=str(path), tofile=str(path)))


def main() -> None:
    parser = argparse.ArgumentParser(description='Apply stronger profile-aware low-risk refactors in patch or write mode.')
    parser.add_argument('mode', choices=['patch', 'write'])
    parser.add_argument('files', nargs='+')
    parser.add_argument('--rules', default='.style-profile/rewrite-rules.json')
    parser.add_argument('--profile', default='.style-profile/style-profile.json')
    parser.add_argument('--plan', default='style-driven-plan.json')
    parser.add_argument('--report-file', default='apply-refactor-report.jsonl')
    args = parser.parse_args()

    rules_json = read_json(args.rules)
    profile_json = read_json(args.profile)
    plan_json = read_json(args.plan)
    report_path = Path(args.report_file)
    if report_path.exists():
        report_path.unlink()

    for file in args.files:
        path = Path(file)
        old = path.read_text(encoding='utf-8', errors='ignore')
        plan_entry = find_plan_entry(plan_json, file)
        new, report = rewrite_text(old, path, rules_json, profile_json, plan_entry)
        report.mode = args.mode

        if args.mode == 'write' and report.changed:
            path.write_text(new, encoding='utf-8')

        with report_path.open('a', encoding='utf-8') as fh:
            fh.write(json.dumps(asdict(report), ensure_ascii=False) + '\n')

        if args.mode == 'patch':
            diff = emit_patch(path, old, new)
            print(diff if diff else json.dumps(asdict(report), ensure_ascii=False))
        else:
            print(json.dumps(asdict(report), ensure_ascii=False))


if __name__ == '__main__':
    main()

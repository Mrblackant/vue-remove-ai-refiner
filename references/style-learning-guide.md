# Style Learning Guide

## Goal
Learn a stable, reusable profile from one or more handwritten Vue projects. The output is not a copybook. It is a distilled style profile that captures recurring habits while filtering out noise.

## Process
1. Detect the stack of each sample project.
2. Classify candidate business-code files.
3. Count style signals by file type and directory.
4. Separate stable patterns from occasional quirks.
5. Mark obvious low-quality noise as anti-patterns.
6. Save profile and derived rewrite rules.

## Confidence model
Treat a pattern as stronger when:
- it appears across many files
- it appears across more than one sample project
- it appears in core business files, not only utility files
- it stays consistent across Vue, JS, and style files

Treat a pattern as weaker when:
- it appears only once or twice
- it appears only in legacy or low-quality files
- it conflicts with more frequent patterns

## What counts as noise
- generated scaffolding
- copied snippets from third parties
- obvious dead code
- stale TODO-heavy files
- formatting-only accidents
- mixed team style from external contributors when flagged by the user

## Output expectations
Always produce:
- a short natural-language summary
- a dimension-by-dimension profile
- strong, medium, weak, and anti-pattern rule buckets

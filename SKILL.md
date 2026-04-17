---
name: vue-business-code-refiner
description: refine vue business code without changing business logic, interaction behavior, api contracts, or overall architecture. use when the user wants a detailed refactor plan, per-file implementation plan, patch generation, or safe code-style improvements for vue projects in the current project directory. this skill is especially relevant for requests about reducing generic or mechanical code patterns, improving maintainability, standardizing naming and control flow, or requests phrased as “减少ai”, “去ai”, “去除ai化”, “去ai改造”, or “软著改造”. treat those phrases as requests for code refinement and review-readiness, not for deception or audit evasion.
---

# Vue Remove AI Refiner

## Overview

Use this skill to inspect a Vue project in the current working directory, identify business-facing code, build a detailed refactor plan, and optionally apply low-risk style and maintainability improvements. Keep all behavior, data flow, API contracts, routes, state semantics, and user interactions unchanged.

Follow this sequence:

1. Detect the stack and collect candidate business files.
2. Build a project overview and classify files by role and priority.
3. Produce a detailed refactor plan before making edits.
4. If the user wants execution, choose either direct-write or patch mode.
5. Recheck the project and summarize completed changes, remaining issues, and validation points.

## Operating principles

- Preserve behavior first. Do not change business logic, interaction flow, visible copy, route behavior, emitted events, prop contracts, or request/response field semantics.
- Prefer the smallest change that improves readability or maintainability.
- Work on business code first. Ignore generated files, build files, dependencies, and broad architecture refactors unless the user explicitly asks.
- For risky files, default to patch mode unless the user explicitly chooses direct-write.
- Always explain the intent of each file-level change.
- When uncertain whether a change is semantic, do not apply it automatically. Flag it in the plan instead.

## Workflow decision tree

### Planning only

Use this path when the user asks for a plan, assessment, detailed steps, or per-file recommendations.

1. Run `scripts/detect_stack.py .`
2. Run `scripts/classify_files.py .`
3. Run `scripts/build_plan.py .`
4. Return a structured report using the planning format below.

### Planning plus execution

Use this path when the user wants edits after planning.

1. Run the planning workflow first.
2. Confirm the execution mode from the request:
   - direct-write → run `scripts/apply_refactor.py . --mode write`
   - patch/diff → run `scripts/apply_refactor.py . --mode patch`
3. Re-run `scripts/recheck_project.py .`
4. Summarize what changed, what was intentionally left alone, and what still needs review.

## Business-file selection rules

Prioritize these areas:

- `src/views/**`
- `src/pages/**`
- `src/components/**` that are clearly business-specific
- `src/composables/**` with domain logic
- `src/store/**` or `src/stores/**` with business state logic
- `src/api/**` that directly supports business pages
- `src/utils/**` only when utilities encode business behavior

Usually exclude these unless the user explicitly includes them:

- `node_modules/**`
- `dist/**`
- `coverage/**`
- `build/**`
- `scripts/**`
- generated code
- framework bootstrap files
- broad architecture wrappers
- static resources and localization bundles

## Analysis dimensions

When planning or rechecking, evaluate files across these dimensions:

1. Naming clarity
   - generic names like `data`, `list`, `item`, `res`, `obj`, `temp`
   - boolean names that do not read as conditions
   - inconsistent naming for similar concepts in the same file
2. Control-flow readability
   - deep nesting
   - missing guard clauses or early returns
   - long chains of conditions in templates or methods
3. Function structure
   - overly large methods or `setup()` blocks
   - repeated stages without grouping
   - unnecessary intermediate variables
4. Vue-specific readability
   - complex inline template expressions
   - `watch` blocks carrying too much business flow
   - unclear separation between source state, derived state, and side effects
5. Comment quality
   - comments that simply restate code
   - missing comments for business constraints or compatibility reasons
6. Consistency
   - different patterns for similar requests, forms, lists, or status handling

Do not label code as AI-generated. Describe issues as generic, mechanical, template-like, noisy, inconsistent, or hard to maintain.

## Safe refactor boundaries

Allowed:

- Rename local variables, local functions, and computed values for clarity.
- Reorder code blocks for readability when it does not affect behavior.
- Extract clearly repeated local expressions into named local helpers.
- Move heavy inline template expressions into named computed values or methods.
- Replace deep nesting with guard clauses where semantics are unchanged.
- Remove low-value comments and add high-value business-context comments.
- Standardize similar patterns inside the same file or tightly related business files.

Not allowed automatically:

- Changing public component props or emits
- Changing route paths or navigation behavior
- Changing API parameter or response shapes
- Changing store semantics
- Introducing new framework abstractions across the codebase
- Large-scale directory moves
- Rewriting business logic under the guise of cleanup

## Output format for planning

Use this structure:

### 1. Project overview

- stack summary
- primary business-code locations
- recommended execution mode for this project

### 2. Priority breakdown

- p0: high-value, high-risk business files
- p1: main flow pages and business components
- p2: supporting components and local utilities
- p3: optional polish

### 3. Per-file implementation plan

For each file include:

- path
- role
- risk level
- current issues
- refactor goals
- concrete actions
- validation checkpoints

### 4. Cross-file rules

List the conventions that should stay consistent across the edited set.

### 5. Deferred items

List changes that were intentionally not made because they may alter behavior or architecture.

## Output format for execution summaries

For each execution batch include:

- edited files
- mode used: write or patch
- what changed in each file
- why the change is behavior-preserving
- manual review checklist
- next recommended batch

## Output format for recheck

Include:

- files analyzed
- issues resolved
- issues still open
- risky areas needing smoke tests
- consistency improvements observed

## Scripts and references

- Use `scripts/detect_stack.py` for stack detection.
- Use `scripts/classify_files.py` to inventory and prioritize business files.
- Use `scripts/build_plan.py` to create the detailed plan.
- Use `scripts/apply_refactor.py` to generate patch proposals or apply low-risk edits.
- Use `scripts/recheck_project.py` after editing.
- Read `references/vue-refactor-rules.md` for detailed refactor rules.
- Read `references/planning-template.md` when the user wants a highly detailed plan.
- Read `references/risk-checklist.md` before execution and before the final summary.

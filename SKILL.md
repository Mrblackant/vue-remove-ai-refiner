---
name: vue-business-code-refiner
description: learn a reusable handwritten style profile from one or more past vue projects, then use that profile to plan, patch, or apply review-friendly business-code refinements in another vue project. use when the user wants to analyze vue/js/css/scss code style, build a personal style profile, align a target project to that learned style, generate detailed per-file plans, produce patch or direct edits, or recheck style fit. also triggers on phrases such as 减少ai, 去ai, 去除ai化, 去ai改造, 软著改造, but the workflow must stay focused on readability, consistency, maintainability, and style-fit without changing business logic, interaction, api contracts, or overall architecture.
---

# Vue Business Code Refiner

Use this skill for Vue repositories when the task is to learn a user's prior handwritten coding style, store that style as a reusable profile, and then use the profile to drive planning, patch generation, direct edits, and rechecks on a target project.

## Workflow selector

Choose exactly one workflow first:

1. **Style learning workflow** if the user provides one or more handwritten sample projects.
2. **Style-driven planning workflow** if a style profile already exists and the user wants a detailed plan only.
3. **Style-driven implementation workflow** if a style profile already exists and the user wants patch or direct edits.
4. **Style-driven recheck workflow** if a target project was already modified and needs fit/risk review.

If no style profile exists yet, do not skip learning. Learn first.

## Non-negotiable constraints

Always preserve these constraints:

- Do not change business logic.
- Do not change page interaction.
- Do not change API contracts.
- Do not change overall architecture.
- Do not introduce large-scale directory migrations.
- Do not replace native project patterns with generic best-practice templates.
- Learn style, but do not inherit obvious defects, stale hacks, or low-quality noise.

## Preferred execution order

Use this default sequence unless the user explicitly asks otherwise:

1. Run `scripts/detect_stack.py` on sample projects and target projects.
2. Run `scripts/classify_files.py` to find business-code candidates.
3. Run `scripts/learn_style_profile.py` on sample projects.
4. Run `scripts/build_style_rules.py` on the generated profile.
5. Run `scripts/map_style_compatibility.py` between the learned profile and the target project.
6. Run `scripts/build_plan.py` before any edits.
7. If the user wants changes, run `scripts/apply_refactor.py` in `patch` or `write` mode.
8. Run `scripts/recheck_project.py` after edits.

## Style learning workflow

### Inputs

Expect one or more sample project roots that the user considers handwritten. Treat them as high-signal style sources, not as literal code templates.

### Sample filtering

Learn primarily from these file types:

- `.vue`
- `.js`
- `.ts`
- `.css`
- `.scss`

Prefer these directories when they exist:

- `src/views`
- `src/pages`
- `src/components`
- `src/composables`
- `src/store`
- `src/stores`
- `src/api`
- `src/utils`
- `src/styles`

Ignore these by default unless the user explicitly opts in:

- `node_modules`
- `dist`
- `coverage`
- `build`
- `scripts`
- generated files
- copied third-party code
- mock data dumps
- large static configs

If the user mentions that some sample directories are cleaner or more representative, weight them more heavily.

### What to learn

Learn style in layers, not as a single fuzzy vibe. Read [references/style-learning-guide.md](references/style-learning-guide.md) and [references/vue-style-dimensions.md](references/vue-style-dimensions.md) before summarizing.

Extract at least these dimensions:

- file structure order
- import grouping habits
- naming patterns for variables, functions, booleans, collections
- template complexity tolerance and condition-lifting habits
- Options API or Composition API organization habits
- watch/computed/lifecycle usage habits
- comment density and comment intent
- CSS/SCSS naming, nesting, spacing, and state-class habits
- abstraction tolerance and local-vs-shared refactor preference

### Required outputs from learning

Always generate both:

- a machine-readable `style-profile.json`
- a human-readable `style-profile.md`

Then run `scripts/build_style_rules.py` to generate:

- `rewrite-rules.json`
- `rewrite-rules.md`

The rules must distinguish:

- **strong rules**: stable patterns that should usually be imitated
- **medium rules**: common patterns worth preferring
- **weak preferences**: soft style choices to use when convenient
- **anti-patterns**: patterns that should be avoided even if they occasionally appeared in samples

Do not treat one-off code quirks as stable style.

## Style-driven planning workflow

Before planning, read:

- `rewrite-rules.md`
- `references/planning-template.md`
- `references/style-compatibility-guide.md`
- `references/risk-checklist.md`

Then:

1. analyze the target stack
2. classify business-code files
3. compare target stack to learned stack with `scripts/map_style_compatibility.py`
4. decide which style rules transfer cleanly, partially, or not at all
5. generate a detailed per-file plan

### Per-file plan requirements

For every selected file, include:

- file path
- role label
- risk level
- priority level
- current issues
- applicable learned style rules
- non-transferable sample rules if the stacks differ
- concrete rewrite actions
- style-fit target
- validation checklist

Use the exact report structure from [references/planning-template.md](references/planning-template.md).

## Style-driven implementation workflow

Before editing, always read the planning output and `rewrite-rules.md`.

### Mode selection

- Use `patch` mode for higher-risk files or when the user asks for review first.
- Use `write` mode only when the user explicitly allows direct file edits.

### Editing rules

Edit expression, organization, and style fit only. Typical allowed actions:

- rename vague identifiers to business-meaningful identifiers
- lift complex template conditions into named script-level expressions
- reorganize long functions into clearer phases without changing behavior
- simplify repeated condition branches
- normalize comment density to match the learned style
- reorganize CSS/SCSS blocks to match learned grouping and nesting habits
- unify small local patterns when the learned style consistently prefers one version

Typical disallowed actions:

- changing business decisions
- changing state flow or side-effect timing without strong evidence that behavior is identical
- converting between Options API and Composition API just to imitate style
- extracting framework-level abstractions
- mass-normalizing everything into a generic style guide

### Implementation output

For each edited file, report:

- why it was selected
- which learned rules were applied
- which learned rules were intentionally skipped
- risk notes
- validation points

## Style-driven recheck workflow

Read `rewrite-rules.md` and `references/risk-checklist.md`, then run `scripts/recheck_project.py`.

Recheck must report both:

- **logic safety**: likely unchanged vs areas needing manual verification
- **style fit**: naming fit, template fit, organization fit, reactive-pattern fit, style-sheet fit, comment fit

Use a clear list of:

- completed improvements
- remaining drift from learned style
- suspect files
- recommended manual smoke tests

## Required filenames and persistence

When learning style, prefer saving generated profile files in a visible project-local folder such as:

- `.style-profile/style-profile.json`
- `.style-profile/style-profile.md`
- `.style-profile/rewrite-rules.json`
- `.style-profile/rewrite-rules.md`
- `.style-profile/compatibility-report.md`

If the user already has a profile, update it in place instead of creating duplicate variants unless the user asks for multiple named profiles.

## Sample prompts to support

- 学习我之前这几个手写 vue 项目的风格，生成一个可复用的 profile 文件。
- 按已有 style profile，先给我这个项目做详细的分文件改造计划。
- 用 patch 模式按 profile 改造这个 vue 项目。
- 直接改低风险文件，但必须遵守已有 style profile。
- 对照 style profile 复检这轮改造，看看还有哪些文件风格偏差较大。

## Resources

- Style learning dimensions: [references/vue-style-dimensions.md](references/vue-style-dimensions.md)
- Style extraction process: [references/style-learning-guide.md](references/style-learning-guide.md)
- Compatibility transfer rules: [references/style-compatibility-guide.md](references/style-compatibility-guide.md)
- Planning output template: [references/planning-template.md](references/planning-template.md)
- Rewrite rule template: [references/rewrite-rules-template.md](references/rewrite-rules-template.md)
- Recheck and risk checklist: [references/risk-checklist.md](references/risk-checklist.md)

# Vue refactor rules

## 1. Naming rules

- Prefer business nouns over placeholders.
- Booleans should read like conditions: `isReady`, `canSubmit`, `shouldRetry`.
- Lists should describe contents: `orderRows`, `selectedIds`, `visibleTabs`.
- Event handlers should describe user or business actions: `submitApproval`, `openDetailDrawer`, `syncFiltersFromRoute`.
- Keep naming consistent for the same concept within one file and across closely related files.

## 2. Control-flow rules

- Use guard clauses for invalid state or missing prerequisites.
- Keep the main path visually central.
- Replace repeated compound conditions with named local booleans.
- Avoid double negatives in conditions.
- Group code by stage: prepare, validate, execute, update, notify.

## 3. Function shaping rules

- Split only when the extracted logic has a stable name or repeats.
- Do not create many one-line helper functions without readability gains.
- Keep transformation logic and side effects visually separated.
- Remove intermediate variables that merely rename the previous expression without clarifying meaning.

## 4. Template rules

- Avoid long inline expressions in `v-if`, `v-show`, and event bindings.
- Move display-oriented conditions into computed values when helpful.
- Keep event bindings concise and explicit.
- Prefer semantic class/computed bindings over repeated ad hoc expressions.
- Do not restructure templates so aggressively that the rendered DOM behavior may change.

## 5. Reactive rules

- Keep `watch` focused on side effects.
- Prefer `computed` for derived display state.
- Distinguish source state from derived state.
- Be careful with destructuring that may break reactivity.
- Do not reorder lifecycle-sensitive code unless safety is obvious.

## 6. Comment rules

Delete comments that only repeat the code.
Keep or add comments that explain:
- business constraints
- compatibility workarounds
- backend quirks
- non-obvious sequencing requirements
- reasons a suspicious-looking branch must remain

## 7. Consistency rules

When editing a set of related files, align these patterns where possible:
- request state flags
- empty/loading/error state naming
- form reset/submit flows
- status mapping patterns
- modal or drawer visibility handling

## 8. Non-goals

Do not turn a readability pass into:
- a large composable extraction campaign
- store redesign
- route redesign
- component boundary redesign
- type-system migration

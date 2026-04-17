# Risk checklist

Review these before editing and again before finalizing results.

## Behavior safety
- Did any prop or emit name change?
- Did any route path, query, or param handling change?
- Did any request payload or response mapping change?
- Did any store state key or action meaning change?
- Did any visibility or disabled condition change beyond readability extraction?

## Vue-specific safety
- Did reactivity survive renaming and extraction?
- Did any watch source or dependency change?
- Did computed values preserve null/undefined behavior?
- Did lifecycle code stay in a safe order?

## Template safety
- Did `v-if` / `v-else-if` order stay equivalent?
- Did key bindings or loop scopes remain the same?
- Did click handlers preserve arguments and `this` semantics?

## Review output
- Is every file summary explicit about why the change is safe?
- Are deferred items called out clearly?
- Are manual smoke-test points included?

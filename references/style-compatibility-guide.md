# Style Compatibility Guide

## Purpose
Map learned style from handwritten samples into the target repository without forcing mismatched framework structures.

## Compatibility levels
### High compatibility
Same or very close stack. Transfer both structure and expression habits.

### Medium compatibility
Related stack but different API style. Transfer naming, condition organization, comment habits, and CSS/SCSS habits first. Avoid forcing incompatible structure.

### Low compatibility
Significant mismatch. Transfer only broad expression-level preferences. Do not imitate structure literally.

## Examples
- Vue 2 Options API sample -> Vue 3 Composition API target: transfer naming, template-thinning, comment density, SCSS habits; do not copy data/computed/watch/methods ordering into setup literally.
- JS sample -> TS target: transfer naming and expression style; do not remove required type annotations.

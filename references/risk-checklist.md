# Risk Checklist

## Functional safety
- page opens correctly
- query/reset/submit flows still work
- dialogs still open and close correctly
- table refresh behavior unchanged
- route params still propagate
- props/emits contracts unchanged
- request payload shape unchanged

## Reactive safety
- watch side effects still fire at the right times
- computed dependencies unchanged
- lifecycle ordering unchanged where relevant
- loading flags still reset correctly

## Style-fit review
- naming matches the learned profile
- template complexity reduced in profile-consistent ways
- comments match profile density and intent
- CSS/SCSS block ordering and nesting fit the profile
- helper extraction level fits the profile

# Choose a policy only where behavior varies

Use this when a selector spreads through clients or an extension request changes many branches. Describe two current variants with the same input and output. Mark which steps vary, who selects them and when selection becomes fixed. A long switch can implement a small closed protocol correctly.

| Variation | First choice | Reason to reconsider |
|---|---|---|
| Constant factors for fixed units | Validated table with explicit units | Different algorithms or invalid combinations |
| Several interchangeable calculations | Function or Strategy selected once per operation | One small, stable branch with no independent owner |
| Shared ordered preparation and completion | One pipeline with injected operations | A framework may already expose a Template Method with controlled hooks |
| An action that must be queued, logged or replayed | Command carrying identity and immutable inputs | Immediate pure calculation requires no deferred action |

**Example.** A quote validates the address, calculates raw cost and rounds once. Let a store choose a supported calculation at the boundary. Keep rounding and validation in the common path. A plug-in returning rounded totals violates the contract even if today's examples agree. Reject an unknown selector before effects. If the configuration can reload midway, retain the selected version for this quote.

```text
rule = resolve(store, configurationVersion)
address = validate(input.address)
return roundCurrency(rule.cost(address, input.parcel))
```

A varying handler selected by prior events needs [transition rules](model-transitions.md). Multiple optional operations with an explicit continuation may fit [a chain](compose-wrappers.md). Avoid creating a subclass per table row or using a single class with booleans for every variant.

When rounding order matters, include one numerical check in the recommendation. State the precision and tie rule as assumptions if unspecified. With exact decimal inputs and half-up rounding to cents, two units at 1.005 each cost 2.01 if rounded once at the end. Rounding the units first gives 2.02. Test the same boundary for every policy that promises an unrounded amount.

**Verify** all algorithms on the same contract cases, including unknown selection and validation failure. Add one realistic variant. Identify which parts of the stable workflow had to change and why. Compare per-call allocations and dispatch in a hot loop before introducing an object per item.

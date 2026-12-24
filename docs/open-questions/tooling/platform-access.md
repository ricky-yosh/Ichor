# How can Blood reach the first target device?

The [development probes](../../../PROGRESS/blood-runs.md#local-observations)
record what ran locally. See [platform observations](../../../tools/platform/README.md)
for host checks and physical device gaps.

After naming a [target](../scope/target-device.md), establish
[Q0 access and Q1 boot](../../architecture/delivery/qualification-design.md#qualification-ladder).
Use the [headless B-07 case](../../research/blood-experiment-plan.md#sequencing-and-stopping-rules)
for the CLI. Neither requires an editor.

**Presentation question.** How can Blood receive input and present an
image on this target? Try a small program that displays a shape and
changes it on input. Record the binding, device and
[probe evidence](../../research/blood.md#proposed-qualification-probes).
Check [real viewport integration](../../architecture/tooling/frontend-integration.md#contract-routing-and-end-to-end-ui-checks)
separately. Qualify the [selected Blood UI](../../decisions-made/native-storage-and-ui.md#editor) on the actual device.

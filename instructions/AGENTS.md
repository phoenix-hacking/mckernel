# McKernel development

Follow the user's current request. Establish the state of the project from the
checked-out source, build definitions, interfaces and test implementations.

The retained planning scope is [M14: compute-kernel Rust/assembly cutover](../milestones/M14.md)
and [M15: custom host/runtime Rust/assembly cutover](../milestones/M15.md).
Their requirement definitions remain authoritative; their current assessment is
unassessed. Establish implementation and acceptance from the new analysis.

## Starting an analysis

- Inspect which C, Rust and assembly implementations the build actually selects.
- Derive findings from the current code and any checks performed for this task.
- State the tested scope and distinguish source inspection, compilation, runtime
  behavior and remaining unknowns.
- Preserve functional behavior, ABI contracts, regression tests and other work
  in progress. Make focused changes and validate the affected behavior.

No previous campaign, saved agent roster, completion count, artifact acceptance
or resource budget is the starting point for new work. Do not restore old run
instructions or results to establish the new baseline. The campaign launcher is
unconfigured; this checkout does not authorize resuming an earlier run.

Use [REPOSITORY-MAP.md](REPOSITORY-MAP.md) to locate the implementation and
[RUST-STYLE.md](RUST-STYLE.md) for Rust conventions. Keep newly generated logs,
transcripts and result captures outside the tracked source tree unless the user
requests their publication. Report the results of the current task directly.

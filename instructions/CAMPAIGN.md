# Analysis starting point

No execution campaign is configured for this checkout.

The two retained milestones are [M14](../milestones/M14.md) and
[M15](../milestones/M15.md). They preserve the required behaviors, scope and
acceptance conditions. No earlier result is assigned to them.

Begin with the user's current task and [AGENTS.md](AGENTS.md). Analyze the current
implementation, actual build selection, interfaces and tests. Establish a new
baseline from that work, with no inherited completion percentages, check counts,
saved agents, run budgets or accepted-result claims.

When checks are requested, record what actually ran, which source and tools were
used, the observed result and the limits of that result. Store generated logs
and captures outside the tracked source tree unless publication is requested.

The previous run harness is not the entry point for a new analysis. Reading this
file or checking out the repository starts no background work.

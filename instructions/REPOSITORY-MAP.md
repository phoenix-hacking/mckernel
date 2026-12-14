# Repository map

Start with [README.rst](../README.rst) for the system description and
[AGENTS.md](AGENTS.md) for working instructions. Establish implementation and
validation status from the current checkout.

## Implementation and build

| Path | Responsibility |
| --- | --- |
| `kernel/`, `kernel/rust/` | Compute-kernel C and Rust implementations and interfaces. |
| `arch/x86_64/`, `arch/arm64/` | Architecture-specific source, entry paths and assembly. |
| `host-kernel/native-rust/` | Project host runtime and native Rust integration. |
| `host-kernel/kbuild/`, `host-kernel/rocky/` | Host build integration, toolchain inputs and compatibility patches. |
| `host-kernel/contracts/`, `host-kernel/reference/` | Interface contracts and reference inputs used by the implementation and tests. |
| `ihk/` | IHK support sources and integration. |
| `executer/kernel/`, `executer/user/` | Host-module integration, program launcher and user runtime. |
| `lib/`, `tools/` | Project libraries, interfaces and utilities. |
| `cmake/`, root `CMakeLists.txt` | Build definitions and C/Rust implementation selection. |

Follow the actual build graph and call paths when determining which code
executes. The existence or language of a source file alone does not establish
integration, functional correctness or completion.

## Tests and development tools

| Path | Responsibility |
| --- | --- |
| `scripts/` | Build, analysis and verification tools; some tools require explicit configuration or inputs. |
| `scripts/tests/`, `scripts/application-tests/` | Functional test implementations, fixtures and workload specifications. |
| `kernel/rust/tests/`, `test/` | Kernel and system test sources. |
| `.github/workflows/` | Available CI definitions and their declared triggers. |
| `milestones/` | M14 and M15 requirement definitions; current assessment is unassessed. |
| `docs/spec/`, `doxygen/`, `docs/locales/` | System documentation and documentation tooling. |

Use [RUST-STYLE.md](RUST-STYLE.md) for source conventions. New analysis starts from
these implementation and test inputs; old campaign commands and status reports
are not the work plan. [M14](../milestones/M14.md) and [M15](../milestones/M15.md)
define the retained planning and acceptance scope. Keep generated run output outside the tracked source tree
unless the user requests publication.

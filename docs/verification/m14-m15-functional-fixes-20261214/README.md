# M14/M15 functional and validation repairs

Base: `110c9237fe4a7361eea86210823bec843a31f08d`.

The request was to close four of the remaining 44 original acceptance checks.
This checkout has the published source and evidence, but not the workstation's
saved image/module cache or its matching native/device execution environment.
The original acceptance criteria therefore remain unchanged: **112/156 closed,
44 open, zero new original-check closures**.

Four concrete software and validation defects were repaired and tested here.
These changes advance the implementation and restore affected validation; they
do not substitute local HOST results for the missing native acceptance.

## Changes

| Repair | Result | Relation to original work |
| --- | --- | --- |
| Executor shebang parsing | Rust and retained C fallback remove a final byte only when it is an actual newline. A script's interpreter path and final argument remain intact at EOF without a newline. | Functional increment toward M15-F02 complete executor behavior. |
| mcinspect command status and cleanup | Failed commands, DWARF finalization and close callbacks return failure; early failures close already-owned descriptors; cleanup attempts each descriptor once and invalidates the device descriptor. | Functional increment toward M15-F03 diagnostic behavior. Matching deployed diagnostic execution remains open. |
| F06 source metadata | Bind the already-committed process-VM source correction to its exact current digest. Preserve the former digest and change provenance; retain strict profile, header, source and binding checks. | Restores source-origin validation used by the M14 source/F06 gates. |
| Native-container test fixture | Include the production read-only stage-source mount in the fake Docker inspection fixture. Add rejection coverage for missing/writable stage mounts. Production mount/ownership checks remain unchanged. | Restores the existing cleanup and lifecycle regression coverage used by integration validation. |

The process-VM code correction itself predates this work. Its five
`remote_iov[li]` to `remote_iov[ri]` substitutions are recorded in commit
`26deaeb7123e986ddd767773c499afb50a96f10d`. The metadata fix accounts for that
source change; it adds no kernel implementation or native qualification.

## Validation

See [RESULTS.json](RESULTS.json) for exact test IDs, tools, source hashes,
baseline failures and acceptance limits, and [focused-tests.log](focused-tests.log)
for the complete local result.

The final bounded suite contains **107 unittest methods**. Its Rust tests use
the repository-pinned `rustc 1.95.0-nightly (c04308580 2026-02-18)`.
CMake is 3.28.3. The recorded result has zero failures, errors, skips, expected
failures or unexpected successes.

- The mcinspect regression compiles the complete production Rust module and
  links a C callback observer using real `/dev/null` descriptors. All 23
  scenarios pass; 17 of the same scenarios failed against the original module.
  Callbacks stand in for BFD/DWARF/device providers; this is not native diagnostic
  execution.
- The executor regression exercises six actual C-loader files, seven Rust
  `getline` cases and an empty-string case. Both original implementations
  reproduce EOF interpreter truncation. The Rust fixture compiles the verbatim
  production trim functions, not the complete executor.
- The source-metadata suite preserves all seven historical output-reference
  hashes. Only verified source/binding receipt fields are normalized for that
  comparison; other content, formatting and generated metadata remain exact.
- All 92 tests in the affected container-owner module pass. Container operations
  are simulated; these results establish no guest or workstation execution.

The optional unchanged historical-source replay is excluded. No full-project
regression, complete kernel rebuild, native launch, service restart or remote
workstation resource-restoration result is claimed.

To repeat this exact selection, set `RUSTC` and `CMAKE` to the tools above and run
from the repository root:

```python
import unittest

modules = [
    "scripts.tests.test_application_native_diagnostic_container_owner",
    "scripts.tests.test_m14_build_origin",
    "scripts.tests.test_m14_metadata_reuse",
    "scripts.tests.test_m15_f02_shebang_eof",
    "scripts.tests.test_m15_mcinspect_command_cleanup",
]

def flatten(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flatten(item)
        else:
            yield item

loader = unittest.TestLoader()
tests = [test for module in modules
         for test in flatten(loader.loadTestsFromName(module))
         if not test.id().endswith(
             ".test_original_source_without_binding_remains_accepted_when_available")]
assert len(tests) == 107
result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(tests))
assert result.wasSuccessful()
assert not (result.skipped or result.expectedFailures or result.unexpectedSuccesses)
```

## Original acceptance still required

`M15-F02-complete-ABI-behavior` still needs the complete supported executor
obligations joined to matching evidence, including its successful loader and
real MCCTRL/GET_CREDV providers. `M15-F03-deployed` and `M15-F04-deployed` still
need their actual diagnostic consumers with matching installed artifacts and
runtime inputs; their parent acceptance checks depend on those results.

The inspected retained records explicitly stop at artifact/HOST scope:
`m15-i01-deployed-20261112/RUNTIME-QUALIFICATION.json`,
`m15-mcinspect-native-consumer-20261110/qualification/REVIEW.json`, and
`m15-diagnostic-original-default-20261110/eclair/qualification/actual-result-1/QUALIFICATION.json`.
They cannot close the four diagnostic/deployed acceptance rows.

The existing native operator must adopt the applicable source changes, rebuild
only the affected artifact dependencies, and execute the remaining original
runtime conditions in the actual matching environment. This publication neither
restarts that campaign nor changes its native ownership, historical holds or
original acceptance ledger.

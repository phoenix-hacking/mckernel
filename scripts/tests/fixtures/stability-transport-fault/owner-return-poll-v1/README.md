# Return-poll classifier regression fixtures

These deterministic input vectors exercise the procfs syscall parser and return
sample classifier. They are test data, not a run log or a claim that a guest or
application has passed.

A read error, incomplete record, negative syscall number or `running` response
must classify as UNKNOWN. A complete record for the selected RET ioctl must
classify as RET. Another complete nonnegative syscall record must classify as
OTHER. A sampled exit requires a prior RET sample followed by OTHER; UNKNOWN
does not establish an exit.

`poll-expectations.json` and `poll_cases.h` define the same 21 cases, retaining
stable case identifiers. The cases include complete read and ioctl records,
repeated ioctl samples, `running`, empty input, negative syscall numbers, a
partial ioctl record, a trailing token, read failure and a missing syscall file.
Each case specifies exact input bytes, an input error and the expected class.

`poll_harness.c` includes `controller.c` with its CLI entry point renamed and
never invoked. The harness calls the parser/classifier for each literal input
and checks the expected classification. Compile with the controller's C flags,
`phase_client.h` and the public `uprotocol.h` dependency. Invoke the harness with
a fresh absolute output directory, a ten-second process limit, fifteen-second
cleanup limit and independent 65536-byte stream limits. Successful execution
requires all 21 exact PASS lines, empty stderr, exit status zero, complete case
records and completed process cleanup.

The sequence expectations in the JSON describe intended behavior. This harness
tests individual classifications; it does not execute the `observe_return` loop
or validate the complete controller state machine. Return values, errno, native
timing, process lifecycle and guest behavior require separate fresh execution.

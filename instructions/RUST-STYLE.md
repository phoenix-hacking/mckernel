# Rust style

Apply these conventions to new and substantively changed project Rust sources.
Keep formatting changes focused, and separate them from behavioral changes when
practical. The current target's build definitions and ABI contracts govern the
implementation.

## Readability

Use idiomatic names, focused functions and modules with clear responsibilities.
Prefer ordinary functions and explicit types over unnecessary macros, cloning,
reference counts or generic abstractions. Comments should explain invariants and
reasons, rather than repeat the code.

Use four spaces, LF line endings and lines within 100 columns where practical.
Preserve readable ABI tables, literal strings and exact protocol bytes. Prefer
explicit imports; separate standard-library, external and local imports. Avoid
glob imports outside small test scopes.

## Kernel interfaces and ownership

Preserve `no_std`, the selected target edition, calling conventions, exported
symbols, layout attributes, integer widths, error codes, configuration gates and
assembly interfaces. Do not rename or reorder ABI fields for appearance. Check
source selection and linkage when replacing a C implementation with Rust.

Prefer borrows and slices where ownership need not transfer. Make allocation,
resource ownership, locking, initialization, teardown and error rollback visible.
Preserve allocation-free and no-panic requirements. Routine input failures need
production error handling, not assertions that disappear in release builds.

Use `Result` and `Option` where appropriate internally, translating them at FFI
boundaries without changing the external return conventions.

## Unsafe code

Use the smallest practical `unsafe` scope. Explain pointer validity, alignment,
lifetimes, aliasing and synchronization with meaningful `SAFETY` comments.
Document caller obligations for public unsafe functions in a `# Safety` section.
Preserve volatile and atomic ordering, IRQ constraints and user-copy behavior.
Do not create references or extend object or lock lifetimes merely to simplify an
unsafe block.

## Formatting a focused change

The explicit formatter configuration is `config/rustfmt.toml`. Use the target's
actual edition and a compatible formatter. The repository's focused helper can
check named canonical Rust files without traversing external module children:

```sh
python3 scripts/check_rust_style.py \
  --rustfmt /absolute/path/to/rustfmt \
  --edition 2021 kernel/rust/numparse.rs
```

The helper is read-only: exit 0 means matching bytes, 1 means a formatting
difference, and 2 means an input or formatter diagnostic. It rejects formatter
warnings. Review its diff and apply only the intended changes. Formatting does
not establish ABI compatibility or runtime behavior.

Validate changed behavior with the applicable existing tests. Record newly
observed results and their exact scope; source inspection or compilation alone
does not prove runtime correctness.

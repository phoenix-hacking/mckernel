.. figure:: docs/mckernel-logo.png

IHK/McKernel is a light-weight multi-kernel operating system designed
for high-end supercomputing. It runs Linux and McKernel, a light-weight
kernel (LWK), side-by-side inside compute nodes and aims at the
following:

-  Provide scalable and consistent execution of large-scale parallel
   scientific applications, but at the same time maintain the ability to
   rapidly adapt to new hardware features and emerging programming
   models
-  Provide efficient memory and device management so that resource
   contention and data movement are minimized at the system level
-  Eliminate OS noise by isolating OS services in Linux and provide
   jitter free execution on the LWK
-  Support the full POSIX/Linux APIs by selectively offloading
   (slow-path) system calls to Linux

Documentation
=============

Documentation is available
`here <https://ihkmckernel.readthedocs.io>`__.

Development entry points
========================

Start with the current source, build definitions and tests.
`Agent instructions <AGENTS.md>`__ describe how to establish a fresh analysis
baseline. The `repository map <docs/development/REPOSITORY-MAP.md>`__ identifies
implementation and test locations, and `Rust style
<docs/development/RUST-STYLE.md>`__ describes source and ABI conventions.

The retained milestones are `M14: compute-kernel cutover <milestones/M14.md>`__
and `M15: custom host/runtime cutover <milestones/M15.md>`__. Their requirements
remain defined; their current assessment is unassessed.

No previous campaign completion or saved-run status is assumed by this checkout.
Newly generated logs and result captures belong outside the tracked source tree
unless their publication is requested.

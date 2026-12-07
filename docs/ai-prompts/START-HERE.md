# Gulf of Mexico — master kickoff

Work in this checkout on maintenance/revival-20261206 (PR #6). Read AGENTS.md, HBSS.md, README.md, docs/UPSTREAM_CONFORMANCE.md and the pinned upstream source first. Upstream: https://github.com/TodePond/GulfOfMexico/blob/cddeef1ae1e43040322a7195e0b39886590a3639/README.md . The implementation is independent; preserve MIT and attribution. Treat the upstream design as the behavioral target, not permission to copy implementation code. Major refactors are authorized when supported by evidence. Preserve tested behavior or document intentional compatibility changes and provide migration. Keep source and data local by default; never auto-email source, alter host clock, use real persistence data in tests, or claim official endorsement. Do not weaken test gates. Work in small commits, report exact tests and remaining gaps. No release, merge, or external publication without explicit approval. Use the existing .venv interpreter.

Execute the phases in order, starting with 01-baseline. Reassess after each phase; do not declare complete conformance from test counts alone.

- [Baseline and compatibility](01-baseline.md)
- [Grammar and rich source](02-grammar.md)
- [Runtime semantics](03-runtime.md)
- [Types and compatibility](04-types.md)
- [IDE and source tooling](05-ide.md)
- [Conformance and release preparation](06-qualification.md)

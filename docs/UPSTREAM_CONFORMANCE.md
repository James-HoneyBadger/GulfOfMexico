# Upstream conformance

Reference: [Lu Wilson / TodePond, Gulf of Mexico (formerly DreamBerd)](https://github.com/TodePond/GulfOfMexico/blob/cddeef1ae1e43040322a7195e0b39886590a3639/README.md).

The upstream text is an informal, satirical design, not a machine-readable specification. This implementation is independent; it does not claim official endorsement. Run `python -m pytest tests/test_dreamb_spec.py` for the executable subset. Passing those tests is not proof of complete conformance.

| Upstream section | Status / remaining work |
| --- | --- |
| Exclamation marks, declarations, arrays | Regression tests cover confidence, mutability and fractional insertion. |
| Immutable data | Local JSON persistence, not worldwide immutable state; current redeclaration behavior differs. |
| Naming | Unicode names supported; punctuation/keyword ambiguity and semantic globals need further qualification. |
| When, lifetimes | Watchers, line/seconds lifetimes and negative hoisting tested; Infinity across runs not implemented for ordinary variables. |
| Loops, booleans, arithmetic, indents | Recursion, three values, spacing and negative indentation covered in existing tests; not exhaustive. |
| Equality, functions, division, strings, interpolation | Existing executable tests; verify additional upstream examples and ambiguous syntax. |
| Types, regular expressions | Ordinary type enforcement is an extension that differs from upstream advisory annotations; generic regex annotations are accepted but not enforced. |
| Previous/current/next | Basic values and promise behavior tested; browser event APIs absent. |
| File structure, exporting | Named sections and import/export implemented; randomized tariff is an approximation, not exact timing/deletion. |
| Classes, class names, time, delete, overloading | Existing tests cover single-instance rule, mutable simulated clock and primitive deletion; additional edge cases remain. |
| Reversing | Local reverse replay semantics; upstream direction reversal needs a dedicated execution-model review. |
| DBX, rich text | Not implemented; requires a markup grammar and a source representation for styled identifiers. |
| Async functions, signals | Cooperative scheduling and nested signal aliases tested; general destructuring is not claimed. |
| SI | Local terminator/bracket/quote insertion; upstream SEMI/SBI/SQMI are the updated names. No automatic external source transmission. |
| Installation, Copilot, ownership, contributing, compiling, highlighting, Vision Pro, edutainment | Project/community or satirical statements; not executable language semantics. |

## Design boundaries

Keep source and persisted values local by default. Do not send source to the author, modify the host system clock, or claim global permanence. Any optional network-backed behavior requires explicit user configuration and consent. Preserve existing extensions where possible, but distinguish them from upstream behavior.

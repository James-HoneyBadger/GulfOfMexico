# Upstream conformance

Reference: [Lu Wilson / TodePond, Gulf of Mexico (formerly DreamBerd)](https://github.com/TodePond/GulfOfMexico/blob/cddeef1ae1e43040322a7195e0b39886590a3639/README.md).

The upstream text is an informal, satirical design, not a machine-readable specification. This implementation is independent; it does not claim official endorsement. Run `python -m pytest tests/test_dreamb_spec.py` for the executable subset. Passing those tests is not proof of complete conformance.

| Upstream section | Evidence (executable tests) | Status / remaining work |
| --- | --- | --- |
| Exclamation marks, declarations, arrays | `spec:TestTerminatorsAndAutoInsertion::test_single_bang`, `::test_multiple_bangs`, `::test_aemi_inserts_missing_terminator`; `spec:TestDeclarationForms::test_const_const_is_immutable`; `spec:TestArraysAndStrings::test_minus_one_indexing` | Covered. |
| Immutable data | `spec:TestDeclarationForms::test_const_const_const_persists`; `persistence:TestStoreOnDisk`, `persistence:TestStoreRobustness` | **Deliberate exception:** local JSON persistence, not worldwide immutable state. Redeclaration behaviour differs. |
| Naming | `spec:TestDeclarationForms::test_any_unicode_name`, `::test_number_as_name`, `::test_overloading_uses_latest`, `::test_more_bangs_win_overloading`; `interp:TestEmojiIdentifiers`, `interp:TestEmojiIdentifiersExtended` | Unicode names supported. Punctuation/keyword ambiguity and semantic globals still need qualification. |
| When, lifetimes | `spec:TestSemantics::test_when_watcher`; `interp:TestLifetimes::test_line_lifetime*`, `::test_temporal_lifetime_with_seconds_suffix`; `interp:TestNegativeLifetimeHoisting`; `interp:TestWhenSemantics` | Watchers and line/seconds lifetimes tested. Infinity across runs is **not** implemented for ordinary variables. |
| Loops, booleans, arithmetic, indents | `interp:TestArithmetic`, `TestLogic`, `TestControlFlow::*`, `TestNegativeIndentation`, `TestFunctions::test_recursive_function`; `spec:TestWhitespaceAndParentheses::*` | Covered; not exhaustive. |
| Equality, functions, division, strings, interpolation | `spec:TestEquality::*`, `spec:TestFunctions::*`, `spec:TestInterpolation::*`, `spec:TestArraysAndStrings::test_quote_count_nesting`; `interp:TestTildeEquality`; `spec:TestSemantics::test_divide_by_zero_is_undefined` | Covered. Division by zero yields `undefined`. |
| Types, regular expressions | `spec:TestTypes::test_generic_regexp_annotation`, `::test_int9_annotation_is_accepted`; `interp:TestTypeAnnotations` | **Extension:** ordinary type enforcement differs from upstream advisory annotations. Generic regex annotations are accepted but not enforced. |
| Previous/current/next | `interp:TestPreviousKeyword::test_previous_returns_prior_value`, `::test_previous_after_single_reassignment`; `spec:TestSemantics::test_current`, `::test_previous_after_postfix`, `::test_await_next_does_not_crash` | Basic values and promise behaviour tested. Browser event APIs absent. |
| File structure, exporting | `interp:TestImportTariff::*` (4 tests incl. `test_import_from_specific_section`) | Named sections and import/export implemented. Randomized tariff is an approximation, not exact timing/deletion. |
| Classes, class names, time, delete, overloading | `spec:TestClasses::test_only_one_instance`, `::test_nested_class_declarations_are_independent`; `interp:TestDelete`, `spec:TestSemantics::test_delete_primitive_value`, `interp:TestVariableOverloading`, `spec:TestReactive::test_date_now_settable` | Single-instance rule, mutable simulated clock and primitive deletion covered. Further edge cases remain. |
| Reversing | `interp:TestReverseBehavior::test_reverse_does_not_stop_following_statements`, `::test_reverse_inside_function_preserves_following_return`, `::test_reverse_in_async_scope_does_not_interrupt_queue`; `interp:TestArithmetic::test_negate_string_reverses` | **Deliberate exception:** local reverse-replay semantics. Upstream direction reversal still needs a dedicated execution-model review. |
| DBX, rich text | none | **Not implemented.** Requires a markup grammar and a styled-identifier source representation. |
| Async functions, signals | `spec:TestReactive::test_async_takes_turns`, `::test_noop_wastes_a_turn`, `::test_signal_split`; `spec:TestNestedSignals`; `interp:TestAsyncInterleaving`; `sched:TestScheduler` | Cooperative scheduling and nested signal aliases tested. General destructuring is not claimed. |
| SI | `spec:TestTerminatorsAndAutoInsertion::test_abi_inserts_missing_brackets`, `::test_aqmi_closes_missing_quote` | **Deliberate exception:** local terminator/bracket/quote insertion; upstream SEMI/SBI/SQMI are the updated names. No automatic external source transmission. |
| Installation, Copilot, ownership, contributing, compiling, highlighting, Vision Pro, edutainment | n/a | Project, community, or satirical statements; not executable language semantics. |

Test-ID legend: `spec:` = `tests/test_dreamb_spec.py`, `interp:` =
`tests/test_interpreter.py`, `persistence:` = `tests/test_persistence.py`,
`sched:` = `tests/test_collections_and_scheduler.py`.

## Verification evidence

Recorded for the v1.3.0 candidate on 2026-12-07 with Python 3.13.7:

| Check | Command | Result |
| --- | --- | --- |
| Test suite | `python -m pytest -q` | 499 passed |
| CI (PR #6, run `47886914347`) | `pytest` on Python 3.11, 3.12, 3.13, 3.14; `ruff`; coverage gate; spec-conformance | all 7 jobs succeeded |
| Lint | `ruff check gulfofmexico/ tests/` | clean |
| Result of running every example | `python -m pytest tests/test_examples.py` | exit 0 for all examples |
| Build | `python -m build` | sdist + wheel produced |
| Metadata | `twine check dist/*` | PASSED for both artifacts |
| Isolated install | fresh venv, `pip install <wheel>`, then `gom --version` and a 2-line program | `gom 1.3.0`, correct output |
| Workflow lint | `actionlint .github/workflows/*.yml` | clean |
| Runtime dependency audit | `pip-audit` on the wheel-only environment | **no third-party runtime dependencies**; only the environment's own `pip` was flagged |
| Secret scan | `git grep` for GitHub/AWS/PyPI token and private-key patterns | no matches |
| IDE | launched with `-o examples/01_hello_world.gom`; Run action executed the file | window renders, console shows program output |

### Unavailable or incomplete checks

- **mypy does not pass.** `mypy` reports 127 errors across 15 files (68 in
  `gulfofmexico/ide/qt_compat.py`, 81 in `gulfofmexico/ide/*` overall, 42 in the
  non-IDE core). mypy is not wired into CI, so the `Typing :: Typed` classifier
  and `[tool.mypy]` configuration are currently unsupported claims.
- **Example outputs are not asserted.** `tests/test_examples.py` checks only the
  exit code. `examples/04_operators.gom` lines 9–13 and
  `examples/09_strings.gom` line 29 print the first operand only, because a
  single space parses as a call (`print 3 + 4` is `print(3) + 4` per §1.4).
  The language behaviour matches the documented rule; the examples contradict it.
- `pip-audit` covered installed packages only. Dependencies declared in
  `poetry.lock` but absent from the environment were not audited.


## Design boundaries

Keep source and persisted values local by default. Do not send source to the author, modify the host system clock, or claim global permanence. Any optional network-backed behavior requires explicit user configuration and consent. Preserve existing extensions where possible, but distinguish them from upstream behavior.

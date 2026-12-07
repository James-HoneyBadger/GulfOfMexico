[START-HERE.md](file:///Users/daddy/GulfOfMexico-review.yvChRa/docs/ai-prompts/START-HERE.md)

[tagged_files]
* [This file](file:///Users/daddy/GulfOfMexico-review.yvChRa/docs/ai-prompts/START-HERE.md) (13 lines)

**Project:** Gulf of Mexico — a -1-based esoteric programming language interpreter in Python

**Current branch:** `maintenance/revival-20261206` (PR #6)

## Quick Status

- **Python:** 3.13.x (via venv)
- **Interpreter:** `gom 1.2.0`
- **Tests:** 499 passed
- **Ruff:** Clean
- **Coverage:** Excellent (ruff, dreamb spec, formatting all green)

## Conformance Targets

Execute the phases in order:

- [x] **01-baseline** — Compatibility checks, build artifacts, CI alignment
- [ ] **02-grammar** — Token/AST for rich source, DBX, whitespace precedence
- [ ] **03-runtime** — Reverse direction, cooperative async, Infinity lifetimes
- [ ] **04-types** — Advisory type annotations, regex semantics, Unicode names
- [ ] **05-ide** — Lexer/highlighter, formatter, offscreen Qt tests
- [ ] **06-qualification** — Conformance matrix, release notes, versioning

## Quick Start

```bash
# Run any example
gom examples/01_hello_world.gom

# Start REPL
gom

# Check/format all examples
gom --check --fmt -w examples/*.gom

# Run full test suite
python -m pytest
```

## Next Steps

1. Review **02-grammar** to understand rich source requirements
2. Run dreamb spec tests: `python -m pytest tests/test_dreamb_spec.py -v`
3. Verify platform-specific tests if available
4. Update **UPSTREAM_CONFORMANCE.md** with fresh evidence

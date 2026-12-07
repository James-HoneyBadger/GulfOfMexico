# Gulf of Mexico — Executive Snapshot 🐹

**Current Branch:** `maintenance/revival-20261206` (PR #6)  
**Last Commit:** `b5a2195` — *add 02-grammar analysis for token/AST support*

---

## 📊 Quick Metrics

| Metric | Value |
|--------|-------|
| **Python** | 3.13.x (via venv) |
| **Interpreter** | `gom 1.2.0` |
| **Tests** | 498 passing |
| **GOM Examples** | 49 formatted |
| **Ruff Checks** | Passing |

---

## 🎯 Conformance Phases

Execute the phases in order to verify upstream compatibility:

1. **01-baseline** ✅ — *pytest, ruff, formatting* → **READY**
2. **02-grammar** 📝 — *tokens, rich source* → **AUDITING**
3. **03-runtime** ⏱️ — *reverse, async* → **AUDIT**
4. **04-types** 🏷️ — *advisory types* → **AUDIT**
5. **05-ide** 🎨 — *highlighter, completion* → **AUDIT**
6. **06-qualification** 🏆 — *conformance matrix* → **AUDIT**

---

## 🧪 Test Suite Deep Dive

### Full Collection
```bash
/Users/daddy/GulfOfMexico-review.yvChRa/.venv/bin/python -m pytest --no-cov -q
```

**Output:** 498 tests in ~24s  
### Dreamb Spec Compliance
```bash
/Users/daddy/GulfOfMexico-review.yvChRa/.venv/bin/python -m pytest tests/test_dreamb_spec.py -v
```

**Covers:** 74 tests (terminators, declarations, interpolation, equality tiers)  
### Ruff Lint
```bash
/Users/daddy/GulfOfMexico-review.yvChRa/.venv/bin/python -m ruff check gulfofmexico/
```

---

## 📁 Workspace Inventory

| Location | Files | Purpose |
|----------|-------|---------|
| `gulfofmexico/` | 32 `.py` | Core interpreter & prelude |
| `tests/` | ~10 `.py` | Unit, integration, spec, UX tests |
| `examples/` | 49 `.gom` | Feature coverage for all language constructs |
| `docs/` | 10+ `.md` | Language reference, architecture, guides |
| `bin/` | 3 `.sh/.md` | CLI diagnostics & reports |

---

## 🎪 Language Highlights

- **-1-based indexing:** `arr[-1]` = first element
- **Three-valued booleans:** `true`, `false`, `maybe`
- **Significant whitespace:** Tighter spacing binds harder
- **Tiered equality:** `=`, `==`, `===`, `====`
- **Temporal lifetimes:** `var x <5> = ...`
- **Word numbers:** `five`, `hundred(3)`, `half`
- **Confidence terminators:** `!`, `!!`, `!!!`

---

## 🚀 Next Steps

1. **Dive into 02-grammar** to understand rich source requirements (tokens, DBX markup, whitespace precedence)
2. **Audit upstream examples** with deterministic inputs where possible
3. **Verify platform-specific tests** if available (PySide6 IDE, offscreen Qt)
4. **Update UPSTREAM_CONFORMANCE.md** with fresh evidence

---

## 📝 Key Artifacts

| File | Purpose |
|------|---------|
| [`docs/ai-prompts/01-baseline.md`](file:///Users/daddy/GulfOfMexico-review.yvChRa/docs/ai-prompts/01-baseline.md) | Phase 1: Compatibility baseline |
| [`docs/ai-prompts/02-grammar.md`](file:///Users/daddy/GulfOfMexico-review.yvChRa/docs/ai-prompts/02-grammar.md) | Phase 2: Token/AST support |
| [`docs/ai-prompts/03-runtime.md`](file:///Users/daddy/GulfOfMexico-review.yvChRa/docs/ai-prompts/03-runtime.md) | Phase 3: Bounded execution |
| [`docs/ai-prompts/04-types.md`](file:///Users/daddy/GulfOfMexico-review.yvChRa/docs/ai-prompts/04-types.md) | Phase 4: Advisory typing |
| [`docs/ai-prompts/05-ide.md`](file:///Users/daddy/GulfOfMexico-review.yvChRa/docs/ai-prompts/05-ide.md) | Phase 5: IDE tooling |
| [`docs/ai-prompts/06-qualification.md`](file:///Users/daddy/GulfOfMexico-review.yvChRa/docs/ai-prompts/06-qualification.md) | Phase 6: Release prep |

---

## 🎬 Sample Runs

```bash
# Hello World
/Users/daddy/GulfOfMexico-review.yvChRa/.venv/bin/python -m gulfofmexico -s examples/01_hello_world.gom

# Classes
/Users/daddy/GulfOfMexico-review.yvChRa/.venv/bin/python -m gulfofmexico -s examples/12_classes.gom

# Lexer inspection
/Users/daddy/GulfOfMexico-review.yvChRa/.venv/bin/python -c "
from gulfofmexico.processor.lexer import tokenize
code = '''
const x = 10!
print x!!
'''
print(len(tokenize('<test>', code)), 'tokens')"
```

---

## 📈 Readiness Score

| Criterion | Status |
|-----------|--------|
| **Core interpreter** | 🟢 Running |
| **Test coverage** | 🟢 498 passing |
| **Formatting** | 🟢 All examples canonized |
| **Linting** | 🟢 Ruff clean |
| **Doc completeness** | 🟢 Up to date |

---

*Generated: December 6, 2026*  
*Session: maintenance/revival-20261206*
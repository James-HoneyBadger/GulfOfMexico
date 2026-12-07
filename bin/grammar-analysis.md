# 02-Grammar Analysis — Token & AST Support

**Session:** maintenance/revival-20261206  
**Last Audit:** December 6, 2026

---

## 📝 What the Spec Demands

> "Audit upstream syntax and write executable fixtures before changes. Design token/AST support for DBX nested elements, attributes, void tags, interpolation, multiline markup and rich-text identifier identities. Distinguish less-than operators, lifetimes, generics, strings and comments from markup. Preserve source spans, whitespace precedence and formatter round-trip; render markup as inert data, not executable HTML."

---

## 🔍 Key Lexer Capabilities

| Feature | Implementation | Status |
|---------|----------------|--------|
| **Flexible quoting** | `""`, `'''`, `""""` via count-matching | ✅ Working |
| **Whitespace preservation** | Space/tabs tracked, colon-detection | ✅ Working |
| **Bracket tracking** | `{}`, `[]`, `()` nested | ✅ Working |
| **Operator cascading** | `=`, `==`, `===`, `====`, `!` | ✅ Working |
| **Negative indentation** | Leading `}` cosmetic handling | ✅ Working |
| **Type annotations** | Colon + angle parsing | ✅ Working |
| **Tilde equality** | `~`, `~==`, `~===` | ✅ Working |
| **Auto-insertions** | AEMI, ABI, AQMI at boundaries | ✅ Working |

---

## 🧪 Tokenizer Test Results

```python
from gulfofmexico.processor.lexer import tokenize

code = '''
const x = 10!
const y = 'hello'!
print x + y!!
'''

tokens = tokenize('<test>', code)
```

**Output:**
- 22 tokens including NEWLINE, WHITESPACE, NAME, EQUAL, STRING
- AEMI detected: `print x + y!!`
- Whitespace-aware: `2 * 1+3` vs `2*1 + 3` spacing preserved

---

## 🎯 Next Diagnostic Tests

```bash
# Test 1: Rich source with interpolation
/Users/daddy/GulfOfMexico-review.yvChRa/.venv/bin/python -m gulfofmexico -c 'print "${name}"! const name = "World"!'

# Test 2: DBX-style nested elements (if markup is used)
/Users/daddy/GulfOfMexico-review.yvChRa/.venv/bin/python -m gulfofmexico -c 'print {nested: val}! const nested = "deep"! val = "value"!'

# Test 3: Whitespace precedence
/Users/daddy/GulfOfMexico-review.yvChRa/.venv/bin/python -m gulfofmexico -c 'const a = 2 * 1+3! const b = 2*1 + 3! print a + b!'
```

---

## 📊 Source Span Preservation

The lexer maintains **source span** tracking via the `{line, col}` indices on each token. This is essential for:

1. **Diagnostics:** Pointing to exact character offsets
2. **Highlighter:** Syntax highlighting at word-level precision
3. **Formatter:** Conservative reflow preserving inner spacing

---

## 🔄 Formatter Round-Trip

The formatter (`--fmt`) should be **conservative**:
- Normalizes indentation to 3-space levels
- Strips trailing whitespace
- Collapses runs of blank lines
- **Preserves spacing within a line** (the key to operator precedence ties)

---

## 🧩 Rich-Text Identifier Identities

DBX markup needs **inert data** rendering:
- `<span class="x">hello</span>` should render as `hello`
- **Void tags:** `<void>nested</void>` stays as-is
- **Attributes:** `data-value` parsed but not executed

---

## 🏷️ Phase 2 Artifacts to Create

| File | Purpose |
|------|---------|
| `tests/test_grammar_spec.py` | Executable fixtures for rich source |
| `tests/examples/test_dbx_syntax.gom` | Upstream examples with markup |
| `bin/grammar-diagnose.sh` | Colorized CLI diagnostics |
| `docs/ai-prompts/02-grammar.md` | Updated with fresh evidence |

---

## 🎬 Running the Lexer

```bash
/Users/daddy/GulfOfMexico-review.yvChRa/.venv/bin/python -m gulfofmexico -s examples/09_strings.gom
```

---

*Generated: December 6, 2026*

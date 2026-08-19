# Primepower

**A visual computational-mathematics workbench for recursive prime-exponent notation.**

[![Explore the first million integers](https://img.shields.io/badge/explore-1%20to%201%2C000%2C000-b7ed67?style=for-the-badge)](https://idltd.github.io/primepower/)
[![Tests](https://img.shields.io/badge/tests-36%20passing-57d8d0)](#development)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-ffc65c)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-b69cff)](LICENSE)

Primepower represents a positive integer by its prime exponents, then represents
those exponents in exactly the same way, recursively. It turns factorisation
into a tree and counting into a walk through a space of changing shapes.

**[Open the live visual explorer →](https://idltd.github.io/primepower/)**

![Primepower visual explorer showing 72, its recursive exponent tree, carry spectrum, and counting timeline](docs/assets/explorer.png)

## The notation

After the initial `0`, columns correspond to the primes `2, 3, 5, 7, …`.
An occupied column is `1`; if its exponent is greater than one, that exponent's
own representation follows in parentheses.

| Integer | Factorisation | Flat | Fully recursive |
|---:|---|---|---|
| 2 | `2` | `01` | `01` |
| 3 | `3` | `001` | `001` |
| 4 | `2²` | `02` | `01(01)` |
| 16 | `2⁴ = 2^(2²)` | `04` | `01(01(01))` |
| 72 | `2³ × 3²` | `032` | `01(001)1(01)` |

The mathematical tree is kept separate from this rendering, so alternative
notations can be tested without changing the representation itself.

Flat exponents from 0 through 9 retain the original one-character notation.
An exponent of 10 or more is one bracketed column token: `2^10 = 0[10]`, not
the ambiguous `010`. The explorer also displays columns as separate labelled
cells, so textual character width is never mistaken for prime-column position.

## The surprising counting interpretation

When counting from `n` to `n + 1`, the exponent `vₚ(n + 1)` is exactly the
length of the carry in ordinary base `p`.

For example:

```text
71 → 72       72 = 2³ × 3²
```

Adding one to 71 carries three places in base 2 and two places in base 3. The
base-prime representation of the result is therefore the simultaneous carry
spectrum across every prime-number base.

That gives structural measurements operational meanings:

- outer prime support = number of bases carrying at once;
- sum of exponents = total carry load;
- largest exponent = longest individual carry;
- recursive height = structure of the carry lengths themselves.

## Visual explorer

The browser interface is designed for rapid human pattern finding rather than
as a fixed report. Views are linked: selecting a number in one place updates
the others.

- Inspect flat and recursive notation, factorisation, tree, height and DAG size.
- Step with the keyboard or previous/next controls.
- See the carry spectrum for every counting step.
- Pan and zoom through the first million integers.
- Colour the counting timeline by shape, height, support or node count.
- Change the lower timeline bars independently.
- Switch structural distribution metrics immediately.
- Vary transition-network density and labels.
- Click graph nodes to inspect representative numbers.
- Compare two numbers, their sum and their product.
- Bookmark a focus using a URL such as `#n=630772`.

The GitHub Pages build carries a compact four-byte structural record for every
integer from 1 to 1,000,000. It runs entirely in the browser—no account, API or
backend.

## Things found so far

These are experimental results over `1 ≤ n ≤ 1,000,000`, not claims that the
representation must contain a profound hidden law.

- Only eight numbers reach recursive height 4: `65536 × {1,3,5,…,15}`.
- Prime `999983` occupies 78,498 columns but has only two tree nodes: positional
  width and structural complexity are almost unrelated.
- The longest identical-shape run has six consecutive integers, 630772–630777.
  Squares and cubes can share a shape because exponents 2 and 3 are both prime-shaped.
- Counting replaces every labelled outer prime support at every step because
  consecutive integers are coprime, yet 9.667% of steps preserve the complete
  unlabelled tree shape.
- The deepest carry is `524287 → 524288 = 2¹⁹`.
- Eight steps carry simultaneously in seven different prime bases.
- Current unlabelled shape predicts the next shape only weakly: 23.99% modal
  accuracy against a 20.99% unconditional baseline.

Every result, definition, tested range and counterexample attempt is recorded in
[FINDINGS.md](FINDINGS.md) and [CONJECTURES.md](CONJECTURES.md).

## Number dossiers and unevaluated history

Primepower distinguishes a number from the dossier of representations and
histories attached to it:

```text
construction expression → exact evaluation → normalized base-prime tree
```

Thus `4 × 4` and `15 + 1` retain different construction histories while sharing
the value 16 and the same normalized tree. Fractions remain exact. Literal
division by zero remains an undefined expression node and is never silently
cancelled.

## Run locally

On Windows:

```powershell
.\explorer.ps1
```

Open <http://127.0.0.1:8765> after the structural arrays load (normally 30–45
seconds).

Or serve the static Pages build directly:

```powershell
cd web
py -m http.server 8080
```

Open `http://127.0.0.1:8080/?static=1`.

## Reproduce the experiments

```powershell
$env:PYTHONPATH = "src"

py scripts/analyze_million.py  --limit 1000000 --output results/million
py scripts/analyze_counting.py --limit 1000000 --output results/counting
py scripts/analyze_carries.py  --limit 1000000 --output results/carries
py scripts/build_pages.py
```

Generated datasets:

| Artifact | Contents |
|---|---|
| `results/million/metrics.csv.gz` | One structural-metric row per integer |
| `results/counting/successor_transitions.csv.gz` | Every `n → n+1` transition |
| `results/carries/carry_spectra.csv.gz` | Every prime-base carry spectrum |
| `web/data/timeline.bin` | Four-byte browser record per integer |

The complete million-range census plus 16 million anchored addition transitions
runs in several minutes on ordinary desktop Python. Compact typed arrays keep
the working set around 100 MiB; Python CPU time is the current scaling limit.

## Architecture

```text
src/primepower/
  model.py          immutable recursive representation; encode/decode
  render.py         replaceable text and Graphviz renderers
  analysis.py       sieve-backed million-range structural measurements
  counting.py       successor carry-spectrum interpretation
  expressions.py    inert expressions, exact evaluation and dossiers

scripts/
  explorer_server.py    local API and static-file server
  analyze_*.py          reproducible experiments
  build_pages.py        compact GitHub Pages data builder

web/
  index.html / app.js   linked visual explorer
  static.js             browser-only million-number data adapter
  data/                 compact generated Pages payload
```

## Development

```powershell
py -m pytest -q
```

The current suite has 36 tests covering round trips through 100, notation,
structural metrics, carry identities, expression histories, exact fractions and
division-by-zero preservation.

Contributions are welcome, particularly new visual encodings, transparent
pattern-discovery experiments, performance improvements, and counterexamples to
recorded conjectures. Please keep exact identities, finite observations,
correlations and conjectures clearly distinguished.

## Research status

This is an exploratory computational-mathematics project. Similarities to prime
exponent vectors, hereditary prime representations, rooted integer trees,
Matula-style constructions and term rewriting are being investigated, but
equivalence is not assumed. The implementation follows the stated representation
first and treats attractive patterns sceptically.

## License

[MIT](LICENSE) © 2026 idltd.

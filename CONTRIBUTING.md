# Contributing

Primepower is an experimental mathematics project. Contributions are welcome,
especially visual encodings, reproducible experiments, performance work, and
counterexamples.

Please:

1. Preserve the separation between the mathematical tree and its rendering.
2. Add tests for representation or arithmetic changes.
3. Record reproducible discoveries in `FINDINGS.md`.
4. Record conjectures—including falsified ones—in `CONJECTURES.md`.
5. Label exact identities, finite observations, statistical correlations, and
   conjectures separately.
6. Do not silently normalize away expression history or domain conditions.

Run the test suite before submitting a change:

```powershell
py -m pytest -q
```

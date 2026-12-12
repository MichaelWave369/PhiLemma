# ΦLemma — Operation First Proof

**R0.1 candidate** · PHI369 Labs

Compile mathematics. Link knowledge. Verify claims against a small, explicit proof calculus.

PhiLemma is a local-first compiler for exact polynomial equalities over the rational numbers. Its first consumer is an Altermath-oriented example module (no existing Altermath repository changes). A separate certificate checker verifies the search engine's output, and package replay does not call proof search. This is a limited mathematical engine, not a general theorem prover.

## Quick start

Python 3.10+; no runtime dependencies. From the repository root:

```sh
python -m unittest discover -s tests -v
python -m philemma build examples/altermath.philem -o altermath.package.json
python -m philemma verify altermath.package.json --source examples/altermath.philem
python -m philemma impact examples/altermath.philem decimal_scale
```

Files are never overwritten by the CLI: choose a fresh output path on subsequent builds. Optional installation: `python -m pip install .`.

## Source format

A `.philem` file is strict JSON; equations are two expression strings, never executable code.

```json
{
  "schema": "philemma.source.v1",
  "module": "Mirror",
  "variables": ["x", "y"],
  "lemmas": [
    {
      "id": "reflect",
      "assumptions": [["x", "y"]],
      "claim": ["-x", "-y"],
      "depends_on": []
    }
  ]
}
```

Supported notation: declared variables, integer literals, unary signs, addition, subtraction, multiplication, division by a nonzero rational constant and bounded nonnegative integer powers (Python-style `**`). For decimal scaling, use integer powers of ten and exact fractions rather than floating point.

## Compiler pipeline

1. Strict source parsing and variable/domain validation.
2. Exact polynomial normalization with rational coefficients.
3. Dependency DAG validation, topological linking, assumption compatibility.
4. Certificate synthesis via Gaussian elimination in monomial-coefficient space.
5. Bounded exact rational counterexample search.
6. Certificate and witness checking by a separate kernel module.
7. Deterministic, SHA-256-linked package and replay.
8. Transitive impact analysis for changed lemma IDs.

The kernel checks whether the claim polynomial is exactly a rational linear combination of the declared premise polynomials. Zero polynomial identities need no assumptions. A dependency can be used only if its proof has been replayed and its normalized assumptions are all present in the consumer context. Premise order is declared assumptions followed by linked dependency claims; the certificate contains one coefficient per premise.

| Status | Meaning |
|---|---|
| verified | Unconditional polynomial identity |
| conditional | Checked proof under explicit equality assumptions; existence of satisfying assignments is not established |
| refuted | Exact rational witness satisfies assumptions and falsifies claim |
| unresolved | No proof or witness found within this fragment/search budget |
| blocked | Dependency is nonverified or requires missing assumptions |

`build` and `verify` return 0 when every receipt is verified or conditional, 2 for a valid package containing nonverified work, and 1 for errors. `impact` returns the named lemma and its transitive dependents; it is not yet an incremental build cache.

## Altermath examples

Nine lemmas cover mirroring, decimal scaling, scalar additivity, reconstruction, recursive expansion, reflection, projection linearity and dependent composition. The research fixture deliberately includes a false identity, a valid statement outside the proof fragment, and blocked dependency cases.

```sh
python -m philemma build examples/research.philem -o research.package.json
```

Expected exit 2, not a failed compiler.

## Trust boundary

The checker and exact arithmetic parser are trusted application code. It is independent of the search routine, not an independently audited formal kernel. Package digests detect changes but are not signatures; replay with `--source` binds results to a caller-selected source. Bounds on input, degree, polynomial size and witness search limit work; this is not a hostile multi-tenant sandbox.

R0.1 deliberately does not claim complete polynomial-ideal reasoning, general proof synthesis, arbitrary real-valued functions, inequalities, Lean integration, SQLite caching, cross-repository integrations or independent release verification. See [the build receipt](docs/FIRST_PROOF.md) and [the architecture](docs/ARCHITECTURE.md).

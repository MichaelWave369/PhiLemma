# First Proof architecture

## Controlling intent

Conversation proposal: ΦLemma, a mathematical compiler and independent proof-checking layer; Altermath is the first intended consumer. R0.1 is a bounded candidate selected by the builder, not a comprehensive frozen specification. No change to Altermath itself.

## Nine subsystem roadmap

| ID | Intended pass | R0.1 |
|---|---|---|
| Φ01 | Lexing | Python AST parses constrained arithmetic |
| Φ02 | Parsing | Strict JSON module and equations |
| Φ03 | Semantics | Rational polynomial domain, declared names, equality assumptions |
| Φ04 | IR | Sparse monomial vectors with exact rational coefficients |
| Φ05 | Dependencies | DAG, premise compatibility, impact traversal |
| Φ06 | Synthesis | Rational linear combinations of premise polynomials |
| Φ07 | Falsification | Bounded rational enumeration; exact witness checking |
| Φ08 | Verification | Separate replay module; no search invocation |
| Φ09 | Linker | Versioned deterministic JSON receipts and hashes |

## Mathematical scope

For polynomial equality L = R, normalize to p = L − R. A certificate for claim q = 0 under premises p_i = 0 is a vector of rational constants c_i such that q = Σ c_i p_i as polynomial identities. This suffices for implication under any assignment satisfying the premises. It does not decide general implication: for example x = y entails x² = y² but the latter need not be a constant-coefficient linear combination of x − y. Counterexample checks evaluate the exact assignment against every explicit assumption. Absence of a witness does not establish truth.

Dependencies are checked in topological order; a conditional dependency is admissible only when every normalized assumption is present in the caller. This conservative rule is sufficient, not necessary. A receipt always preserves its explicit assumptions even when some are unused or inconsistent. An unconditional result requires an empty assumption list. No inference about satisfiability is made.

Hashes bind the source, theorem statement, dependency receipts and package. They do not attest authorship. Replay validates structure, context, each claimed certificate and each witness. An unresolved receipt makes no proof claim.

## Next milestones

- R0.2: polynomial-multiplier certificates, substitution, bounded proof minimization, richer transforms.
- R0.3: persistent dependency registry, incremental invalidation, cross-module packages and import contracts.
- R0.4: pinned Lean backend and axiom audit; independently verified equivalence between source and backend encoding.
- R0.5: Altermath/PhiEpisteme interop, proposal-only model-assisted proof search.
- Later: recursive formations, reconstruction and higher-dimensional transforms subject to proof obligations.

# Operation First Proof — R0.1 implementation receipt

**Authority:** Michael Wave's request to build PhiLemma in the newly created repository. Controlling intent: the conversation's PhiLemma and Altermath compiler proposal. No separately versioned specification or independent verification available.

**Milestone:** bounded runnable compiler and review candidate. Existing remote repository was empty. No production release or merge authorization inferred.

| Requirement | Implementation | Local evidence |
|---|---|---|
| PL-01 strict source, typed domain | algebra.py, compiler.py | malformed expressions, duplicate IDs/JSON, exact rational tests |
| PL-02 normalization, proof search | algebra.py, search.py | nine Altermath fixtures |
| PL-03 linking and assumptions | compiler.py | dependency use, cycle, unknown ID, missing assumption, impact |
| PL-04 check proof and witness | kernel.py | tampered proof/witness and status tests |
| PL-05 deterministic package replay | compiler.py | determinism, replay without search, hash and source checks |
| PL-06 explicit epistemic statuses | compiler.py | positive and negative fixture outcomes |
| PL-07 CLI and reproducibility | __main__.py, ci.yml | local build, verify, impact; four-platform/version CI matrix configured |

**Bounded design decisions:** Python standard library instead of proposed Rust/SQLite/Lean for a dependency-free first executable (those integrations are deferred, not claimed). JSON rather than custom DSL. Rational polynomial equalities and constant-coefficient certificates rather than a general mathematical compiler. No external model or service is needed. No actual Altermath source was imported. These choices are milestone boundaries, not changes to the long-term vision.

## Local implementation checks

Environment: Linux, Python 3.12.16. Commands from repository root:

- `python -m unittest discover -s tests -v`: **20/20 passed**.
- Altermath build and replay with expected source: **5 verified, 4 conditional**, exit 0. Package SHA-256 `e61dc404f1ab548675a2dd9b358ea82f458f615921a38b59094d5083f2fa3f2c`.
- Research build: **1 conditional, 1 refuted, 1 unresolved, 2 blocked**, expected exit 2. Package SHA-256 `88c7220cffb76f32c8aa88b349932b0111d0b8f332449a67b06ff5ad5d5c45da`.
- Impact on decimal_scale: decimal_scale, mirror_scale.

The implementation test log is included in docs/local-tests.txt. These are builder-authored checks, not independent verification.

## Wayne Rider handoff

Candidate identity: review branch commit/tree (Git provides immutable hashes). Prior baseline: empty repository, initialized with a README. No mocks or simulated proof statuses; search, checking, replay and examples execute. Deferred: formal backend, actual Altermath adapter, persistent caching, general theorem proving, resource hardening, independent audit. No cross-repository changes.

Suggested independent checks: replay both example modules on WaveLab, construct independently authored certificates and invalid witnesses, fuzz malformed input and resource bounds, compare polynomial identities with an independently implemented algebra system, inspect assumptions/links, and inspect exact CI head. Release authority remains with Michael Wave.

# Voracity V1: find the parts hidden in a mixture

**For mathematical review:** the [method and algorithm breakdown](MATHEMATICAL_METHOD.md)
provides the full derivation, exact pseudocode, source mapping, numerical
contracts, complexity, benchmark interpretation and reproducible counterexamples.

**Yes, this prototype beats a defined vanilla greedy search on a toy problem.**
Across 140 planted mixtures, Voracity finds the complete correct set of parts
in 120 cases; greedy does so in 40. It improves both reconstruction accuracy
and component recall in 80 cases, ties in 60, and loses in none. It costs more
time than greedy. A stronger pair-search finds all 140, so this is a measured
tradeoff, not a claim that Voracity beats every existing search algorithm.

Read the full [results and timing table](RESULTS.md). The project remains
public-data-first, but **these particular signals are synthetic**. They are
not new biochar measurements, concentration mixtures, or a discovery about
phosphorus. This Python prototype is not the native GIGI measurement-design
endpoint; it tests the structural-search idea before an engine port.

## In plain English

Imagine two nearly identical patterns. Most of each pattern describes the same
thing, but their small difference carries the information you need. Searching
for the best-looking single pattern can choose an attractive partial match and
use up the room needed for the correct pair.

Voracity first finds related patterns and separates their shared and differing
directions. It preserves the small difference, proposes searching the related
parts together, and checks the completed answer against the ordinary greedy
answer. Everything uses the same data, number of allowed parts, and error
measure. It also keeps the unexplained remainder and labels it for review.

![Shared and difference directions](decomposition.svg)

The small difference is not discarded just because it has low variance. The
groups are discovered from the supplied dictionary, not provided as answer
labels. Learning that dictionary from arbitrary raw measurements is a separate,
unimplemented capability.

## What the code actually does

Given unit-normalized dictionary columns D and observed vector y, a support S
is scored by joint least squares:

```math
L(S)=\min_a\|y-D_Sa\|_2^2,\qquad |S|\leq k.
```

The baseline is forward orthogonal least squares (OLS): try every possible next
atom, refit all selected coefficients, and take the greatest reduction in L.
It is already geometric. OMP, which selects by residual correlation before
refitting, is also included as a standard comparator.

Voracity adds these steps:

1. Connect atoms when their absolute cosine similarity is at least 0.90.
2. Decompose graph edges and feasible connected components by SVD. Keep all
   directions above the 1e-12 numerical cutoff. Record the basis, atom
   coordinates, rank, singular values and reconstruction error.
3. For a group G with orthonormal basis Q, calculate

   ```math
   E_G=\|Q_G^Ty\|^2,\qquad M_G=\sum_{j\in G}(d_j^Ty)^2.
   ```

   If E_G exceeds M_G by the declared tolerance, route that group to joint
   search. This detects complementary span coverage in these fixtures; it is
   not a general definition of synergy or statistical independence.
4. Begin with the whole group, then complete its support using ordinary OLS
   within the same atom budget. All coefficients are jointly refitted.
5. Compare completed structural proposals with the completed greedy answer:

   ```math
   S_V=\arg\min_{S\in\{S_{greedy}\}\cup\mathcal S_{struct}}L(S).
   ```

   With exact scores this cannot worsen observed reconstruction loss; the
   code allows the documented floating-point tolerance. It does not guarantee
   better latent truth, clean-signal accuracy or support identity in general.
6. Return the selected parts, coefficients, residual, component audits and
   search trace. A residual larger than the supplied noise bound is marked
   `unresolved_residual`. It is retained, not silently discarded as noise.

The original per-atom-gain block-pursuit prototype remains a comparator. It
fails the same hard fixtures as greedy. Geometry alone is not enough; the
decision rule must use the jointly useful pieces.

This is related to established block sparse recovery, not a claim of new
mathematics. See [Eldar, Kuppinger and Bolcskei](https://arxiv.org/abs/0906.3173)
and [Dai and Milenkovic](https://arxiv.org/abs/0803.0811). Their recovery theorems
are not asserted for this implementation or these highly coherent dictionaries.

## Reproduce from a clean checkout

Requirements: Git, Python **3.12**, and about 100 MB for the environment. No
GIGI server, Rust build, API key, database, network dataset download or lab data
is needed after dependency installation. The repository contains the exact
input arrays as a compressed NumPy archive, loaded with `allow_pickle=False`.

```powershell
git clone --branch feat/voracity-structural-search https://github.com/nurdymuny/gigi-biochar.git
cd gigi-biochar
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r experiments/voracity_search/requirements.txt
.\.venv\Scripts\python.exe -m unittest experiments.voracity_search.test_search -v
.\.venv\Scripts\python.exe -m experiments.voracity_search.verify
.\.venv\Scripts\python.exe -m experiments.voracity_search.mutations --output build/voracity-mutations
.\.venv\Scripts\python.exe -m experiments.voracity_search.verify --benchmark-output build/voracity-replay.json
.\.venv\Scripts\python.exe -m experiments.voracity_search.report --results build/voracity-replay.json --output build/voracity-report
```

On Linux/macOS, use `python3.12 -m venv .venv` and replace the Windows Python
path with `.venv/bin/python`. The same module commands apply. Output paths
for mutation runs and timing JSON must be new: use a new filename/directory
for another run. No command deletes an earlier result.

Expected checks: **12 tests pass**, **5 real removals caught**, and portable
replay verifies **140 problems / 840 method outcomes**. The two unchanged/restored
mutation runs must pass; each removal must produce exactly one assertion
failure and no exception. The mutation runner works only in a temporary copy.

`verify` uses the archived arrays and independently recomputes all supports,
scores, OLS/OMP references and SciPy refits. It validates input/source/receipt
hashes, checks the baseline safeguard and reports the preserved boundary loss.
`--benchmark-output` adds five shuffled timed calls per case and method on your
machine. Expect the same quality results within tolerance, **not identical
wall-clock times**. Total runtime is usually a few minutes or less.

All six methods get the same input arrays and atom budget. None receives the
true coefficients or support. Array generation and scoring are outside timing
for every method. Decomposition, discovery, native-coordinate audits, baseline
generation and search are inside each timed call. Timings use a warmed process
and single-thread BLAS, with no per-problem cache reused between calls.

## Audit trail and source map

| File | Role |
|---|---|
| [PROTOCOL.md](PROTOCOL.md) | Fixed question, cohort, metric definitions and controls |
| [freeze.json](freeze.json) | Original pre-score source and fixture fingerprints |
| [portability_amendment.json](portability_amendment.json) | Explicit post-score OMP tie-handling repair; no Voracity or fixture tuning |
| [algorithm.py](algorithm.py) | Reusable `Problem`/`solve`, decomposition, routing, pursuit and safeguards |
| [fixtures.py](fixtures.py) | Seven planted families, 20 fixed seeds each |
| [reference.py](reference.py) | Independent SciPy exhaustive and singleton references |
| [test_search.py](test_search.py) | Analytic and structural controls, separate development seeds |
| [mutations.py](mutations.py) | Five actual executable source removals in temporary copies |
| [run.py](run.py) | Original cohort generation, freeze validation and full timing run |
| [verify.py](verify.py) | Portable exact-input replay, independent scoring and optional timings |
| [evidence/inputs.npz](evidence/inputs.npz) | Exact matrices, observations and scorer-only truth arrays |
| [evidence/first-run/results.json](evidence/first-run/results.json) | Unmodified initial results before the OMP tie correction |
| [evidence/portable-run/results.json](evidence/portable-run/results.json) | Canonical full rerun after the correction |
| [evidence/portable-mutations/summary.json](evidence/portable-mutations/summary.json) | Canonical source-removal receipts; text logs beside it |
| [evidence_manifest.json](evidence_manifest.json) | Raw evidence and archive hashes |
| [report.py](report.py) | Tables and scientific figures generated from recorded numbers |

The original generator can be rerun with
`python -m experiments.voracity_search.run --output build/voracity-generated`.
It demands bit-identical regenerated inputs to the original freeze. Random QR
factorization may differ in final bits across BLAS builds; **use portable
`verify --benchmark-output` if that strict check fails**. Do not relax the hash
check or replace the freeze. `package_inputs.py` was the one-time archival
helper; readers do not need to run it or create a new freeze.

## What remains outside this result

The seven families are deliberate mechanisms and controls, with repeated
rotations/permutations and optional noise. This is not a broad external dataset
competition. Precision and recall happen to coincide because all selected
supports have the same size as the truth. Numerical rank and exact duplicate
atom warnings do not establish global sparse identifiability.

The declared below-threshold family loses to stronger search in all 20 cases.
That boundary stays in the headline denominator. The unresolved residual route
does not yet trigger a broader search. Dictionary learning, nonlinear and
overlapping hierarchies, noise-model estimation, continuous streaming updates,
native engine integration, persistence and actual chemical validation are not
claimed here. D0 and C0-C2 remain unchanged.

Code is covered by the repository's PolyForm Noncommercial license; new prose
and figures by CC BY-NC 4.0. See the repository license files for exact terms.

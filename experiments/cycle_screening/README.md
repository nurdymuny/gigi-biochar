# Reproduce cycle-screening C0

C0 tests proposed cycle-screening safeguards on planted systems. It does not
fit chemistry data, establish chemical pool counts, or establish a GIGI
prediction advantage over SciPy. The [specification](../../docs/CYCLE_SCREENING_SPEC.md),
[protocol](PROTOCOL.md), [results](RESULTS.md) and [machine-readable receipt](results/results.json)
separate those claims.

## Install and run

From the repository root, with Python 3.10 or newer:

```powershell
python -m venv .venv-cycle
.venv-cycle/Scripts/python -m pip install -r experiments/cycle_screening/requirements.txt
.venv-cycle/Scripts/python -m experiments.cycle_screening.run_c0 --mutations --output build/cycle-screening
```

On macOS/Linux, replace `.venv-cycle/Scripts/python` with
`.venv-cycle/bin/python`. NumPy and SciPy are the only runtime dependencies.
The checked receipt records exact versions. No credentials, database, web
download or lab data are required.

For a quick clean-only run:

```text
python -m unittest experiments.cycle_screening.test_c0 -v
```

The full command runs 12 tests, then compiles Python source with nine separate
mechanisms removed and executes the corresponding tests in temporary copies.
Every mutant must produce the named assertion failure; an import error,
syntax error or other runtime error is not a detection. Temporary copies are
removed automatically; the original source is never mutated. Logs and
`results.json` are written to the selected output directory. Exit status is
nonzero if the baseline or any mutation control fails. CI runs that same command.

The v0.2 NumPy-only script remains at `docs/check_cycle_screening.py` as an
independent numerical reference and historical check. It alone is **not** the
complete C0 gate. The new reference uses SciPy's matrix exponential and compares
transition, forcing and export blocks to that original implementation.

```mermaid
flowchart TD
  A[Separate condition calibrations] --> B{Shared state supported?}
  B -->|No| U[Unresolved: obtain evidence]
  B -->|Yes| C[Compose on the real clock and close the P ledger]
  C --> D{Predictions distinguishable above noise?}
  D -->|No| U
  D -->|Yes, within the declared family| E[Candidate certificate]
  E --> F[SUDOKU checks each measured field]
  F --> G[Satisfied]
  F --> H[Measured failure]
  F --> I[Unmeasured: keep separate]
```

## What each file does

- `core.py`: conservative phase propagation, inventory ledger, shared-state
  permutation checks through the guarded predict_cycle entry point, fixed-model compatibility, physical-time routed export,
  finite norm crossing.
- `test_c0.py`: independent expected answers and the planted counterexamples.
- `run_c0.py`: test/mutation orchestration, hashes, versions and receipts.
- `PROTOCOL.md`: exact fixtures, seed range, noise, tolerances, gates and limits.
- `results/`: the checked run, including the deliberately failing mutant logs.
- `engine_evidence/`: companion SUDOKU receipts and verification summary, when
  present. The engine implementation lives in GIGI, not this Python package.

## SUDOKU integration

The companion GIGI branch is `feat/sudoku-evidence-states`, based on the
transaction durability repair `e4375cff`. Build with the `kahler` feature.
Its `docs/SUDOKU_EVIDENCE.md` is the complete contract and reproduction guide.
Missing/unusable evidence is represented separately for each candidate and
predicate. Missing values must be null or absent, never a fabricated zero.

SUDOKU applies the shortlist predicates to supplied certificate fields. The
ODE/reference model supplies the predictions. The software contract does not
make synthetic values measured chemistry, or validate model calibration.

## How to read the evidence

The two noise runs each use 128 fixed seeds and known 0.01 mg Gaussian noise.
All predictions are fixed before those observations are generated; the scored
data do not fit parameters. The reported pool labels are conditional on the
declared candidate family and exact tracer information. Near-aliased candidates
remain unresolved even when one has a slightly smaller residual.

Shared-state anchors are exact synthetic measurements of the full inventory
vector. Outlet-only calibrations do not supply those anchors. This gate proves
a bad link is refused when contradictory anchors are available, and that no
link is invented when they are absent. General noisy link fitting remains
research work.

A separate C1 must carry the cycle calculations through GIGI forced response.
These C0 receipts and the live SUDOKU test do not claim that C1 has run.
The frozen 40-corrupt/40-valid package benchmark is unchanged.

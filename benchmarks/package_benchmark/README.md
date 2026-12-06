# Reproduce the paired package benchmark

**Result:** both arms detect 40/40 corrupt packages and accept 40/40 valid ones.
The tested GIGI transaction path loses acknowledged artifact records on abrupt
restart, so overall acceptance fails. Read [RESULTS.md](RESULTS.md) before
interpreting the nonzero exit as a harness problem.

## Setup and execution

Use Python 3.12 (tested), Rust/Cargo, this repository and the GIGI source checkout
containing local commit `a7549c22`. These branches were not pushed by this work.
The full engine commit, binary hash and environment are in the receipts. Newer
engines can be tested, but their results must be labeled separately.

From the repository root:

```powershell
python -m venv .venv
./.venv/Scripts/Activate.ps1
python -m pip install -r benchmarks/package_benchmark/requirements.txt
python -m unittest discover -s tests -p test_package_benchmark.py -v
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:CARGO_TARGET_DIR = 'C:/path/to/isolated-cargo-target'
python -m benchmarks.package_benchmark.run `
  --gigi-repo 'C:/path/to/gigi-source' `
  --output '../package-benchmark-new-run'
```

The output directory must be new. The runner uses committed `frozen_v2` inputs;
**do not regenerate fixtures to reproduce a result**. It checks all frozen
hashes before execution, builds `gigi-stream`, selects a temporary port and
random API key, and creates a private database under the output directory.
It connects through `127.0.0.1` and stops only its own process. No production
database is contacted. Use a separate Cargo target if another engine is running.

On the tested engine the command completes the measurements, saves
`summary.json`, then exits nonzero at the restart assertion. Expected fields:

```json
{"completed": true, "overall_acceptance": false,
 "restart_equivalent": {"sqlite": true, "gigi": false},
 "detection_difference_gigi_minus_sqlite": 0.0}
```

Inspect `runs.primary`, `restart_details`, `validator_mutations` and
`rollback_controls`. All per-case outputs and exact HTTP receipts are retained.
Crashes/operational errors do not count as detections. `comparison_eligible`
concerns pre-restart detection, not overall durable-replay acceptance.

Primary, fresh replay and atomic-write-ablation runs use separate SQLite files
and GIGI bundles. Restart checks read their original stores. Numerical tolerance
is 1e-9 absolute and relative. The runner opens the independent oracle only
after all three paired workflows have emitted their decisions.

## Minimal persistence reproducer

Use the binary from the build above:

```powershell
python -m benchmarks.package_benchmark.probe_durability `
  --binary 'C:/path/to/isolated-cargo-target/debug/gigi-stream.exe' `
  --output '../two-record-durability-new-run'
```

This probe records observations in `results.json`; a zero exit alone does not
assert durability. On the tested binary the transaction row goes from 1 to 0
after restart; the ordinary-insert row remains 1. It has no rollback injection
or chemistry calculation.

## Files and limits

- `common.py`: shared eligibility and SciPy calculation.
- `fixtures.py`: deterministic corpus generator, seed 20261206.
- `stores.py`: real SQLite/GIGI adapters.
- `run.py`: execution, oracle scoring, mutations, ablation and restart evidence.
- `DESIGN.md`: frozen methods and the disclosed v2 amendment.
- `protocol_snapshot.txt`: original protocol, preserved as supplied.
- `frozen_v2/`: packages, separate oracle, code/data hashes.
- `evidence/`: results and compressed raw runs.

All calibration, tracer and convergence assertions are planted synthetic
evidence. This tests consistency checks, not authentication of real lab facts.
Geometry, native-kernel speed and operator reproduction time are not endpoints.

The v1 exception and newline correction remain recorded. Extract
`evidence/v1/frozen_input_bytes.zip` into an empty directory to inspect the
exact originally run code and inputs; use v2 for ordinary replay. Future
evaluator/protocol changes require a new freeze and new run. Do not loosen
checks in place to turn the observed failure green.

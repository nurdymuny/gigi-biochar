# Voracity — measurement selection and mathematical review

**Plain English:** GIGI can recommend which test or pair to buy next from a
declared menu, then reconsider after a result arrives. It accounts for shared
uncertainty, costs and unavailable tests. The geometric selector is **Voracity**.

On 14 planted cases it beats plain greedy information selection three times and
ties eleven times. Against a stronger standard baseline it ties thirteen and
loses once. These are simulated design scores, not laboratory outcomes.

The user's fuller definition of consumption is **transform → decompose →
assimilate → exclude waste**. This endpoint accepts prepared likelihood tables.
Raw-data digestion and classification of residual components are not yet built.
Read the [mathematical review](MATH_REVIEW.md) for that distinction and the
proposed digestion contract.
The subsequent [structural-consumption specification](https://github.com/nurdymuny/gigi/blob/feat/next-measurement-design/docs/specs/VORACITY_STRUCTURAL_CONSUMPTION.md)
makes the agreed requirement explicit: preserve the existing greedy policy,
then add structure-aware decomposition, routing and transformation. The
prototype's different geometric objective alone does not satisfy that contract.

## Read the evidence

- [All paired scores, costs and diagrams](RESULTS.md).
- [Original protocol](PROTOCOL.md) and [geometry amendment](GEOMETRY_PROTOCOL.md).
- [Fourteen frozen requests and hidden scoring targets](cases.json).
- [Final full-precision results](results/results.json).
- [Archive manifest](evidence_manifest.json) and [raw receipts](evidence.zip).
- [Native API contract](https://github.com/nurdymuny/gigi/blob/feat/next-measurement-design/docs/specs/NEXT_MEASUREMENT.md).
- [Native implementation](https://github.com/nurdymuny/gigi/blob/feat/next-measurement-design/src/experiment_design.rs).

The geometry amendment predates scoring the new strategy. An early smoke call
reached the older binary while its replacement was still building; that binary
refused the strategy field. The failed attempt is archived as
`early_strategy_smoke`, excluded from success and mutation counts. Canonical runs
followed completed builds and record binary SHA-256 hashes. No protocol threshold
or case was changed to erase Voracity's loss. `geometry_greedy` is its draft-name
API alias; the final strategy name is `voracity`.

## Compared methods

All methods receive identical ensembles, likelihoods, costs and constraints.

1. Native exhaustive information design: exact finite-menu EIG optimum.
2. Native Voracity: posterior-weighted Hellinger spread; singleton/pair greedy
   extensions by marginal spread per cost, recalculated after observations.
3. Standard greedy EIG per cost with a best-singleton safeguard.
4. Strong standard EIG: seed all feasible empty/single/pair sets, complete each
   greedily, choose the highest-information plan.
5. Independent NumPy/SciPy exhaustive EIG reference.
6. Uniform: exact average over maximal affordable batches.

The strong baseline is an explicit standard design construction, not a claimed
reproduction of a particular library. Exhaustive design supplies a second, exact
baseline. Python independently implements Voracity and scores native choices.
Every metric averages all possible outcomes under the stated finite model; no
population significance, row-bootstrap intervals or empirical lab savings are
claimed. Geometry does not guarantee better EIG, Brier loss or physical prediction.

Six cases use **planted** release models; eight test complementarity, separation,
aliasing and constraints. Public measurements and C0–C2 remain unchanged. This is
D0 engineering validation, not C3 laboratory calibration.

## Reproduce on Windows

Use Python 3.12, Rust 1.92.0 and Git. The workflow
[`measurement-design.yml`](../../.github/workflows/measurement-design.yml) pins
the exact engine revision. Check out that revision rather than current main.
Assume sibling directories `gigi` and `gigi-biochar`, starting in `gigi-biochar`.
Use a new output path for every run; the harness refuses overwrites.

```powershell
python -m venv .venv
./.venv/Scripts/Activate.ps1
python -m pip install -r experiments/measurement_design/requirements.txt
python -m experiments.measurement_design.verify_evidence

$env:CARGO_TARGET_DIR = (Join-Path (Split-Path (Get-Location)) 'design-target')
$env:CARGO_PROFILE_DEV_DEBUG = '0'
$env:CARGO_BUILD_JOBS = '2'
Push-Location ../gigi
cargo build --locked --features kahler --bin gigi-stream
if ($LASTEXITCODE -ne 0) { throw 'Build failed' }
Pop-Location
$engine = Join-Path $env:CARGO_TARGET_DIR 'debug/gigi-stream.exe'
python -m experiments.measurement_design.run --binary $engine --engine-source ../gigi/src/experiment_design.rs --output build/design-live
```

Expected: 15 passing gates, 48 HTTP receipts, 14 paired cases. The harness starts
its own authenticated `127.0.0.1` engine on an unused port with isolated storage
and stops only that process. It never uses a production database. Wait for the
build to finish before calling it; a passing library test does not refresh an
already-running binary.

Regenerate the report, figures and algebra review:

```powershell
python -m experiments.measurement_design.report --results build/design-live/results.json --output build/design-report
python -m experiments.measurement_design.review_math --output build/math-review.json
```

Run every compiled source removal in an isolated engine worktree, with no
concurrent edits or build using the same target directory:

```powershell
Push-Location ../gigi
python scripts/verify_measurement_design_mutations.py --biochar ../gigi-biochar --baseline ../gigi-biochar/build/design-live/results.json --output ../gigi-biochar/build/design-mutations --target-dir ../design-target
Pop-Location
```

Ten source variants must produce eleven single-gate assertion failures; the
posterior variant exercises two gates. Compiler failures, HTTP refusals, empty
tests and crashes cannot count. The controller checks the baseline source hash,
restores exact source bytes in `finally`, rebuilds and reruns the clean suite.

Run native and unchanged regression checks:

```powershell
Push-Location ../gigi
cargo test --locked --features kahler --all-targets
Pop-Location
python -m unittest discover -s tests -v
python -m experiments.cycle_screening.run_c0 --mutations --output build/design-c0
python -m experiments.cycle_screening_c1.run_c1 --binary $engine --output build/design-c1
python -m experiments.cycle_screening_c2.run_c2 --binary $engine --output build/design-c2
```

The original 40/40 package benchmark is hash-checked but is not rerun by these
commands; its existing reproduction guide covers that independent audit.

## Linux

Activate with `source .venv/bin/activate`, set environment variables with `export`,
use `cd` instead of PowerShell location commands, and select
`../design-target/debug/gigi-stream` without `.exe`. The Python commands and API
are identical. The GitHub workflow contains the Linux sequence and optional full
native mutation audit. No LaTeX, GUI, lab credentials or dataset download is
needed once the two repositories and dependencies are present.

## Call the endpoint

Start an isolated engine with `PORT`, `GIGI_DATA_DIR` and `GIGI_API_KEY` following
the engine guide. Send JSON to
`POST http://127.0.0.1:PORT/v1/design/next-measurement` with `X-API-Key`.
The engine's `docs/specs/NEXT_MEASUREMENT.request.json` is a complete toy request.
Set `strategy` to `voracity`; omit it for exhaustive information design.
`GET /v1/design` lists the available strategies.

Each request supplies the original prior and complete observation ledger. The
endpoint is stateless. Supplying an already-updated posterior and replaying old
observations double-counts evidence. Declare state meaning, calibrated likelihoods,
outcome bins, noise assumptions, revision and actual costs. Null predictions
remain unmeasured. Unavailable assays need reasons. Unsupported observations
trigger review instead of a forced model winner.

## What the removals test

- Removing joint search misses the complementary pair.
- Treating nuisance identity as model identity rewards an irrelevant assay.
- Removing budget or availability constraints recommends infeasible actions.
- Freezing the posterior breaks both the probability update and branching choice.
- Removing the practical floor or surprise check issues unsupported recommendations.
- Removing pair lookahead breaks Voracity's complementary-pair control.
- Replacing square-root coordinates with raw probabilities changes the selected assay.
- Integrating nuisance before the joint likelihood destroys shared-state information.

## Limits and attribution

The likelihoods assume independent measurement noise conditional on a complete
shared particle. Omitted shared noise or inconsistent state alignment invalidates
that assumption. Resolution is conditional on the family/prior; it does not prove
the true mechanism is represented. Binning and prior support can change choices.
The prototype is a batch heuristic with replanning, without a globally optimal
adaptive policy or hard real-time guarantee.

The geometric objective has direct prior art in
[Bingham and Chipman, section 2.1](https://uwaterloo.ca/business-and-industrial-statistics-research-group/sites/default/files/uploads/documents/rr-02-03.pdf).
The algorithm name does not claim a new geometric theorem. The
[mathematical review](MATH_REVIEW.md) covers information bottlenecks, sufficiency
and the missing raw-to-native transformation layer. Unexplained residuals remain
reviewable rather than being automatically classified as waste.

Copyright 2026 Bee Rosa Davis. Code: PolyForm Noncommercial 1.0.0; original prose
and figures: CC BY-NC 4.0 under the repository terms. See
[LICENSE](../../LICENSE) and [third-party notices](../../THIRD_PARTY_NOTICES.md).

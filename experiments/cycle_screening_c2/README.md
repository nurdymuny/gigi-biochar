# C2: real biochar data, paired with SQLite/SciPy

**C2 ran on real published data. Both implementations made the same decisions.
The chosen early-time kinetic model performed worse than a simple baseline.**
This is a retrospective secondary analysis, with simulated evidence-update events.
It is not a new laboratory experiment or validation of loading/release cycles.

## What happened

- 12 paired tests passed, using 80 live GIGI HTTP calls.
- Each backend made 103 scored candidate decisions, with zero unsupported approvals,
  missed eligible candidates, field-status mismatches or stale selected revisions.
  These repeated candidate/event combinations are not independent experiments.
- All 12 Python/SQL source mutations and all 3 separately compiled native Rust
  mutations were caught by actual assertion failures, with zero test errors.
- The unchanged C0 suite and its 9 mutations passed again. The unchanged live C1
  suite passed all 23 checks (470 HTTP calls).
- The existing 28 repository tests also passed. Full Rust regression completed
  with 2,114 passed, zero failures and 19 ignored across 230 target result blocks;
  the evidence manifest and archive retain the log.

The [pre-run protocol](PROTOCOL.md) and [input freeze](freeze.json) were written
before C2 scoring, after the underlying datasets had already been examined in
earlier analyses. This is not external preregistration or a blinded holdout.

## Scientific result: predicting later uptake

For each of six Wang materials, fit the same single-rate curve
`q(t) = a * (1 - exp(-k*t))` to the seven observed means through 6 h.
The five observations at 8, 12, 24, 48 and 72 h are excluded from fitting.
The baseline carries the measured 6 h mean forward to each later time.
This split tests later summaries from the same experiments, not independent
columns, manufacturing batches or new materials.

The shared SciPy fitter is deterministic, unweighted and multistart. GIGI
propagates the fitted curve using its native forced-response endpoint; the
reference uses SciPy matrix exponentiation and a closed-form cross-check.
GIGI and SciPy predictions differ by at most **1.78e-14 mg/g**.

| Material | Fitted model MAE, mg/g | Carry-forward MAE, mg/g |
|---|---:|---:|
| Al-BC | 3.2881 | 2.9040 |
| BC | 0.2769 | 0.1980 |
| Ca-BC | 1.1748 | 0.2040 |
| Fe-BC | 1.7237 | 1.0060 |
| La-BC | 0.0180 | 0.0120 |
| Mg-BC | 1.7347 | 0.4220 |
| Equal-weight mean across materials | **1.3694** | **0.7910** |

The error ratio is **1.7312**: this fitted model has about 73% larger macro MAE.
It is numerically worse on all six materials. This is not a significance claim;
in particular, small differences for La-BC should not be overinterpreted relative
to reported measurement variation. Source SDs are preserved but are not treated
as independent errors, standard errors or confidence intervals. One rounded
zero SD does not acquire infinite fitting weight.

![Held-out uptake predictions](figures/heldout_predictions.png)

The model assumes zero net uptake at t=0, one rate, and a signed asymptotic
amplitude. The BC rate reaches its declared upper numerical bound. Its amplitude
is not an experimentally established Qmax, and no chemical pool count is inferred.
The fitting bounds are numerical constraints, not verified dose-derived limits.
Failure can reflect this model's inadequacy and the limited early observations;
it does not show that all kinetic models fail.

To execute the same curve in the native nonnegative-state solver, absolute
amplitude is represented as a conservative two-compartment transfer normalized
to one gram, and the fitted sign is applied to the transferred amount.
Those latent inventories are model parameters, not measured P inventories.
Internal solver conservation is therefore not evidence that the physical
batch experiment's total phosphorus balance has been established.

## Decision replay and GIGI attribution

An illustrative query asks for observed uptake at 2 h >=8 mg/g, backed by an
active source. The event stream hides and reveals La-BC's actual observation,
withdraws and restores its simulated support, changes Mg-BC's unit encoding,
and introduces a Padilla capacity record that cannot answer a Wang 2 h question.
No article was actually retracted or corrected.

The release question adds a requirement <=0.1 mg/g after loading.
Those measurements are absent. La-BC remains unmeasured for that question;
other candidates can fail their observed uptake requirement while still
showing release as unmeasured. Missing release never becomes a zero release.

The Padilla sign query flags 17 of 36 formulations as having at least one
negative archived uptake observation; 19 have none in this archive. There are
171 negative observations out of 540. This is a descriptive review flag, not
proof of unsafe field release, post-loading desorption, or a statistical
comparison of materials. Solution conditions and measurement uncertainty matter.

| Scored outcome | Native GIGI workflow | SQLite/SciPy workflow |
|---|---:|---:|
| Candidate/event decisions | 103 | 103 |
| Unsupported satisfied decisions | 0 | 0 |
| Missed eligible decisions | 0 | 0 |
| Incorrect failed/unmeasured/satisfied status | 0 | 0 |
| Incorrect per-field evidence | 0 | 0 |
| Stale revision selected | 0 | 0 |

**No incremental decision-quality or prediction advantage was demonstrated.**
GIGI supplied native per-field/candidate constraint evidence through SUDOKU;
SQLite used explicit, independently written SQL CASE expressions.
Both received identical normalized records and the same thresholds.
Units, study/quantity matching, support status, fitting and revision selection
are shared Python application rules. Neither database automatically discovered
a bad source or invalidated dependent conclusions.

Native exclusion of incomplete candidates from near-miss/relaxation suggestions
is also tested, but is not counted as an advantage over an unimplemented SQLite
near-miss interface. Speed, researcher time and implementation effort were not
measured. Providing these rules as a native API is a capability demonstration;
claims of operational savings need a separate measurement.

## What was loaded

All 648 original records are stored and round-tripped identically by both backends:
72 Wang kinetic summaries, 540 Padilla isotherm observations and 36 Padilla capacity
summaries. Only one capacity record enters the deliberately ineligible scope test.
Raw files remain unchanged; test transformations occur on copies.

- [Wang Dryad dataset](https://doi.org/10.5061/dryad.3xsj3txf4): six materials,
  12 sampling times, published summary means and SD.
- [Padilla Dryad dataset](https://doi.org/10.5061/dryad.pc866t1w7): archived isotherm
  observations, retained separately from the published fitted capacity summaries.
- [Repository data dictionary](../../data/README.md): source cells, units,
  original extraction limits and article/workbook metadata distinctions.

No unverified unit repair or SD-to-SE conversion is made. The separate
Dharmakeerthi flooded-soil workbook is not part of C2.

## Reproduce

Use Python 3.12, NumPy 2.4.0 and SciPy 1.16.3. The recorded Windows run used
Python 3.12.10 and Rust 1.92.0. Matplotlib is optional for the figure.

Clone sibling checkouts:
```sh
git clone --branch feat/cycle-screening-c2 https://github.com/nurdymuny/gigi-biochar.git
git clone --branch test/cycle-screening-c2 https://github.com/nurdymuny/gigi.git
```

The engine's production code remains at the C1 baseline d169acd0d431d4211564a8d243a37bee78d8dfb5;
the C2 engine branch adds only the mutation controller and its documentation.
The C2 workflow pins the exact controller commit. The biochar parent is
ea6f9c35f6fd97af7da7328628f843a3650aa4ef.

From gigi-biochar:
```sh
python -m venv .venv
# Activate: Windows PowerShell .\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install numpy==2.4.0 scipy==1.16.3
python -m experiments.cycle_screening_c2.verify_evidence
python -m unittest discover -s tests -v
python -m experiments.cycle_screening.run_c0 --mutations --output build/c2-c0
```

Build the engine from its checkout, with no process using that target binary:
```sh
cargo test --locked --features kahler --all-targets
cargo build --locked --features kahler --bin gigi-stream
```

From gigi-biochar:
```sh
python -m experiments.cycle_screening_c1.run_c1 --binary ../gigi/target/debug/gigi-stream --output build/c2-c1
python -m experiments.cycle_screening_c2.run_c2 --binary ../gigi/target/debug/gigi-stream --output build/c2-live
python -m experiments.cycle_screening_c2.check_mutations --binary ../gigi/target/debug/gigi-stream --output build/c2-python
```

On Windows add .exe to each binary path. Each output directory must be new.
The runner owns a fresh 127.0.0.1 engine, a new SQLite database and an ephemeral
API key. It never contacts or terminates a user's existing engine. Keys are
excluded from HTTP receipts. Do not run a build concurrently against the live
executable on Windows.

From a clean isolated gigi checkout, run native mutations sequentially:
```sh
python scripts/verify_cycle_c2_mutations.py --biochar ../gigi-biochar --baseline ../gigi-biochar/build/c2-live/results.json --output ../gigi-biochar/build/c2-native --target-dir target
```

That script changes actual src/geometry/sudoku.rs, rebuilds gigi-stream for each
mutant, and scores the named C2 HTTP gate. It restores source in a finally block,
then rebuilds and repeats the paired suite after a successful mutation sequence.
If interrupted or a build fails, rebuild before reusing the target executable.

Shared mutations remove holdout isolation, sign preservation, unit conversion,
study/quantity matching and latest-revision selection; each runs against both
backends. Two SQL mutants remove missingness and failure precedence. Three
compiled Rust mutants remove missingness, failure precedence and incomplete
counterfactual exclusion. All 15 require one executed assertion failure and
zero errors. Compilation errors, crashes and empty suites do not count.

Optional figure regeneration:
```sh
python -m pip install "matplotlib>=3.8,<4"
python -m experiments.cycle_screening_c2.plot_results --results build/c2-live/results.json --output build/c2-figures
```

## Inspect the record

[Machine-readable results](evidence/results.json) preserve predictions,
parameters, exact statuses and source fingerprints.
[The manifest](evidence/manifest.json) fingerprints the compressed raw evidence.

```sh
python -m experiments.cycle_screening_c2.verify_evidence
python -m zipfile -e experiments/cycle_screening_c2/evidence/raw_runs.zip build/c2-archived
```

The archive retains the first passing baseline, all mutation runs, restored
baseline, original C0/C1 replay, build logs and regression logs. Runtime stores,
executables and credentials are excluded. The initial and restored suites both
contain the same 12 C2 tests; no threshold or scientific gate was relaxed.
The new workflow repeats the paired checks and Python mutations; compiled
mutations are available through its manual full-audit option. Local verification
does not establish that hosted Actions ran.

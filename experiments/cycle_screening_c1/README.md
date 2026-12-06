# C1: live GIGI versus SciPy

C1 runs the frozen C0 synthetic physics through a freshly built, isolated GIGI HTTP server and compares it with SciPy. **The implementations agree; this is not a demonstration that GIGI predicts chemistry better than SciPy.** The models, rates, noise and measured-state assumptions are planted. No new laboratory data are used.

## Recorded result

The final run passed **23 tests**: all 12 unchanged C0 tests and 11 additional live checks, using **470 HTTP calls**. Across 48 load/recovery cycles, the maximum absolute per-cycle recovery-yield difference was 7.11e-15 mg for the one-pool model and 4.22e-14 mg for the two-pool model. The comparison tolerance was 1e-9 absolute plus 1e-9 relative; sample times had to match exactly.

For each planted truth, both backends made the same 128/128 correct decisions under the frozen noise protocol. The near-aliased case remained unresolved. A two-cell transport-only bed was classified as zero binding pools **conditional on the known tracer model and candidate family**, and remained unresolved without the tracer constraint. These are fixed-model checks, not parameter estimation or proof that real material pool counts are identifiable.

The full Rust regression completed with 2,114 passed, 19 ignored and zero failures across 230 target result blocks. The existing 28 biochar repository tests also passed; both logs are archived.

| Predeclared request metric | Live GIGI | SciPy with independent contract validator |
|---|---:|---:|
| Invalid requests refused | 7 / 7 | 7 / 7 |
| Valid requests accepted | 2 / 2 | 2 / 2 |

The SciPy comparator includes an independent positivity, clock, units and mass-ledger validator; bare matrix exponentiation is not the comparator. No additional scientific error-detection advantage was demonstrated on this small, deliberately selected request set. Latency and storage advantages were not measured.

See [results.json](evidence/results.json) for full precision and [the evidence manifest](evidence/manifest.json) for provenance. The [protocol](PROTOCOL.md) and [audit amendments](AMENDMENTS.md) explain the initial 21-test run, an intermediate 22-test run and the final 23-test run. The original freeze preceded the first scoring run; the v2 snapshot is explicitly a later implementation audit, not external preregistration.

## Which component does what?

- Native GIGI: forced state propagation, phase-to-phase state carry, independent phosphorus export integration, units and conservation checks, physical clocks, and concentration-times-flow trace integration.
- The HTTP adapter: extracts affine maps using independent zero-state/forced and unit-state/unforced solves; carries state across 100 h chunks and across 32-cycle/16-cycle request batches.
- Shared Python research code: state-coordinate alignment and evidence checks, composition, finite settling, routed-feed identity, tracer conditioning and compatibility-based model decisions.
- SciPy: an independent exponential-based reference and quadrature reference. It never supplies the live adapter's state transitions.
- SUDOKU's unmeasured-state semantics were exercised in the preceding C0 engine work. C1 does not add a new live SUDOKU claim.

The source of the prediction is the declared dynamical model. GIGI provides a validated native execution surface. Calibrating that model and proving its usefulness for biochar remain separate tasks.

## Controls that actually failed on removal

All **seven compiled Rust mutants** and **ten live Python workflow/adapter mutants** produced one failure in their named test, with zero test errors. The original **nine C0 mutants** were also rerun unchanged and caught. These are 26 mutation executions across three sets, not 26 independent scientific discoveries.

| Layer | Removed or corrupted mechanism |
|---|---|
| Rust, 7 | forcing; phase carry; elapsed clock; independent export; microgram conversion; structural mass-ledger validation; exact product integration for linearly varying concentration and flow |
| Adapter/workflow, 10 | carry across long-phase requests; carry across cycle batches; shared-state evidence guard; state alignment; elapsed clock; forcing; routed feed; tracer conditioning; preservation of ambiguity; finite-time settling |
| Original C0, 9 | Unchanged original source mutations; see the C0 protocol and replay receipts |

Native mutations rebuild the actual gigi-stream binary; they do not substitute a fake HTTP server. Some broken native mechanisms cause remaining guards to refuse a valid planted request. That counts as a failed behavior, and is disclosed separately from returning a wrong number. A compiler failure, server crash, import error, empty test selection or arbitrary nonzero exit does **not** count as a caught mutant.

The tiny unaccounted-loss fixture is deliberately above the structural ledger tolerance and below the runtime residual tolerance, so the latter cannot conceal removal of the former.

## Reproduce on a clean checkout

Prerequisites: Git, Python 3.12, Rust/Cargo and the native linker required by GIGI. On Windows use the Visual Studio C++ build tools. The recorded run used Python 3.12.10, NumPy 2.4.0, SciPy 1.16.3 and rustc 1.92.0. The C0 dependency bounds remain unchanged.

Use sibling checkouts and the feature branches published for this work:
```text
research/
  gigi/          branch test/cycle-screening-c1
  gigi-biochar/  branch feat/cycle-screening-c1
```

Clone if needed:
```sh
git clone --branch feat/cycle-screening-c1 https://github.com/nurdymuny/gigi-biochar.git
git clone --branch test/cycle-screening-c1 https://github.com/nurdymuny/gigi.git
```

The tested production engine source is commit 475719632fa3b075230db67456e7c8888a34a06e. The C1 engine branch adds only the mutation controller and its documentation. The biochar C0 baseline is 386084c1bedcb40cd4d33842b84a2db6c384e6d2. Use the immutable commits from the evidence manifest and workflow for an archived reproduction rather than assuming branch tips never change.

From gigi-biochar, create and activate an environment:
```sh
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux/macOS, instead:
# source .venv/bin/activate
python -m pip install numpy==2.4.0 scipy==1.16.3
python -m experiments.cycle_screening_c1.verify_evidence
python -m experiments.cycle_screening.run_c0 --mutations --output build/c1-c0-replay
```

Each output directory must be new; the runners refuse to overwrite a previous run. Choose a new name when repeating a command.

Build and run regression tests from the gigi checkout. Do this before starting an executable from that target directory:
```sh
cargo test --locked --features kahler --all-targets
cargo build --locked --features kahler --bin gigi-stream
```

From gigi-biochar, run the paired live suite and adapter mutations:
```sh
# Linux/macOS:
python -m experiments.cycle_screening_c1.run_c1 --binary ../gigi/target/debug/gigi-stream --output build/c1-live
python -m experiments.cycle_screening_c1.check_workflow_mutations --binary ../gigi/target/debug/gigi-stream --output build/c1-workflow
# Windows: use ../gigi/target/debug/gigi-stream.exe in both commands.
```

No manually started server, port or API key is needed. Each invocation starts its own fresh process on 127.0.0.1 with an ephemeral API key and isolated data, verifies the endpoint catalog, records HTTP requests/responses, and stops only that owned process. Keys are not written to receipts. Requests are never sent to an existing user server.

For the seven native mutations, use a **clean isolated GIGI checkout**. This command temporarily edits src/response.rs and rebuilds its executable seven times; run it sequentially, with no other build or server using that target directory. From gigi:
```sh
python scripts/verify_cycle_c1_mutations.py --biochar ../gigi-biochar --baseline ../gigi-biochar/build/c1-live/results.json --output ../gigi-biochar/build/c1-native --target-dir target
```

The controller checks a passing 23-test baseline, restores the exact source bytes in a finally block, rebuilds, and reruns the full live suite. If a mutation or build fails unexpectedly, source restoration still occurs but subsequent rebuild/testing may not; inspect results and rebuild before using the executable. The controller does not modify Git history.

The optional native-mutation job in [the C1 workflow](../../.github/workflows/cycle-c1.yml) repeats this process. Ordinary CI runs the paired suite and ten workflow mutants. A workflow file is not evidence of a successful hosted run; local results are archived here.

## Inspect and verify the evidence

```sh
python -m experiments.cycle_screening_c1.verify_evidence
python -m zipfile -e experiments/cycle_screening_c1/evidence/raw_runs.zip build/c1-archived
```

The verifier checks archive/member hashes, frozen C0 and final C1 source hashes, test and mutant counts, actual assertion failures, binary identity, final HTTP receipt count and the paired decision metric. It verifies the recorded evidence; it does not rerun the engine.

Archive contents retain the initial run, intermediate native-restored run, final run, original C0 replay, first and final workflow runs, native mutant builds and exact HTTP receipts, plus the full Rust regression log. Databases, executables, runtime directories and credentials are excluded. Raw logs can contain local checkout paths and ephemeral ports. The original native controller is retained because that first mutation run began with the 21-test baseline; its seven selected gates are unchanged in the final version.

The original C0 sources, v0.3 specification, original C0 results and frozen 40/40 package benchmark were not rewritten. [The C1 addendum](../../docs/CYCLE_SCREENING_C1.md) records this stage without changing their fingerprints.

## Limits

These checks establish numerical agreement and sensitivity to specific implementation defects on low-dimensional, linear planted systems. They do not establish novel chemistry, successful cycle prediction on independent columns, the identifiability of fitted pool rates, or generalization to nonlinear/high-loading sorption. A model can pass every numerical check and still describe a material poorly.

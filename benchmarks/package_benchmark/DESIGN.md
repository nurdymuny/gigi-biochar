# Paired package benchmark: frozen execution plan

This is a synthetic software benchmark, not a biochar experiment. It implements
the eight-family, 40-corrupted/40-valid comparison in `protocol_snapshot.txt`.
All calibration, tracer, uncertainty and convergence evidence is **planted**.
Checking its internal consistency does not verify real experimental evidence.

## Arms and endpoint

- GIGI: actual authenticated REST calls to an isolated, freshly built engine;
  normalized versioned artifact rows, explicit keys, payload hashes, atomic
  per-package transactions, verified readback and persisted decisions.
- SQLite: actual SQLite database with foreign keys, primary/unique keys, JSON,
  revision and digest-shape constraints, atomic transactions, the same hashes,
  verified readback and persisted decisions. Values are parameter-bound SQL.
- Both: the **same** Python scientific eligibility checks and SciPy matrix
  exponential solver. GIGI's native response solver is not used in this arm
  comparison. Its numerical equivalence was a separate earlier qualification.

Artifacts (source, analysis, model, calibration, identities, solver, event
history, prediction) are distinct rows, keyed by case/kind/revision. Structured
payloads are JSON on both sides. Latest-version selection and scientific
currentness checks use the same application code. GIGI geometry is not used
as a validity test. SQLite is not deprived of equivalent application safeguards.

The primary metric is correctly named refusals of corrupted packages / 40,
paired with false refusals of valid packages / 40. A refusal counts only if
its exact reason matches the independent oracle and it emits no scored result.
An always-refuse classifier fails the valid controls. Operational errors,
including readback/HTTP/solver failures, never count as detections. Compare
detection fractions only with zero false refusals and zero operational failures.
Publish per-family counts, discordances and all decisions. No statistical or
speed superiority claim is inferred from 80 deliberately designed fixtures.

## Fixture construction and independence

Seed: 20261206. Eight families × five different variants, each paired with a
matched valid package. Opaque shuffled package IDs carry no family or validity
labels. Oracle labels are in a separate file; neither adapter nor validator
opens it. The runner opens it only after all three paired workflow runs.
The same author built fixtures and checks, so this is an authored acceptance
benchmark, **not blinded external validation or a representative error survey**.

| Family | Five variants |
|---|---|
| Units | PO4/P factor, ug/mg, concentration/flow, g/mg, hour/minute factor |
| Clock | Wrong origin, altered phase duration, duplicate clock, dropped boundary, wrong time conversion |
| Mass | Missing export, withdrawal, initial inventory, input, remaining inventory |
| Currentness | Revised source measurements, model capture rate, calibration domain, physical identity, solver revision with stale dependency hash |
| Identity | Score unit reused from A, B or validation; aliases hiding A or R overlap |
| Calibration | Scenario promoted, R absent, wrong material, pH outside range, feed outside range |
| Resolution | Wrong tracer-derived tank count, state-count mismatch, failed grid check, failed timestep check, >32 states claimed native |
| Freeze | Prediction after outcome, parameter refit, structure selection, scoring-rule selection, prediction replacement after freeze |

The independent source ledger and the forward-model prediction are different
objects. The former tests observed inventory accounting; it is not fabricated
to equal the forward model's output. Unit/clock conversions are checked against
raw source declarations. The model is a positive linear surrogate with mobile
and retained P in each tank, an external feed followed by flush, and integrated
outlet export. Tracer moments determine the tank count; changing the tank count
changes physical dispersion. The resolution gate checks that consistency plus
supplied refinement evidence; it does not run a reactive-transport mesh study.

Calibration ranges are intentionally broad synthetic metadata so a unit fault
does not also become a domain violation. This is **not** a plausible measured
linear range for a real biochar. Eligibility asserts only the scope of the
planted evidence. No fitted chemical parameters are claimed.

Each corrupt package has one intended defect. Artifact dependency hashes are
updated after corruption except in the dedicated currentness cases, so an
unrelated stale-hash check cannot catch every defect. Valid currentness controls
actually revise the artifact and regenerate the dependency reference. Historical
versions remain stored, rather than replacing a stale flag with a boolean.

## Mechanism-removal and backend attribution

1. Primary: all 80 packages in each arm, with full validators and atomic batches.
2. Clean replay: all 80 in new databases/bundles, reversed arm order; identical
   decisions and numerical outputs within absolute/relative 1e-9 are required.
3. Backend ablation: all 80 through both adapters with atomic batches removed
   (each row committed separately), with the scientific validator unchanged.
   Detection unchanged means the atomic storage mechanism did not explain
   detection on these 80 packages. This does not test all possible GIGI features.
4. Non-vacuous rollback companion: outside the 80-case denominator, insert a row
   then attempt to increment a nonexistent row. With atomicity, the first row
   must be absent; without it, the row must remain. SQLite checks update rowcount
   and raises inside its transaction; GIGI rejects the missing-key increment
   inside its native transaction. Both guards must be observed actually firing.
5. Validator mutations: compile eight modified copies of `common.py`, each
   removing exactly one check from eligibility. On stored records in **both**
   original databases, its five corrupt fixtures must become eligible and five
   valid controls must remain eligible. The original eligibility gate must fail
   on that mutated behavior. These test the admission layer before solving;
   they do not claim every mutated package could complete a numerical solve.
   Syntax/import failures do not count. Original source remains unchanged.
6. Stop/restart the owned GIGI process, close/reopen SQLite, and read/re-evaluate
   all original records and persisted decisions without changing those records.
   This checks the observed acknowledged-write replay, not every crash scenario.

## Freeze and failure handling

Before any arm execution, freeze fixture bytes, separate oracle, generator,
validator, adapters, runner, protocol and requirements in `frozen_v1/manifest.json`.
Commit the freeze. Record its SHA-256 and the engine commit, binary hash/mtime,
environment and full credential-free HTTP receipts. The runner refuses code/data
hash drift and refuses to overwrite a result directory. Do not repair a failed
run in place. Preserve it and issue a documented new manifest version if a
harness correction is necessary. No backend-specific tuning after viewing the
paired results is part of v1. Read-only/reporting code may summarize the frozen
outputs without changing the evaluator.

All comparisons concern this limited workflow. A tie supports no incremental
GIGI error-detection advantage here. It neither establishes that GIGI is useless
nor measures geometry, large-scale queries, concurrent users, or operator effort.

## Amendment v2 — 6 December 2026, after the preserved v1 run

The initial run emitted both arms' primary, replay and ablation decisions, but
the restart scorer stopped on the first missing GIGI artifact (`KeyError:
source`). V2 records each missing/failed case as an operational failure and
finishes restart accounting for all three run modes. No scientific checker,
model, expected decision or package content changes. The runner's overall
acceptance still fails if durable replay fails. A separate two-record probe
distinguishes transaction persistence from rollback-control interference.

The v1 JSON writer also used Windows CRLF while the repository normalizes to
LF. V2 explicitly writes LF so frozen hashes survive a clean Git checkout.
V1 exact input bytes and its results are preserved in `evidence/v1/`; its
original evaluator is also at commit `a6ba5bb`. V2 uses `frozen_v2/` and a new
output directory. Its decoded packages and oracle must equal v1 exactly.
This amendment improves failure accounting and portable reproduction, not
the scientific detection result. Engine code remains unchanged for comparison.

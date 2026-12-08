# Detection tie; transaction durability failure

6 December 2026. Synthetic packages; Windows x86_64, Python 3.12,
SciPy 1.16.3, NumPy 2.4.0. Tested GIGI commit
`a7549c2224e2831d87f904a9c77f378dee3756d0`.

**Both workflows caught all 40 planted faults and accepted all 40 valid
controls. No incremental GIGI error-detection benefit was demonstrated.**
The separate restart gate failed for GIGI's single-bundle transaction route.
This benchmark therefore does not pass overall acceptance.

| Endpoint | SQLite + SciPy | GIGI + SciPy |
|---|---:|---:|
| Corrupted packages refused with the exact intended reason, before restart | 40/40 | 40/40 |
| Valid controls accepted, before restart | 40/40 | 40/40 |
| False refusals | 0/40 | 0/40 |
| Operational failures before restart | 0/80 | 0/80 |
| Clean replay into new databases/bundles | Equivalent | Equivalent |
| Artifact rows recovered after abrupt restart, primary atomic run | 650/650 | **0/650** |
| Artifact rows recovered after restart, non-atomic ablation | 650/650 | 650/650 |

All eight families scored 5/5 correct corrupted refusals and 5/5 valid accepts
in both arms: units, clocks, P accounting, currentness, experimental identity,
calibration domain, numerical applicability and scoring freeze. There were
zero paired decision or numerical-result discrepancies before restart.
The observed difference in primary detection fraction is **0 percentage points**.
The corrupt-package denominator is 40, not the 650 underlying artifact rows.

## Attribution

Both arms used the same scientific validator and SciPy solver. Eight actual
modified copies of the validator each removed one family check. For each copy,
all five corresponding corrupt packages became eligible and all five valid
controls remained eligible, on records read from **both** databases: 16
behavioral gate failures across the two arms. These controls concern eligibility
before solving; they do not claim every bypassed package could complete a solve.

Removing atomic batch writes left all 80 primary decisions unchanged in both
arms. Separate failed-write controls demonstrated active rollback: an inserted
row followed by an invalid update left zero rows with a transaction and one
row without it, for both adapters. Atomicity did not explain detection of these
semantic package faults and must not receive credit for the Python checks.

GIGI stored/queried versioned records, returned the same results through the
shared solver, and supported live rollback. Those are demonstrated capabilities,
but not advantages over this competent SQLite baseline. GIGI geometry, broader
query workloads, concurrent operators and human effort were not measured.

## Confirmed durability finding

The primary and clean-replay GIGI artifact bundles were written using
`POST /v1/bundles/{name}/transaction`. Every transaction acknowledged commitment,
and every package was immediately read back and compared against its input.
After terminating and restarting only the owned process, neither artifact
bundle recovered any of its 650 package rows. SQLite recovered all of them.

GIGI decision records used ordinary `/insert` and survived. The 650 artifact
rows written through ordinary inserts in the non-atomic ablation also survived.
The recovered primary GIGI state therefore retained decisions without their
transaction-written supporting evidence. All 80 primary package re-evaluations
became operational failures after restart.

A fresh two-record reproducer, with no scientific checks or rollback controls,
confirmed the distinction:

| Write path | Immediately after acknowledgment | After restart |
|---|---:|---:|
| Transaction insert | 1 | 0 |
| Ordinary insert | 1 | 1 |

Binary SHA-256:
`dbddcec6e1ade164b8df1f2763cddbc03c18f62f2d46c3344505abf1572b5395`.
This is confirmed behavior of the tested default-feature build under abrupt
termination before any manual checkpoint. It is not a claim about every
transaction implementation, deployment or shutdown mode.

Source inspection suggests the cause: `execute_transaction` in
`src/bin/gigi_stream.rs` obtains `engine.bundle_mut()` and invokes the store's
transaction method directly. Ordinary insertion calls `engine.batch_insert()`
through the engine persistence path. The loss is confirmed; the final fix
requires a dedicated engine change and durable transaction/recovery tests.
No engine patch or compensating snapshot was applied to make this run pass.

## Freeze and reproduction

- Initial freeze commit: `a6ba5bb`. Both arms completed all primary/replay/ablation
  decisions before the original restart scorer stopped at the first missing
  source. Its exact input bytes and partial result are preserved.
- Amendment freeze: `ddca8dd`. Missing records now count as operational failures
  for every case and run mode. Frozen JSON uses LF so hashes survive Git checkout.
  **All 80 decoded packages and oracle labels are unchanged.** No scientific
  check was tuned after results were seen.
- V2 manifest SHA-256:
  `4cc0ce3f49efcc69c898e1dd4a6c552ebdd9e6b47f3423b2c2b45b2d88bf0c47`.
- A separate clean Git worktree at `ddca8dd` reproduced the same per-family
  results, all restart counts and the failure, with new databases/processes.
- All 28 repository Python tests passed. Three added development tests check
  a closed-form solver result, real SQLite rollback/removal, and content hashes.
  They are separate from the 80 scored fixtures.

See the [execution plan](DESIGN.md), [frozen manifest](frozen_v2/manifest.json),
[primary receipt](evidence/v2/summary.json),
[clean-checkout receipt](evidence/clean-checkout/summary.json), and
[minimal durability receipt](evidence/durability/results.json).
Raw evidence archives preserve requests/responses, decisions, logs, SQLite
files, GIGI data and mutated validators. HTTP receipts contain no API keys.

## Interpretation

Credit the shared validation workflow for catching these faults. Drop the
incremental GIGI error-detection claim for this benchmark. This authored,
synthetic acceptance corpus is not externally blinded and establishes neither
general error rates nor chemical predictive accuracy.

Before relying on the tested GIGI transaction path for research evidence,
qualify durable commitment: successful multi-operation writes must survive
restart; failed transactions must leave neither live nor replayed partial state;
records and decisions must remain linked. Preserve this failing case and score
a repaired engine as a **new engine version** against the unchanged corpus.

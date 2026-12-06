# Durability repaired; scientific detection remains tied

6 December 2026. The **unchanged frozen v2 benchmark passes** on repaired GIGI
commit `e4375cffb66509e59f90126a2e12a79157b9d661`, branch
`fix/transaction-persistence`. The command exited 0 and recorded
`completed: true`, `overall_acceptance: true`.

In plain English: GIGI now keeps the experiment's committed records when it
restarts, and a failed transaction does not leave part of its work behind.
Both database workflows still catch exactly the same deliberately planted
scientific mistakes. This repairs a reliability defect; it does not demonstrate
that GIGI detects more scientific errors than SQLite/SciPy.

## Same test, repaired engine

| Endpoint | Original GIGI | Repaired GIGI | SQLite/SciPy in repaired run |
|---|---:|---:|---:|
| Corrupted packages refused for the intended reason | 40/40 | 40/40 | 40/40 |
| Valid packages accepted | 40/40 | 40/40 | 40/40 |
| False refusals | 0/40 | 0/40 | 0/40 |
| Primary artifact records recovered after abrupt restart | **0/650** | **650/650** | **650/650** |
| Primary records, decisions and recalculation match after restart | No | Yes | Yes |

The repaired primary, fresh replay and non-atomic-ablation stores all recover
650/650 artifact records in **both** arms. Their records, saved decisions and
recomputed results match their pre-restart states. No restart case is missing;
all 80 packages in each arm retain the correct outcome after restart.

All eight fault families retain five correct refusals and five valid accepts
per arm. The paired detection difference remains **0 percentage points**, with
no discordant primary decisions. The 650 artifact rows are not 650 independent
experiments: the scored corpus contains 40 corrupted and 40 valid packages.

All 16 validator mechanism-removal controls still fire: removing each family
check admits its five planted faults in each backend, while its five valid
controls remain eligible. Removing atomic writes still leaves scientific
decisions unchanged. Separate rollback controls leave zero rows with atomicity
and one planted partial row without it, for both databases.

## What changed in GIGI

The REST transaction route previously mutated the in-memory store directly,
without journalling those changes. It now validates in a private store, writes
one CRC-protected transaction frame, fsyncs it, then publishes the changes.
Both heap and mmap recovery understand the frame. Incomplete frames contribute
no changes; a torn suffix is preserved separately and removed before later writes.

Failed validation leaves live records and WAL bytes unchanged. Injected write
errors roll back bytes before publishing. If storage also prevents rollback,
the API explicitly reports an indeterminate outcome and poisons further writes.
Append semantics are preserved across startup's replacement of engine handles;
Windows rollback uses a separate write-capable handle for truncation.

The scope is the single-bundle REST endpoint used by this benchmark. It is not
a claim about the separate feature-gated interactive transaction API, concurrent
processes sharing one database directory, or physical power-loss tolerance.
The new transaction WAL opcode requires the repaired engine or a compatible
later version; older binaries cannot replay these new entries.

The same repaired binary also passes the separate live mixed-operation probe:
inserts, updates, increments and deletes survive two abrupt process restarts;
a deliberately failed transaction leaves its inserted row absent and earlier
updates/deletions unapplied. Moving a write outside the transaction leaves a
partial row, making the rollback control falsifiable. The original binary fails
the same probe at restart. Neither probe calls a manual snapshot endpoint.

Dedicated Rust checks cover every byte truncation of a transaction, later
commits after recovery, encrypted fields, index replacement, mmap/snapshot
replay and injected write failures. Five actual source mutants are caught:
omit persistence; split the atomic frame; publish before durable commit;
omit torn-tail recovery; replace append mode with a stale cursor. Each compiles
and fails an executed test assertion. Compiler failures do not count.

Final validation on the restored, committed source: `cargo test --locked
--all-targets` exited 0 with **1,639 passed, 0 failed, 19 ignored** across 222
target result blocks. The research repository's **28 unittest tests** also pass.
These are default-feature Windows results. Linux/Windows CI jobs were added,
but GitHub Actions was not run in this work. Exact counts, probe outcomes and
mutation receipts are in [verification.json](evidence/repaired-v2/verification.json).

## Frozen inputs and receipts

No corpus, oracle, validator, adapter, scorer, protocol or threshold changed.
All **11 frozen files** match the existing manifest. The corpus was not regenerated.

- Manifest SHA-256: `4cc0ce3f49efcc69c898e1dd4a6c552ebdd9e6b47f3423b2c2b45b2d88bf0c47`.
- Original engine: `a7549c2224e2831d87f904a9c77f378dee3756d0`.
- Repaired engine: `e4375cffb66509e59f90126a2e12a79157b9d661`.
- Repaired binary SHA-256: `a304beb9ef90fe63f1ce37322b1470d7b60ff6db7a309a0a6f881ce3d40805a6`.
- Environment: Windows 11 x86_64, Python 3.12.10, NumPy 2.4.0, SciPy 1.16.3,
  SQLite 3.49.1, default-feature debug engine build with debug information disabled.

The [original failure report](RESULTS.md) and all original evidence are retained.
The [repaired summary](evidence/repaired-v2/summary.json),
[complete raw run](evidence/repaired-v2/raw_run.zip), and
[engine verification receipts](evidence/repaired-v2/engine_verification.zip)
are separate artifacts. Their hashes are in
[checksums.json](evidence/repaired-v2/checksums.json).
API authentication headers are excluded. These are synthetic data, not lab data.

See the [reproduction guide](README.md) for the unchanged benchmark command and
the engine's `docs/TRANSACTION_PERSISTENCE.md` at the repaired commit for the
transaction contract and standalone verification commands. The engine and
research branches are local commits; this work did not push or deploy them.

## What the result supports

GIGI now satisfies this benchmark's durable-replay and rollback checks, matching
the SQLite comparator. Scientific predictions and eligibility decisions still
come from the shared SciPy model and Python validator. Geometry, native-kernel
speed, operator time and harder scientific error detection were not measured.
No new laboratory chemistry result or incremental detection advantage follows
from repairing transaction persistence.

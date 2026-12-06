# C1 implementation audit

The first live scoring run passed 12 unchanged C0 tests and 9 C1 tests (21).
Its source fingerprints, protocol freeze and complete receipts are retained.

Inspection then identified a coverage gap: the original C0 near-alias and
transport-only controls compute their explicit response curves locally.
Replacing the phase-map backend therefore did not send those particular curves
through GIGI. One additional C1 gate now generates the **same** near-alias and
two-cell transport curves through the live endpoint before applying the unchanged
noise, tracer and compatibility rules. No C0 file, rate, seed, threshold or
tolerance changed. That intermediate clean run required 22 tests (12 + 10).

The native mutation controller was launched using the passing 21-test initial
baseline before this extra gate was added. Its seven selected gate definitions
did not change; its restored full run uses all 22 tests. The initial controller
source is archived with those receipts. The checked-in controller requires the final 23-test baseline for reproduction.

The current post-audit source snapshot is freeze_v2.json; freeze.json records the first run.
Neither is a claim of external preregistration. This amendment strengthens
live coverage; it does not replace a failed scientific gate with an easier one.

A second audit added one adapter-specific check: a 250 h slow scalar phase
split into 100 + 100 + 50 h must retain both its initial-state and forcing
contributions. Two new source mutants reset state between long-phase requests
and between the 32-cycle/16-cycle batches. These concern new C1 transport code,
not changed C0 physics. The final clean suite requires 23 tests (12 + 11), and
the live workflow mutation set contains ten mutants. The first eight-mutant
run is retained; the final run repeats all ten. The native seven-mutant run
restored a passing 22-test suite; a subsequent clean final run executes all 23.
The v2 snapshot records this implementation audit, not a pre-scoring freeze.

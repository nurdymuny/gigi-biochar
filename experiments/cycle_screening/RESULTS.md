# C0 result: safeguards pass on the planted systems

Run date: 6 December 2026. **12 tests pass; all 9 actual source-removal mutants
are caught by assertion failures.** The protocol is an engineering validation
protocol, not a registered clinical or laboratory study.

| Check | Observed result |
|---|---|
| Two-pool recovery, supported shared coordinates | 1.7334753 mg |
| Same recovery model with a false identity link | 0.9661878 mg if composed naively; the anchor guard refuses that link |
| Correct supported pool permutation | Restores 1.7334753 mg |
| No shared-state calibration anchors | Unresolved |
| Noisy planted one-pool model | 128/128 correctly classified within the fixed family; 0 wrong |
| Noisy planted two-pool model | 128/128 correctly classified within the fixed family; 0 wrong |
| Near-aliased decay candidates | Both compatible; unresolved |
| Two-cell transport-only bed | Two observable modes; zero bound pools within the tracer-conditioned family |
| Tracer information absent | Unresolved |
| Clean-bed half-feed breakthrough, one pool | 6.885612 h, 4.577856 mg retained |
| Clean-bed half-feed breakthrough, two pools | 2.037483 h, 1.401306 mg retained |
| Constant 1 mg inventory with 1 mg/h routed feed for 10 h | 10 mg recovery, despite zero inventory loop area |
| Jordan-block settling counterexample | Spectral proxy 3 cycles; first 90% norm reduction at cycle 4 |

The refined breakthrough values replace the original 0.05 h grid estimates.
They do not represent measured filter performance.

Nine removed mechanisms, nine detected failures: shared-anchor validation,
coordinate alignment, generator mass conservation, real dwell time, forcing,
routed feed, tracer conditioning, preservation of ambiguous candidates, and
finite-state propagation for the settling score. The named failing logs and
source hashes are in [results](results/results.json).

Additional controls verify that AB/BA periodic cycles are phase shifts, that
affine forcing contributes to the order effect, and that doubling alone misses
a homogeneous nonlinearity. These mathematical counterexamples are not claimed
as nine additional software mechanisms or as chemistry discoveries.

## What this earns

The companion native GIGI upgrade also passes four evidence-contract tests,
with all four compiled source-removal mutants detected. Its standalone SUDOKU
and composite intent-gate endpoints pass 20 live checks across five planted
cases before and after an abrupt restart. The exact requests, responses and
binary fingerprint are in [engine evidence](engine_evidence/live_verification.json);
the [native mutation receipt](engine_evidence/mutations/mutations.json) records
each removed mechanism and confirms restoration of the original source.

The implementation can discriminate the deliberately separated toy responses
and can refuse specific unsupported interpretations. It does not establish
that real biochars have identifiable binding pools, that column parameters can
be inferred from available public data, or that GIGI predicts better than
SciPy. Full-state anchors and exact tracer cell counts are strong assumptions.
Correlated noise, calibration uncertainty, nonlinear loading and laboratory
transfer remain outside this C0 result.

C1 and the laboratory stages remain unrun. The [protocol](PROTOCOL.md) states
exactly what must change before interpreting real observations.

The final native full-suite run passed **2,114 tests, with 0 failures and 19 ignored**. The [engine manifest](engine_evidence/manifest.json) pins GIGI commit `47571963`, source fingerprints, compiler versions and all receipt hashes.

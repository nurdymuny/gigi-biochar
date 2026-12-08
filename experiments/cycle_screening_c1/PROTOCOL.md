# C1 protocol: frozen C0 controls through the live GIGI engine

6 December 2026. This protocol is fixed before the first C1 live scoring run.
It is engineering validation, not an externally registered laboratory study.

## Fixed inputs and outcomes

C0 commit 386084c1bedcb40cd4d33842b84a2db6c384e6d2 remains unchanged.
Reuse its exact 12 tests, constants, 48-cycle schedules, 128 seeds per truth,
0.01 mg noise, 0.01 family error rate and nine source-removal controls.
C1 loads a separate copy of the C0 module and replaces only its phase-map
calculation with HTTP calls. The SciPy reference remains a separate, unpatched
module. The original NumPy exponential remains an independent oracle too.

A phase map is obtained from zero initial state with feed, plus each unit
initial state without feed. This avoids subtracting two large forced responses.
The client composes maps and computes eigenvalues/steady states; those are
not claimed as native cycle-operator outputs. Native GIGI does the propagation
and independent input/export accounting.

Preserve 2000 h dwells with consecutive requests of at most 100 h, carrying
state and accumulating export. Preserve all 48 cycles with two multi-phase
requests (32 then 16 cycles), carrying state across the request boundary.
No rate, horizon, start state or noise threshold is changed to fit engine limits.
Record the chunk boundaries. The direct 48-cycle run must agree with both
SciPy and the phase-map composition; it exercises native inter-phase carry,
which isolated one-phase requests cannot test.

## Comparisons and tolerances

- Keep every original C0 assertion unchanged.
- Additional paired numeric comparisons: absolute 1e-9 plus relative 1e-9
  for mg inventories/exports and fluxes; physical clock values must match
  the submitted observation schedule. Report maximum absolute errors.
- Direct finite sequences: AB and BA from one common prepared state;
  periodic AB/BA phase-origin equivalence remains the original C0 control.
- Noisy scoring: generate observations from the SciPy truth and the same C0
  seeds; score fixed SciPy and fixed GIGI predictions against those identical
  observations. Require identical decisions, zero wrong counts and at least
  120/128 correct per planted truth.
- Near-alias and tracer controls retain the original C0 definitions.
- Response trace: keep real irregular clocks; test zero-loop-area routed feed,
  independent integration of concentration times flow (1/3, not 1/2), and
  same-shape/different-duration traces on one fixed window.
- Primary workflow comparison metric: number of predeclared corrupted requests
  refused and valid requests accepted, by each backend. No runtime superiority
  claim. The SciPy baseline includes independent unit, positivity and ledger
  validation; comparing against an unchecked expm alone would be unfair.
- Paired faults: undeclared loss, negative off-diagonal transfer, incorrect
  mass-unit allocation, incorrect input allocation, duplicate observation
  clock, negative starting inventory, and a tiny structural ledger fault.
  Include valid mg-P/hour and properly converted ug-P/hour requests. Detection
  means named refusal; unexpected errors and server crashes are not detections.

## Mechanism-removal controls

Replay all nine original C0 mutants unchanged against the SciPy reference in
a separate output directory. Additionally exercise eight corresponding shared
workflow/adapter mutants with the live backend. The ninth original mechanism,
structural mass conservation, is tested in the actual native engine below
rather than bypassing it with a Python precheck. Replace the real-clock and
forcing changes in the HTTP adapter, since the frozen SciPy implementation is
not called by that backend. Remove the shared anchor guard, coordinate
alignment, tracer conditioning, ambiguity preservation, routed-feed term and
finite-settling propagation from isolated copies of the shared workflow.

Compile seven independent mutations of GIGI's actual response.rs and run each
in a fresh full gigi-stream process against a named C1 gate: forcing, phase
carry, real clock, independent export, mass-unit conversion, structural ledger
guard, and concentration-flow product integration. No shim server or fake
HTTP response substitutes for the engine. Mutated sources must compile.
The named gate must fail an assertion, not an import/compile/runtime error.
A valid request refused by a damaged propagator counts as a behavioral failure
and is disclosed separately from a numerically wrong HTTP 200 response.

The tiny-loss fixture is selected to exceed the structural tolerance while
remaining below the runtime ledger tolerance, so removing the structural guard
cannot be masked by a different guard. Record exact requests and responses.

Restore the original engine source bytes, rebuild, and rerun clean C1.
Retain binary fingerprints, source hashes, logs, HTTP receipts and failure
details. Preserve earlier C0 receipts and the 40/40 package benchmark.

## Attribution and scope

Shared-state identification, tracer conditioning, model compatibility and
pool labels belong to the Python workflow, not the stateless physics endpoint.
SUDOKU's field-level missing-evidence contract remains covered by the pinned
C0 native evidence; C1 must not relabel that earlier run as new physics testing.
No rates are fitted, no chemical data are added, and no priority claim is tested.

# Column calibration and the test of GIGI's contribution

6 December 2026 · Protocol v0.1 · Design decisions, not measured results

This amendment resolves the four follow-up review findings in the research
design. It does not supply missing calibration measurements or assert that
the resulting experiments have passed. It governs the
[research spec](PHOSPHORUS_RELEASE_RESEARCH_SPEC.md) and
[engineering spec](GIGI_RESPONSE_ENGINE_SPEC.md) where their earlier wording differs.

## 1. Attribution and independent scientific work

The mechanistic model predicts the response. Its equations, calibrated
parameters, initial conditions, boundary conditions and measurement model
determine the prediction. GIGI can execute the admitted linear model and
organize its input/output records and checks. A PHREEQC calculation must be
attributed to PHREEQC and its selected chemical database, not to a native GIGI
chemistry solver.

Augmented matrix exponentials, physical-time integration, profile likelihood
and T-optimal design are established methods. Their implementation here is
engineering, not a mathematical novelty claim. SciPy already provides
[matrix exponentials](https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.expm.html).
The present independent Python RK4/closed-form probe is a numerical oracle
for synthetic fixtures. It is not yet a calibrated scientific instrument.

Current implementation status: GIGI commit `f01f264a`, on the local
`feat/forced-response` branch, implements the native linear P-compartment
response and physical-time trace comparison. It is not merged/deployed.
`DISTINGUISH_MODELS`, profile likelihood, uncertainty propagation and design
ranking are not implemented by that commit. Previous records of 24 focused
tests, ten killed mutations and 15 live checks concern numerical/software
behavior, not prospective chemical accuracy.

The chemistry workflow may use a pinned, independently verified Python/SciPy
or PHREEQC reference without waiting for additional Rust work. Qualification
of that reference requires conservation, numerical convergence, calibration,
an observation/noise model and independent validation. Native equivalence is
required only to use or make claims about the native backend. Both backends
must accept the same scientific inputs; using another backend is not a way
to waive missing calibration.

## 2. Predeclared software comparison

**Primary question:** with the same model, data, scientific checks and operator
policy, does the GIGI-backed workflow prevent more known invalid analysis
packages from being accepted for scoring than a SQLite/Python/SciPy workflow?

Use a common solver and shared scientific validator in both arms to isolate
the record-management contribution. Test native-versus-reference numerical
equivalence separately. SQLite receives proper transactions, constraints,
source/model hashes and the same validators; a deliberately unvalidated
baseline would not measure GIGI's incremental value. Record implementation
effort, but do not handicap the baseline to manufacture an advantage.

Before running either arm, freeze a versioned fixture manifest containing
eight error families and five variants per family (40 corrupted packages),
plus 40 matched valid packages. These are proposed benchmark fixtures, not
already generated or executed cases:

| Family | Planted fault | Matched legitimate control |
|---|---|---|
| Units/analyte basis | mg PO4 treated as mg P; concentration treated as mass | Documented elemental conversion and flow/volume |
| Clock | Shifted origin, changed duration or discarded phase boundary | Declared unit conversion preserving physical time |
| P accounting | Export or withdrawn sample omitted | Complete measured/supplied ledger |
| Provenance/currentness | Data/model changed while old prediction remains eligible | New revision explicitly regenerates dependents |
| Experimental identity | Calibration and scored units overlap or aliases hide overlap | Disjoint units with a recorded material-lot block |
| Calibration domain | Scenario coefficients promoted as measured condition-specific rates | Scoped calibrated parameter set with evidence |
| Numerical applicability | Tracer-required resolution reduced to fit a state cap | Adequate external solver or verified reduction |
| Scoring freeze | Outcome-informed refit presented as a prospective prediction | Frozen prediction followed by append-only outcome |

Exactly one declared defect is injected into each corrupted fixture; keep the
expected decision and reason in a separate oracle. Variants must not be trivial
byte copies. Freeze names, hashes, expected decisions, seeds and evaluator code
before results are inspected. An error is **caught** only if acceptance for
scoring is actually prevented with the correct named reason before the scored
result is emitted. Logging an ignored warning does not count. A crashing
workflow or absent output is an operational failure, not a detection success.

Primary metric for each arm is caught/40, reported with false refusals/40 on
the valid controls. Compare the paired detection difference **only at zero
observed false refusals** in this finite benchmark. Otherwise report both
rates and failure cases, and make no superiority claim. Always-refuse fails
the valid controls. Publish per-family counts, discordant pairs, operational
failures and the complete denominators. No row-level confidence interval or
population/general reliability claim is justified by these designed fixtures.

The scientific validators must receive mechanism-removal tests. Backend
attribution also requires an ablation of the claimed backend safeguard while
the common validator remains intact. If detection is unchanged, credit the
common validator. If both workflows catch the same faults, report equivalence
on these fixtures and **drop the incremental error-detection claim**.

Secondary endpoint: successful clean replay produces the same frozen decisions
and numerically equivalent results within preregistered tolerances. Report
success/failure, commands and environment. Human time-to-reproduce and speed
superiority are not endpoints of this benchmark; they require a separate
operator/runtime study. No benchmark advantage has yet been established.

## 3. Hydrodynamics chooses the model; software does not

The native limit is **32 total P state variables**, not 32 spatial cells.
For a simple chain with one mobile aqueous inventory plus one retained pool
per cell, at most 16 cells fit; with two retained pools, at most 10 fit.
Additional mobile/immobile inventories reduce these counts further. General
compartment models need not be a uniform tanks-in-series chain.

For N identical ideal mixing tanks, independent residence-time variances add:
mean = tau and variance = tau squared/N. Thus N = tau squared/variance for
that model. Matching a high-Peclet axial-dispersion variance gives Pe roughly
2N, **not a universal identity**. Boundary conditions and the matching
convention matter; the IAEA guide also quotes 2(N-1) as a large-N approximation.
Fit the full tracer curve and inspect tails rather than using that conversion
as an exact calibration formula. [IAEA RTD guide, sections 5.1–5.2](https://www-pub.iaea.org/MTCD/publications/PDF/TCS-31_web.pdf).

Use bromide or another tracer only after checking recovery, background,
interaction with the material and the tested solution chemistry. Record inlet
pulse shape, tubing/dead volume, actual flow, outlet concentration, sampling
windows, recovery, tail truncation and uncertainty. Account for a finite inlet
pulse by input/output convolution or an appropriate measured-input model.
Fit hydrodynamic parameters before fitting reactive P parameters, then
propagate their uncertainty rather than silently treating the estimates as exact.
Check the relevant A/B/R solution conditions and conditioning histories;
do not assume hydrodynamics is invariant after material or chemistry changes.

Distinguish a fitted number of physical mixing compartments from a numerical
mesh. Refining a numerical mesh must hold the inferred physical dispersion
fixed. Adding serial perfectly mixed tanks at fixed total residence time
changes dispersion and is not, by itself, a valid grid-convergence check.
PHREEQC's transport specification separately exposes cell count and
dispersivity. [USGS TRANSPORT documentation](https://water.usgs.gov/water-resources/software/PHREEQC/documentation/phreeqc3-html/phreeqc3-56.htm).

Before scoring, compare spatial and temporal refinements at fixed physical
parameters. Predeclare tolerances for exported P and the scored concentration
trace from the analytical error budget and practical decision margin. Record
the actual differences. If resolution needs more than 32 states, use a
verified sparse/reference or reactive-transport solver. A reduced model is
eligible only after its endpoint error is bounded over the declared calibration
domain. Never lower N or change dispersion merely to satisfy a work budget.
USGS explicitly demonstrates grid/time refinement and cases needing 100 or
more cells; a converged small example is not a universal resolution guarantee.
[PHREEQC Example 15](https://water.usgs.gov/water-resources/software/PHREEQC/documentation/phreeqc3-html/phreeqc3-77.htm).

Linear kinetics also needs a declared validity envelope. Low concentration
alone does not guarantee it: occupation, competition, pH and mineral changes
matter. As an illustrative derivation, for q = qmax K C/(1+K C), the dilute
linear approximation has relative error K C against q. A chosen relative
tolerance epsilon therefore requires an upper plausible K times Cmax no
greater than epsilon **for that specific model**. This algebra does not
validate Langmuir chemistry or select epsilon for the experiment.
Test loading and unloading over the intended range; if the envelope fails,
use nonlinear chemistry rather than silently extrapolating the linear kernel.

## 4. Calibrate conditions before the scored crossover

Use distinct physical units for development, independent validation and final
scoring, with material-lot and packing blocks recorded. Do not split effluent
fractions from one column into different cohorts. Replication and analytical
precision are determined from pilots and the desired effect, before scoring.

| Cohort | Purpose and measurements | May influence the final model? |
|---|---|---|
| Hydrodynamic/analytical pilots | Tracer response, blanks, recovery, flow/volume, detection limits, analytical precision | Yes, before freeze |
| A-only calibration | Loading, washout/release and inventory under A over the candidate envelope | Yes |
| B-only calibration | The corresponding measurements under B on separate units | Yes |
| R-only calibration | Release kinetics under the common final challenge R, including relevant initial loading states | Yes |
| Switch development, if needed | A→B, B→A and transitions to R on separate development units; test whether fixed-condition models transfer across a switch | Yes; these are never scored as prospective successes |
| Independent validation | New units, withheld excitation levels or schedules, including the intended transitions | No routine fitting; failure returns the protocol to development and requires a new independent validation set |
| Scored crossover | Randomized A→B versus B→A, followed by the same R; final export/inventory endpoints | No parameter fitting or model selection |

Construct A_A, A_B and A_R from a low-dimensional, physically constrained
parameterization, not independent free matrix entries. Share geometry,
elemental bookkeeping and justified parameters. Identify condition-specific
rates from the corresponding calibration data, with joint uncertainty,
residual checks, identifiability/aliasing diagnostics and scope. Keep a common
state basis across conditions; a new chemical phase or a changed meaning of
“retained pool” may invalidate simple state carry and require an explicit
validated mapping or a different solver.

Single-condition fits are necessary but do not prove switching validity.
Changes in pH, ions or mineral phases can introduce new dynamics; the separate
transition-validation cohort is what checks that omission. Calibrate the
common final challenge too: knowing A and B does not determine release under R.

Measure actual feed composition, P analyte basis, flow, temperature, relevant
solution chemistry, native-P background, initial/remaining inventory and all
export/sample losses. Loading-only batch summaries cannot identify column
dispersion or condition-specific release kinetics. Obtain time-resolved loading
and release records with independent unit identities. Fit a one-pool null and
identifiable alternatives using the same admissible calibration evidence.

Freeze model structure, parameters/uncertainty, solver/database versions,
readout, tolerances and scoring code before scored-column outcomes. For the
**whole-sequence prediction**, also freeze the initial-state inference rule
and propagate forward without scored-P updates. For the separate
**state-conditioned final-release prediction**, allow only the preregistered
pre-challenge state measurements and their uncertainty; freeze that prediction
before R begins. A retrospective fit is a new analysis, never a replacement
for the frozen prediction.

## 5. Readiness and the next concrete deliverable

| Gate | Required artifact | Present status |
|---|---|---|
| Numerical calculation | Versioned reference, conservation and independent numerical checks | Synthetic native/Python checks exist; chemical reference qualification pending |
| Hydraulic applicability | Qualified tracer data, fitted transport and resolution evidence | Missing for the intended columns |
| Chemical calibration | A/B/R datasets, parameterized fits, uncertainty and linear/nonlinear scope | Missing for the intended columns |
| Transition validity | Independent prediction of the intended switches and final challenge | Missing |
| Prospective scoring | Disjoint unit manifest, frozen predictions, outcome blinding and scoring rules | Protocol only |
| GIGI benefit | Frozen paired fixture benchmark and backend ablation | Specified here; not implemented or run |

The next scientific deliverable is a calibration/data-request package covering
these cohorts and fields, and a reference model that can ingest them. Public
data can qualify methods or suggest parameter ranges, but must remain labeled
as scenarios unless they match the material, conditions and measurement design.
No identified public archive currently supplies the required A/B/R column
calibration package. Another native verb is not the prerequisite for this work.

The numerical API remains callable for valid synthetic or hypothetical models.
It does not currently enforce this experiment-readiness protocol. Do not
confuse successful HTTP execution with readiness for a chemical prediction claim.

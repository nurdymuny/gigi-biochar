# C2 protocol — frozen before scoring
Date: 2026-12-06. Retrospective secondary analysis; the data have already been inspected.
No prospective/blinded validation, real source retraction or new laboratory experiment is implied.

## Inputs and independent questions
Use unchanged wang_kinetics.json (72 summary means/SD, six materials, 12 times)
and isotherm_records.json (540 observations, 36 formulations), plus capture_records.json
only for a deliberately ineligible cross-study capacity record. Do not merge study/material identities.
Preserve negative uptake and nulls. Published SD is not SE; zero rounded SD is not infinite precision.
C0/C1 source, protocols and evidence remain frozen.

1. Predict later Wang mean uptake from times <=6 h, scoring all times >6 h (8,12,24,48,72).
Fit each material separately with q(t)=a*(1-exp(-k*t)), q(0)=0 as an explicit model assumption.
Signed a in [-1000,1000] mg/g, k in [1e-5,20] h^-1. Deterministic multistart unweighted
least squares, starting k at .001,.01,.1,1,10. Do not use held-out means/SD to fit or select.
Report per-material MAE and RMSE versus carrying forward the measured 6 h mean, and macro MAE.
Flag fits at numerical bounds. No confidence intervals or significance claims from correlated summary rows.
GIGI and SQLite use identical retrieved training data and the same SciPy fitter. GIGI propagates
the fitted model through forced-response; the reference uses scipy.linalg.expm plus a closed form.
For native execution encode absolute amplitude as the initial amount in a conservative
two-compartment transfer, then apply the fitted sign to transferred inventory. This is a
phenomenological representation normalized to 1 g, not measured total P inventory or a validated batch mass balance.
Compare every held-out prediction at atol=1e-8, rtol=1e-9, preserving the real clock.
Prediction superiority over the carry-forward baseline is a model result, not a GIGI advantage.

2. Decision replay: illustrative uptake requirement q(2 h)>=8 mg/g and active supporting evidence.
The threshold is exploratory and previously inspected, not regulatory or selected for clinical/field benefit.
GIGI SUDOKU is compared with independent SQLite CASE expressions implementing the SAME three-valued rules:
known failure dominates; otherwise any unknown yields unmeasured; otherwise satisfied.
Global sat if any satisfied, unknown if any viable unmeasured (or empty), otherwise unsat.
Compare full per-field and candidate evidence, not just top-ranked results.
A separate question requires post-loading release <=0.1 mg/g. No such values exist here: retain null.
No uptake-only record may be certified for that question.

Replay initial support; hide/reveal La-BC's real 2 h observation; withdraw/restore its support;
encode Mg-BC's real value in ug/g then normalize; introduce a Padilla Qmax record that is NOT
a Wang 2 h uptake observation; and ask for missing release measurements.
These are labeled simulated evidence events, not discoveries of actual source errors/retractions.
The application explicitly stores append-only decision revisions and selects the latest revision.
No automatic dependency invalidation is attributed to either database.
For Padilla, ask only whether each formulation has any negative uptake observation in the archive.
This descriptive sign query does not establish release after loading or performance across independent studies.

## Primary paired metrics and attribution
For the exact same requests count unsupported satisfied decisions, missed eligible decisions,
incorrect failed/unmeasured distinctions, stale revisions and per-field mismatches versus an
independently constructed source-derived oracle. Report denominators and all discordances.
Both backends receive identical normalized input, versions and rules. Native SUDOKU supplies
constraint evidence; SQLite supplies explicit SQL CASE evaluation. Units, source-context validation,
support revisions and kinetic fitting are shared Python. Do not credit those safeguards to GIGI alone.
No speed, developer-time, code-size or scientific superiority claim is predeclared.
An exact tie is a valid result.

## Controls and mutation requirement
Keep valid eligible and known-failed cases, hide/reveal, withdraw/restore, a scope mismatch,
unit equivalence, signed uptake, and missing release. Every selected mutation must compile/run
and cause exactly one named assertion failure with zero test errors; a crash/import/build error
or empty selection is not a detected mechanism.
Shared mutations (train/test boundary, signed uptake, unit conversion, study/quantity scope,
latest-revision selection) run once per backend. SQLite-specific missing and failure-precedence
mutations exercise its SQL. Native SUDOKU missing-evidence, failure-precedence and incomplete
counterfactual mutations are compiled into actual gigi-stream executables and exercised through
the C2 live gates. Restore exact source bytes and rerun the clean suite.
A mutable staging defect may be fixed, but preserve initial run receipts and disclose amendments.
No fit or decision threshold may be relaxed after scoring.

## Scope
Uptake models cannot supply cycle certificates, column transport, safe regeneration,
hidden-pool identity, or cross-material causal effects. All data remain public-study measurements;
test-event corruptions are kept separate from the unmodified source files.

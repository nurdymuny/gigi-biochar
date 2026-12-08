# GIGI measured response and experiment design

**Model-first companion to the phosphorus research specification**  
6 December 2026 · v0.2 · Native linear-response prototype exists; chemical calibration and model-discrimination remain proposed

## The ambition

Build a research workflow that uses **calibrated mechanistic models to predict a measured response to a specified intervention, records which assumptions support the prediction, and selects a measurement that distinguishes competing models**. The model supplies the scientific prediction; GIGI can execute an admitted model and manage the records and checks. Its incremental contribution requires a separate benchmark. Biochar phosphorus retention and release is the first application. The same infrastructure could support reaction kinetics, environmental transport, and other biological or chemical experiments.

This preserves the larger research goal. Qualify the scientific reference model and its calibration before claiming chemical prediction. Further Rust integration is a parallel engineering activity, not a prerequisite for chemistry. Improved software cannot reconstruct experiments that were never measured, but it can make the eventual experiment substantially more informative.

The first scientific target is prospective prediction of phosphorus export under declared changing conditions. Controlled recovery and transfer to another material lot are later, separate acceptance stages. None is an achieved claim.

## What the criticism establishes

| Existing operation | What is mathematically useful about it | What this application additionally needs |
|---|---|---|
| COMPARE_PATHS | Bounded comparison of geometric paths with an explicit matching witness | A second comparison that preserves physical timing, flow, mass, and exposure boundaries |
| TRANSIENT_GAIN | Fixed-time state amplification in a declared metric; an honest contraction answer for passive models | Forced input/output response and measured output peaks, even when the state norm contracts |
| TRACK_MODE | Comparison of whole eigenspaces rather than unstable eigenvector labels | Optional timescale/conditioning diagnostics; no automatic identification of chemical species |
| Evidence registry and settling-applicability adapter | Separates numerical calculations, observed records and physical applicability | Versioned chemical models, measurement operators, uncertainty and missing-evidence decisions |

These are different observables and contracts, not a ranking of verbs as strong or weak. Preserve existing semantics. Add a complementary response layer rather than changing Fréchet distance into a timing metric or forcing TRANSIENT_GAIN to produce a value above one.

The [audit response](PHOSPHORUS_SPEC_REVIEW_RESPONSE.md) derives the limited contraction theorem and gives explicit counterexamples to broader claims in the review. The [analytic check script](check_review_math.py) is a design aid, not evidence that a GIGI implementation passes.

### Existing code to reuse, and its status

Audit baseline: GIGI main `b856f98b3f6dc9dabca3d07f176367b02e89b43a`; the active checkout is a different, dirty research branch. COMPARE_PATHS (`be045b81`) and TRACK_MODE (`70cfdaf5`) are ancestors of that main. TRANSIENT_GAIN (`98d667c1`) is not. Reuse their validated matrix decoding, numerical diagnostics and receipt patterns where appropriate; do not assume the three can be used together from the current binary.

`docs/SETTLING_APPLICABILITY_SPEC.md` and its Python adapters are present on main. They explicitly separate model arithmetic, observations, forcing applicability and hardware qualification, and include measured-input replay. Their reported acceptance is a one-node RC application result. The native `src/geometry/passive_network.rs` and `docs/CONDUCT_SETTLE_RESULTS.md` are local working-tree files absent from audited main. Therefore the adapter's committed documentation does not establish a self-contained, buildable native chemistry capability on main. Check and deliberately integrate dependencies in an isolated worktree before reuse.

A bounded source search did not identify an integrated general forced chemical input/output and model-discrimination API. That is a scoped finding, not a claim that no useful lower-level component exists.

## Implementation status and governing amendment

The [column calibration and benchmark protocol](COLUMN_CALIBRATION_AND_BENCHMARK_PROTOCOL.md) governs attribution, the software-comparison metric, tracer-derived hydrodynamics, resolution, and disjoint A/B/R calibration/validation/scoring cohorts. The numerical methods below are established methods, not mathematical novelty. GIGI commit `f01f264a` on local `feat/forced-response` implements the phosphorus-compartment subset of FORCED_RESPONSE and the physical-time comparison subset of RESPONSE_TRACE as REST/library calls. It is not merged or deployed. Its Python RK4/closed-form probe is a synthetic numerical oracle, not a calibrated chemistry instrument. DISTINGUISH_MODELS remains design-only.

## Three capabilities and their scope

### 1. RESPONSE_TRACE: keep the clock and phosphorus ledger

First implement a pure numerical/application reference for comparing observed or predicted responses. It accepts an event-relative physical clock, measured quantities, units, optional flow, and declared sampling/interpolation semantics. No dynamic time warping, per-curve rescaling, fitted phase shifts, or arbitrary time-origin adjustment.

Return separately:

- Pointwise errors over the declared common observation window, with a documented common-grid/interpolation rule and excluded regions.
- Cumulative mass where concentration and flow/collection volumes support it; fixed sampling windows and integration error/sensitivity.
- Measured peak and observed threshold-crossing bracket; never a certified continuous peak from sparse samples.
- Arrival-time moments when a nonnegative flux and a nonzero normalizing mass make them meaningful. Signed net exchange is not a probability distribution.
- Agreement with measurement uncertainty, and reasons the data cannot decide a comparison.

Refuse unsupported time extrapolation, duplicate clocks, unapproved large gaps, missing required flow, and incompatible analyte bases. A flow-weighted quantity requires its flow record. Do not silently replace concentration by mass or censor negative net exchange. Disclose finite-record truncation and the distinction between an observation and an interpolation assumption.

**Discriminating control:** two traces with identical geometric paths but different durations must have the same shape-only comparison and different physical-time/mass results. Both outcomes are correct for their respective questions.

### 2. FORCED_RESPONSE: intervene and predict the measured output

Version 1 solves a bounded piecewise-constant linear model with explicit input and output maps:

$$
\dot x=A_jx+B_ju_j+b_j,\qquad y=C_jx+D_ju_j+d_j.
$$

Each phase has a declared duration, model revision, units and applicable conditions. State is carried through every phase; predicted output must never be used to reset the state to a measured value. The initial state must be independently specified or estimated from a disjoint calibration phase, with its uncertainty.

The local native prototype admits 1–32 total P states, 1–8 input/output channels, at most 64 phases and 4096 observation times, with finite-input and integration-work bounds. This is a backend limit, not a physical resolution rule. A chain with an aqueous inventory and one retained pool per cell fits at most 16 cells; two retained pools fit at most 10. Fit hydrodynamics from qualified tracer records and establish convergence at fixed physical dispersion. If the required model exceeds the limit, use a verified external solver or validated reduction; never coarsen the physics to fit the native budget. The general linear-response class below is a proposed extension, not implemented by this P-only kernel.

Use an augmented matrix exponential for constant forcing, including singular A, rather than an inverse-A formula. A second augmentation can integrate output flux. Include a synthetic pulse discontinuity exactly at the phase boundary; conventions for sampling the left/right side must be explicit. Matrix-exponential agreement checks are numerical diagnostics, not a rigorous forward error certificate.

Two model classes have different contracts:

| Class | Additional requirements | Valid result |
|---|---|---|
| General linear response | Declared state/input/output coordinates and dimensions; complete finite matrices | Conditional numerical response, without automatic physical positivity or conservation claims |
| Phosphorus compartment model | States are P amounts; nonnegative initial inventories and admitted inputs; Metzler generator; explicit inflow/outflow/reaction ledger and conserved-element weights | Conditional physical response with positivity and mass-balance diagnostics |

Compartment losses must match recorded exported flux or explicitly modeled sinks. Internal transfer cancels in the total-P balance. A nonnegative state is not guaranteed by clipping a negative numerical result. Refuse materially violated positivity or conservation, and separately report small numerical residuals with predeclared tolerances. Changes in liquid volume and sample withdrawal need explicit balance-preserving event maps; v1 should refuse unimplemented event types.

Units belong to each state, input, output and matrix entry, not one shared text label. A switch from mg to µg must transform the model, observations, constraints and uncertainty together. General basis changes also transform positivity cones and measurement maps; preservation of a Euclidean matrix norm is not sufficient.

Return the predicted output trace, integrated export, remaining inventories, phase boundaries, model/input/initial-state hashes, independent-reference diagnostics and applicability disclosures. A sampled output maximum is a sampled maximum. Continuous-time peak certification is a later capability with an explicit enclosure/search contract.

**Do not fold this into TRANSIENT_GAIN.** The latter retains its exact question about initial perturbations. Forced response answers a different experimental question.

### 3. DISTINGUISH_MODELS: proposed application-layer model discrimination

This starts in the application layer. It accepts competing, physically admissible models; calibration data and their noise model; allowed interventions and measurement schedules; and resource constraints.

First distinguish three problems:

1. **Structural ambiguity:** even perfect observations under the chosen experiment cannot distinguish the models or parameters.
2. **Practical ambiguity:** finite, noisy measurements are insufficient, although a different experiment might distinguish them.
3. **Predictive adequacy:** parameters can be uncertain while a specific output is nevertheless well predicted.

Use profile likelihood or an independently checked equivalent to assess parameter/output uncertainty. A local sensitivity matrix is a useful screening calculation, not a standalone proof of nonlinear identifiability. Structural observability of a known linear system and identification of unknown parameters are also different tasks.

Rank an explicit finite candidate set by noise-scaled output disagreement, allowing each rival model to refit nuisance parameters to the calibration data. Inspect whether added measurements separate plausible rivals after that refitting. Start with a T-optimal/model-disagreement design; use expected information gain only with justified model and parameter priors. These are established methods, not new mathematical inventions. See [profile-based experimental design](https://www.nature.com/articles/s41540-023-00325-1).

For finite model ensembles, distinguish minimum separation over the supplied ensemble from an enclosure over a continuous parameter region. A sampling result cannot become a robust certificate by renaming it. Unknown analytical precision or unstable candidate rankings should trigger a specific next-measurement request.

Return ranked conditions, the measurements/times driving each separation, rival predictions and uncertainty, cost assumptions, and explicit `not_distinguishable` cases. Do not force a winning mechanism.

## Chemical fidelity beyond v1

The next layer is an adapter to a validated reaction/transport solver. [PHREEQC](https://water.usgs.gov/water-resources/software/PHREEQC/documentation/phreeqc3-html/phreeqc3-2.htm) and [PhreeqcRM](https://pubs.usgs.gov/publication/70189910) provide existing chemistry and coupling infrastructure. GIGI should manage declared models, parameters, conditions, results and their evidence; it should not silently invent thermodynamic constants or call an external calculation a native engine feature.

Version 2 can add nonlinear competition, mineral precipitation/dissolution and declared variable flow. Each adapter pins the solver/database revision, species and elemental bases, initial solution/solid state, boundary conditions and convergence evidence. Benchmark speciation and conservation before evaluating phosphorus predictions. Missing chemistry remains a scenario assumption.

Version 3 can select operating schedules subject to capture, release, material-loss and resource constraints. Initially this is robust selection over finite candidate schedules and explicitly bounded model sets. Continuous optimal control or universal performance guarantees are not v1 promises. A model-recommended schedule must beat a predeclared feasible baseline in independent measurements before “controls release” becomes an empirical claim.

## Acceptance gates and order of work

| Gate | Planted fixture / independent reference | Mechanism removal that must fail |
|---|---|---|
| R1 Physical timing | Equal geometric paths with different clocks; analytic integrals 1 and 3 | Replace clocks with row indices or warp to a common duration |
| R2 Forced state carry | Closed-form one-pool phase schedule and a coupled two-pool example | Reset state between phases or omit forcing |
| R3 Output versus state | Contracting state with an interior output peak; exact independent solution | Substitute state gain for output response |
| R4 Mass and units | Inflow + initial P = final inventory + exported P, including withdrawal events where supported | Drop an export term or convert observations without the model |
| R5 Genuine discrimination | Noiseless one-pool source fits its own response; well-separated two-pool source fails that null on held-out excitation; aliased two-pool source is unresolved | Classify any order effect as two-pool, or force a winner in the aliased case |
| R6 Honest uncertainty | Known-noise simulation ensembles with predeclared coverage/false-positive tolerances | Treat means as independent replicates, set missing noise to zero, or calibrate on holdout outcomes |
| R7 Valid design ranking | Analytic simple example and independent solver: an informative intervention separates rivals; an uninformative one does not | Rank prior to nuisance refitting or ignore the measurement-noise scale |
| R8 Real execution | Native and HTTP results match independent references and include traces, not an empty success envelope | Bypass dispatch, drop witnesses, or read a stale model revision |

The one-pool check is not an always-refuse test: the identifiable two-pool fixture must succeed, and the deliberately aliased fixture must remain unresolved. In noisy ensembles, predeclare a false-positive rate rather than demand zero false positives from a valid statistical test.

Work plan (scientific work and native integration proceed independently):

1. Freeze these contracts and analytic fixtures; implement RESPONSE_TRACE and FORCED_RESPONSE in an isolated reference harness. Demonstrate that the proposed observable resolves the review's counterexamples.
2. Parallel engineering: maintain and selectively extend the native kernel/HTTP implementation on `feat/forced-response`. Verify fresh binaries, all-target tests and mechanism removals when code changes. This is not a prerequisite for steps 3–5 using a qualified scientific reference. Preserve the user's existing working tree.
3. Develop the scientific reference and model-discrimination/design adapters independently of the native backend. For a GIGI-specific benefit claim, run the separately preregistered paired workflow benchmark: 40 planted-invalid packages and 40 matched-valid controls, error-detection fraction at zero observed false refusals, per-family results, and backend-safeguard ablation. Both arms receive the same solver and scientific validators. Credit shared validation when it explains detection; a tie means no demonstrated incremental detection benefit. See the governing protocol for the frozen fixture manifest and scoring requirements. No speed or operator-time superiority claim is in scope.
4. Replay suitable public observed responses. The newly acquired flooded-soil archive is a measurement-data candidate, not a controlled flow/reversal benchmark. Field bioretention and tile-drain sources are separate transport benchmarks only after metadata review.
5. Acquire qualified tracer data and separate A-only, B-only and final-challenge R calibration data; fit constrained parameterizations with uncertainty. Validate fixed-condition and switched predictions on separate units, then freeze and score the inventory/state-aware crossover on new randomized columns. Single-condition calibration does not establish switching validity. Only later score a model-selected intervention.

The local Rust prototype is numerically qualified for its declared scope; this document does not deploy it or establish chemical accuracy. The immediate recommendation is **reference-model and calibration planning now, with GIGI integration and its benefit benchmark in parallel, followed by independent transition validation and prospective biochar scoring**. Missing calibration is a scientific blocker; a native port is not.

```mermaid
flowchart LR
    A[Measured inputs, clocks and inventories] --> B[Declared model and measurement map]
    B --> C[Forced response with mass balance]
    C --> D[Physical-time comparison with observations]
    D --> E[Which models remain plausible?]
    E --> F[Select an informative intervention]
    F --> G[Freeze prediction before experiment]
    G --> H[Independent measured outcome]
    H --> D
```

# Cycle certificates: screening phosphorus sorbents by what they do around a loop

**A research and engineering specification for GIGI**
Prepared for Bee Rosa Davis · 6 December 2026 · Version 0.3 · Proposed research. The only results here are synthetic checks. Run `python -m experiments.cycle_screening.run_c0 --mutations`; see [C0 protocol](../experiments/cycle_screening/PROTOCOL.md) and [results](../experiments/cycle_screening/RESULTS.md).

## The claim we are trying to earn

A biochar is usable when it behaves well under repeated changes of condition: storm then baseflow for a filter, load then elute for a recovery sorbent. Capacity ($Q_{\max}$) is a single-condition equilibrium number and does not determine either.

**Target result.** Calibrate a sorbent from a limited set of single-condition and switching experiments tied to one shared state definition, compose those measurements into a prediction of a multi-condition cycle it has never been run through, freeze the prediction with its uncertainty, and score it against independent columns. Where the calibration cannot support a prediction, the answer is unresolved. If independently validated across materials and protocols, this could establish a more useful screening standard than capacity alone. The composition residual measures predictive inadequacy of the declared state and model; it does not by itself identify material memory. Neither outcome has been reported for phosphorus sorbents in the searches run for this document; that is a targeted search, not a systematic review.

C0 below is synthetic engineering validation. Laboratory prediction, transfer and novelty remain unearned claims. Each subsequent stage has a falsifiable gate; publication is not guaranteed.

## Mathematics

### Phase maps and the cycle operator

State $x\in\mathbb{R}^n_{\ge 0}$ holds amounts of elemental P in compartments (mobile, bound pools). Condition $i$ has a generator $A_i$ (Metzler, column sums equal to minus the export rates), a feed vector $b_i$, an export row $e_i$, and a dwell $\tau_i$:

$$
\dot x=A_ix+b_i,\qquad T_i(x)=e^{\tau_iA_i}x+c_i,\qquad c_i=\int_0^{\tau_i}e^{sA_i}b_i\,ds .
$$

A cycle $\gamma=(i_1,\dots,i_k)$ is the composition $T_\gamma=T_{i_k}\circ\cdots\circ T_{i_1}$, an affine map $x\mapsto M_\gamma x+c_\gamma$ with $M_\gamma=e^{\tau_{i_k}A_{i_k}}\cdots e^{\tau_{i_1}A_{i_1}}$. $M_\gamma$ is the monodromy (cycle-return) operator on perturbations. This is standard periodically driven linear-system mathematics, not GIGI's SU(2) holonomy contract.

### The certificate

If $\rho(M_\gamma)<1$ there is a unique limit cycle $x^\circ_\gamma=(I-M_\gamma)^{-1}c_\gamma$. On it, define per cycle:

| Quantity | Definition | Unit |
|---|---|---|
| Yield $W$ | P exported during phases routed to recovery | mg P |
| Leak $L$ | P exported during phases routed to the environment | mg P |
| Capture $\eta$ | $W/(W+L)$; the ledger gives feed $=W+L$ on the limit cycle | – |
| Productivity $\Pi$ | $W/\sum_i\tau_i$ | mg P h⁻¹ |
| Memory $\mu_1$ | $\rho(M_\gamma)$, the leading Floquet multiplier | – |
| Spectral decay proxy | $\ln 0.1/\ln\mu_1$; asymptotic, not a finite settling guarantee | cycles |
| Finite settling | Measured norm/observable falls below a declared tolerance from a declared start, with a specified stay-below window and horizon | cycles |

A recovery sorbent, or a filter that is regenerated or harvested, is judged on the $(\eta,\Pi)$ frontier over dwell schedules, and $\mu_1$ describes asymptotic decay. Actual finite settling also depends on mode amplitudes, nonnormality, Jordan terms and the measured observable. C0's Jordan example gives a proxy of 3 cycles but first 90% norm reduction at cycle 4; the helper reports first crossing only.

A filter with no harvest cannot be judged on the limit cycle: the ledger forces $L$ to equal the feed for every material. It is scored on the transient from a declared starting state $x_0$ over a declared sequence of environmental conditions and a finite horizon $H$: net retained mass $\mathcal R(t)=\int_0^t(\text{feed}-\text{export})\,ds=N(t)-N(0)$, and service life $t_\theta$. Actual inventory is $N(0)+\mathcal R(t)$. Under constant positive feed, service life is the first outlet-flux crossing of $\theta$ times feed. For variable/zero-feed phases, declare an absolute concentration or flux threshold, eligible time windows and flow conversion instead. Unreached thresholds are horizon-censored, never zero. Declare horizon, starting inventory, clock and threshold before scoring.

### Three identities the numerics must reproduce

1. **Ledger.** On the limit cycle, feed per cycle equals $W+L$.
2. **Routed export.** For total inventory $N$, feed flux $F$ and recovery routing weight $w$, conservation gives
   $W=\int wF\,dt-\int w\,dN=\int wF\,dt+\int N\,dw-[wN]_{\rm start}^{\rm end}$.
   On a closed cycle the boundary term vanishes. Only the inventory term is a loop integral; routed feed depends on real time. For complete loading followed by **feed-free** recovery to its stable zero inventory, $W\to N^*_{\rm load}=11$ mg in the toy models. A general fed recovery phase does not have yield equal to an inventory difference.
3. **Affine order effect.** Use augmented generators
   $\widetilde A_i=\begin{pmatrix}A_i&b_i\\0&0\end{pmatrix}$.
   The finite-sequence difference is
   $\tau^2[\widetilde A_j,\widetilde A_i](x,1)^\top+O(\tau^3)$;
   its forcing column is $A_jb_i-A_ib_j$. Even scalar commuting $A_i$ can have an order effect through forcing. A repeating two-phase cycle has one orbit: AB versus BA changes phase origin, not per-cycle phase-labelled exports or multipliers. Test order with finite sequences from one prepared state, or non-cyclic permutations such as ABC versus ACB. A nonzero difference is not automatic; it must be measured.


### Two residuals that carry the science

**Shared state.** Outlet data in one condition fix $(A_i,b_i,e_i)$ only up to a change of hidden-state coordinates, and maps fitted in different coordinates do not compose. Every $T_i$ must therefore act on one physically defined state vector. In the restricted, well-mixed one-mobile/one-bound-pool model, known volume and flow plus a closed ledger with known initial inventory can determine the two inventories. Spatial transport, unknown rates, unknown initial P and noise still require observability and identifiability checks. With two or more hidden pools, include pool-inventory measurements or switching experiments and demonstrate that they identify the inter-condition link with uncertainty; collecting them does not automatically establish identifiability. C0 checks full-rank, exact synthetic inventory anchors for a pool permutation only. If neither is available the composed prediction is reported unresolved.

**Composition residual.** Calibrate each $T_i$ on that shared state. For a cycle $\gamma$ not used in calibration,

$$
R(\gamma)=Y_{\rm observed}(\gamma)-Y_{\rm predicted}(\gamma),
$$

for each certificate entry $Y$, with uncertainty from both sides. An uncertainty interval wholly inside a predeclared equivalence margin supports adequacy on the tested protocols only. A reproducible residual outside that margin can arise from omitted state, incorrect transport or forcing, calibration/measurement error, nonlinearity or drift. It does not uniquely demonstrate memory.

**Linearity controls.** With zero initial state (or after subtracting the common zero-input response), test both homogeneity $y[2u]=2y[u]$ and additivity $y[u+v]=y[u]+y[v]$ on independent input histories. A nonzero native-P baseline must be accounted for. Feed doubling alone cannot establish linearity: C0 includes a mass-conserving, homogeneous nonlinear transfer that passes doubling and fails additivity. Passing finite controls bounds departures on those inputs; it does not separate all nonlinear explanations from hidden-state memory.

### Cycle spectroscopy

Start from a declared state and record per-cycle yields. For a diagonalizable linear cycle operator, $W_n-W_\infty=\sum_j a_j\mu_j^n$; Jordan blocks add polynomial factors, complex modes can oscillate, and some modes are unobservable or unresolved. Jointly compare models conditional on independently calibrated tracer transport. Do not simply subtract a number of tracer modes: sorption changes coupled transport modes. Extra resolved dynamics are evidence against the specified baseline, not a chemical pool count. Assigning pools requires independent structural evidence.

C0 uses fixed candidate predictions, a known Gaussian noise model and a simultaneous absolute lack-of-fit gate. It retains all compatible candidates; incompatible pool labels among them produce unresolved. This tests a limited decision mechanism, **not** general kinetic fitting or pool identification. Parameter-fitting uncertainty, correlated errors, censoring and group-level resampling belong to C3/C4, before any real-data claim.

## Synthetic evidence

Two models with identical quasi-steady loaded inventory $N^*=11$ mg, under the specified loading condition: one bound pool, and a fast pool feeding a slow pool holding 80% of bound equilibrium inventory. This one equilibrium inventory does not separate them. The linear models have no finite saturation capacity $Q_{\max}$, so this is not an experimental capacity-ranking result. Load at 1 mg P h⁻¹, recover with no feed and a 40-fold lower partition coefficient.

| Dwell (load, recover), h | Capture, one-pool | Capture, two-pool | $\mu_1$, one-pool | $\mu_1$, two-pool |
|---|---:|---:|---:|---:|
| 1, 1 | 0.732 | 0.660 | 0.382 | 0.976 |
| 3, 3 | 0.746 | 0.578 | 0.067 | 0.930 |
| 10, 10 | 0.596 | 0.300 | 0.00015 | 0.788 |
| 30, 30 | 0.331 | 0.136 | <0.00001 | 0.492 |

At 3 h dwells the rounded-up spectral decay proxies are 1 and 32 cycles, respectively; these are not measured settling times. Defect ratios $D_{n+1}/D_n$ are constant at 0.0669 for one pool and move from 0.874 to 0.930 for two. Both models return $W\to11$ mg in the quasi-static limit, and the ledger closes to $10^{-9}$ mg. The original homogeneous-block check matches its commutator to within 5% at $\tau=10^{-3}$ h. C0 additionally checks the affine forcing contribution.

Three further checks were added after review. For the unharvested filter case under constant loading from a clean bed, the original 0.05 h grid gave 6.90 h / 4.585 mg and 2.05 h / 1.408 mg. C0 refines the first crossings continuously and publishes the refined values in its results. Load-recover and recover-load repeating cycles have equal multipliers and equal per-cycle yield. Swapping the two bound-pool labels in the recovery model leaves it an admissible compartment system that reproduces the step-down calibration from a fully loaded bed, yet changes the composed yield at 3 h dwells from 1.7335 mg to 0.9662 mg.

These are planted linear models with chosen rates. They show the certificate can separate equilibrium-aliased materials; they say nothing about any real biochar.

## Hypotheses and what falsifies them

| | Statement | Falsified when |
|---|---|---|
| H1 Ranking | Certificate ranking of materials differs from $Q_{\max}$ ranking and predicts column cycle performance better | Rankings agree, or $Q_{\max}$ predicts held-out cycle yield as well, on independent columns |
| H2 Spectroscopy | Tracer-conditioned dynamical alternatives can be distinguished at the stated noise level; proposed pool interpretations agree with independent isotope/extraction evidence | Count disagrees beyond predeclared resolution limits |
| H3 Composition | $R(\gamma)$ lies within the equivalence margin for cycles outside calibration, including finite two-condition sequences in both orders from one prepared state and a three-condition cycle in both orientations | A residual interval outside the equivalence margin; an overlapping interval is unresolved |
| H4 Control | A model-selected dwell schedule beats a predeclared feasible baseline on $\Pi$ at fixed $\eta$, or on service life $t_\theta$ | No improvement beyond noise in independent columns |

H3 is the central claim. Failure is reportable predictive inadequacy. Any attribution to memory requires eliminating calibration, transport, nonlinear, drift and measurement explanations using independent controls.

## Coordinated use of GIGI

Each capability is used only inside its contract. Status is as recorded in the phosphorus specification's Appendix A and the forced-response documentation.

| Capability and status | Role here | Boundary |
|---|---|---|
| Forced response with ledger (`feat/forced-response`, `f01f264a`, unmerged) | Phase maps, limit-cycle ledger, $W$, $L$. $M_\gamma$ and $c_\gamma$ assemble from $n+1$ calls with unit and zero initial states | Linear, piecewise-constant, 32 states. Supplies no rates |
| Response trace (same branch) | Per-phase observed export and physical-time error against prediction | Needs flow records; linear interpolation is an assumption |
| `WITH JACKKNIFE ALONG cycle` (main) | Error bars for per-cycle yields, which can be autocorrelated | `avg()` measures only; needs a settled segment. Its autocorrelation time describes the observation series and is not an estimate of $\mu_1$ |
| COMPARE_PATHS (main) | Compare predicted and observed limit-cycle loops in a measured plane such as outlet P against pH or a competitor. Auxiliary comparison of anchored, scaled path shape only; an area-invariance argument does not make a path-distance metric a yield or timing metric | Needs at least two measured coordinates and a predeclared common scaling. Never used for mass or timing |
| TRACK_MODE (main) | Track relaxation eigenspaces across a family sharing one equilibrium weighting, to see when a slow mode rotates toward the exporting compartment | Refuses when conditions change the weighting, which a chemistry swing usually does. Optional |
| SUDOKU (kahler feature) | Shortlist query over certificate fields, with per-candidate and per-field satisfied / failed / unmeasured evidence | The new `feat/sudoku-evidence-states` implementation treats absent/null/unusable numeric evidence as unmeasured. Unknown can reflect incomplete evidence even at full search coverage. Incomplete candidates never generate threshold relaxations. Measurement absence must be encoded as null, never zero; see the engine contract |
| Evidence registry (main, probe layer) | Keep calibration, frozen prediction and scored outcome as separate records | Checks support metadata, not chemical truth |
| TRANSIENT_GAIN, `HOLONOMY AROUND CYCLE` | Not used | The first takes one fixed generator, not a product of phase maps. The second is SU(2)-only; $M_\gamma$ is an invertible general linear map for finite generators, but is generally not SU(2); the existing verb's contract does not apply |

One engine addition is proposed, not required for stages C0 to C2: a `cycle-operator` route returning $M_\gamma$, $c_\gamma$, $x^\circ$, the multipliers and the limit-cycle ledger in one receipt, with refusal when $\rho(M_\gamma)\ge1-\epsilon$.

Every engine result is checked against an independent NumPy or SciPy reference on identical inputs. The comparison metric for GIGI against that baseline is declared before C1: planted unit, sign and ledger faults caught by each workflow, out of the same planted set.

## Stages and gates

| Stage | Work | Gate |
|---|---|---|
| C0 Synthetic | Certificate, identities and residuals on planted one-pool, two-pool and aliased models; noise added at declared illustrative analytical precision | Conservation, routed export and affine order checks pass. Noisy planted one-pool and positive two-pool controls pass; near-aliased candidates remain unresolved. Full-state anchors reject a false identity link and support the corrected permutation. A tracer-conditioned transport-only bed has zero inferred binding pools within the fixed family. Each implemented safeguard has a source-removal mutation gate; see C0 protocol |
| C1 Engine | Reproduce C0 through the forced-response route and the reference; planted-fault comparison | Agreement within declared tolerance; fault-detection table published with losses |
| C2 Public data | Fit single-condition kinetics where data allow (Wang uptake series); compute what the certificate would need and cannot get | Explicit list of missing quantities per material. No certificate is issued from uptake-only data |
| C3 Calibration columns | Per material and condition: step-up and step-down experiments, bromide tracer, flow record. For more than one hidden pool: measured pool inventories or the minimal switching experiments that pin the shared state | Each $T_i$ identified with uncertainty on the shared state; cell count fixed by the tracer, not by the state budget; unpinned links declared unresolved |
| C4 Frozen prediction | Predict held-out cycles at two feeds: finite two-condition sequences in both orders from one prepared state, and a three-condition cycle in both orientations; then run them | H3, homogeneity and additivity scored against margins set from C3 analytical and calibration uncertainty, resampling independent columns rather than rows. H2 scored if an independent pool measurement exists |
| C5 Control and transfer | Model-selected schedule against baseline; repeat on a second material lot | H4, then H1 across lots |

C0 has run on the planted systems; C1 needs no laboratory but has not run. C3 onward needs a named laboratory, and the columns need outlet P, flow and a conservative tracer, plus pool inventories or switching runs for materials with more than one hidden pool. Isotopes or sequential extraction strengthen H2, and are one way to supply the shared state H3 needs when a material has more than one hidden pool.

## Prior art

- Cyclic steady states of adsorption processes, their direct determination and stability are established in pressure-swing adsorption ([Croft and LeVan 1994](https://doi.org/10.1016/0009-2509(94)80067-7)). Purity, recovery and productivity trade-offs are standard there. This specification borrows that frame.
- Regeneration studies of phosphate sorbents routinely report capacity retained after a few cycles, for example a La/Fe biochar composite keeping 76.7% after four ([Biochar 2022](https://link.springer.com/article/10.1007/s42773-022-00177-8)). These are observed fades, not predictions.
- Geometric pump flux in periodically driven kinetic networks is established ([Sinitsyn and Nemenman 2007](https://arxiv.org/abs/q-bio/0612018)); a Floquet treatment of the non-adiabatic case exists ([Ohkubo 2008](https://arxiv.org/abs/0712.0432)).
- Working capacity under feed-free regeneration is standard inventory accounting. A general routed yield includes the feed term shown above; loop area alone is not its definition.

The open part is the combination: limited calibration on a shared state, composed prediction of unseen multi-condition cycles for a phosphorus sorbent, a composition residual with explicit homogeneity/additivity controls, and tracer-conditioned discrimination of dynamic alternatives. Pool identification is a separate, stronger hypothesis. A systematic review is required before any claim of priority.

## Limits

- Linear maps hold only at low loading. Independent homogeneity and additivity controls test departures on the declared inputs; a nonlinear phase-map version needs an external solver such as PHREEQC.
- A column is not one well-mixed cell. $N$ cells in series impose dispersion with $Pe\approx2N$, so $N$ comes from the tracer.
- $\mu_1$ near 1 means slow settling and long experiments. The dwell sweep in C0 must show the planned cycle count resolves it.
- Rates and inventories come from C3. No public archive held by this project contains cycle data.
- Observable mode counts are not, without structural assumptions and independent evidence, chemical pool counts.

## Decision

C0 passes under its declared illustrative noise and exact calibration assumptions. C1 must still test the live engine and publish the fault-detection comparison before any claim of an incremental GIGI advantage. No laboratory validation is implied. The phosphorus specification's P0 and P1 continue unchanged; its crossover experiment becomes the finite-sequence case of C4.

## Changes in v0.2

Five corrections from an independent review, each reproduced in `check_cycle_screening.py` where a calculation applies: unharvested filters are scored on a finite transient, not the limit cycle; two-phase order is a phase shift, so order tests use finite sequences or three conditions; composition requires one shared state definition; SUDOKU cannot yet separate unmeasured from failed; multiplier counts include transport modes, and observation autocorrelation is not a relaxation estimate.

## Changes in v0.3

Preserves the v0.2 finite-filter, phase-origin, shared-state, transport and
JACKKNIFE corrections. Adds executable source-removal gates, explicit noisy
fixed-model ambiguity, a tracer-conditioned transport-only control, and
native SUDOKU field-level missing-evidence semantics. Corrects routed feed,
affine forcing, finite settling and claims about linearity, pool counts and
prediction residuals. C0 is implemented; C1 and laboratory stages remain unrun.

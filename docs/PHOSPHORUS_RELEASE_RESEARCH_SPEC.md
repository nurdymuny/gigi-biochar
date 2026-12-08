# When a phosphorus filter becomes a phosphorus source

**A public-data and calibrated-model research specification with GIGI**  
Prepared for Bee Rosa Davis · 6 December 2026 · Version 0.3 · Proposed research, not new experimental results

## The idea in plain English

Biochar can catch phosphorus in water, but it can also release phosphorus. The long-term goal is to **predict the release caused by a change in conditions, then choose conditions that retain phosphorus during treatment and recover it deliberately later**. That remains the ambitious research target.

The ODE or reactive-transport model supplies the prediction. We will qualify and calibrate that model independently, while testing whether GIGI improves the checking and reproducibility of its records. Chemistry need not wait for further Rust integration. Existing public data can describe uptake, native phosphorus release and condition-specific source/sink boundaries. They cannot yet test release after a controlled sequence of loading exposures.

The decisive question is sharper than “does history matter?” A simple kinetic model already allows different exposure sequences to leave different amounts of phosphorus behind. **Can measured starting state and a one-pool kinetic model predict the next release, or do we need additional state measurements or processes?** The useful result could be a successful simple prediction, evidence of missing information, or a validated richer model.

### What GIGI contributes: the sample-folder analogy

Imagine a laboratory storeroom. Each labeled position identifies a sample and its conditions. Attached to it is a folder containing measurements, units, uncertainty, instrument traces and exact sources. In a fiber-bundle database analogy, positions are the **base**, and the possible entries in the attached folders are the **fibers**. Following a sample through tests follows its recorded history.

The proposed response layer adds something practical: the folder also holds a declared model, its predicted outcome for a particular intervention, the measurement that could distinguish it from another model, and the result of that test. A numerical calculation, a plausible mechanism and a measured confirmation remain different records.

This analogy does not establish a smooth chemical manifold or give database confidence the meaning of experimental uncertainty. An ordinary database plus numerical software can reproduce the calculations. GIGI's proposed contribution is execution of an admitted numerical model and checked records of evidence, conditions and results. Its incremental benefit is unproved. The [governing calibration/benchmark protocol](COLUMN_CALIBRATION_AND_BENCHMARK_PROTOCOL.md) predeclares planted errors caught at zero observed false refusals against a competent conventional baseline with the same scientific validators. A tie does not support a superiority claim.

## Keep the ambition; separate the evidence stages

| Workstream | Supported scope and completion target |
|---|---|
| Scientific reference and parallel engineering | Qualify the mechanistic reference, calibration and uncertainty model. A local native linear P-response/trace prototype exists at GIGI `f01f264a`; model-discrimination/design remains proposed. Further native integration does not gate chemistry. See the [engineering specification](GIGI_RESPONSE_ENGINE_SPEC.md). |
| Public data | EPC0/native-P atlas; within-study prediction of measured uptake and sign; kinetic-model adequacy; material-characterization audit. No history-dependent release prediction is validated here. |
| Prospective biochar experiment | Freeze predictions before independent order-reversal columns; account for retained state, hydrodynamics and uncertainty; test a common final release challenge. |
| Later intervention test | Test a model-selected operating schedule against a feasible predeclared baseline. Transfer requires independent material lots and conditions. |
| Biological extension | Deferred. Plant uptake and fertilizer equivalence require their own measured endpoints and experimental design. |

This is a path toward the larger claim, not a promise that implementation alone establishes it. Source acquisition and public-data preparation can proceed while the numerical capability is built.

## Hypothesis and prospective estimands

Let $O$ identify exposure order, $Y$ the phosphorus exported during the common final challenge, and $Z(T)$ the declared measured state immediately before that challenge. Candidate components of $Z$ include retained P inventory, aqueous P, operationally labile P, exchangeable P where a validated assay is available, and hydrodynamic descriptors. Record uncertainty and the measurement's operational definition. Destructive assays require matched sacrificial columns; they are not measurements from the continuing individual column.

The predictive null is that the specified state measurements and a calibrated **one-pool kinetic model** adequately predict $Y$ without an order-specific correction. The alternative is a reproducible predictive deficiency under the tested conditions. A conditional-independence formulation is $Y\perp O\mid Z(T)$, interpreted with the observation model and overlap assumptions, not as a mechanism-proof machine.

Keep two estimands separate:

1. The randomized **total order effect** under a fixed-dose/fixed-duration protocol, which can include different retained inventories.
2. The **state-conditioned predictive discrepancy**, assessed with measured-state error and uncertainty in the baseline prediction. This asks whether the declared state description is sufficient.

Retained P is affected by order. Adjusting for it does not automatically estimate a causal direct effect. Residual order dependence can arise from measurement error, unsupported extrapolation, hydrodynamics, model misspecification or omitted chemical state. It does not uniquely prove an extra pool or non-Markovian memory. A sufficiently precise equivalence result can support state sufficiency in the tested domain; a low-power nonsignificant result cannot.

## Prior art and the remaining research opportunity

The [review response and source ledger](PHOSPHORUS_SPEC_REVIEW_RESPONSE.md) records access level for each citation. Barrow and Shaw (1975) and Barrow (1983) already establish contact-history effects and mechanistic sorption/desorption modeling. Zhao and Stanforth (2001) provide sequential oxyanion exposure precedent, and Drizo et al. (2008) show schedule/rest effects in slag filters. These claims were checked at publisher or author-institution abstract level; full protocols still need retrieval before use.

The equilibrium phosphorus concentration at zero net sorption, **EPC0**, and native adsorbed P are established quantities. Penn and McGrath's [2011 full-text comparison](https://www.scirp.org/pdf/JWARP20110400007_45928764.pdf) also demonstrates why flow-through prediction is a different task from a batch capacity fit. Capacity ML, multi-pool models, active experimental design and nutrient recovery are not inventions of this project.

The potential contribution is an integrated, prospectively scored, inventory/state-aware test on specified biochar materials, supported by reusable response and model-discrimination infrastructure. A targeted search has not established whether the complete design is novel. Perform a systematic prior-art review before claiming a first, and demonstrate transfer on another lot before claiming a transferable chemical rule.

## Data and source corrections

| Source | Current evidence and admitted use |
|---|---|
| [Padilla archive](https://datadryad.org/dataset/doi:10.5061/dryad.pc866t1w7) | Local baseline: 540 signed observations, 36 formulations, 171 negative net-uptake values. Suitable for within-design source/sink analysis. No controlled prior loading followed by release challenge. Negative net uptake does not separately identify gross adsorption and release. |
| [Wang archive](https://datadryad.org/dataset/doi:10.5061/dryad.3xsj3txf4) | Local baseline: 72 kinetic mean/SD summaries for six materials. Full text now confirms triplicate experiments and serial sampling. These are three trajectories, not independent experimental units at every time. Existing derived files remain the frozen workbook-only baseline. |
| [Biochar- and gypsum-amended flooded soils](https://zenodo.org/records/4243435) | The 44,816-byte XLSX was acquired from the Zenodo mirror and matched its repository MD5. Stored unchanged with [provenance](../data/source/dharmakeerthi_2020/provenance.json). Numerical columns, replicate identifiers and Eh availability are not yet reviewed. This is a separate soil-release track, not a loading-order experiment. |
| [Strawn et al.](https://journals.plos.org/water/article?id=10.1371/journal.pwat.0000092) | Published desorption/characterization evidence. A machine-readable raw series has not been obtained. Figure reconstruction must retain its distinct status and cannot invent replicates. |
| [Bioretention](https://zenodo.org/records/7999926) and [tile-drain transport](https://zenodo.org/records/7894034) | Repository metadata and file inventories verified; files not yet analyzed. Candidates for separate response/transport benchmarks, not interchangeable biochar replicates. |

Wang's full text defines uptake in mg/g. That supports an intended mass-based quantity but does not by itself repair the conflicting isotherm workbook header. Reconcile the archived values with source equations/figures and the relevant protocol before normalizing those 60 summaries. Al-BC has a different extended isotherm protocol. Article-level triplication permits a pointwise SEM calculation only once the archived uncertainty columns are verified as SD for those replicates; it does not recover cross-time covariance or independent replicate trajectories.

Padilla's article and supplement description identify PL7 as the 7–9-year feedstock. PL9 in additional workbook sheets is a plausible alias, but a row/cell-level crosswalk remains required. No silent relabeling. Extractable-P measurements can inform native-P modeling after that linkage is resolved. Preserve the original source analyte/method; filtered elemental P is not automatically dissolved reactive P.

The archives use laboratory concentration ranges and protocols. Weighting their higher concentrations differently does not create low-concentration runoff measurements. Restrict inference to supported conditions. Previously frozen/cold and unfrozen/warm flooded soils also confound freezing history and temperature; sparse weekly measurements cannot establish storm-scale peaks.

## Measurement contract: EPC0, uncertainty and phosphorus balance

For a source-supported closed batch,

$$
q_{\rm net}=(C_0-C_e)V/m.
$$

Preserve negative values, blanks, detection limits, analyte bases and source units. Distinguish gross capture, native release and net change. Fit in concentration space when original concentrations, sample mass, volume and uncertainty are available; $C_e$ and derived $q$ have correlated errors. For fixed $V/m$ and independent concentration errors, $\operatorname{Cov}(C_e,q)=-(V/m)\operatorname{Var}(C_e)$; shared analytical errors require the fuller covariance model.

Define **protocol-specific EPC0** by $q_{\rm net}(C_e)=0$ at declared contact time, solution chemistry and solid/liquid ratio. Call it an equilibrium quantity only when equilibrium is supported. Report an observed bracket or an identifiable model-based estimate within the measured domain. All-positive/all-negative observations do not identify a crossing; do not extrapolate a threshold from them.

A candidate offset isotherm is

$$
q_{\rm net}(C_e)=\frac{Q_{\max}KC_e}{1+KC_e}-N.
$$

Here $N$ is a protocol-specific release/offset parameter, not automatically the total native P inventory. For $0<N<Q_{\max}$ and $K>0$, its root is $N/[K(Q_{\max}-N)]$. This is one candidate observation model, not a mechanistic proof or a mandatory fit. Estimate the offset once: do not subtract it again in the concentration balance. An independently measured extractable-P assay can constrain it only with a justified mapping of protocols.

Classify uptake, release and unresolved sign using a predeclared measurement dead band such as $|q|\le k\sigma_q$ when a defensible $\sigma_q$ exists. Unknown precision remains unknown. Detection limits and propagated volume/mass/blank error inform the noise floor; source SD and analytical noise are not interchangeable.

For flow, compute $M_{\rm out}=\int Q C_{\rm out}\,dt$ and $M_{\rm in}=\int Q C_{\rm in}\,dt$ on the actual clock. Initial P plus input must reconcile with final solid/liquid inventory, export and removed samples. Measure relevant particulate fractions rather than silently assigning losses to dissolved P. During a zero-P flush, report mass, not percent removal with a zero denominator. Sampling withdrawals and changing liquid volume require explicit accounting.

## Public work packages and engine prerequisites

| Package | Decision and deliverable | Gate |
|---|---|---|
| P0 Evidence freeze | Go: immutable sources, provenance, source-cell maps, replication/units crosswalk | Reject HTML as XLSX; verify hashes and assay identities; keep unresolved repairs explicit |
| P1 EPC0 and native-P atlas | Go, within measured protocols | Reproduce the existing 540/171 baseline; show observed sign/brackets, uncertainty and unidentified roots; no claimed captured-P release prediction |
| P2 Chemical context | Go, limited: FTIR/XRD/BET metadata and flooded-soil review | Verify before/after identity, protocols and independent units; gas-sorption hysteresis is not phosphate hysteresis |
| P3 Public prediction | Conditional: uptake/sign or identifiable capacity within a study's design; kinetic adequacy as a separate task | Whole-formulation and whole-factor-level challenges matched to declared generalization; no cross-study history claim |
| P4 Experimental design | Go as a design study | Simulate plausible rival models and measurement noise; rank interventions after nuisance refitting; no claim that a selected condition has worked |
| E1–E3 Response engineering | Go to implementation in isolation | Physical-time, forced-response and discrimination gates in the [companion spec](GIGI_RESPONSE_ENGINE_SPEC.md); no chemistry claim from synthetic controls |

P0–P2 can proceed while E1–E3 are built. The new measured-response engine must pass before it supports a prospective chemical prediction. Use external numerical/chemical reference solvers; do not require a GIGI-specific mathematical feature to appear in every scientific result.

## Candidate mechanisms and discriminating evidence

| Candidate explanation | Useful measurements/contrasts | Interpretation limit |
|---|---|---|
| Native P versus previously added P | Total inventory, unloaded/loaded controls and a validated tracer/source balance | Net release alone cannot allocate source fractions |
| One-pool exchange versus slow exchange or intraparticle diffusion | State-aware order experiment, particle size and flow-interruption contrasts | An order effect or rebound alone does not prove two pools or separate transport from reaction |
| Competitive displacement | Competitor front, P and relevant aqueous chemistry; model-predicted contrasts | Co-elution or $C_{\rm out}>C_{\rm in}$ alone is not diagnostic |
| Ca/Mg-P precipitation/dissolution | Ca/Mg, pH, alkalinity, phase characterization and speciation scenarios | Saturation indices and simultaneous release do not prove a solid-phase mechanism |
| Colloids and biochar fines | Operational filtered/unfiltered P fractions and particle measurements | Filtration cutoff and particle-associated transport must be stated |
| Redox-related release | Verified redox/Fe chemistry with hydrology controlled | Separate temperature, DOC and other changing conditions; a later design extension |
| Biological P transformations | Appropriate biochemical measurements and a reviewed control design | Non-reactive dissolved P is not uniquely microbial P; controls can change sorbent chemistry |

Fit hydrodynamics from qualified tracer records, not from the 32-state native work budget. For a chosen tanks-in-series model, fitted mixing and spatial resolution must not be conflated. Validate the linear loading/release envelope and refine a numerical mesh at fixed physical parameters. Use a validated external chemistry solver such as PHREEQC where justified, with declared databases, species and measured/assumed inputs. Missing concentrations or surface parameters produce scenario uncertainty, not measured facts. The new GIGI layer manages model/measurement contracts and checked numerical results; it does not invent chemical constants.

## Validation and uncertainty

The null is a physically admissible one-pool kinetic model with its own observation and sampling model. Compare richer models only where identifiable. A good fit to a pseudo-second-order equation does not prove chemisorption. Parameter uncertainty and predictive uncertainty are distinct.

Freeze hypotheses, calibration/holdout units, candidate models, tolerances and endpoint windows before observing new outcomes. Within Padilla, whole-formulation holdout tests unseen combinations of known levels. Whole-temperature, activation-level and feedstock-level holdouts test stronger extrapolations and may legitimately require abstention. No fold can share replicate observations of a held-out experimental unit. Fit transformations inside training folds. Two heterogeneous studies do not support a general transfer estimate.

For later prospective release, report paired grouped error ratios

$$
\rho=\mathrm{MAE}_{\rm candidate}/\mathrm{MAE}_{\rm one\mbox{-}pool},
$$

plus absolute error differences and calibration. Define group weighting in advance. Resample independent columns/material lots at the level of the claim, not effluent fractions. Report an unstable or zero baseline denominator instead of manufacturing a ratio. With too few independent groups, use descriptive comparisons and simulation-based design checks rather than a precise-looking bootstrap interval.

Remove the arbitrary 20% improvement target. Set practical-equivalence margins from analytical precision and the intended retention decision before testing. If those inputs are absent, keep the margin pending and run sensitivity analysis. An error close to the noise floor may leave no meaningful room for improvement. Report abstention risk versus coverage; conformal/group coverage guarantees require exchangeability assumptions that factorial holdouts do not automatically meet.

Required falsification controls include:

- Signed source values survive unchanged; clamping negatives fails.
- Unit/identity mismatches are refused; removing the check admits a planted invalid record and fails acceptance.
- Known inflow/inventory/export fixtures close; deleting a flux or sampling loss fails.
- A one-pool kinetic system with an order effect is not labeled two-pool. A separately identifiable two-pool fixture succeeds, while an observationally aliased fixture remains unresolved.
- Noisy simulation ensembles meet predeclared error/coverage rates; statistical false positives are not required to be identically zero.
- An output peak in a contracting system is predicted without calling it state-norm amplification.
- A physical-time comparison distinguishes equal paths with different durations and loads.
- Claim promotion is attempted with and without support. Removing evidence must change the decision; an untouched proposed record proves nothing.

These are proposed acceptance gates. The small [analytic review script](check_review_math.py) establishes selected mathematical counterexamples only, not implementation or statistical acceptance.

## Prospective design: state-aware exposure-order experiment

**Prerequisite:** the [calibration protocol](COLUMN_CALIBRATION_AND_BENCHMARK_PROTOCOL.md) requires qualified hydrodynamic pilots and separate A-only, B-only and final-challenge R calibration columns. Parameterize A_A, A_B and A_R with physically constrained rates in a shared state basis, not free fitted matrices. Propagate parameter, initial-state and tracer uncertainty. Independently validate the proposed transitions on units that never contribute to the final scored crossover. If switching introduces unrepresented chemistry, revise and revalidate before freezing a new scoring cohort. No public dataset identified here supplies this calibration package.

Select A/B conditions by model disagreement under experimentally realistic constraints, after refitting rival nuisance parameters. Begin with noise-scaled disagreement/T-optimal design; EIG requires defensible priors. A homogeneous-generator commutator can guide a restricted linear model, but complete forcing, boundary conditions and observation maps determine the experiment's actual output difference.

Use independent columns randomized to A→B or B→A within material-lot blocks. Predeclare fixed-dose/fixed-duration arms to estimate the total order effect. Before the **common final challenge**, measure retained inventory and the feasible components of $Z(T)$. Confirm that state ranges overlap sufficiently for conditional comparison. A separate inventory-clamped protocol may be useful, but it changes exposure duration/dose and must be analyzed as a different intervention, not called matched in every dimension.

Use hydrologic blanks, an unloaded-material control and a common-history reference. Include a conservative tracer and a declared flow-interruption contrast where it improves mechanism discrimination. Sacrificial matched columns can provide total/labile P and phase information at phase boundaries; propagate the uncertainty of using those companions to characterize the continuing columns. Choose sampling times to capture predicted fronts and peaks.

Plan isotope source attribution with the collaborating lab. A validated phosphorus radiotracer design can help separate added from native P and investigate exchange. Labeling only phase A leaves native and phase-B unlabeled P potentially confounded: validate source-specific activities, exchange and the rank/identifiability of the full mixing model before selecting label-swapped or additional cohorts. Phosphate-oxygen tracers require separate biochemical-exchange validation and are not a drop-in substitute. Without an adequate tracer design, keep the claim at total-P release rather than source allocation.

Freeze model structure, parameter distributions, solver/readout and scoring rules before any scored-column outcomes. For whole-sequence prediction, freeze the initial-state rule before exposures and do not update from scored P trajectories. For the separate state-conditioned final-release estimand, use only preregistered pre-challenge state measurements and freeze that prediction before the final challenge begins. Keep physical calibration, validation and scored units disjoint. Use pilot noise and a meaningful effect to design independent replication; do not adopt a universal “4–6 columns” rule or add columns until a desired result appears. Any sequential stopping rule must be preregistered.

The progression to a larger claim is explicit: first demonstrate prospective prediction in the tested lot, then validate a model-selected schedule, then test transfer to independent lots and chemistry. A plant trial is deferred to a separate protocol with dose-response/reference fertilizer and amendment controls. It is not necessary to validate this first chemical prediction.

## Technical drawings

Conceptual designs only; no measured trajectories or installed apparatus are depicted.

```mermaid
flowchart LR
    A[Public sources and exact locators] --> B[Units, identity and replication checks]
    B --> C[EPC0 and native-P atlas]
    B --> Q[Unresolved evidence]
    E[Qualified calibrated reference model] --> F[Rival model predictions]
    K[Separate tracer and A/B/R calibration columns] --> E
    C --> F
    F --> G[Select a discriminating experiment]
    G --> V[Independent transition validation]
    V --> H[Freeze predictions]
    H --> I[Independent chemical measurements]
    I --> J[Score prediction and applicability]
```

```mermaid
flowchart LR
    I[Randomized matched initial columns] --> AB[Condition A then B]
    I --> BA[Condition B then A]
    AB --> Z1[Measure state and inventory with uncertainty]
    BA --> Z2[Measure state and inventory with uncertainty]
    Z1 --> P1[Freeze state-aware prediction]
    Z2 --> P2[Freeze state-aware prediction]
    P1 --> R1[Common final challenge]
    P2 --> R2[Common final challenge]
    R1 --> O[Export and inventory balance]
    R2 --> O
    O --> T[Total order effect and predictive discrepancy assessed separately]
```

## Deliverables and present decision

Produce the source/metadata ledger, EPC0/native-P atlas, independent reference calculations, qualified response/discrimination tools, grouped within-study benchmark and a preregistered prospective protocol. Keep the old manuscript and numerical results as a frozen baseline; append new evidence with explicit versions rather than silently upgrading old uncertainty labels.

**Proceed with the scientific reference and calibration/data-request package; continue GIGI engineering and its benefit benchmark in parallel.** Keep prospective prediction and intervention as the larger goal, attributed to the calibrated model. The [governing protocol](COLUMN_CALIBRATION_AND_BENCHMARK_PROTOCOL.md) specifies the required cohorts, resolution checks and comparison metric; these requirements are not yet fulfilled by chemical data. The engineering companion states what to build and how it can fail; the [review response](PHOSPHORUS_SPEC_REVIEW_RESPONSE.md) records corrections, source access and remaining gaps.

Related documents: [reproduction guide](../README.md), [completed contact-time analysis](KINETIC_EXPERIMENT.md), [earlier capture/flush proposal](NEXT_EXPERIMENT.md).

## Appendix A: existing GIGI capabilities and their limits


The biochar repository's latest baseline commit is `ab31ccf` on **5 October 2026**, roughly two months before this review. This audit examined GIGI history from 1 October through 6 December, across available branches, plus relevant working-tree specifications and implementation files. Remote HEAD and local `origin/main` agreed at `b856f98b3f6dc9dabca3d07f176367b02e89b43a`. The active checkout was `feat/reading-the-curve` at `63b44717`, with substantial uncommitted work.

This appendix preserves the original bounded audit. Being committed on main does not establish deployment, and numerical fixtures do not establish chemical validity. After that audit, local GIGI commit `f01f264a` qualified the native linear P-response/trace prototype against synthetic references and live requests. It remains outside audited main; see the governing protocol for current scope.

| Capability and inspected evidence | Observed status | Appropriate role and boundary |
|---|---|---|
| [COMPARE_PATHS](https://github.com/nurdymuny/gigi/blob/be045b81cc3a86548580494baea3db4e8150af72/docs/COMPARE_PATHS_SPEC.md), `be045b81`, 1 December | Included in main; source and recorded results inspected | Compare multivariate trajectories in a declared common coordinate system; return distance bounds and witness alignment. It does not establish chemical equivalence, synchronization, rates, or causation. |
| [TRACK_MODE](https://github.com/nurdymuny/gigi/blob/70cfdaf57643990ca99899bcadaa4a298cded644/docs/TRACK_MODE_SPEC.md), `70cfdaf5`, 1 December | Included in main | Optional comparison of whole eigenspaces of real symmetric forms in an identical positive-definite metric and common basis. A general chemical kinetic generator is not an admissible input. |
| [TRANSIENT_GAIN](https://github.com/nurdymuny/gigi/blob/98d667c1bfe9a5a34024dc55cf3a426fa6ef732a/docs/TRANSIENT_GAIN_SPEC.md), `98d667c1`, 1 December | On `feat/transient-gain`; not an ancestor of audited main | Optional disturbance diagnostic for a supplied fixed linear model. Requires branch integration and live qualification. Does not infer the model or predict effluent phosphorus by itself. |
| Research relationship registry, `55267f3f`, 24 October; `e2e/probes/registry/registry_review.py` on audited main | Python application/probe layer over GIGI records; included in main | Reuse the distinction between asserted and supported relationships, source locators, promotion checks, and review flags. These metadata checks do not verify chemical truth. Retraction-aware retrieval is not automatic rewriting of all dependent conclusions. |
| `docs/STATISTICAL_SUMMARIES_RESULTS.md`, 29 October | Local uncommitted work; scoped acceptance reported; no production deployment | Potential complete-case summaries and covariance with missingness accounting. Not a substitute for independent replication or a calibrated prediction interval. |
| `docs/CONDUCT_SETTLE_RESULTS.md`, 13 November | Local work; overall gate OPEN | Passive electrical-network accounting may suggest a mathematical analogy. Do not substitute sorption capacity for capacitance without a dimensional physical derivation. Not a core dependency. |
| `docs/ANALYTIC_OBJECTS_RESULTS.md`, plus source/schema evidence results | Local work; analytic objects release NO-GO | Do not depend on a production object registry or automatic currentness guarantees. Use explicit hashes, revisions, and invalidation records in this project. |
| Bounded holomorphic/harmonic endpoints, `290b7b4e`; recent SU(2), curvature, flow, and spectral research | Branch/local capabilities with specialized contracts | Not evidence of a phosphate molecular simulator. Ordinary pH/adsorption data do not justify holomorphic assumptions or a gauge-theory interpretation. |

This is the original bounded capability audit, not a fresh runtime qualification. The additional committed settling-applicability adapter and its missing native-main dependencies are documented in the engineering companion. Existing verbs retain their contracts. Implementing established response numerics is engineering; neither numerical novelty nor a GIGI-specific chemical prediction advantage has been established.


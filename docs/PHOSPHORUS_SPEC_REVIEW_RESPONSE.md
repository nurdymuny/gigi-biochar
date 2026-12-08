# Response to the phosphorus-specification review

6 December 2026 · Evidence audit and design corrections · No new chemical results

**The review justifies correcting the experimental null and reducing the claims made from the existing data. It does not justify concluding that GIGI's numerical verbs are generally weak.** Their contracts answer different questions from forced chemical output prediction. The updated response preserves the ambitious goal through a qualified, calibrated scientific reference, with native integration and its benefit benchmark in parallel: [measured response and experiment design](GIGI_RESPONSE_ENGINE_SPEC.md).

## Follow-up review disposition

The subsequent Fable review identified four actionable gaps: attribution of established numerics, an unnamed GIGI-benefit metric, column applicability under a state cap, and absent condition-specific calibration. The [governing protocol](COLUMN_CALIBRATION_AND_BENCHMARK_PROTOCOL.md) now separates the scientific reference from native integration, predeclares the paired error-detection benchmark, requires tracer-derived hydrodynamics and resolution/linearity evidence, and specifies disjoint A/B/R calibration, transition validation and scored cohorts. The common final challenge also needs calibration. These are corrected requirements, not completed chemical experiments. DISTINGUISH_MODELS remains proposed.

## What is accepted, and what changes

| Review recommendation | Disposition |
|---|---|
| Replace “history matters” with a state-aware hypothesis | Accepted. One-pool kinetic null, measured state and uncertainty, common challenge; residual order dependence is not automatically proof of a hidden pool. |
| Narrow the novelty claim | Accepted for the current evidence. Exposure-history effects, EPC0, flow-through modeling and experimental design are prior art. The prospective biochar prediction/design package remains a research target; a systematic search is still needed. |
| EPC0 and native-P atlas | Accepted with a protocol qualifier: a measured finite-contact zero crossing is not automatically a universal equilibrium constant. |
| Resolve source metadata | Partly resolved: Wang's full text confirms triplication and mg/g uptake definitions. Workbook unit reconciliation and PL9 crosswalk remain explicit tasks. Flooded-soil workbook acquired and verified. |
| No history claim from public uptake archives | Accepted. No verified local archive contains the required controlled loading/release order experiment. This is not a proof that no such public data exist anywhere. |
| Replace the 20% improvement gate | Accepted. Use paired grouped error ratios and absolute error differences, experimental noise and decision relevance; uncertainty intervals need enough independent units. |
| One-pool negative control | Accepted. Add positive identifiable two-pool and unresolved/aliased controls so refusal cannot pass by default. |
| Inventory-aware crossover and isotope evidence | Accepted as design work. Separate total randomized order effect from conditional predictive sufficiency. Tracer identifiability and laboratory capability must be established. |
| Add omitted mechanisms | Accepted; measurements must distinguish alternatives rather than treat one symptom as diagnostic. |
| Move existing verbs out of the scientific decision path | Accepted for their current narrow use, not as a dismissal of GIGI. Existing contracts move to an appendix; a new input/output and identifiability layer becomes the engineering workstream. |
| Use model disagreement before EIG | Accepted. Account for nuisance refitting and measurement noise. EIG requires defensible priors. |
| Defer the plant trial | Accepted. It remains a later extension and does not test the present state-sufficiency question. |

## Claims in the review that need qualification or correction

### 1. A one-pool system can show order effects, but not every finite-rate system must

Take the synthetic dimensionless model $\dot x=u-x$, with two unit-duration inputs 2 and 1, and $x(0)=0$. At the final time, reversing input order changes the state by $(1-e^{-1})^2\approx0.3995764$. A subsequent unit-duration clean flush releases $x(T)(1-e^{-1})$. The order effect is fully explained by the different starting inventories; it is not evidence for a second pool.

This validates the review's main objection. However, “unless A=0” is not an exhaustive condition for equal outcomes, and A=0 describes an integrator in the stated equation, not instantaneous equilibrium. Commuting homogeneous phase operators, unexcited directions, equal inputs, or an insensitive output can eliminate an observed order effect.

For homogeneous switched systems, the leading difference is $t^2[A_B,A_A]x_0$. With forcing or different equilibrium offsets, use augmented affine generators or the complete input convolution. Commutation of the homogeneous matrices alone is insufficient. A scalar one-pool system with different forcing can already have order effects.

### 2. State contraction does not eliminate an outlet peak

For a closed, detailed-balance linear exchange model with positive equilibrium weights, the appropriate weighted generator is self-adjoint and nonpositive. State gain is at most one; a conserved-total mode can make it exactly one. TRANSIENT_GAIN returning contraction is correct.

For one specific linear column model, let

$$
\theta c_t+\rho s_t=\theta D c_{xx}-\theta v c_x,\qquad
s_t=k(K_dc-s),
$$

with constant positive coefficients, homogeneous Danckwerts inlet $Dc_x(0)=vc(0)$ and zero-gradient outlet $c_x(L)=0$. For perturbations with no inlet forcing,

$$
E=\tfrac12\int_0^L(\theta c^2+\rho s^2/K_d)\,dx,
$$

$$
\dot E=-\tfrac{\theta v}{2}[c(0)^2+c(L)^2]
-\theta D\int_0^L c_x^2\,dx
-\frac{\rho k}{K_d}\int_0^L(K_dc-s)^2\,dx\le0.
$$

Thus the review's energy argument holds **for these equations and boundaries**. It is not a theorem about every column, changing chemistry, forcing or output metric. Energy contraction and a local concentration peak are compatible.

An explicit counterexample to the review's broader output claim is $\dot s=-s$, $\dot c=s-2c$, $s(0)=1$, $c(0)=0$, with no inlet. Its state norm contracts, yet $c(t)=e^{-t}-e^{-2t}$ peaks at $t=\log2$ with value $1/4$. The outlet exceeds its zero inlet without nonlinear competitive displacement. Retained inventory plus integrated export remains one. These are synthetic mathematical facts, not measured biochar behavior.

Therefore “outlet exceeds inlet” is not a unique displacement diagnosis, and “linearization cannot see this” is too broad. A linearization can capture local input/output responses in its validated neighborhood; large nonlinear regime changes require a richer model. Nor is every gain in a different, scientifically justified norm merely a scaling artifact. The required norm or output must follow the experimental question.

### 3. Shape comparison is deliberately different from time-resolved transport

The COMPARE_PATHS contract explicitly discloses that its clock sets ordering, not shape distance. Two identical piecewise-linear concentration paths can have durations 2 and 6, and integrals 1 and 3. A shape comparison can correctly agree while a physical-time comparison correctly differs. That is a missing companion observable for this task, not evidence that the existing Fréchet calculation is low-fidelity.

Retain COMPARE_PATHS for a justified shape-only question. Build RESPONSE_TRACE for timing, mass and measured-output questions. TRACK_MODE remains optional; it cannot establish species identity from an eigenspace.

### 4. Residual order dependence is not automatically a discovered pool

Conditioning on measured state is a prediction/sufficiency question. Retained P is itself affected by randomized order, so a state-adjusted coefficient is not automatically the causal direct effect of order. Measurement error, poor overlap between orders, unmodeled hydrodynamics, parameter misspecification or a missing chemical pool can all leave residual dependence. Declare the measured state and its observation model, test overlap, and keep the randomized total effect separate.

A null with a narrow, predefined equivalence interval supports sufficiency for the tested conditions; a nonsignificant low-power test does not establish equivalence. Model failure is a reason to measure or revise, not permission to name a mechanism.

### 5. Tracers and ancillary measurements need their own identifiability checks

A single label in one loading phase leaves native P and the other unlabeled loading phase potentially confounded. Separate total added/native P from phase-specific attribution. Validate the complete tracer/chemical balance, source specific activities and exchange model before choosing labeled cohorts. A phosphorus radiotracer and phosphate-oxygen isotope are not interchangeable: oxygen exchange under biochemical transformations can alter the latter's interpretation. [Helfenstein et al.](https://doi.org/10.1038/s41467-018-05731-2) is a methods lead; its full methods have not been verified in this audit.

Similarly, TP minus TDP is an operational particulate fraction; TDP minus reactive P is not uniquely microbial or organic P. Flow-interruption rebound indicates kinetic/non-equilibrium behavior but does not by itself separate physical diffusion from chemical exchange. Competitor/P co-elution and saturation indices are supporting evidence, not unique proofs.

### 6. Grouped validation must match the intended generalization

Whole-formulation holdout tests unseen combinations of already represented factor levels; shared levels are not automatically leakage for that estimand. Whole-level holdouts are needed for a claim about a new temperature, activation level or feedstock age. Entire study/lot holdouts address another question. Neither row-random splits nor two heterogeneous studies establish general biochar transfer.

Resample independent units, pairing errors from models on the same units. Three or four factor-level folds do not support a precise population interval just because a bootstrap function runs. Group conformal coverage requires appropriate group exchangeability; deterministic experimental factor levels do not automatically satisfy it.

## Source verification ledger

Only the support actually retrieved is claimed. Abstract-verified items below establish broad prior art; full methods remain acquisition tasks and are not imported as validated protocols.

| Source | Verified access and consequence |
|---|---|
| [Barrow and Shaw 1975](https://research-repository.uwa.edu.au/en/publications/the-slow-reactions-between-soil-and-anions-5-effects-of-period-of/) | Author-institution abstract confirms prior-contact effects. Full text not obtained; no detailed protocol adopted. |
| [Barrow 1983](https://doi.org/10.1111/j.1365-2389.1983.tb01068.x) | Publisher summary confirms a sorption/desorption model including prior-contact and diffusion effects. Full methods not obtained. |
| [Zhao and Stanforth 2001](https://pubs.acs.org/doi/10.1021/es010890y) | Publisher abstract confirms simultaneous/sequential phosphate–arsenate addition. Full text not obtained. Liu et al.'s stronger common-challenge analogy remains a lead, not verified here. |
| [Drizo et al. 2008](https://researchportal.hw.ac.uk/en/publications/new-evidence-for-rejuvenation-of-phosphorus-retention-capacity-in/) | Author-institution abstract confirms feeding/resting effects in slag; full methods not obtained. |
| [Zhou et al. 2005](https://doi.org/10.1016/j.watres.2005.01.026) | Publisher abstract confirms modified Langmuir, native adsorbed P and EPC0 as prior art. Detailed estimator selection remains open. |
| [Penn and McGrath 2011](https://www.scirp.org/pdf/JWARP20110400007_45928764.pdf) | Full text inspected. Batch Langmuir and flow-through prediction are explicitly compared. Correct title is *Predicting Phosphorus Sorption onto Steel Slag Using a Flow-through Approach with Application to a Pilot Scale System*; the review conflates it with a different flow-through paper. |
| [Wang et al. 2021](https://doi.org/10.1098/rsos.201789) | Full text retrieved via NCBI BioC, PMC8170202. Methods confirm triplication, serial samples from flasks and mass-based uptake units. Workbook numerical reconciliation remains required. Al-BC also has an extended isotherm protocol; do not assume identical times/ranges across all materials. |
| [Padilla et al. 2023](https://link.springer.com/article/10.1007/s42773-023-00263-5) | Full article and publisher supplement description inspected. PL7 denotes the 7–9-year feedstock; raw PL9 cell mappings still need a documented crosswalk. No automatic alias applied. |
| [Flooded-soil mirror](https://zenodo.org/records/4243435) | Repository metadata and actual workbook obtained. CC0; 44,816 bytes; repository MD5 matched; XLSX container verified. Two sheets, with column-level analysis and Eh availability still pending. |
| [Bioretention record 7999926](https://zenodo.org/records/7999926) | Repository API metadata verified: roadside bioretention with drinking-water treatment residuals, CC BY 4.0. Workbook not downloaded or analyzed. |
| [Tile-drain record 7894034](https://zenodo.org/records/7894034) | Repository API metadata verified: field-to-stream P transport, including breakthrough CSVs and detection-limit data, CC BY 4.0. Not a biochar crossover; files not analyzed. |

Wang full-text XML SHA-256: `947dc00676ef866031a3d365f467a3c33ce4366074e52df512bd936f74487170`. Retrieval endpoint: [NCBI BioC](https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_xml/PMC8170202/unicode). The local research cache is not redistributed as a paper supplement.

Flooded-soil source and hashes are preserved in [the acquisition manifest](../data/source/dharmakeerthi_2020/provenance.json). Acquisition does not imply that the data have been imported into GIGI or used to fit a release model.

## Reproducible mathematical checks

Run from the repository root:

```sh
python docs/check_review_math.py
```

The script checks the one-pool order effect, a contracting linear system with an outlet peak and closed inventory, and equal geometric paths with unequal physical-time integrals. It uses elementary closed forms and no external packages. These calculations passed on 6 December 2026. They do not test statistical model selection, the new proposed API, or GIGI execution. Those require the gates in the engineering specification.

**Updated decision:** keep prospective prediction and intervention as the goal of the calibrated mechanistic model. Qualify a scientific reference and acquire the required calibration/validation evidence; do not wait for more Rust work. Test GIGI's incremental record/checking contribution in the separate benchmark. Native numerical correctness does not supply condition-specific chemical rates.

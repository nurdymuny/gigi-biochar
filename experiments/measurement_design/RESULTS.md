# D0: Voracity measurement-design results

All cases are planted. None is a newly calibrated real biochar. The original
14-case protocol and the later geometry amendment are retained separately.

Voracity is native posterior-weighted Hellinger-spread greedy selection with
singleton/pair lookahead. Standard information design uses a different objective.
All methods receive the same finite priors, likelihoods, costs and constraints.

## Complete paired scores

Expected information about model identity, in bits (larger is better).
These are exact averages under the supplied finite prior/likelihood model,
not empirical confidence intervals or an estimate of laboratory performance.

| Planted case | Voracity | Greedy EIG | Strong EIG | Exhaustive EIG | Uniform |
|---|---:|---:|---:|---:|---:|
| complementary_0.01 | 0.859684 | 0.118709 | 0.859684 | 0.859684 | 0.365701 |
| complementary_0.05 | 0.547057 | 0.118709 | 0.547057 | 0.547057 | 0.261492 |
| complementary_0.15 | 0.118709 | 0.118709 | 0.180893 | 0.180893 | 0.139437 |
| separable_0.05 | 0.726290 | 0.726290 | 0.726290 | 0.726290 | 0.380893 |
| separable_0.15 | 0.424042 | 0.424042 | 0.424042 | 0.424042 | 0.222704 |
| separable_0.3 | 0.174229 | 0.174229 | 0.174229 | 0.174229 | 0.090585 |
| aliased | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| cost_and_feasibility | 0.547057 | 0.118709 | 0.547057 | 0.547057 | 0.261492 |
| release_sigma0.05_budget1 | 0.332822 | 0.332822 | 0.332822 | 0.332822 | 0.119125 |
| release_sigma0.05_budget2 | 0.556540 | 0.556540 | 0.556540 | 0.556540 | 0.264220 |
| release_sigma0.05_budget3 | 0.651296 | 0.651296 | 0.651296 | 0.651296 | 0.406784 |
| release_sigma0.15_budget1 | 0.242158 | 0.242158 | 0.242158 | 0.242158 | 0.061307 |
| release_sigma0.15_budget2 | 0.299686 | 0.299686 | 0.299686 | 0.299686 | 0.124260 |
| release_sigma0.15_budget3 | 0.355624 | 0.355624 | 0.355624 | 0.355624 | 0.187557 |

![All paired scores](comparison.svg)

## What the comparison establishes

- Against plain greedy: 3 higher, 11 tied, 0 lower information scores.
- Against pair-seeded greedy: 0 higher, 13 tied, 1 lower information scores.
- Against uniform: 12 higher, 1 tied, 1 lower information scores.

The strong baseline equals exhaustive information design in all 14 cases.
The native exhaustive mode agrees with the independent NumPy/SciPy oracle.
Voracity agrees with the independent square-root implementation in all 14.
Thus this is a new verified GIGI capability, not a demonstrated advantage
over the strongest standard design method.

The loss at complementary_0.15 is retained: Voracity selects the cheaper
single decoy for 0.118709 bits at cost 1; the strong baseline selects the
complementary pair for 0.180893 bits at cost 2. Marginal gain per cost can
commit too early. Geometric lookahead does not eliminate this greedy weakness.
That also puts Voracity below uniform's 0.139437 expected bits in this case.
The alias case stops at cost 0 for all informed methods; uniform spends 1
and learns nothing. Inspect costs, not just information.

## Cost and prediction scores

Model Brier is the expected multiclass probability Brier loss (smaller is
better). P72 MSE is the posterior-mean squared error for the planted
72-hour release target, in mg^2. Selection never reads that target.

| Case | Method | Cost | Model Brier | P72 MSE |
|---|---|---:|---:|---:|
| complementary_0.01 | geometry | 2.000 | 0.038816 | n/a |
| complementary_0.01 | greedy | 1.000 | 0.420000 | n/a |
| complementary_0.01 | strong | 2.000 | 0.038816 | n/a |
| complementary_0.01 | exhaustive | 2.000 | 0.038816 | n/a |
| complementary_0.01 | uniform | 2.000 | 0.292939 | n/a |
| complementary_0.05 | geometry | 2.000 | 0.171950 | n/a |
| complementary_0.05 | greedy | 1.000 | 0.420000 | n/a |
| complementary_0.05 | strong | 2.000 | 0.171950 | n/a |
| complementary_0.05 | exhaustive | 2.000 | 0.171950 | n/a |
| complementary_0.05 | uniform | 2.000 | 0.337317 | n/a |
| complementary_0.15 | geometry | 1.000 | 0.420000 | n/a |
| complementary_0.15 | greedy | 1.000 | 0.420000 | n/a |
| complementary_0.15 | strong | 2.000 | 0.379950 | n/a |
| complementary_0.15 | exhaustive | 2.000 | 0.379950 | n/a |
| complementary_0.15 | uniform | 2.000 | 0.406650 | n/a |
| separable_0.05 | geometry | 2.000 | 0.093248 | n/a |
| separable_0.05 | greedy | 2.000 | 0.093248 | n/a |
| separable_0.05 | strong | 2.000 | 0.093248 | n/a |
| separable_0.05 | exhaustive | 2.000 | 0.093248 | n/a |
| separable_0.05 | uniform | 2.000 | 0.282208 | n/a |
| separable_0.15 | geometry | 2.000 | 0.242756 | n/a |
| separable_0.15 | greedy | 2.000 | 0.242756 | n/a |
| separable_0.15 | strong | 2.000 | 0.242756 | n/a |
| separable_0.15 | exhaustive | 2.000 | 0.242756 | n/a |
| separable_0.15 | uniform | 2.000 | 0.360459 | n/a |
| separable_0.3 | geometry | 2.000 | 0.387784 | n/a |
| separable_0.3 | greedy | 2.000 | 0.387784 | n/a |
| separable_0.3 | strong | 2.000 | 0.387784 | n/a |
| separable_0.3 | exhaustive | 2.000 | 0.387784 | n/a |
| separable_0.3 | uniform | 2.000 | 0.439631 | n/a |
| aliased | geometry | 0.000 | 0.500000 | n/a |
| aliased | greedy | 0.000 | 0.500000 | n/a |
| aliased | strong | 0.000 | 0.500000 | n/a |
| aliased | exhaustive | 0.000 | 0.500000 | n/a |
| aliased | uniform | 1.000 | 0.500000 | n/a |
| cost_and_feasibility | geometry | 2.000 | 0.171950 | n/a |
| cost_and_feasibility | greedy | 1.000 | 0.420000 | n/a |
| cost_and_feasibility | strong | 2.000 | 0.171950 | n/a |
| cost_and_feasibility | exhaustive | 2.000 | 0.171950 | n/a |
| cost_and_feasibility | uniform | 2.000 | 0.337317 | n/a |
| release_sigma0.05_budget1 | geometry | 1.000 | 0.310559 | 0.019047 |
| release_sigma0.05_budget1 | greedy | 1.000 | 0.310559 | 0.019047 |
| release_sigma0.05_budget1 | strong | 1.000 | 0.310559 | 0.019047 |
| release_sigma0.05_budget1 | exhaustive | 1.000 | 0.310559 | 0.019047 |
| release_sigma0.05_budget1 | uniform | 1.000 | 0.430645 | 0.022585 |
| release_sigma0.05_budget2 | geometry | 2.000 | 0.196262 | 0.004091 |
| release_sigma0.05_budget2 | greedy | 2.000 | 0.196262 | 0.004091 |
| release_sigma0.05_budget2 | strong | 2.000 | 0.196262 | 0.004091 |
| release_sigma0.05_budget2 | exhaustive | 2.000 | 0.196262 | 0.004091 |
| release_sigma0.05_budget2 | uniform | 2.000 | 0.351450 | 0.011882 |
| release_sigma0.05_budget3 | geometry | 3.000 | 0.161890 | 0.000588 |
| release_sigma0.05_budget3 | greedy | 3.000 | 0.161890 | 0.000588 |
| release_sigma0.05_budget3 | strong | 3.000 | 0.161890 | 0.000588 |
| release_sigma0.05_budget3 | exhaustive | 3.000 | 0.161890 | 0.000588 |
| release_sigma0.05_budget3 | uniform | 3.000 | 0.277039 | 0.006082 |
| release_sigma0.15_budget1 | geometry | 1.000 | 0.355385 | 0.023688 |
| release_sigma0.15_budget1 | greedy | 1.000 | 0.355385 | 0.023688 |
| release_sigma0.15_budget1 | strong | 1.000 | 0.355385 | 0.023688 |
| release_sigma0.15_budget1 | exhaustive | 1.000 | 0.355385 | 0.023688 |
| release_sigma0.15_budget1 | uniform | 1.000 | 0.462194 | 0.029157 |
| release_sigma0.15_budget2 | geometry | 2.000 | 0.324173 | 0.010263 |
| release_sigma0.15_budget2 | greedy | 2.000 | 0.324173 | 0.010263 |
| release_sigma0.15_budget2 | strong | 2.000 | 0.324173 | 0.010263 |
| release_sigma0.15_budget2 | exhaustive | 2.000 | 0.324173 | 0.010263 |
| release_sigma0.15_budget2 | uniform | 2.000 | 0.424307 | 0.020469 |
| release_sigma0.15_budget3 | geometry | 3.000 | 0.293349 | 0.006024 |
| release_sigma0.15_budget3 | greedy | 3.000 | 0.293349 | 0.006024 |
| release_sigma0.15_budget3 | strong | 3.000 | 0.293349 | 0.006024 |
| release_sigma0.15_budget3 | exhaustive | 3.000 | 0.293349 | 0.006024 |
| release_sigma0.15_budget3 | uniform | 3.000 | 0.387149 | 0.014507 |

Full precision, selected assays, conditional resolution probability and
expected wrong-confident-decision probability are in results/results.json.
The .95 resolution score is conditional on the supplied family/prior, not
frequentist coverage or assurance against omitted mechanisms.

## Geometry changes actual decisions

The objective control deliberately separates Hellinger and information
rankings. Voracity picks an intermittent, fully revealing assay (spread .12,
information .24 bits); information design picks a symmetric noisy assay
(spread .10, information 0.278072 bits). This is evidence of different
behavior, not a win for Voracity on the information metric.

After opposite outcomes of a shared-nuisance calibration, the live engine
recommends different assays: left after low, right after high. Freezing
the posterior breaks that branch test. This proves online replanning
on this planted state, not a hard real-time control guarantee.

![Geometric selection and observation update](geometry.svg)

## Native removal audit

Ten distinct compiled source mutants are caught across eleven single-test
live runs, each with one assertion failure and zero errors. All tested HTTP
calculations execute successfully; compilation failure or an HTTP refusal
cannot count as a detected algorithm mutation. One posterior mutant is
checked by both a posterior-value gate and the online-branch gate.
The original bytes are restored and the full 15-test live suite passes.
See evidence_manifest.json, evidence.zip and verify_evidence.py.

## Interpretation for the biochar project

GIGI now can choose measurements from declared model predictions and revise
that choice after observing results. This goes beyond matching SciPy's ODE
solution, but it is standard mathematical design implemented and audited
inside GIGI. The present study demonstrates no unique scientific advantage
over the strong information-design reference.

Turning these into real assay recommendations still requires independent
release/transport calibration, justified noise distributions, shared-state
identification and actual costs. Existing C2 source data and conclusions
are unchanged. No laboratory savings or new chemical mechanism is claimed.

Established model-discrimination design: [Vanlier et al. (2014)](https://doi.org/10.1186/1752-0509-8-20).
The frozen geometry amendment was added after the initial non-geometric
D0 run, in response to the user's steering, before scoring Voracity.

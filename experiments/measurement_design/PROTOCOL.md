# Measurement design D0 — protocol frozen before comparative scoring

Date: 2026-12-06. Engineering validation of a new native GIGI capability.
C0, C1, C2, source measurements and the 40/40 package benchmark are unchanged.
This is not stage C3 laboratory calibration. No new biochar data are claimed.

## Native question
Given a finite weighted ensemble of competing model/parameter states, outcome
likelihoods for feasible experiments, costs and a total budget, which small
measurement batch has the largest expected information about MODEL IDENTITY?
Preserve the same nuisance state across the joint likelihood of all measurements.
Measurement noise is independent conditional on that complete latent state.
The caller supplies calibrated likelihoods and bins; the engine does not fit them.
Missing predictive tables remain unmeasured, not zero-probability outcomes.
Unavailable and already acquired experiments cannot be recommended.

Assimilate supplied observed outcome labels by Bayes' rule, debit their costs,
and replan. Refuse duplicate observations without separately identified units.
If an observed outcome falls below the declared predictive-probability floor,
return unsupported_observation before assimilation or a confidence declaration.
This is a limited surprise check, not a universal model-misspecification detector.

The objective is I(model; joint outcomes), in bits. Enumerate all feasible batches
up to max_batch_size, break information ties within 1e-12 by lower cost and then
ID-sorted traversal order. Empty beats zero gain. Return unresolved when best
gain does not exceed the declared floor; conditional resolution threshold .95.
The recommendation is a batch, not an optimized outcome-contingent policy.

## Comparators
All methods receive identical particles, priors, likelihoods, costs and feasible
menu, budget and conditional-independence assumption.
1. Uniform: exact average over maximal feasible batches, with no outcome-based
   preference. A maximal batch cannot be extended under budget and batch cap.
2. Standard greedy Bayesian design: add the greatest marginal model information
   per cost; stop at marginal gain <=1e-12; retain a best-singleton safeguard.
3. Strong baseline: seed greedy completion from every feasible subset of size
   zero, one or two, and choose the best result under the same objective/ties.
   This protects against complementary measurement pairs.
4. Independent NumPy/SciPy exhaustive reference: correctness oracle, also a
   strong standard finite Bayesian-design implementation. Equality is expected
   when both searches enumerate the same feasible batches. No exclusive
   scientific advantage over an equivalent implementation is claimed.

## Frozen cases
Fourteen declared cases: complementary model/nuisance XOR with sensor error
.01, .05, .15; simple separable models with error .05, .15, .30; fully aliased
models; a costly/unavailable menu; and six phosphorus release design cases
(noise SD .05 or .15 mg, budgets 1,2,3).
The phosphorus examples are PLANTED one-rate versus two-rate release models,
not fits to C2: uncertain starting inventory .8/1.2 mg and uncertain rate,
with an inventory assay and release at .25,1,4,16,48 h as candidate experiments.
Independent prepared units share the declared material parameters. Gaussian
measurement noise is binned using fixed edges .1,.3,.6,.9,1.1 mg, including
both infinite tails. No negative noisy measurement is clipped or discarded.
The selected design may change with binning, priors, candidate family or costs.
These are deliberately small cases; results do not estimate population-level
advantage on real biochars.

## Scores and fair interpretation
Enumerate all possible joint outcome labels rather than simulate favorable
random trials. Report expected model entropy, model-probability Brier loss,
conditional resolution probability at .95, expected wrong confident decision,
measurement cost and (for phosphorus only) posterior predictive MSE for
the hidden 72 h release target. Include every case, ties and failures.
Selection never reads the true latent state, outcomes or held-out target.
The truth/target is used only by the independent scorer.
Report per-case values; no pooled significance test across these planted cases.
Uniform may spend more than a method that honestly stops; show cost explicitly.
Matching the strong/exhaustive baseline is a capability result, not novel math.

## Controls
Positive complementary pair; nuisance-only alias; binding budget; unavailable
high-information assay; posterior update; removal of observed actions; surprise
refusal; missing prediction; practical information floor; malformed likelihood
and unknown-key refusals; bounded-search refusal.
Run actual compiled source removals of joint search, model-vs-nuisance objective,
cost constraint, availability constraint, observation update, practical floor
and surprise guard. Each must compile and fail exactly one named live assertion
with no test errors. Crashes, empty selections or compiler failures do not count.
Restore exact source bytes, rebuild and rerun all clean controls and comparisons.
Keep the initial baseline and all mutant receipts.

## Prior art and scope
Expected predictive-distribution information for model discrimination and the
value of combinations of measurements are established:
Vanlier et al. (2014), https://doi.org/10.1186/1752-0509-8-20.
This is a bounded finite-ensemble implementation, not that paper's kNN estimator.
Parameter identifiability and model discrimination are distinct:
Liu, Maini and Baker (2025), https://arxiv.org/abs/2506.11311.
No claim of new mathematical optimal-design theory, chemical pool identification,
real-world assay savings, or successful independent-column prediction is made.

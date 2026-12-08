# Voracity: mathematical review of geometric consumption
Date: 2026-12-06. Status: review, with implemented and proposed parts separated.

## The user's definition
Consumption means recognizing and organizing an incoming object's structure,
decomposing it into related parts, routing those parts to appropriate processing
compartments, and transforming/assimilating them there. The user's subsequent
clarification supersedes a literal keep-versus-discard interpretation of waste.
The initial implementation solved measurement selection and posterior updating.
It takes prepared likelihood tables. It DOES NOT yet digest raw laboratory
files, discover admissible coordinates, or classify their residual components.
Calling that complete geometric consumption would overstate the implementation.

A working architecture is:
raw source -> organize relations -> decompose -> route components ->
component-specific transformations -> native state and next acquisition.
The routes include task-relevant signal, calibration/context, unresolved
structure, measurement-noise assessment and invalid-input quarantine. Every
component has a destination; routing is not equivalent to deleting it.
The next-measurement selector operates on that state and decides what to acquire.
Exclusion means removal from active computation with a reason and source pointer,
not destruction of the raw source.

## What geometry must do before scoring a measurement
Greedy is a local selection rule, not a representation of data. Some greedy
algorithms already use geometric structure: matching pursuit chooses dictionary
elements aligned with the residual and decomposes a signal into them. Therefore
the claim that all greedy methods are geometry-blind is false. The gap in the
current prototype is learned/validated STRUCTURE OF THE INPUT: parts, relations,
local subspaces, scale and hierarchy, rather than only a geometric score over
already-prepared predictive distributions.

A decomposition may take the form z = sum_k B_k a_k + r, with each component
routed alongside its context, uncertainty and relations. The bases B_k cannot
simply be asserted to be real chemical mechanisms. They must be calibrated or
learned under explicit assumptions and tested on held-out data. Mixed or
overlapping structure can require shared membership rather than a hard partition.
Pairwise correlation is one useful relation, not a complete description:
nonlinear dependence and synergistic measurements can have no marginal signal.
Large variance is not the same as task relevance, and a small residual is not
automatically noise.

Closest decomposition precedents found in the targeted search:
- [Mallat and Zhang 1993, Matching Pursuits](https://www.di.ens.fr/~mallat/papiers/MallatPursuit93.pdf):
  adaptive signal decomposition using a dictionary of matching waveforms.
- [Tropp and Gilbert 2007, Orthogonal Matching Pursuit](https://users.cms.caltech.edu/~jtropp/papers/TG07-Signal-Recovery.pdf):
  a greedy sparse-recovery method with geometric projection and recovery
  guarantees under its measurement assumptions; those guarantees do not
  automatically apply to laboratory mixtures or to Voracity.
- [Allard, Chen and Maggioni, Geometric Multi-Resolution Analysis](https://arxiv.org/abs/1105.4924):
  data-dependent dictionaries describing local geometry across scales, with
  compressibility guarantees conditional on assumptions about that geometry.

A future structural-consumption benchmark must include these kinds of geometric
baselines, not just flat greedy selection. It must plant correlated nuisance,
low-amplitude relevant components, nonlinear interactions, curved/mixed
structure, and structured residuals. Removing decomposition, dependency
retention, routing or component-specific transforms must break distinct gates.
The existing 14-case benchmark does not test this unimplemented layer.

## A concrete mathematical digestion operator (proposal, not built)
For a declared local observation model y = f(theta0) + J delta + noise, with
positive-definite known noise covariance Sigma, whiten:
z = Sigma^(-1/2) [y - f(theta0)], B = Sigma^(-1/2) J.
The same whitening must act on data AND basis. Define
P = B B^+, a = B^+ z, u = B a = P z, r = (I-P) z.
Here B^+ is the Moore-Penrose inverse.
Then z = u + r, B^T r = 0 and ||z||^2 = ||u||^2 + ||r||^2.
The coordinates a are a proposed native parameter correction; u is the
explainable component; r is the unassimilated residual.
This is a local linear decomposition under a declared model and noise metric.
It does not automatically identify chemical mechanisms. Nonlinear changes,
parameter constraints and rank deficiency require their own checks/refusals.

Useful decomposition must separate task-relevant directions and nuisance
directions, retaining their dependence. A nuisance direction can enable a later
measurement. A component's usefulness is relative to a declared downstream task.
Residuals may be noise, calibration failure or an omitted mechanism; a projection
alone cannot decide which. Systematic residuals must be available for review.

## What permits exclusion?
For task target Y and representation T(D), the ideal preservation condition is
P(Y | D) = P(Y | T(D)), under the declared model.
For sequential design, require preservation of JOINT predictive distributions
for all declared feasible future batches S:
P(Y_S | D) = P(Y_S | T(D)).
Preserving only the current model probabilities is insufficient: calibration can
change nuisance probabilities while leaving model probabilities unchanged.
The existing XOR/branch controls are direct counterexamples to that shortcut.

Classical sufficiency gives a stronger model-specific form:
p(D | theta) = g(T(D),theta) h(D).
The removed factor carries no theta information within that family.
This does not make it irrelevant to every possible future model.
An approximate representation should declare and measure its task/predictive
distortion; it should not label unknown distortion zero.

## Relation to established research
Targeted search, not a systematic novelty review. Exact-phrase searches for
"geometric consumption" found no established statistical-learning definition
matching the user's definition; unrelated economic uses do exist.

- [Tishby, Pereira and Bialek, The Information Bottleneck Method](https://arxiv.org/abs/physics/0004057):
  compress the input while preserving information about a declared relevant
  target. This is a close formal counterpart to retaining usable components.
  Its relevance target must be specified; it cannot identify universal waste.
- [Ay, Jost, Le and Schwachhofer, Information geometry and sufficient statistics](https://arxiv.org/abs/1207.6736):
  sufficient transformations preserve statistical information; the paper relates
  these to invariance/monotonicity of information-geometric structures.
- [Bialek, Nemenman and Tishby, Predictability, Complexity and Learning](https://arxiv.org/abs/physics/0007070):
  predictive information formalizes the part of a past record relevant to its
  future. Relevant context need not be immediately discriminative.
- [Pirolli and Card, Information Foraging in Information Access Environments](https://www.chi1995.chistatic.hosting.acm.org/proceedings/papers/ppp_bdy.htm):
  information value versus acquisition cost supports the selection metaphor;
  it does not supply the raw-to-native decomposition.
- [Bingham and Chipman, Optimal Designs for Model Selection, section 2.1](https://uwaterloo.ca/business-and-industrial-statistics-research-group/sites/default/files/uploads/documents/rr-02-03.pdf):
  the CURRENT implemented spread is exactly their weighted predictive Hellinger
  criterion in a finite categorical form. The 2002 manuscript was revised into
  [the 2007 Technometrics article](https://doi.org/10.1198/004017007000000038),
  as identified on [Chipman's publications page](https://www.acadiau.ca/~hchipman/publications.html).
- [Silk et al. 2014](https://doi.org/10.1371/journal.pcbi.1003650):
  applies Hellinger model-discrimination design in systems biology and shows
  that confidence under chosen experimental conditions can fail to imply broad
  predictive correctness. We read the full article, not only the abstract.
- [Golovin, Krause and Ray, EC2](https://arxiv.org/abs/1010.3091):
  noisy active learning through equivalence-class edge cutting. Its guarantees
  depend on that problem/objective; Voracity does not inherit them.
- [Jagadeesan, Raman and Tangirala 2026](https://doi.org/10.1371/journal.pcsy.0000082):
  uses Bhattacharyya overlap and prior/posterior angles for experimental design
  in biological models. That is related geometry, not our exact implementation.
  Reviewed definition/results sections; not an independent reproduction.

This review supports a grounded research direction. It does not establish
novelty for projection, sufficiency, bottleneck compression or adaptive design.

## The exact math currently running
Let p index a complete model/parameter/nuisance state, with weight w_p.
For an observed outcome y from experiment e:
w'_p = w_p L_e(y | p) / sum_j w_j L_e(y | j).
This updates the full shared state, not only a model label.

For an unobserved batch S and model m, with pi_m=sum_(p in m) w_p:
q_m(y_S) = sum_(p in m) (w_p/pi_m) product_(e in S) L_e(y_e | p).
Conditional independence holds at the COMPLETE particle level. Swapping sum
and product incorrectly redraws nuisance variables across measurements.

Map q_m to sqrt(q_m), a unit vector in the positive sphere. Then
H^2(q_m,q_n) = 1 - sum_y sqrt(q_m(y)q_n(y))
            = 0.5 ||sqrt(q_m)-sqrt(q_n)||^2.
The code's spread is
G(S) = 1 - ||sum_m pi_m sqrt(q_m)||^2
     = 2 sum_(m<n) pi_m pi_n H^2(q_m,q_n).
G is bounded by 1-sum_m pi_m^2, not always by the same maximum across priors.

Voracity chooses the affordable singleton/pair B maximizing
[G(S union B)-G(S)] / cost(B), then repeats up to the batch cap.
It recalculates after later observation requests. It is not an optimized
outcome-contingent policy. It cannot invent likelihoods from uncalibrated data.

In the noisy XOR control with sensor error .05, calibration and response
individually reveal no model information. Together, parity error is
2*.05*.95 = .095. Predictive parity probabilities are (.905,.095) versus
(.095,.905). H^2 = .4135701235 and G = .2067850618.
Mutual information is .547057 bits. The direct .7-accurate assay gives
G=.0417424305, information=.118709 bits. The pair wins per cost at .05 noise.
At .15 noise the greedy ratio instead takes the cheaper decoy and loses total
information to pair-seeded information design. That loss remains published.

## A separate meaning of 'consumed uncertainty' (not the user's full digestion)
Before the clarification, we derived an optional expected-ambiguity reduction.
It is retained here to distinguish it from assimilation and from current G.
Define A(pi)=sum_(m<n) sqrt(pi_m pi_n). Bayes' rule gives the exact identity
A(pi) - E_y[A(pi | y,S)]
 = sum_(m<n) sqrt(pi_m pi_n) H^2(q_m,q_n).
Proof: the predictive mass cancels the posterior denominator in each expected
sqrt(pi'_m pi'_n), leaving sqrt(pi_m pi_n) times the Bhattacharyya coefficient.
This is nonnegative on average; individual outcomes can increase ambiguity.
It is NOT generally the current spread: weights sqrt(pi_m pi_n) differ from
2 pi_m pi_n. With two equally likely models they coincide; with more than two
or unequal priors they need not have the same value (two-model rankings are
still proportional at a fixed posterior).

review_math.py verifies both identities on 100 seeded cases; this numerical
check supplements the algebra and makes no new-theorem claim.
For priors (.7,.2,.1) and a perfectly revealing experiment, consumed A is
.7801622260 while current G is .46.
[Reid and Williamson 2011, section 4.6](https://www.jmlr.org/papers/volume12/reid11a/reid11a.pdf)
provides established background linking expected uncertainty reduction and
statistical information. Our displayed algebra is a derivation, not a claim
that their paper proposes Voracity.

## Review criteria for the missing digestion layer
1. The transformation is explicit and respects physical units, timestamps,
   shared state, error covariance and phosphorus conservation.
2. Decomposition reconstructs the normalized input to its stated tolerance;
   using the wrong metric or removing a physical constraint fails a planted gate.
3. Retained representation preserves joint future predictions in the declared
   scope. Dropping useful nuisance context must fail the calibration/branch test.
4. Duplicate evidence cannot be assimilated twice; invalid units and incompatible
   calibrations cause named refusals.
5. Unexplained structured residuals enter a review queue, not the waste channel.
6. Every excluded component carries its reason and reversible source reference.
7. If task or model family changes, the system can re-digest the source and
   recover components previously irrelevant.

These are proposed acceptance criteria. No raw-data digestion endpoint is
implemented by the present branch.

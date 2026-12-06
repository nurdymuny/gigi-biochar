# Voracity V2 dual refinement protocol

2026-12-06. This prospective implementation comparison uses the unchanged 140
V1 archived inputs. It is an additional analysis of a known cohort, not an
unseen validation set. Freeze this protocol and implementation before scoring.
Do not overwrite V1 evidence or add new fixtures to its frozen denominator.

## Method fixed before cohort scoring

V2 retains forward OLS, computes a backward candidate when the full dictionary
has full column rank with condition number at most 1e6, selects the better by
observed squared residual, then runs best-improvement one-for-one swaps.
Every swap must lower loss by more than 1e-12*max(1, ||y||^2). At most 100 swap
passes are permitted; report a cap rather than silently claiming convergence.
Keep the original forward answer as a final guard. Budget and metric match V1.

Backward starts with every atom and removes the atom with minimum exact
deletion cost a_j^2 / ||row_j(R^-1)||^2. Compute R from QR of the current
working columns; use triangular solves, not inverse normal equations. Refit
the chosen reduced support and check predicted versus actual loss increase.
This first version refactors each working set. It does NOT claim the proposed
O(p^3) downdate implementation. Ties use ascending indices at the same tolerance.

Refuse the backward branch if p>n, numerical rank is deficient (relative cutoff
1e-12), condition exceeds 1e6, or a removal identity fails its 1e-8 scaled
numerical check. A hybrid returns forward-plus-swap with a named reason;
standalone backward returns no candidate. Do not fabricate a dual frame or
claim an untested wide-dictionary expansion. These branches receive positive
and negative fixtures separately. The rank/condition limit is an engineering
guard, not a statistical recovery certificate.

## Prepared geometry

Factor D=QR once, project w=Q^T y and explicitly store the perpendicular norm
||y-Qw||^2. Each compact support loss is ||w-R_S a||^2+perpendicular_loss.
The dictionary and observation states carry matching content fingerprints;
cross-dictionary reuse is rejected. Arrays are read-only copies. Query returns
support and coefficients, not an n-coordinate reconstruction. Materializing a
full reconstruction still costs O(nk). No database persistence is introduced.

Report cold end-to-end calls (preparation, projection and search) for every
method, and separately compact queries with preparation/projection excluded
for ALL eligible methods. Do not compare compact V2 latency against cold
greedy. New data ingestion and changed-dictionary rebuilds retain their costs.

## Comparators and metrics

Methods: original full-coordinate OLS and V1; compressed OLS; compressed
OLS+swap; compressed backward alone; compressed forward/backward without swap;
V2; independent SciPy exhaustive reference. Cold calls for all methods; compact
timing for the five new compressed policies. Five full invocations in shuffled
order after one warm-up, single-thread BLAS. Include materialization only in
scoring for every method. Record fits, QR and triangular-solve counts, swaps,
refusals and selected branch. Show paired ratios and absolute medians.

Primary scores on every archived case: clean relative squared reconstruction
error, true-support recall and precision, exact support, observed-loss gap to
exhaustive optimum (1e-10 normalized tolerance). No observed-loss-only claim of
scientific accuracy. Report all losses against forward+swap and V1, not just
wins. Bootstrap per-family paired differences over whole seeds, 2000 draws,
seed 89001; no claim of external population validity.

## Separate development and supplementary controls

Use analytic hidden pair, below-threshold pair, double distractor, two disjoint
pairs (budget 4), rank-deficient/wide/near-singular examples, and independently
generated noisy coherent dictionaries to find/load fixed development fixtures
where backward alone loses and swap strictly helps. These are not new scored
validation data. Never import the reviewer's reported rates as reproduced.

Test direct deletion identities, QR loss equivalence including perpendicular
energy, exact dictionary provenance, strict improvement, bounded execution,
eligibility refusals, forward safeguard, recovery on pair/group traps, and an
independent direct-refit backward/swap reference. Actual source removals must
cause one assertion failure and zero errors in a named test; original/restored
tests must pass. Required mutations: disable backward, omit dual normalization,
disable swaps, bypass conditioning, bypass rank checks, remove forward guard,
omit perpendicular loss, and bypass dictionary binding.

## Claims to distinguish

Interaction E-M is joint gain minus summed singleton gains, a local
complementarity statistic at the empty set; its spectral contrast form remains
valid. Positive pair interaction violates submodularity at that comparison,
but does not determine the global submodularity ratio.

For isotropic Gaussian noise, Var(epsilon^T A epsilon)=2*sigma^4*tr(A^2),
and with signal mu an additional 4*sigma^2*mu^T A^2 mu enters. The expectation
is sigma^2*(rank-group_size), zero only at full column rank. A norm bound eta
does not by itself specify Gaussian variance or multiple-testing calibration.
V2's backward branch does not use the V1 interaction gate; no uncalibrated
eta^2/n threshold is substituted into the frozen implementation.

Full-rank backward recovery has substantial prior art; any theoretical guarantee
requires its actual hypotheses and numerical eligibility. Retaining forward
preserves its observed-objective bound, up to tolerance, not universal true-
support recovery. This is a Python research implementation, not a native GIGI
endpoint, a new mathematical algorithm, or a claim of constant total compute.

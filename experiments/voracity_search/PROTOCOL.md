# V1: decomposition before sparse search

Frozen before scoring on 2026-12-06. This is a Python research prototype, not
the existing native Voracity-v0 measurement-design endpoint. D0 and C0-C2 are
unchanged. Source hashes and fixture hashes are recorded before the first run.

## Question and scope

Can preserving local shared AND difference directions improve recovery of a
mixed signal over choosing one dictionary item at a time? The task is sparse
linear reconstruction: input a measured vector y, calibrated dictionary D and
an atom budget k; minimize ||y-D_S a||^2 with |S| <= k. Coefficients are signed:
these are synthetic differential signals, NOT nonnegative chemical amounts or
real biochar measurements. No algorithm receives true coefficients or groups.

Vanilla greedy is forward **orthogonal least squares** (OLS): at each step try
every remaining atom and jointly refit all selected coefficients. This is a
stronger singleton selection rule than just taking the largest correlation.
All methods receive the same raw vector, dictionary, budget and metric. No
test labels, clean signals, support IDs or planted grouping enter search.

Voracity discovers an absolute-cosine graph at threshold 0.90, forms connected
components, and SVD-decomposes their spans. It retains every numerically
resolved direction (relative singular cutoff 1e-12), including low-energy
differences. Potential joint proposals are graph edges and whole components
that fit the budget. Project the observation into each group's native basis;
route it to joint-seed search if its projection energy exceeds the sum of
its atoms' individual projection energies. This is a proposal heuristic, not
a statistical independence test. Complete each proposed seed with ordinary
OLS; compare all completed answers, including completed ordinary greedy,
under the ORIGINAL residual objective. The common tie rule uses fewer atoms,
then lexicographic IDs; identical support retains the baseline.
Thus observed-fit loss cannot worsen beyond tolerance; clean-signal accuracy
and support recovery have no such guarantee. Structural-off is exactly OLS.

This is a bounded local linear slice of the larger contract. It does not learn
an arbitrary manifold, implement nonlinear synergy, identify chemical pools,
or integrate with native GIGI persistence. Exhaustive search can solve these
tiny examples without decomposition: "needs decomposition" is relative to
the singleton heuristic, not an information-theoretic impossibility.

## Comparators

- OLS greedy as defined above.
- Standard orthogonal matching pursuit (OMP), joint refit after correlation
  selection, normalized atoms.
- Geometry block pursuit: on the same discovered blocks, greedily maximize
  conditional projection energy per newly used atom, jointly refitting. This
  was the first development prototype; it failed the analytic hidden-pair
  controls because the 0.64 single-atom gain exceeds 1/2 for the useful pair.
  Retained as a comparator, without claiming it isolates only the safeguard.
- Strong pair-seeded OLS: complete every feasible empty/singleton/pair seed
  with OLS and take the best. It receives no privileged group labels.
- Exhaustive subset oracle, all subsets of size <= k, using an independent
  SciPy least-squares driver. It is a small-instance reference, not scalable.

## Fixed evaluation cohort

Seven families x 20 seeds (1000..1019) = 140 problems, each 64 measurements,
18 dictionary atoms, budget 2 or 3. A random orthogonal rotation and dictionary
permutation hide the coordinate construction. No selection over seed outcomes.
Odd seeds add a random direction with norm 0.02 times the clean signal norm;
even seeds are noiseless. All columns are normalized.

1. Hidden pair: two highly correlated patterns whose difference is the target;
   a partial-match distractor defeats the singleton rule.
2. Weak difference: a common unit-amplitude component plus a difference of
   amplitude 0.08. Retaining only large singular directions loses it.
3. Three-part difference: a correlated triple and a partial-match distractor;
   the full target needs three items.
4. Orthogonal: ordinary sparse data where greedy should already work.
5. Random: unstructured random dictionary with two active atoms.
6. Below-threshold pair: a useful dependency outside the graph threshold;
   intentionally retained as a likely failure boundary, not tuned away.
7. Missing mechanism: hidden pair plus a component outside the dictionary;
   residual must be reported as unresolved when it exceeds the known noise
   bound. The hidden component is not an eligible dictionary atom.

Development controls use separate fixed seeds and analytic vectors. Freeze
thresholds and cohort before evaluation; report every case and family.

## Scores and speed

Primary: clean reconstruction relative squared error (accuracy), true-atom
recall (completeness), precision and exact-support rate. Ground truth is used
only by the scorer. Dictionary support is a computational identity, not a
chemical interpretation. Alias controls separately require ambiguous identity
to be exposed. Also report observed residual objective and oracle gap.
Tie tolerance is 1e-10 for normalized losses. No single combined score.

Time every full call including graph construction, decomposition, baseline
fallback and search. Pre-generated inputs and scoring are excluded for ALL
methods. One process warm-up, then five full calls per case/method in shuffled
order. Report median and 10th-90th percentiles plus paired ratios. No persistent
dictionary cache; these are warmed-process, uncached-problem timings, not
process startup. Single BLAS thread, record machine/software. Count least-
squares fits/projection work as an additional deterministic compute measure.
Speed is secondary; do not suppress quality wins because they cost time.

Per-family uncertainty resamples whole seeds, 2000 paired bootstrap draws,
seed 89001. These intervals describe this planted generator, not real data.
No hyperparameter tuning, selected best seeds or claims of universal dominance.

## Gates and real removals

Executable source mutants must produce an assertion failure, not an exception:
remove structural proposals; remove minor SVD directions; remove joint refit;
remove the completed-greedy safeguard; hide unresolved residuals. Also check
exact compatibility, coordinate invariance, signed cancellation, weak signal,
rank ambiguity, bounded inputs, oracle agreement on planted answers, and
independent OLS/OMP references. Save full mutation stdout, counts and hashes.
Mutate a temporary copy; never leave a mutant in the working source.

## Prior art

This is an engineering combination of known sparse-search ideas. Block sparse
recovery already exploits group structure to improve over atom-wise pursuit:
[Eldar, Kuppinger and Bolcskei (2010)](https://arxiv.org/abs/0906.3173).
[Dai and Milenkovic (2009)](https://arxiv.org/abs/0803.0811) give a separate
subspace-pursuit approach. We do not claim their guarantees for our discovered
groups or our highly coherent fixtures. A prototype win is not novelty proof.

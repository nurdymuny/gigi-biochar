# Voracity V1 mathematical method and algorithm review

Prepared for Bee Rosa Davis to review the mathematics, implementation and
evidence, and to decide how to improve accuracy, completeness and speed.

**Review target:** the Python structural-search implementation at commit
[`ca8e18a8fa7ceafdffee1b8e7e65a7349c67aa0c`](https://github.com/nurdymuny/gigi-biochar/tree/ca8e18a8fa7ceafdffee1b8e7e65a7349c67aa0c/experiments/voracity_search).
The algorithm file has SHA-256
`d503f71b9fd03570bbbb5eac13cbff94922c24f245eb9a7acb463c95105610d7`.
The name used in code and this review is **Voracity**.

**Subsequent review and implementation:** [V2 dual refinement](../voracity_dual/README.md)
adds the missing OLS-plus-swap comparator, backward elimination and prepared QR
state. Its [mathematical response](../voracity_dual/REVIEW_RESPONSE.md) explains
the complementary-gain interpretation below and the limits of recovery and
speed claims. The V1 implementation and original results remain unchanged.

Voracity V1 is **geometry-guided group proposal followed by ordinary greedy
completion, with the completed greedy answer retained as a safeguard**. It
does not replace the reconstruction objective with a geometric score. Its
geometric score determines which joint searches are worth trying.

The frozen toy benchmark establishes a quality improvement over singleton
greedy, with additional compute. It does not establish an advantage in quality
over exhaustive pair-seeded search. The review below derives why the method
works on that benchmark, where it can miss useful structure, and which parts
are engineering choices rather than theorems.

## 1 Scope and reading guide

This review concerns **V1 sparse structural search**. The earlier native
Voracity-v0 measurement selector works with prepared likelihood tables and a
Hellinger-based criterion. That is a different algorithm and objective. V1 is
not a native engine endpoint, a streaming algorithm or an implementation of
the full proposed hierarchy of geometric consumption.

For a first pass, read Sections 2, 5, 8 and 14. For implementation review, read
Sections 3–7 and the source map in Section 15. For assessing the evidence, read
Sections 9–12. Section 13 presents possible improvements as proposals for
review, not changes already made.

The **larger intended behavior** is to recognize relationships among data and
their parts, decompose them into usable representations, preserve dependencies,
route the parts to appropriate operations, and choose an action. V1 implements
one local linear case: relationships between supplied dictionary columns,
joint subspaces, complementary proposals, least-squares fitting, and a retained
residual. It does not infer arbitrary geometry from an unstructured dataset.

## 2 Problem and notation

Let the observation and supplied dictionary be

$$
y\in\mathbb R^n,\qquad D=[d_1,\ldots,d_p]\in\mathbb R^{n\times p},
\qquad \|d_j\|_2=1.
$$

An **atom** is one dictionary column: a candidate pattern that may contribute
to the observation. A **support** is a set of selected atom indices. Selecting
an atom costs one unit of the cardinality budget, regardless of its coefficient.

| Symbol | Meaning |
|---|---|
| $S\subseteq\{1,\ldots,p\}$ | Selected atom indices; code uses zero-based indices |
| $D_S$ | Matrix containing the selected columns |
| $a_S$ | Signed coefficients fitted jointly for those columns |
| $k$ | Maximum number of selected atoms |
| $r_S$ | Observation minus the fitted signal |
| $L(S)$ | Squared residual norm on the observed signal |
| $G$ | A proposed group of related atoms |
| $Q_G$ | Orthonormal basis for the retained group span |
| $\gamma$ | Cosine threshold, default 0.90 |
| $\eta$ | Supplied bound on the observation-noise norm |

The task is

$$
\min_{S:\,|S|\leq k} L(S),\qquad
L(S)=\min_{a_S}\|y-D_Sa_S\|_2^2. \tag{1}
$$

This is a sparse approximation problem with a known dictionary. The coefficients
can be positive or negative. A difference signal can therefore be represented
by cancellation of two similar patterns. This is not a nonnegative mixture
model for chemical amounts.

The synthetic generator has $y=D a_*+u+\epsilon$: planted coefficients $a_*$,
optional omitted component $u$, and noise $\epsilon$. Neither $a_*$ nor the
clean signal is passed to the search. They are available only to the scorer.

The implemented metric is Euclidean. Whitening, calibration, units and the
choice of dictionary must be supplied externally. For example, a weighted
application could transform $y$ and $D$ using a suitable noise covariance,
then normalize columns while retaining the coefficient conversion. V1 does
not perform or validate that scientific calibration.

## 3 Fitting and the baseline greedy algorithm

For a fixed support, ideal exact arithmetic gives

$$
\widehat a_S=D_S^+y,\quad
\widehat y_S=P_Sy,\quad
P_S=D_SD_S^+,\quad
r_S=(I-P_S)y. \tag{2}
$$

The code uses `numpy.linalg.lstsq(..., rcond=1e-12)`, then calculates the
prediction and residual explicitly. It caches fits by sorted support tuple.
When solutions are nonunique, NumPy returns a minimum-norm coefficient vector;
numerically negligible singular directions are excluded according to its
relative cutoff. [NumPy 2.4 least-squares documentation](https://numpy.org/doc/2.4/reference/generated/numpy.linalg.lstsq.html).

The baseline is **orthogonal least squares selection**, abbreviated OLS here:
from the current support, try every remaining atom, jointly refit each trial
support, and retain the trial with the best residual loss. Repeat until the
budget is used or no trial is preferred. Already selected atoms are never
removed or exchanged.

It is useful to write the ideal marginal improvement explicitly. For an atom
outside the selected span, let

$$
v_j=(I-P_S)d_j.
$$

Then

$$
\Delta_j(S)=L(S)-L(S\cup\{j\})
=\frac{(v_j^Tr_S)^2}{v_j^Tv_j}. \tag{3}
$$

An atom already in the span contributes zero ideal gain. Equation (3) shows
that this baseline is already geometric: it recognizes the geometry of the
currently selected span. Its limitation is the sequence of **single-atom
choices**, not an absence of geometry in its mathematics.

OMP is a separate comparator. It chooses the largest absolute residual
correlation $|d_j^Tr_S|$, then jointly refits. Its ranking omits the denominator
in Equation (3), so OLS and OMP need not choose the same atom after the first
step. The benchmark reports both.

## 4 How Voracity discovers and decomposes groups

### 4.1 The graph is constructed from the dictionary

Construct the unsigned cosine matrix

$$
C_{ij}=|d_i^Td_j|.
$$

Include the edge $\{i,j\}$ when $C_{ij}\geq\gamma$. Find the connected
components of this graph. A connected component is not required to be a clique:
two atoms may be connected through intermediate atoms despite low direct
similarity.

The candidate group collection is exactly

$$
\mathcal G=\{\text{graph edges}\}
\cup\{\text{whole connected components of size }2\ldots k\}, \tag{4}
$$

with duplicate groups removed and groups larger than the budget skipped.
If a component has more than $k$ atoms, its edges remain eligible; its arbitrary
triples, quadruples or other connected subgroups are **not** enumerated.
Disjoint groups are not combined into larger proposals.

Group discovery uses $D$, not $y$ or the planted support. Task conditioning
enters in the next step, when the observation is projected into each span.

### 4.2 The local decomposition

For each eligible group,

$$
D_G=U\Sigma V^T.
$$

Retain singular vectors whose singular values satisfy

$$
\sigma_i>\max(10^{-12}\sigma_1,10^{-12}),\qquad Q_G=U_{\rm retained}. \tag{5}
$$

The native atom coordinates and observation coordinates are

$$
B_G=Q_G^TD_G,\qquad z_G=Q_G^Ty. \tag{6}
$$

The audit records $Q_G$, $B_G$, $z_G$, singular values, retained rank, and
$\|D_G-Q_GB_G\|_F$. Retaining the minor directions is essential: the discriminating
difference between two similar atoms may lie along a small singular value.

This is a representation of a **local span**, not a set of independent physical
causes. Overlapping candidate groups are alternatives. Their projected signals
must not be summed as though they partitioned $y$. The final selected atoms
are fitted jointly once to avoid that double counting.

## 5 The proposal gate and what it actually measures

Voracity calculates

$$
E_G=\|Q_G^Ty\|_2^2,\qquad
M_G=\|D_G^Ty\|_2^2=\sum_{j\in G}(d_j^Ty)^2. \tag{7}
$$

$E_G$ measures the observation energy explained by the group's retained span.
$M_G$ sums individual projection energies. For correlated atoms, $M_G$ can
double-count shared directions; it is not the energy of an orthogonal
decomposition.

A group is routed to joint-seed search only if

$$
E_G-M_G>\tau(y),\qquad
\tau(y)=10^{-12}\max(1,\|y\|_2^2). \tag{8}
$$

Otherwise the audit route is `ordinary_search`. That means the group is not
used as a joint seed; ordinary greedy completion may still select its atoms.

### 5.1 Spectral derivation

Write $z_i=u_i^Ty$. If all nonzero directions are retained,

$$
E_G-M_G=\sum_i(1-\sigma_i^2)z_i^2. \tag{9}
$$

With numerical truncation, the exact expression for the implemented basis is

$$
E_G-M_G=
\sum_i\left(\mathbf 1_{i\text{ retained}}-\sigma_i^2\right)z_i^2. \tag{10}
$$

**Interpretation:** shared directions with $\sigma_i^2>1$ contribute negatively;
difference directions with $\sigma_i^2<1$ contribute positively if retained.
The test favors observations aligned with differences that individual atoms
represent weakly. It is a contrast-sensitive proposal heuristic.

Equivalently, with $f(S)=\|P_Sy\|^2$ and unit columns, it is the local
gain interaction $\Delta_G(\varnothing)-\sum_{j\in G}\Delta_j(\varnothing)$.
Positive interaction means that joint gain exceeds summed singleton gains;
for a pair it violates submodularity at that comparison. This functional
interpretation and the spectral contrast identity describe the same statistic.
It does not by itself determine a global submodularity ratio.

This is not a general measure of usefulness, mutual information, causal
independence or nonlinear synergy. For an orthonormal group, every singular
value is one, so $E_G=M_G$ and the group is not proposed. A group may also contain
a useful difference but fail the gate because its shared component is larger.

The supplementary [equation checks](review_checks.py) verify Equation (10)
against the direct computation on 100 fixed random inputs. They also verify
the OLS gain identity, Equation (3), independently of this derivation.

## 6 Completion and final selection

For each admitted group $G$, start with all of its atoms selected and call the
same OLS completion used by the baseline:

$$
S_G=\operatorname{OLSComplete}(G;k).
$$

The group occupies its full atom cost, even if a fitted coefficient is zero.
There is no pruning of a seed, joint-group addition during completion, beam
search, replacement, posterior update or second decomposition of the residual.

Let $S_g=\operatorname{OLSComplete}(\varnothing;k)$. In ideal arithmetic the
final answer is

$$
S_V=\arg\min_{S\in\{S_g\}\cup\{S_G:G\text{ admitted}\}}L(S). \tag{11}
$$

**Narrow guarantee:** because the complete baseline remains a candidate,
$L(S_V)\leq L(S_g)$ under exact scoring. The implemented final comparator
ensures $L(S_V)\leq L(S_g)+\tau(y)$ for finite, well-behaved computations.

This is an observed-fit guarantee. It says nothing by itself about the true
support, clean-signal error, future predictions or correct scientific
interpretation. A more flexible search can also fit noise better.

The geometric test does not directly choose the final answer. It controls
which full candidates are available to the original reconstruction objective.

### 6.1 Faithful pseudocode

```text
FIT(S):
    sort S; reuse this invocation's cached fit if present
    coefficients = least_squares(D[:, S], y, rcond=1e-12)
    prediction = D[:, S] @ coefficients
    residual = y - prediction
    return support, coefficients, prediction, residual, residual @ residual

BETTER(A, B):
    if loss(A) < loss(B) - tau(y): return true
    if abs(loss(A) - loss(B)) <= tau(y):
        return (size(A), indices(A)) < (size(B), indices(B))
    return false

OLS_COMPLETE(seed):
    current = FIT(seed)
    while size(current) < k:
        best = current
        for j in ascending atom order, excluding current:
            trial = FIT(current union {j})
            if BETTER(trial, best): best = trial
        if support(best) == support(current): break
        current = best
    return current

VORACITY(D, y, k):
    validate input
    baseline = OLS_COMPLETE(empty)
    groups = cosine_graph_edges union feasible_whole_components
    best_structural = FIT(empty)
    for G in lexicographic order:
        if size(G) > k: continue
        Q = retained_left_singular_vectors(D[:, G])
        E = squared_norm(Q.T @ y)
        M = squared_norm(D[:, G].T @ y)
        record decomposition and route
        if E - M > tau(y):
            completed = OLS_COMPLETE(G)
            if BETTER(completed, best_structural):
                best_structural = completed
    chosen = best_structural if BETTER(best_structural, baseline) else baseline
    return chosen, residual route, component audits, trace, alias warnings
```

All completion paths share a fit cache **within one invocation**. The baseline
is computed first; structural paths can reuse its fits. Separate timed calls
do not reuse a dictionary decomposition or fit cache. Setting `structural=False`
takes the exact ordinary greedy code path.

## 7 Numerical and output contracts

| Item | Actual implementation |
|---|---|
| Dimensions | $1\leq n\leq4096$, $1\leq p\leq64$ |
| Budget | Python integer $0\leq k\leq\min(4,p)$ |
| Inputs | Finite values; matching observation length; copied into float arrays |
| Column norms | Must be approximately one, `rtol=1e-10`, `atol=1e-12` |
| Graph threshold | Default 0.90; checked in $(0,1]$ when discovery runs |
| Fit cutoff | `lstsq` relative `rcond=1e-12` |
| Basis cutoff | Equation (5), including its absolute floor |
| Loss and gate tolerance | $10^{-12}\max(1,\|y\|^2)$ |
| Ties | Fewer atoms, then lexicographically smaller index tuple |
| Residual route | `unresolved_residual` if $\|r\|>\eta+10^{-9}$; otherwise `within_declared_noise_bound` |
| Alias warning | Selected atom paired with any other atom having absolute cosine at least $1-10^{-12}$ |

The residual route does not identify whether the cause is noise, search failure,
an omitted pattern, an inaccurate dictionary or an incorrect scientific model.
It does not automatically launch additional analysis. The benchmark supplies
the exact planted noise norm; real applications must estimate or declare it.

Alias detection is a warning about essentially identical signed columns. It
does not test uniqueness among all sparse supports or quantify coefficient
uncertainty. Returning a support does not prove its identifiability.

Two numerical review points matter:

- Approximate ties are not a transitive equivalence relation. Search order can
  affect results near tolerance boundaries. The final baseline comparison still
  provides the stated one-comparison tolerance bound.
- Ideal rotation and atom-sign invariance apply to the projections and losses.
  Finite precision, threshold boundaries and index tie-breaking qualify exact
  implementation invariance. Scaling the observation is not exactly invariant
  because the gate has an absolute floor; the residual route has another floor.

No overflow-aware dynamic-range contract, peak-memory limit, timeout, or
condition-number refusal is implemented. Valid finite input values alone do
not guarantee that all intermediate arithmetic stays finite.

## 8 A worked example and two review counterexamples

### 8.1 Why the hidden-pair example works

Take orthonormal directions $e_0,e_1,e_2$, and define

$$
a=\frac{e_0+\varepsilon e_1}{\sqrt{1+\varepsilon^2}},\qquad
b=\frac{e_0-\varepsilon e_1}{\sqrt{1+\varepsilon^2}},\qquad
c=0.8e_1+0.6e_2,\qquad y=e_1.
$$

Here $c$ is a tempting partial match. With $k=2$, the first OLS choice is $c$:
it explains $0.64$ of the unit target energy, while either $a$ or $b$ explains
only $\varepsilon^2/(1+\varepsilon^2)$. Adding one of the true atoms after $c$
cannot complete the cancellation. Its final loss is

$$
L(S_g)=\frac{0.36}{1+0.36\varepsilon^2}. \tag{12}
$$

But

$$
y=\frac{\sqrt{1+\varepsilon^2}}{2\varepsilon}(a-b),
$$

so the joint pair reconstructs the target exactly. For $\varepsilon=0.12$:

| Quantity | Value |
|---|---:|
| Cosine similarity of $a,b$ | 0.9716088 |
| Shared singular value | 1.4041399 |
| Difference singular value | 0.1684968 |
| Joint energy $E$ | 1 |
| Marginal sum $M$ | 0.0283912 |
| Greedy loss | 0.3581434 |
| Voracity coefficients | $(4.1965594,-4.1965594)$ |
| Ideal joint-pair loss | 0 |

![Shared and differing directions](decomposition.svg)

The gain comes from searching a pair whose useful direction is revealed by
decomposition, not from supplying an answer label. Exhaustive search can also
find that pair. Decomposition is useful relative to the singleton heuristic;
it is not mathematically necessary for all possible solvers.

The graph requirement is also explicit:

$$
\frac{1-\varepsilon^2}{1+\varepsilon^2}\geq0.90
\quad\Longleftrightarrow\quad
\varepsilon\leq\sqrt{\frac{0.10}{1.90}}\approx0.229416
\quad(0\leq\varepsilon\leq1). \tag{13}
$$

At $\varepsilon=0.5$, the pair still solves the problem, but its cosine is 0.6.
V1 does not propose it. This is the frozen below-threshold failure family.

### 8.2 A useful difference can be suppressed by shared energy

For the same pair, let $y=t e_0+u e_1$. Then

$$
E-M=\frac{1-\varepsilon^2}{1+\varepsilon^2}(u^2-t^2). \tag{14}
$$

When $|t|\geq|u|$, the gate does not admit the pair, even though $u\neq0$ may
carry task-relevant information. At $t=2,u=1,\varepsilon=0.12$, its excess is
$-2.9148265$. In the two-atom diagnostic, ordinary greedy still recovers both
atoms, so this example demonstrates a **proposal-gate limitation**, not a final
search failure. It must not be reported as the latter.

### 8.3 Two correct groups are not automatically composed

Use two orthogonal copies of the hidden-pair construction:
$(a,b,c)$ on directions $e_0,e_1,e_2$ and $(a',b',c')$ on
$e_3,e_4,e_5$. Set $y=e_1+e_4$ and $k=4$.

Both true pairs are recognized by the graph and admitted individually. The
optimal support is $\{a,b,a',b'\}$, with zero residual. V1 seeds one pair at a
time, then completes with singleton OLS. It never proposes the union of the
two groups. Measured with the unchanged implementation:

| Method | Observed squared residual |
|---|---:|
| Ordinary OLS greedy | 0.3600000 |
| Voracity V1 | 0.3581434 |
| Exhaustive support search | 0 |

Voracity recovers three of the four true atoms and returns `unresolved_residual`.
This is a verified limitation at the API's supported budget four, outside the
original benchmark's budgets two and three. The full matrix, observation and
returned supports are in [the supplementary receipt](review/equation_checks.json).
It is a post-benchmark review diagnostic, not an addition to the headline cohort.

This case is a direct reason to investigate residual-conditioned group
composition rather than only lowering the correlation threshold.

## 9 What the benchmark measures

The cohort contains seven families, each with 20 seeds, 64 observation
coordinates, 18 normalized atoms and budget two or three. Seeds rotate and
permute the construction; half add noise of norm 2% of the clean signal norm.
Most families are variations of a fixed geometry. They are not 140 unrelated
scientific applications.

The scorer measures

$$
\mathrm{Error}=\frac{\|\widehat y-y_{clean}\|^2}{\|y_{clean}\|^2},\quad
\mathrm{Recall}=\frac{|\widehat S\cap S_*|}{|S_*|},\quad
\mathrm{Precision}=\frac{|\widehat S\cap S_*|}{|\widehat S|}. \tag{15}
$$

Exact recovery requires $\widehat S=S_*$. The implementation scores selected
indices, not coefficients thresholded after fitting. In this cohort each
method selects the planted number of atoms, so precision and recall coincide.
They are not independent dimensions of improvement here.

Accuracy is clean-mixture reconstruction on these observation coordinates, not
prediction on an independently measured future signal. Completeness is
dictionary-support recall, not a claim to have found every physical mechanism.
In the omitted-mechanism family, even the oracle cannot reconstruct the part
outside the supplied dictionary.

| Method | Mean clean relative squared error | Mean recall | Exact supports | Median call time in ms |
|---|---:|---:|---:|---:|
| OLS greedy | 0.162851 | 68.57% | 40/140 | 0.922 |
| OMP | 0.162851 | 68.57% | 40/140 | 0.172 |
| Density-based block pursuit | 0.162851 | 68.57% | 40/140 | 1.649 |
| Voracity V1 | 0.048605 | 92.86% | 120/140 | 1.148 |
| Pair-seeded OLS | 0.001423 | 100% | 140/140 | 5.488 |
| Exhaustive support oracle | 0.001423 | 100% | 140/140 | 4.873 |

Voracity improves accuracy and recall in 80 cases, ties in 60, and loses in none
against OLS greedy. Against the stronger search it ties in 120 and loses in the
20 below-threshold cases. Those comparisons use a $10^{-10}$ score tolerance,
distinct from the algorithm's $10^{-12}$ selection tolerance.

Pair-seeded OLS completes every empty, singleton and pair seed. For budgets at
most three, every three-atom support has a two-atom subset from which its last
atom is considered. Consequently this baseline can attain the exhaustive
objective optimum in exact arithmetic. It is deliberately a strong comparison;
its support identity is not universally unique when multiple optima tie.

## 10 Speed and memory

Let $q$ be the number of feasible distinct graph groups, $m\leq q$ the number
admitted by the gate, and $U$ the number of unique supports actually fitted.
For $n\geq k$, useful coarse costs are:

| Operation | Approximate dense cost |
|---|---|
| Build cosine matrix | $O(np^2)$ time, $O(p^2)$ storage |
| Decompose candidate groups | $O(\sum_G n|G|^2)$ time |
| One support fit of size $s$ | $O(ns^2)$ time, plus residual/prediction storage |
| One uncached OLS completion | At most $O(pnk^3)$ time |
| All completion paths | At most $O((m+1)pnk^3)$ before cache savings |
| Stored fits | $O(nU)$ memory, because each caches prediction and residual |
| Detailed group audits | $O(\sum_G n|G|)$ numeric entries, plus Python/list overhead |

These are bounds and implementation observations, not measured scaling laws.
No cross-call decomposition reuse is implemented. A second full Gram matrix
is computed for alias warnings. Every trial fit is cached, including supports
not selected. Bounds of 64 atoms and budget four do not guarantee small memory:
there are up to $\sum_{j=0}^4\binom{64}{j}=679121$ possible supports, although
not all are visited by this policy.

The benchmark measures five shuffled full calls per method and problem after
warm-up. Decomposition, baseline completion, search and audit construction are
inside the timing. Problem construction and score calculation are outside.
BLAS is configured for one thread. Caches do not survive between calls.

The median of paired Voracity/greedy time ratios is **1.31**. The ratio of the
two reported marginal medians, $1.148/0.922$, is a different statistic. Voracity's
median paired time ratio to pair-seeded search is **0.189**, with the reported
quality loss on 20 cases. Speed should be reviewed on a Pareto frontier, not
reported as an unconditional win.

The oracle uses SciPy's `gelsy` driver while the prototype uses NumPy's solver;
that provides a useful independent numerical check, but its timing is not a
pure comparison of support-enumeration strategies. Operation counts count
explicit calls, not all internal LAPACK work or floating-point operations.
Peak memory has not been measured.

## 11 Tests and what their evidence supports

The original suite contains 12 tests, including positive fixtures, source
independence checks and known failure cases. The archived mutation runner
changes real source in a temporary copy and requires **one assertion failure,
zero exceptions** for each removal. The unchanged and restored suites pass.

| Removed mechanism | Gate that must fail | Scope of evidence |
|---|---|---|
| Dependency graph | Hidden-pair recovery | Integrated search loses the useful pair |
| Minor SVD directions | Weak-difference recovery | Rank-one truncation loses the useful contrast |
| Joint coefficient refit | Shared-component fit | Direct fit test detects treating overlapping atoms independently |
| Completed baseline safeguard | Better completed answer retained | Direct comparator test; not a broad adversarial search evaluation |
| Unresolved-residual route | Omitted-component routing | Correct residual is no longer exposed with the required status |

The suite also checks exact structural-off compatibility, one rotation/sign
fixture, OMP memory-layout tie handling, triple recovery, independent OLS/OMP
references, the below-threshold loss, duplicate-atom warnings, zero signal and
input bounds. The five removals do not exhaust the failure space. In
particular, there is no original control showing that group unions are searched,
because V1 does not implement them.

Portable replay checks 140 archived problems and 840 method outcomes, with
independent SciPy refits and unchanged source/data fingerprints. Agreement
establishes numerical consistency for these inputs; it does not prove the
dictionary or scientific model is correct.

The original source freeze preceded cohort scoring but followed analytic
development tests. An explicit later amendment fixes OMP tie handling after
memory layout exposed an ambiguous argmax. The first run remains archived.
The amendment changes neither Voracity's search policy nor the cohort.

Per-family intervals bootstrap whole seed cases, not individual vector
coordinates. Pooled intervals resample the 140 cases and do not preserve a
seven-family hierarchy or cross-family seed blocks. They should not support
claims about performance across unseen mechanism families.

## 12 Main review risks

**A fixed coherence graph can omit the answer before search begins.** This is
demonstrated by Equation (13), not just a hypothetical concern. Threshold
sweeps on held-out families and residual-driven expansion would measure the
cost of relaxing this restriction.

**The admission test is a contrast detector, not a general task-utility bound.**
Equation (14) gives an explicit shared-energy suppression case. The gate is
computed on the original $y$, not updated on each completion's residual.

**The method does not compose several discovered groups.** The budget-four
counterexample shows that detecting both relationships is insufficient. The
completion policy can still consume the remaining budget on singleton traps.

**Small directions may be useful and unstable at the same time.** In the pair
example the singular-value ratio is $1/\varepsilon$. As $\varepsilon\to0$,
the coefficients needed for cancellation grow. For homoscedastic noise and a
fixed full-rank support, coefficient covariance is proportional to
$(D_S^TD_S)^{-1}$. Preserving the direction does not remove noise amplification.

**The evidence favors the mechanism it was designed to test.** These planted
examples establish that the implementation can exploit this structure. They
do not establish the prevalence of that structure, performance on naturally
occurring mixtures, or whether another standard sparse solver is preferable.

**The scientific meaning is supplied externally.** A selected atom could mean
a spectral pattern, response basis or abstract signal. It is not automatically
a chemical species or phosphorus pool. Native GIGI integration, persistence,
streaming revision, physical constraints and dictionary learning remain separate
work. A Rust port alone would not resolve the mathematical limitations above.

## 13 Improvement options for review

These are candidate changes, not implemented promises. Accuracy and completeness
take priority over speed, as specified by Bee.

| Candidate | Intended benefit | Tradeoff or risk | Required evaluation |
|---|---|---|---|
| Recompute group gains on the current residual and allow group unions | Recover multiple complementary structures | More branches; stopping/pruning can introduce new misses | Budget-four disjoint-pair case, mixed triple/pair cases, planted negatives |
| Relax or expand graph neighborhoods when residual remains unexplained | Recover below-threshold dependencies | Dense graphs can approach exhaustive search | Freeze threshold/noise sweeps; report quality and compute together |
| Rank proposals by conditional gain or achievable completed loss | Better alignment with the actual task | Ranking can itself cost as much as fitting; a bound must be proved | Shared-mode suppression examples and cases where the original gate helps |
| Carry several competing partial supports | Avoid premature commitments | Beam width trades compute for incomplete exploration | Compare fixed budgets with pair-seeded search, subspace pursuit and small exact oracles |
| Use noise-aware fit penalties or validation-based stopping | Reduce overfitting and false components | Can suppress real weak components; needs a credible noise model | Unknown support sizes, out-of-dictionary noise, correlated/heteroscedastic noise |
| Cache the calibrated geometry across observations | Lower repeated-call cost | Dictionary/metric changes require explicit invalidation | Separate cold-build cost, warm-query cost and invalidation controls |
| Incremental QR/SVD for trial supports | Reduce repeated least-squares work | Numerical drift and near-collinearity | Same answers within declared tolerances; conditioning and coordinate tests |
| Store compact fit summaries; materialize full audits only when requested | Reduce memory and serialization cost | Less immediate detail unless reconstruction is available | Peak-memory measurements and complete audit reconstruction |
| Constrained coefficients or physical response models | Match an actual chemistry task | Changes the mathematical problem and invalidates the signed-cancellation example | New frozen scientifically appropriate fixtures and independent solver |

Computing with $D^TD$ can accelerate some operations, but forming normal
equations can square the condition number. Any such optimization deserves
particular scrutiny here because useful information is deliberately carried
by nearly collinear patterns. Faster arithmetic must not erase that information.

## 14 Questions for the reviewer

1. Does Equation (9) capture the structure we actually want to prioritize, or
   should the proposal test be conditioned on an evolving residual or a
   scientifically defined target?
2. What minimum extension lets discovered groups compose without reverting
   to exhaustive subset enumeration? What guarantee, if any, is defensible?
3. Which proposal-pruning rules can preserve useful weak directions without
   granting every low singular value scientific importance?
4. What assumptions make the supplied dictionary trustworthy, and how should
   dictionary uncertainty affect support confidence?
5. How should completeness be defined when the support is not unique, the
   number of components is unknown, or the true pattern is absent?
6. Which strong standard solvers should be included before claiming practical
   advantage: block OMP, subspace pursuit, CoSaMP, regularized sparse recovery,
   mixed-integer selection, or another method suited to the actual data?
7. Which optimizations preserve the numerical behavior of the small singular
   directions, and which require new conditioning/refusal rules?
8. What external dataset and holdout design would distinguish general utility
   from success on deliberate cancellation fixtures?

For each proposed improvement, a useful review outcome is: the mathematical
claim, its assumptions, an explicit counterexample it fixes, a case it could
break, the compute tradeoff, and the test that must fail when the added
mechanism is removed. No approval or redesign is assumed by this document.

## 15 Source map and reproduction

All implementation links below are pinned to the reviewed commit so the review
does not silently change if the feature branch moves.

| Mathematical step | Source |
|---|---|
| Input contract | [Problem, line 15](https://github.com/nurdymuny/gigi-biochar/blob/ca8e18a8fa7ceafdffee1b8e7e65a7349c67aa0c/experiments/voracity_search/algorithm.py#L15) |
| SVD basis | [basis, line 60](https://github.com/nurdymuny/gigi-biochar/blob/ca8e18a8fa7ceafdffee1b8e7e65a7349c67aa0c/experiments/voracity_search/algorithm.py#L60) |
| Fitting and ties | [Solver.fit, line 74](https://github.com/nurdymuny/gigi-biochar/blob/ca8e18a8fa7ceafdffee1b8e7e65a7349c67aa0c/experiments/voracity_search/algorithm.py#L74) |
| OLS completion | [Solver.greedy, line 93](https://github.com/nurdymuny/gigi-biochar/blob/ca8e18a8fa7ceafdffee1b8e7e65a7349c67aa0c/experiments/voracity_search/algorithm.py#L93) |
| Residual and aliases | [Solver.result, line 107](https://github.com/nurdymuny/gigi-biochar/blob/ca8e18a8fa7ceafdffee1b8e7e65a7349c67aa0c/experiments/voracity_search/algorithm.py#L107) |
| Graph | [discover, line 117](https://github.com/nurdymuny/gigi-biochar/blob/ca8e18a8fa7ceafdffee1b8e7e65a7349c67aa0c/experiments/voracity_search/algorithm.py#L117) |
| Baseline safeguard | [choose_completed, line 143](https://github.com/nurdymuny/gigi-biochar/blob/ca8e18a8fa7ceafdffee1b8e7e65a7349c67aa0c/experiments/voracity_search/algorithm.py#L143) |
| Group gate and completion | [structural_completions, line 197](https://github.com/nurdymuny/gigi-biochar/blob/ca8e18a8fa7ceafdffee1b8e7e65a7349c67aa0c/experiments/voracity_search/algorithm.py#L197) |
| Method dispatch | [solve, line 233](https://github.com/nurdymuny/gigi-biochar/blob/ca8e18a8fa7ceafdffee1b8e7e65a7349c67aa0c/experiments/voracity_search/algorithm.py#L233) |

Install the pinned dependencies and follow the complete
[reproduction guide](README.md). The shortest review sequence from the repository
root, with the environment active, is:

```bash
python -m unittest experiments.voracity_search.test_search -v
python -m experiments.voracity_search.verify
python -m experiments.voracity_search.mutations --output build/reviewer-mutations
python -m experiments.voracity_search.review_checks --output build/reviewer-equations.json
```

Use a new output directory for each mutation run. The supplementary equation
checks use the unchanged V1 algorithm and verify its source hash. They do not
alter the original cohort, protocol, tests, thresholds or recorded results.

## 16 Relevant mathematical precedents

Sparse recovery already contains geometric greedy algorithms and structured
search. Block-sparse recovery exploits groups of coefficients under stated
coherence assumptions; that is a close precedent for the motivation, although
V1 discovers groups differently and does not inherit those guarantees.
[Eldar, Kuppinger and Bolcskei, Compressed Sensing of Block-Sparse Signals](https://arxiv.org/abs/0906.3173).

Subspace pursuit combines support exploration and refinement and provides a
stronger reference point than singleton selection alone. Its guarantees depend
on conditions not established for the present coherent fixtures.
[Dai and Milenkovic, Subspace Pursuit for Compressive Sensing Signal Reconstruction](https://arxiv.org/abs/0803.0811).

The novelty question is therefore about a specific useful composition,
validated behavior or application—not the invention of SVD, joint fitting or
geometry-aware greedy search. A targeted reference check is not a systematic
priority search. The present review should first determine whether the method
is the right foundation for the user's intended capability.

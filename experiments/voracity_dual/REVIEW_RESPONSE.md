# Voracity V2 response to the mathematical review

V2 implements the reviewer's **later dual-frame proposal**: forward OLS,
eligible full-set backward elimination, selection by the same loss, then
strictly improving single swaps. It does not combine that proposal with the
earlier recursive pair-search variant. V1 remains unchanged.

## The interaction interpretation is a useful correction

Let $f(S)=\|P_Sy\|^2$ and
$\Delta_G(S)=f(S\cup G)-f(S)$. With unit-norm columns,

$$
E_G-M_G=\Delta_G(\varnothing)-\sum_{j\in G}\Delta_j(\varnothing).
$$

This is a local gain-interaction or complementarity statistic. For two atoms,
a positive value violates the submodularity inequality at that particular
comparison. It does not determine the global submodularity ratio. The spectral
description in the V1 review is equivalent, not a competing definition.

For a full-rank normalized pair with signed cosine $c$, align its signs and
form normalized sum and difference directions $u_+,u_-$. Then

$$
E-M=|c|\left[(u_-^Ty)^2-(u_+^Ty)^2\right].
$$

The sign criterion holds for $0<|c|<1$ in exact arithmetic; the implementation's
positive tolerance also makes admission depend on magnitude. At $c=0$ the
interaction is zero; at $|c|=1$ the two-dimensional full-rank derivation no
longer applies. The earlier 0.90 graph threshold can exclude substantial
interaction. V2's full-rank backward branch does not use this threshold.

Conditioning on an existing support requires residualizing the remaining atoms
and normalizing their nonzero residuals before summing singleton gains. Reusing
the original normalization would not be the same marginal-gain identity.

## Zero noise mean is not a zero noise threshold

Write $A=Q_GQ_G^T-D_GD_G^T$, $y=\mu+\epsilon$, and assume
$\epsilon\sim N(0,\sigma^2 I)$ for these formulas. Then

$$
\mathbb E[y^TAy]=\mu^TA\mu+\sigma^2\operatorname{tr}(A),
$$

$$
\operatorname{Var}(y^TAy)=
2\sigma^4\operatorname{tr}(A^2)+4\sigma^2\mu^TA^2\mu.
$$

For normalized columns, $\operatorname{tr}(A)=r-|G|$, zero when the group has
full column rank. For a full-rank pair, $\operatorname{tr}(A^2)=2c^2$, so pure
Gaussian-noise variance is $4\sigma^4c^2$. The statistic can fluctuate above
zero even when its mean is zero.

A norm bound $\eta$ alone does not establish Gaussian noise, its variance or a
multiple-testing threshold over many groups. We therefore do not silently
replace V1's numerical tolerance with $\eta^2/n$. A future noise-calibrated
interaction policy needs its own protocol. The new V2 selector uses deletion
costs instead of an interaction gate.

## Backward deletion in the dual geometry

For full-column-rank $D_T$, define

$$
\widetilde D_T=D_T(D_T^TD_T)^{-1},\quad
\widehat a=\widetilde D_T^Ty.
$$

Let $v_j=(I-P_{T\setminus\{j\}})d_j$. The dual column equals
$v_j/\|v_j\|^2$. Removing $j$ loses the fitted component along that residualized
direction, giving

$$
L(T\setminus\{j\})-L(T)
=\widehat a_j^2\|v_j\|^2
=\frac{\widehat a_j^2}{\|\widetilde d_j\|^2}.
$$

This is not coefficient-magnitude pruning. The denominator is essential and
has a dedicated source-removal test. With a fixed support and homoscedastic
noise, the deletion cost equals $\sigma^2$ times a squared standardized
coefficient. It is not by itself a calibrated significance test after adaptive
selection, and normalization does not remove all consequences of ill-conditioning.

With $D_T=Q_TR_T$, the implementation obtains coefficients by a triangular
solve and obtains dual squared norms from the row norms of $R_T^{-1}$. It
recomputes a QR factorization for each working set and validates each selected
deletion against the independently evaluated loss increase. It does not form
or recursively update the inverse normal matrix.

Ament and Gomes give this deletion criterion, discuss full-rank restrictions
and recovery conditions, and warn that inverse-normal-equation updates can
propagate numerical errors. Their paper also presents forward/backward
combinations. This is established prior art, not a new recovery theorem for
Voracity. [Primary paper, Sections 2–3](https://www.cs.cornell.edu/gomes/pdf/2021_ament_arxiv_srr.pdf).

## What is and is not inherited from the guarantees

Retaining forward OLS ensures the final observed residual is no worse than its
forward candidate, up to the declared numerical tolerance. A forward explained-
energy approximation bound therefore transfers when its assumptions and exact
selection conditions apply; a finite-tolerance implementation does not get an
unqualified exact-arithmetic theorem.
[Das and Kempe, Theorem 3.2](https://icml.cc/2011/papers/542_icmlpaper.pdf).

Backward support-recovery guarantees require rank, signal/noise and separation
conditions. We have not certified those conditions on every input. Nor does
simply retaining a backward candidate prove that a hybrid chosen by observed
loss preserves a true-support recovery claim under arbitrary noise. If the
desired support is also the unique objective optimum and an eligible candidate
attains it, selecting a no-worse candidate preserves that optimum. Those
qualifications matter.

The implementation is also not an implementation of FoBa. Zhang's adaptive
forward/backward procedure is related prior art with its own algorithm and
assumptions. [Primary paper](https://www.tongzhang-ml.org/papers/it11-foba.pdf).

## Prepared QR state and the speed claim

Factor $D=QR$, store $w=Q^Ty$ and explicitly compute
$c_\perp=\|y-Qw\|^2$. Then every support satisfies

$$
L(S)=\min_a\|w-R_Sa\|^2+c_\perp.
$$

This identity supports compact queries without reading the original
$n$-coordinate observation. Preparation costs about $O(np^2)$ for $n\geq p$;
projection costs $O(np)$ per observation. Materializing a selected full signal
still costs $O(nk)$, and a database-wide scan still depends on the number of
records. No database persistence or indexing claim is made here.

The prepared-state fingerprint binds the dictionary **and the exact QR frame**.
QR sign changes can otherwise make a cached $w$ incompatible with a rebuilt
$R$ even though both represent the same dictionary. The original scored run
was preserved; [an explicit amendment](frame_binding_amendment.json) added this
binding and a rejection test, followed by an unchanged-cohort rerun.

This implementation refactors working subsets and solves for $R_T^{-1}$ at
each deletion. Its coarse backward-query bound is $O(p^4)$, not the proposed
$O(p^3)$ downdate bound. Query dimension is at most $p\leq64$, independent of
the original vector length after projection. That is a conditional bounded-
dimension query claim, not constant total work or evidence of a speed win.

## What the comparison actually establishes

The new run adds the missing OLS-plus-swap comparator and scores the same 140
archived problems on observed optimum, clean error and component recovery.
Its [results](RESULTS.md) are the reproducible comparison; the reviewer's
separate 150/160-case tables use generators not supplied here and have not
been represented as reproduced evidence.

The separate double-distractor control demonstrates a true single-swap local
minimum: OLS-plus-swap stays at residual $9/41$, while backward and V2 recover
the two complementary atoms. A noisy coherent development case makes backward
worse than forward, and another requires a strict swap after selecting the
better forward/backward candidate. These controls show why the mechanisms
exist; they are not additional successes in the frozen 140-case denominator.

The full-dual branch refuses wide, rank-deficient and poorly conditioned
dictionaries. The hybrid then reports that refusal and returns forward-plus-
swap. The proposed forward-expansion/group-search route for $p>n$ is not built
or covered by a recovery claim. Pair recursion, calibrated interaction
thresholds and fast QR downdates remain separate proposals.

# Voracity V1 results

This is a synthetic sparse-recovery prototype, not a biochar result or a native GIGI endpoint.

## Main result

| Method | Clean relative squared error ↓ | Component recall ↑ | Exact support | Median time (ms) |
|---|---:|---:|---:|---:|
| greedy | 0.162851 | 68.57% | 40/140 | 0.922 |
| omp | 0.162851 | 68.57% | 40/140 | 0.172 |
| block_pursuit | 0.162851 | 68.57% | 40/140 | 1.649 |
| pair_seeded | 0.001423 | 100.00% | 140/140 | 5.488 |
| voracity | 0.048605 | 92.86% | 120/140 | 1.148 |
| oracle | 0.001423 | 100.00% | 140/140 | 4.873 |

Voracity vs OLS greedy: **80 wins, 60 ties, 0 losses** in both accuracy and completeness on this cohort.
Median paired time ratio is **1.31x** greedy; the ratio of table medians is a different statistic.
Precision equals recall here because every returned support uses the planted atom count. They are not independent successes.

The strong pair-seeded baseline and exhaustive oracle recover all 140 supports. Voracity ties their quality in 120 cases and loses in 20 below-threshold cases.
Its median paired runtime is 0.189x the strong baseline; that speed benefit comes with the reported misses.

![Completeness, accuracy and full-call timing](benchmark.svg)

## Per-family results

| Family (20 seeds each) | Greedy recall | Voracity recall | Greedy error | Voracity error |
|---|---:|---:|---:|---:|
| Hidden pair | 0.500 | 1.000 | 0.358152 | 8.40064e-06 |
| Weak difference | 0.633 | 1.000 | 0.00229203 | 9.35677e-06 |
| Three-part difference | 0.667 | 1.000 | 0.0847077 | 1.05133e-05 |
| Orthogonal | 1.000 | 1.000 | 8.62041e-06 | 8.62041e-06 |
| Random | 1.000 | 1.000 | 4.1587e-06 | 4.1587e-06 |
| Below threshold | 0.500 | 0.500 | 0.330284 | 0.330284 |
| Missing mechanism | 0.500 | 1.000 | 0.364507 | 0.00990939 |

![Shared and difference directions](decomposition.svg)

## What the result establishes

The new behavior is structural proposals followed by ordinary greedy completion, evaluated on the same reconstruction objective as the baseline. The decomposition retains a low-energy direction that a singleton search misses. The original density-based block-pursuit prototype failed; its numbers remain in the table.

Twelve tests pass. Five actual source removals each produce one assertion failure and zero errors: dependency graph, minor SVD directions, joint refitting, baseline safeguard, residual routing. The full original source passes again. Portable replay also checks all 840 method outcomes against independent SciPy refits.

## Limits and audit

- These are seven planted geometries, not 140 unrelated applications. Most seed variation rotates/permutates a fixed geometry and adds bounded noise. Half the cases are noiseless. No claim about empirical success rates outside this generator follows.
- Accuracy measures reconstruction of the known clean mixture, not future-data prediction. Completeness means dictionary-atom recall, not identifying all chemical mechanisms.
- The calibrated dictionary is supplied equally to every method. Groups are discovered, but dictionary learning and nonlinear/hierarchical structure are not implemented.
- The 0.90 coherence threshold misses the below-threshold dependency. The residual is retained and routed, but V1 does not automatically expand its search. The missing-mechanism family deliberately leaves a 0.1-amplitude component unreconstructed.
- Strong pair-seeded completion is exact for the budgets 2 and 3 used here: every feasible support is reachable. It is not an artificial weak comparator.
- The baseline safeguard guarantees only observed objective loss, up to the declared tolerance. It does not guarantee cleaner predictions or correct components on arbitrary noisy inputs.
- Speed is single-machine, warmed-process and uncached-problem timing. All per-call samples, operation counts, and per-family paired seed-bootstrap intervals are in the JSON. Pooled intervals are descriptive; they do not treat seven mechanisms as 140 independently discovered mechanisms.
- The original first run is preserved. A disclosed portability amendment changes only OMP tie handling, its reference/regression test and freeze validation. It does not tune Voracity or the data after scoring.

See [protocol](PROTOCOL.md), [reproduction instructions](README.md), [frozen inputs and raw runs](evidence/), and [source amendment](portability_amendment.json).

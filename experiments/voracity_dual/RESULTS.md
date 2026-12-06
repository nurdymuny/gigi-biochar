# Voracity V2 results on the unchanged 140 problems

V2 recovers all 140 planted supports and reaches the exhaustive observed-loss optimum on every case. The newly added OLS-plus-swap comparator recovers 138; it explains most of the gain over plain greedy. V2 is slower than OLS-plus-swap. These are synthetic, previously examined problems, not an external validation set.

| Method | Exact support | Observed optimum | Mean clean error | Recall | Cold ms | Compact-query ms | Median fits |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original OLS | 40/140 | 40/140 | 0.16285082 | 68.57% | 0.527 | — | 36 |
| Voracity V1 | 120/140 | 120/140 | 0.04860492 | 92.86% | 0.648 | — | 37 |
| QR forward OLS | 40/140 | 40/140 | 0.16285082 | 68.57% | 0.733 | 0.529 | 36 |
| OLS + swap | 138/140 | 138/140 | 0.00145591 | 99.05% | 1.196 | 0.994 | 67 |
| Backward alone | 140/140 | 140/140 | 0.00142269 | 100.00% | 1.817 | 1.601 | 17 |
| Forward/backward | 140/140 | 140/140 | 0.00142269 | 100.00% | 2.390 | 2.216 | 53 |
| Voracity V2 | 140/140 | 140/140 | 0.00142269 | 100.00% | 2.846 | 2.576 | 83 |
| Exhaustive oracle | 140/140 | 140/140 | 0.00142269 | 100.00% | 2.664 | — | 172 |

V2 vs OLS-plus-swap: **2 wins, 138 ties, 0 losses** in both clean error and recall. Median paired cold runtime ratio: **2.34x**; compact-query ratio: **2.54x**.
Precision equals recall on this cohort; it is not independent corroboration. Per-family bootstrap intervals and every timing sample are in the result JSON. The pooled improvement interval reaches zero and does not establish a broad population advantage.

![Recovery and timing comparison](comparison.svg)

## The two cases beyond swap refinement

| Case | True atoms | OLS + swap | V2 | Swap clean error | V2 clean error |
|---|---|---|---|---:|---:|
| weak_difference_1009 | [3, 13, 16] | [0, 3, 7] | [3, 13, 16] | 0.00231811 | 0.00000410 |
| weak_difference_1019 | [0, 6, 17] | [6, 8, 11] | [0, 6, 17] | 0.00235043 | 0.00001377 |

All 140 dictionaries pass the backward eligibility checks. V2 selects the forward candidate on 40 cases and the backward candidate on 100. Its final swap pass changes 0 answers on this cohort. Backward alone already attains the same quality here; the hybrid's forward safeguard and swap machinery earn their place in separate noisy development controls, not an additional headline improvement.

## What was tested separately

- Double distractor with 15 orthogonal filler atoms: OLS-plus-swap remains at loss 9/41; backward and V2 recover the true pair. This is a separate control, not part of the 140 denominator.
- A noisy coherent fixture makes backward worse than forward, so the retained forward answer matters. Another needs a swap after selecting the better forward/backward answer.
- Wide, rank-deficient and excessively ill-conditioned dictionaries produce named backward refusals. V2 still returns forward-plus-swap. A forward-expanded superset policy for wide dictionaries is not implemented.
- Prepared-state tests retain perpendicular energy and reject a projection from a different dictionary or QR frame, including a sign-flipped representation of the same dictionary.

Fourteen tests pass. Nine actual source removals each cause one assertion failure and zero errors. The rank-removal test verifies the required named refusal; the independent condition guard still blocks that mutant's input. The original and restored suites pass. Independent direct-refit backward and swap implementations reproduce the decisions on all 140 problems.

## Timing interpretation

Cold measurements include geometry preparation and projection for compressed policies. Compact timings exclude both for every compact policy. Original V1/OLS return full-coordinate fit objects; compact policies return coefficients and loss. Full-coordinate reconstruction for quality scoring is outside the timer. These are implementation timings, not proof of asymptotic dominance.
Each method is run five times in shuffled order with one-thread BLAS. All within-invocation caches are rebuilt for each query. Run-to-run absolute timings vary; the first run is retained and is not treated as a separate quality sample. The explicit frame-binding correction changes provenance, not search or inputs.
The implementation refactors QR at each deletion and therefore does not claim an O(p^3) downdate implementation. At this problem size even the exhaustive oracle is competitive with the full hybrid. No speed win over OLS-plus-swap is claimed.

See [reproduction instructions](README.md), [response to the review and mathematics](REVIEW_RESPONSE.md), [frozen protocol](PROTOCOL.md), and [raw results](evidence/frame-bound-140/results.json).

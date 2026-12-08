# D0 geometry extension — protocol amendment, 2026-12-06

The original 14-case D0 run completed before this amendment. Its protocol,
inputs and receipts are retained unchanged. The user then asked for a
geometrically aware greedy method that updates as measurements arrive.
This extension is prospectively declared before scoring that new method.
It is not a retroactive claim that geometry was in the original design.

## Mathematical object
For a batch S, integrate the joint likelihood over the SAME latent particle
within each model to obtain p(y_S | m, data). Map each model's predictive
distribution to its square-root coordinates on the positive unit sphere.
Use posterior-weighted Hellinger spread:
G(S) = 1 - ||sum_m p(m | data) sqrt(p(y_S | m, data))||^2
     = 2 sum_{m<n} p_m p_n H^2(p_m(y_S), p_n(y_S)),
where H^2(p,q)=1-sum_y sqrt(p(y)q(y)).
This measures separation of MODEL predictive distributions after nuisance
integration. It is not curvature of a physical sorbent or a fitted manifold.

## Policy
An optional native geometry_greedy strategy adds the affordable singleton OR
pair with greatest marginal G per added cost, re-evaluated at the current
selected batch. Stop at marginal rate <=1e-12 or the batch/budget cap.
Break rate ties by lower added cost, then sorted IDs. Return the full batch;
a complementary pair is not represented as two independently useful actions.
The original exhaustive mutual-information strategy remains the default.
Both apply the same information floor and conditional resolution guard.
No optimality guarantee is claimed for the geometry heuristic.
Pair lookahead is ordinary combinatorial search, not a uniquely geometric gain.

## Paired comparison
Run the unchanged 14 cases through native geometry_greedy and an independent
NumPy square-root implementation. Score it on the SAME entropy/Brier/cost and
held-out-target metrics as all original arms. The strong pair-seeded EIG
baseline and exhaustive EIG oracle stay in the table. Report every loss/tie.
This tests Hellinger geometry as a different objective, not a rename of EIG.
The original EIG objective itself equals weighted Jensen-Shannon divergence;
standard optimal design already has a distribution-geometric interpretation.

## Online controls and ablations
After either outcome of a nuisance calibration, recalculate the posterior
predictive geometry. A planted branching case must recommend the left assay
after one result and the right assay after the other. Replanning is an HTTP
request with the full observation ledger; there is no autonomous lab controller,
hard real-time latency guarantee or continuously fitted chemistry model.

Native source mutations must separately expose:
- removing pair lookahead;
- replacing square-root coordinates by raw probabilities;
- averaging nuisance states before forming the joint likelihood;
- freezing the posterior at its prior.
Each selected live gate must run, compile and fail an assertion, not crash.
The original seven mechanism removals remain in the audit.
Planted controls establish implementation behavior, not a measured advantage
on real biochar. No new calibration data or unique-design-theory claim.

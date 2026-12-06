# C0 protocol and limits

Protocol date: 6 December 2026. This is an engineering validation protocol,
fixed in source for reproducibility, **not an externally preregistered study**.
The initial gates were run while implementing them; no claim of blind validation
is made. Gate definitions, seeds and tolerances must be versioned together.

The toy generators and rates are those in docs/check_cycle_screening.py.
Amounts are mg elemental P; time is hours. The archived v0.2 draft used a 0.05 h
breakthrough grid. C0 solves the first crossing continuously, so its numbers
differ slightly and are the authoritative results for v0.3.

- Models: one bound pool versus fast/slow bound pools, each plus one mobile cell.
  Load partition 2; recovery partition 0.05; feed 1 mg/h; 3 h per phase unless
  the dwell sweep specifies 1, 3, 10, 30 or 100 h.
- Ledger tolerance: 1e-9 mg for these toy trajectories. Generator conservation:
  absolute 1e-12. Independent NumPy scaling/Taylor exponential versus SciPy expm:
  1e-9 relative and 1e-10 absolute for transition blocks.
- Shared-state links: physical compartment **permutations only** in C0.
  Known synthetic full-state calibration anchors must span the state space,
  condition number at most 1e6, residual at most 1e-9 mg. No anchors or rank
  deficiency means unresolved. These exact anchors are not outlet-only fits,
  are not available in public biochar data, and do not validate noisy link fitting.
- Noise: independent Gaussian observation noise with known sigma=0.01 mg,
  48 recovery yields; 128 seeds, integers 20261206 through 20261333, separately
  for each planted truth. Precision is illustrative, not measured lab precision.
- Model gate: candidates have fixed predictions and no parameters are fitted
  to the scored observations. Absolute lack-of-fit statistic RSS/sigma^2,
  chi-square with 48 degrees of freedom. Per-candidate cutoff is
  chi2.ppf(1 - 0.01/K, 48), Bonferroni over K declared candidates.
  Keep every compatible candidate. Distinct compatible pool counts → unresolved;
  none compatible → unresolved. This is not profile likelihood or a general
  pool-count estimator. A family with only the wrong models can still mislead.
- Noise gate: zero wrong pool-count classifications and at least 120/128 correct
  for each planted truth; all other cases must remain unresolved.
  Publish counts, not just pass/fail. These finite fixtures do not estimate a
  universal false-positive rate.
- Near alias: signals 1-exp(-0.07 n) and 1-exp(-0.07001 n), n=0..47,
  different candidate pool labels, same sigma/seed. Both must remain compatible.
  These are phenomenological decay traces, not identified chemical mechanisms.
- Tracer gate: observable two-cell transport-only bed with zero bound pools,
  A=[[-1,0],[1,-2]]. An output-aliased candidate claiming two binding pools
  uses the wrong tracer cell count. Conditioning on independently supplied
  tracer cells must retain the transport-only candidate; absent tracer → unresolved.
  This is a deliberately exact tracer fixture, not a bromide inverse problem.
- Additional identities: periodic AB/BA phase shift; finite clean-bed breakthrough;
  affine forcing commutator; routed feed plus inventory boundary identity;
  Jordan-block spectral-proxy counterexample; homogeneous nonlinear/additivity
  counterexample. A measured linearity control must include additivity, not only
  feed doubling.
- Mutation gates: nine independent, actual source edits in temporary copies.
  A mutant counts as caught only if the named test executes and raises an
  assertion failure. Syntax/import/runtime errors do not count. Originals are
  untouched. Native SUDOKU mutations are a separate engine gate.

C0 establishes behavior on planted systems only. C1 still requires the cycle
predictions through GIGI's live forced-response route and a fair fault comparison.
The live SUDOKU test exercises the new shortlist contract, not all of C1.

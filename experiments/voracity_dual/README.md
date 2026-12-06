# Voracity V2 dual refinement

**V2 recovers all 140 archived planted supports. OLS-plus-swap recovers 138.**
The stronger comparator explains most of the advantage previously measured
against plain greedy. V2 closes the remaining two cases at additional cost.
Read the [complete results](RESULTS.md) and the
[mathematical response to the reviewer](REVIEW_RESPONSE.md).

This Python implementation follows the later dual-frame proposal:

1. Compute forward OLS and retain it.
2. If the dictionary is full column rank and has condition number <= 1e6,
   eliminate atoms from the full set using normalized dual deletion costs.
3. Choose the better forward/backward candidate under the original loss.
4. Apply best-improvement single-atom swaps, accepting strict decreases only.
5. Retain the forward safeguard and report the selected branch and residual.

V1, its source freeze, archived inputs, benchmark and original controls remain
unchanged. This is a research prototype, not a new native GIGI endpoint, an
external-data result, a new sparse-recovery theorem or a speed-win claim.

## Numerical behavior

Backward uses QR and triangular solves. The deletion cost is

```math
\Delta_j^-=\frac{\widehat a_j^2}{\|\operatorname{row}_j(R_T^{-1})\|_2^2}.
```

The chosen deletion is checked against an actual refit. The implementation
refactors each working subset; it does not use recursive inverse-Gram updates.
Full-rank/coherent does not mean unconditionally recoverable under noise.

The backward branch reports `refused_wide_dictionary`,
`refused_rank_deficient`, `refused_condition_limit`, or a numerical-check reason
when it cannot safely proceed. A standalone backward call returns no fit in
that case. V2 retains forward-plus-swap and records the refusal. The proposed
forward expansion for p>n is not implemented or claimed as validated.

Swaps use the same tolerance scale as V1, must decrease loss strictly, and stop
at a one-swap local optimum or an explicitly reported 100-pass cap. The
safeguard bounds observed loss relative to the retained forward answer; it
does not guarantee correct support or clean-signal prediction on arbitrary data.

## Prepared geometry and compact queries

For D=QR, store w=Q^T y and the perpendicular residual norm. Search uses R and
w, so it need not reread the original n-coordinate observation. Coordinates
are bound to a fingerprint of D, Q, R and the frame version; changing dictionary
or basis requires reprojection. Arrays are read-only copies, not a security or
cryptographic authenticity boundary. No persistence layer is included.

```python
from experiments.voracity_dual.algorithm import PreparedDictionary, query
from experiments.voracity_dual.controls import pair

problem, truth = pair(double=True, fillers=15)  # synthetic demonstration
frame = PreparedDictionary.prepare(problem.dictionary)
observation = frame.project(problem.observation, problem.noise_bound)
answer = query(frame, observation, problem.budget, method="v2")
print(answer.fit.support)       # (0, 1)
print(answer.backward_status)  # eligible_completed
```

Preparation and projection still cost time, and reconstructing a full signal
costs O(nk). This is not constant-time ingestion, table-wide search or
reconstruction. The first implementation uses O(p^4) backward refactorization
in a coarse bound, with p<=64; faster downdates need separate validation.

## Reproduce on Windows

Use Python 3.12. The exact original data arrays are already in the repository;
no lab, database, engine process, API key or extra dataset download is required.

```powershell
git clone --branch feat/voracity-dual-refinement https://github.com/nurdymuny/gigi-biochar.git
cd gigi-biochar
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r experiments/voracity_dual/requirements.txt
.\.venv\Scripts\python.exe -m unittest experiments.voracity_dual.test_dual -v
.\.venv\Scripts\python.exe -m experiments.voracity_dual.verify
.\.venv\Scripts\python.exe -m experiments.voracity_dual.mutations --output build/dual-mutations
.\.venv\Scripts\python.exe -m experiments.voracity_dual.math_checks --output build/dual-math.json
.\.venv\Scripts\python.exe -m experiments.voracity_dual.run --output build/dual-run
.\.venv\Scripts\python.exe -m experiments.voracity_dual.report --results build/dual-run/results.json --output build/dual-report
```

For Linux/macOS, create the environment with `python3.12 -m venv .venv` and use
`.venv/bin/python` with the same module commands. Run/output directories must
be new; use a different name to repeat a run. Do not overwrite the freeze.

Expected: **14 tests pass; 9 real removals are caught; 1120 method outcomes
on 140 cases reproduce**. The verifier also runs independent direct-refit
backward and swap policies and checks per-case quality against the saved run.
The ninth removal tests strict swap acceptance. The rank-check removal tests
the named rank refusal; the separate condition guard still rejects that input.
Every counted removal produces one assertion failure and no errors. Mutations
run in temporary copies and leave the working source unchanged.

Timing runs use five shuffled repeats and single-thread BLAS. Cold V2 includes
dictionary preparation, projection and query. Compact timings exclude
preparation/projection for every compact policy. All per-call samples,
operation counts, selected branches and refusal states are recorded. Original
V1/OLS internally form full-coordinate fit objects; compact policies return
coefficients/loss, so interpret cross-implementation timing accordingly.

## Evidence and audit trail

| File | Purpose |
|---|---|
| [PROTOCOL.md](PROTOCOL.md) | Policy and comparison declared before archived-cohort scoring |
| [freeze.json](freeze.json) | Source and unchanged V1 data hashes |
| [algorithm.py](algorithm.py) | QR preparation, compact fitting, backward, swaps and safeguard |
| [reference.py](reference.py) | Independent backward/swap selection by full-coordinate refits |
| [controls.py](controls.py) | Analytic and separately selected development cases |
| [test_dual.py](test_dual.py) | Positive controls, refusals, identities and provenance checks |
| [evidence/frame-bound-140/results.json](evidence/frame-bound-140/results.json) | Canonical complete rerun, all per-case results and timings |
| [evidence/frame-bound-mutations/summary.json](evidence/frame-bound-mutations/summary.json) | Nine source-removal receipts and links-by-name to raw logs |
| [evidence/mathematics.json](evidence/mathematics.json) | 200 pair-interaction, noise-trace and deletion-identity checks |
| [frame_binding_amendment.json](frame_binding_amendment.json) | Post-score correction binding coordinates to the actual QR frame |
| [evidence/archived-140/results.json](evidence/archived-140/results.json) | Preserved first run before the provenance correction |
| [REVIEW_RESPONSE.md](REVIEW_RESPONSE.md) | Mathematical corrections, prior art and scope of guarantees |

The frame-binding amendment changes provenance and regression coverage, not
search policy, thresholds or data. The same cohort and removals were rerun.
Absolute timings changed between runs; no performance improvement is attributed
to that amendment. The independent archived-input verifier passes on the final
source. V1 controls/evidence are still separately verifiable.

The reviewer's independent generator tables are not reproduced here. The
double-distractor and noisy coherent controls are supplementary development
examples, not new members of the frozen cohort. No high-noise or wide-dictionary
population success rate is inferred from them. On the archived cohort backward
alone already matches the oracle; the hybrid and swap controls show reasons for
retaining those mechanisms, not an extra cohort quality gain.

Repository licensing applies: PolyForm Noncommercial for code, CC BY-NC 4.0 for
new prose/figures, with original third-party data terms preserved.

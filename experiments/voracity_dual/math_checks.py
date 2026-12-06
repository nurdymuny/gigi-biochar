"""Check reviewer identities without changing either search policy."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import numpy as np
from .algorithm import PreparedDictionary, Solver
from .controls import pair
from ..voracity_search.algorithm import Problem
from ..voracity_search.reference import fit


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rng = np.random.default_rng(44621)
    pair_errors, deletion_errors, trace_errors = [], [], []
    for _ in range(200):
        d = rng.normal(size=(20, 2))
        d /= np.linalg.norm(d, axis=0)
        y = rng.normal(size=20)
        cosine = float(d[:,0] @ d[:,1])
        sign = 1. if cosine >= 0 else -1.
        plus = d[:,0]+sign*d[:,1]
        minus = d[:,0]-sign*d[:,1]
        plus /= np.linalg.norm(plus)
        minus /= np.linalg.norm(minus)
        closed = abs(cosine)*((minus @ y)**2-(plus @ y)**2)
        q, _ = np.linalg.qr(d, mode="reduced")
        direct = np.sum((q.T @ y)**2)-np.sum((d.T @ y)**2)
        pair_errors.append(abs(float(closed-direct)))
        np.testing.assert_allclose(closed, direct, atol=1e-11, rtol=1e-11)
        a = q @ q.T-d @ d.T
        trace_errors.append(abs(float(np.trace(a))))
        np.testing.assert_allclose(np.sum(a*a), 2*cosine*cosine, atol=1e-12)
        problem = Problem(d, y, 1)
        prepared = PreparedDictionary.prepare(d)
        solver = Solver(prepared, prepared.project(y), 1)
        costs = solver.deletion_costs((0,1))
        base = fit(problem,(0,1))[0]
        measured = np.array([fit(problem,(1,))[0]-base, fit(problem,(0,))[0]-base])
        deletion_errors.append(float(np.max(np.abs(costs-measured))))
        np.testing.assert_allclose(costs, measured, atol=1e-10, rtol=1e-10)
    # A small difference is projected as a vector, not by subtracting two large correlations.
    near, _ = pair(epsilon=1e-7)
    d, y = near.dictionary[:,:2], near.observation
    minus = d[:,0]-d[:,1]
    minus /= np.linalg.norm(minus)
    assert abs(float(minus @ y)-1.) < 1e-12
    result = dict(random_pairs=200, max_pair_interaction_error=max(pair_errors),
        max_deletion_cost_error=max(deletion_errors), max_full_rank_noise_trace_error=max(trace_errors),
        checked_noise_variance_identity="tr(A^2)=2*c^2 for a full-rank normalized pair; Gaussian variance is 4*sigma^4*c^2",
        near_collinear_difference_projection=float(minus @ y),
        distinction="Analysis checks only; V2 uses dual deletion, not an interaction threshold or pair recursion")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()

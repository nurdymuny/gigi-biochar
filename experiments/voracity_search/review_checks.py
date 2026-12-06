"""Supplementary mathematical checks for the review, not a new scored cohort.

The implementation, original tests, protocol and 140-case results stay frozen.
"""
import argparse
import hashlib
from itertools import combinations
import json
from pathlib import Path
import numpy as np
from .algorithm import Problem, Solver, basis, discover, solve
from .reference import fit

HERE = Path(__file__).resolve().parent
IMPLEMENTATION_SHA256 = "d503f71b9fd03570bbbb5eac13cbff94922c24f245eb9a7acb463c95105610d7"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert hashlib.sha256((HERE/"algorithm.py").read_bytes()).hexdigest() == IMPLEMENTATION_SHA256
    rng = np.random.default_rng(63201)
    spectral_errors, ols_errors = [], []
    for _ in range(100):
        d = rng.normal(size=(12, 4))
        d /= np.linalg.norm(d, axis=0)
        y = rng.normal(size=12)
        u, s, _ = np.linalg.svd(d, full_matrices=False)
        q, _ = basis(d)
        z = u.T @ y
        keep = s > max(1e-12, s[0]*1e-12)
        direct = np.sum((q.T @ y)**2)-np.sum((d.T @ y)**2)
        spectral = np.sum((keep.astype(float)-s*s)*z*z)
        spectral_errors.append(abs(float(direct-spectral)))
        np.testing.assert_allclose(direct, spectral, rtol=1e-11, atol=1e-11)
        problem = Problem(d, y, 3)
        solver = Solver(problem)
        current = solver.fit((0, 1))
        selected_basis, _ = basis(d[:, (0, 1)])
        v = d[:, 2]-selected_basis @ (selected_basis.T @ d[:, 2])
        predicted_gain = float((v @ current.residual)**2/(v @ v))
        actual_gain = current.loss-solver.fit((0, 1, 2)).loss
        ols_errors.append(abs(actual_gain-predicted_gain))
        np.testing.assert_allclose(actual_gain, predicted_gain, rtol=1e-11, atol=1e-11)

    epsilon = .12
    e = np.eye(6)
    a = (e[0]+epsilon*e[1])/np.sqrt(1+epsilon**2)
    b = (e[0]-epsilon*e[1])/np.sqrt(1+epsilon**2)
    c = .8*e[1]+.6*e[2]
    d = np.column_stack([a, b, c])
    example = Problem(d, e[1], 2)
    greedy, voracity = solve(example, "greedy"), solve(example)
    closed_form_loss = .36/(1+.36*epsilon**2)
    np.testing.assert_allclose(greedy.fit.loss, closed_form_loss, atol=1e-12)
    assert voracity.fit.support == (0, 1)
    assert voracity.fit.loss < 1e-20
    # A large shared component suppresses the gate even with a real contrast.
    mixed = solve(Problem(d[:, :2], 2*e[0]+e[1], 2))
    assert mixed.structure[0]["route"] == "ordinary_search"
    assert mixed.fit.support == (0, 1)  # Greedy rescue in this example.
    direct_excess = mixed.structure[0]["joint_energy"]-mixed.structure[0]["summed_marginal_energy"]
    rho = (1-epsilon**2)/(1+epsilon**2)
    np.testing.assert_allclose(direct_excess, rho*(1-2**2), atol=1e-12)

    a2 = (e[3]+epsilon*e[4])/np.sqrt(1+epsilon**2)
    b2 = (e[3]-epsilon*e[4])/np.sqrt(1+epsilon**2)
    c2 = .8*e[4]+.6*e[5]
    two = Problem(np.column_stack([a, b, c, a2, b2, c2]), e[1]+e[4], 4)
    two_greedy, two_voracity = solve(two, "greedy"), solve(two)
    best_support, best_loss = (), float(two.observation @ two.observation)
    for k in range(1, 5):
        for support in combinations(range(6), k):
            loss, _, _ = fit(two, support)
            if loss < best_loss-1e-12:
                best_support, best_loss = support, loss
    assert best_support == (0, 1, 3, 4)
    assert best_loss < 1e-20
    np.testing.assert_allclose(two_voracity.fit.loss, closed_form_loss, atol=1e-12)
    np.testing.assert_allclose(two_greedy.fit.loss, .36, atol=1e-12)
    assert len(set(two_voracity.fit.support) & set(best_support)) == 3
    assert two_voracity.route == "unresolved_residual"

    result = dict(implementation_sha256=IMPLEMENTATION_SHA256,
        purpose="Post-benchmark mathematical review diagnostics; not added to the frozen cohort",
        spectral_identity=dict(cases=100, max_absolute_error=max(spectral_errors)),
        ols_gain_identity=dict(cases=100, max_absolute_error=max(ols_errors)),
        hidden_pair=dict(epsilon=epsilon, cosine=rho, greedy_loss=greedy.fit.loss,
            voracity_loss=voracity.fit.loss, coefficients=voracity.fit.coefficients.tolist(),
            singular_values=np.linalg.svd(d[:, :2], compute_uv=False).tolist(),
            max_epsilon_for_090_edge=float(np.sqrt((1-.9)/(1+.9)))),
        shared_mode_gate=dict(shared_amplitude=2, contrast_amplitude=1,
            energy_excess=float(direct_excess), proposed=False, rescued_by_greedy=True),
        disjoint_two_pair_counterexample=dict(dictionary=two.dictionary.tolist(),
            observation=two.observation.tolist(), budget=4, graph_edges=discover(two.dictionary)[0],
            greedy_support=two_greedy.fit.support, greedy_loss=two_greedy.fit.loss,
            voracity_support=two_voracity.fit.support, voracity_loss=two_voracity.fit.loss,
            oracle_support=best_support, oracle_loss=best_loss,
            voracity_route=two_voracity.route))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k != "disjoint_two_pair_counterexample"}, indent=2))
    print("Disjoint-pair counterexample:", two_voracity.fit.loss, "vs oracle", best_loss)


if __name__ == "__main__":
    main()

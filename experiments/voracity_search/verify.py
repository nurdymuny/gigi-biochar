"""Portable replay of exact archived inputs, independent refits and score audit."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import time
from .run import HERE, METHODS, digest, effective_freeze, evaluate, fingerprints, summarize
import numpy as np
from .algorithm import Problem, solve
from .fixtures import Case, FAMILIES
from .reference import fit, oracle, singleton


def load_cases():
    cases = []
    with np.load(HERE/"evidence"/"inputs.npz", allow_pickle=False) as archive:
        for i, name in enumerate(archive["names"]):
            problem = Problem(archive["dictionary"][i], archive["observation"][i],
                              int(archive["budgets"][i]), float(archive["noise_bounds"][i]))
            coefficients = archive["coefficients"][i]
            cases.append(Case(str(name), str(archive["families"][i]), int(archive["seeds"][i]),
                problem, archive["clean"][i], tuple(np.flatnonzero(coefficients).tolist()), coefficients))
    return cases


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--benchmark-output", type=Path,
                        help="also time five full calls and save this machine's timings")
    args = parser.parse_args()
    manifest = json.loads((HERE/"evidence_manifest.json").read_text(encoding="utf-8"))
    for name, expected in manifest["files"].items():
        assert digest((HERE/name).read_bytes()) == expected, name
    assert digest((HERE/"freeze.json").read_bytes()) == manifest["freeze_sha256"]
    assert digest((HERE/"portability_amendment.json").read_bytes()) == manifest["amendment_sha256"]
    cases = load_cases()
    freeze = effective_freeze()
    for key, values in fingerprints(cases).items():
        assert values == freeze[key], f"changed frozen {key}"
    saved = json.loads((HERE/"evidence"/"portable-run"/"results.json").read_text(encoding="utf-8"))
    original = {row["name"]: row for row in saved["rows"]}
    assert len(cases) == len(original) == 140
    mutation_path = HERE/"evidence"/"portable-mutations"
    mutants = json.loads((mutation_path/"summary.json").read_text(encoding="utf-8"))
    assert mutants["mechanism_removals_caught"] == 5
    for record in mutants["records"]:
        assert record["expected_result_observed"]
        log = (mutation_path/(record["name"]+".txt")).read_text(encoding="utf-8")
        if record["gate"]:
            assert "Ran 1 test" in log and "FAILED (failures=1)" in log and "ERROR:" not in log
        else:
            assert "Ran 12 tests" in log and "\nOK" in log
    replay = []
    order = np.random.default_rng(71003)
    for case in cases:
        scores = {method: evaluate(case, method) for method in METHODS}
        for method, actual in scores.items():
            expected = original[case.name]["methods"][method]
            assert actual["selected"] == expected["selected"], (case.name, method)
            for key in ("observed_loss", "clean_relative_squared_error", "recall", "precision"):
                np.testing.assert_allclose(actual[key], expected[key], rtol=1e-8, atol=1e-10)
            # Independently score the returned support using a different solver.
            support = tuple(actual["selected"])
            independent_loss, coefficients, prediction = fit(case.problem, support)
            np.testing.assert_allclose(independent_loss, actual["observed_loss"], atol=1e-10)
            np.testing.assert_allclose(coefficients, actual["coefficients"], atol=1e-9)
            error = np.sum((prediction-case.clean)**2)/(case.clean @ case.clean)
            np.testing.assert_allclose(error, actual["clean_relative_squared_error"], atol=1e-10)
            recall = len(set(support).intersection(case.truth))/len(case.truth)
            assert recall == actual["recall"]
        for method in ("greedy", "omp"):
            independent_support, _ = singleton(case.problem, omp=method == "omp")
            assert list(independent_support) == scores[method]["selected"]
        assert scores["voracity"]["observed_loss"] <= scores["greedy"]["observed_loss"]+1e-10
        assert scores["oracle"]["observed_loss"] <= scores["voracity"]["observed_loss"]+1e-10
        if case.family == "missing_mechanism":
            assert scores["voracity"]["route"] == "unresolved_residual"
        # Scores above also warm each implementation, always rebuilding caches.
        times = {method: [] for method in METHODS}
        if args.benchmark_output:
            for _ in range(5):
                for method in order.permutation(METHODS):
                    start = time.perf_counter_ns()
                    if method == "oracle":
                        oracle(case.problem)
                    else:
                        solve(case.problem, str(method))
                    times[method].append((time.perf_counter_ns()-start)/1e6)
        for method in METHODS:
            values = times[method] if args.benchmark_output else original[case.name]["methods"][method]["timings_ms"]
            scores[method].update(timings_ms=values, median_ms=float(np.median(values)))
        replay.append(dict(name=case.name, family=case.family, seed=case.seed, methods=scores))
    summary = summarize(replay)
    assert summary["methods"]["voracity"]["exact_support_count"] == 120
    assert summary["methods"]["greedy"]["exact_support_count"] == 40
    assert summary["comparisons"]["greedy"]["recall"]["wins"] == 80
    assert summary["comparisons"]["greedy"]["clean_relative_squared_error"]["losses"] == 0
    if args.benchmark_output:
        args.benchmark_output.parent.mkdir(parents=True, exist_ok=True)
        with args.benchmark_output.open("x", encoding="utf-8") as f:
            json.dump(dict(created_utc=datetime.now(timezone.utc).isoformat(), rows=replay,
                all_cases=summary, families={family: summarize([r for r in replay if r["family"] == family])
                                            for family in FAMILIES}), f, indent=2)
    print("Verified 140 exact inputs, 840 method outcomes, independent refits, 5 mutation failures and unchanged frozen sources.")


if __name__ == "__main__":
    main()

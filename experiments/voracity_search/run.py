"""Freeze once, then score all cases and time full uncached problem calls."""
import os
for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[variable] = "1"
import argparse
from contextlib import redirect_stdout
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import platform
import time
import numpy as np
import scipy
from .algorithm import solve
from .fixtures import FAMILIES, cohort
from .reference import oracle

HERE = Path(__file__).resolve().parent
METHODS = ("greedy", "omp", "block_pursuit", "pair_seeded", "voracity", "oracle")
FROZEN = ("PROTOCOL.md", "algorithm.py", "fixtures.py", "reference.py", "test_search.py", "mutations.py", "run.py")


def digest(value):
    return hashlib.sha256(value).hexdigest()


def fingerprints(cases):
    return dict(sources={name: digest((HERE/name).read_bytes()) for name in FROZEN},
        cases={c.name: digest(b"".join(np.asarray(a, dtype="<f8").tobytes() for a in
            (c.problem.dictionary, c.problem.observation, c.clean, c.coefficients))) for c in cases})


def effective_freeze():
    frozen = json.loads((HERE/"freeze.json").read_text(encoding="utf-8"))
    amendment_path = HERE/"portability_amendment.json"
    if amendment_path.exists():
        amendment = json.loads(amendment_path.read_text(encoding="utf-8"))
        assert amendment["original_freeze_sha256"] == digest((HERE/"freeze.json").read_bytes())
        for name, change in amendment["source_changes"].items():
            assert frozen["sources"][name] == change["before"]
            frozen["sources"][name] = change["after"]
    return frozen


def evaluate(case, method):
    if method == "oracle":
        support, (loss, coefficients, prediction), calls = oracle(case.problem)
        details = dict(work=dict(least_squares=calls), route=None, ambiguity=[])
    else:
        result = solve(case.problem, method)
        support, loss = result.fit.support, result.fit.loss
        coefficients, prediction = result.fit.coefficients, result.fit.prediction
        details = dict(work=result.work, route=result.route, ambiguity=result.ambiguity,
            used_greedy_safeguard=result.used_greedy_safeguard, baseline_loss=result.baseline_loss,
            groups=len(result.structure), proposed_completions=len(result.trace))
    truth = set(case.truth)
    selected = set(support)
    norm2 = float(case.clean @ case.clean)
    return dict(selected=list(support), coefficients=coefficients.tolist(),
        observed_loss=loss, normalized_observed_loss=loss/norm2,
        clean_relative_squared_error=float(np.sum((prediction-case.clean)**2)/norm2),
        recall=len(selected & truth)/len(truth),
        precision=len(selected & truth)/len(selected) if selected else 0.,
        exact_support=selected == truth, **details)


def compare(rows, comparator):
    rng = np.random.default_rng(89001)
    answer = {}
    for metric in ("clean_relative_squared_error", "recall", "precision"):
        difference = np.array([r["methods"]["voracity"][metric]-r["methods"][comparator][metric] for r in rows])
        boot = np.mean(difference[rng.integers(0, len(rows), size=(2000, len(rows)))], axis=1)
        answer[metric] = dict(mean_difference=float(difference.mean()),
            paired_seed_bootstrap_95_percent=np.quantile(boot, [.025, .975]).tolist(),
            wins=int(np.sum(difference < -1e-10)) if "error" in metric else int(np.sum(difference > 1e-10)),
            ties=int(np.sum(np.abs(difference) <= 1e-10)),
            losses=int(np.sum(difference > 1e-10)) if "error" in metric else int(np.sum(difference < -1e-10)))
    ratios = [r["methods"]["voracity"]["median_ms"]/r["methods"][comparator]["median_ms"] for r in rows]
    answer["paired_time_ratio"] = dict(median=float(np.median(ratios)),
        p10_p90=np.quantile(ratios, [.1, .9]).tolist())
    return answer


def summarize(rows):
    return dict(methods={method: dict(
        mean_clean_relative_squared_error=float(np.mean([r["methods"][method]["clean_relative_squared_error"] for r in rows])),
        mean_recall=float(np.mean([r["methods"][method]["recall"] for r in rows])),
        mean_precision=float(np.mean([r["methods"][method]["precision"] for r in rows])),
        exact_support_count=sum(r["methods"][method]["exact_support"] for r in rows),
        median_ms=float(np.median([r["methods"][method]["median_ms"] for r in rows])),
        median_fit_count=float(np.median([r["methods"][method]["work"]["least_squares"] for r in rows])))
        for method in METHODS}, comparisons={method: compare(rows, method) for method in METHODS if method != "voracity"})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--freeze", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    cases = cohort()
    fingerprints_now = fingerprints(cases)
    frozen_path = HERE/"freeze.json"
    if args.freeze:
        with frozen_path.open("x", encoding="utf-8") as f:
            json.dump(dict(created_utc=datetime.now(timezone.utc).isoformat(),
                stage="before first cohort scoring; analytic development tests already run",
                **fingerprints_now), f, indent=2)
            f.write("\n")
        print(f"Frozen {len(cases)} cases and {len(FROZEN)} source files")
        return
    frozen = effective_freeze()
    for key in fingerprints_now:
        if fingerprints_now[key] != frozen[key]:
            raise RuntimeError(f"frozen {key} changed; make a disclosed amendment, do not overwrite the freeze")
    if args.output is None:
        parser.error("--output is required for a run")
    args.output.mkdir(parents=True, exist_ok=False)
    # Warm each implementation once. Every timed call reconstructs its caches.
    for method in METHODS:
        evaluate(cases[0], method)
    rows = []
    ordering = np.random.default_rng(71003)
    for index, case in enumerate(cases):
        outputs, times = {}, {method: [] for method in METHODS}
        for repeat in range(5):
            for method in ordering.permutation(METHODS):
                start = time.perf_counter_ns()
                # Timing excludes metric construction below: only the solver.
                result = oracle(case.problem) if method == "oracle" else solve(case.problem, str(method))
                elapsed = (time.perf_counter_ns()-start)/1e6
                times[method].append(elapsed)
                support = result[0] if method == "oracle" else result.fit.support
                if method in outputs and tuple(outputs[method]) != support:
                    raise AssertionError("nondeterministic selection")
                outputs[method] = list(support)
        metrics = {method: evaluate(case, method) for method in METHODS}
        for method in METHODS:
            if metrics[method]["selected"] != outputs[method]:
                raise AssertionError("scored run differs from timed runs")
            metrics[method].update(timings_ms=times[method], median_ms=float(np.median(times[method])))
        rows.append(dict(name=case.name, family=case.family, seed=case.seed,
            noise_bound=case.problem.noise_bound, budget=case.problem.budget,
            truth=list(case.truth), methods=metrics))
        if (index+1) % 20 == 0:
            print(f"Scored {index+1}/{len(cases)}: {case.family}", flush=True)
    config = io.StringIO()
    with redirect_stdout(config):
        np.show_config()
    result = dict(created_utc=datetime.now(timezone.utc).isoformat(),
        freeze_sha256=digest(frozen_path.read_bytes()),
        amendment_sha256=digest((HERE/"portability_amendment.json").read_bytes()) if (HERE/"portability_amendment.json").exists() else None,
        environment=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
            platform=platform.platform(), processor=platform.processor(), numpy_config=config.getvalue(),
            blas_thread_limit=1, timing="warm process, uncached problems, five shuffled repetitions"),
        all_cases=summarize(rows),
        families={family: summarize([r for r in rows if r["family"] == family]) for family in FAMILIES},
        rows=rows)
    (args.output/"results.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    example = solve(cases[0].problem)
    (args.output/"decomposition_example.json").write_text(json.dumps(dict(case=cases[0].name,
        structure=example.structure, trace=example.trace), indent=2)+"\n", encoding="utf-8")
    print(json.dumps(result["all_cases"], indent=2))


if __name__ == "__main__":
    main()

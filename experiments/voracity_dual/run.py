"""Freeze policy, then compare on the unchanged archived V1 problems."""
import os
for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[name] = "1"
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import time
import numpy as np
import scipy
from .algorithm import PreparedDictionary, query, solve
from ..voracity_search.algorithm import solve as v1_solve
from ..voracity_search.reference import oracle, fit as independent_fit
from ..voracity_search.verify import load_cases

HERE = Path(__file__).resolve().parent
V1 = HERE.parent/"voracity_search"
METHODS = ("ols", "v1", "forward", "forward_swap", "backward", "hybrid", "v2", "oracle")
COMPACT = ("forward", "forward_swap", "backward", "hybrid", "v2")
FROZEN = ("PROTOCOL.md", "algorithm.py", "controls.py", "reference.py", "test_dual.py", "mutations.py", "run.py")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprints():
    return dict(sources={n:sha(HERE/n) for n in FROZEN},
        v1_sources={n:sha(V1/n) for n in ("algorithm.py", "reference.py", "verify.py", "freeze.json", "portability_amendment.json")},
        archived_inputs_sha256=sha(V1/"evidence"/"inputs.npz"))


def effective_freeze():
    frozen = json.loads((HERE/"freeze.json").read_text(encoding="utf-8"))
    amendment_path = HERE/"frame_binding_amendment.json"
    if amendment_path.exists():
        amendment = json.loads(amendment_path.read_text(encoding="utf-8"))
        assert amendment["original_freeze_sha256"] == sha(HERE/"freeze.json")
        for name, change in amendment["source_changes"].items():
            assert frozen["sources"][name] == change["before"]
            frozen["sources"][name] = change["after"]
    return frozen


def invoke(problem, method):
    if method in ("ols", "v1"):
        return v1_solve(problem, "greedy" if method == "ols" else "voracity")
    if method == "oracle":
        return oracle(problem)
    return solve(problem, method)


def unpack(result, method):
    if method == "oracle":
        support, (loss, coefficients, _), calls = result
        return support, loss, coefficients, dict(work=dict(fits=calls), backward_status="not_requested")
    extra = dict(work=result.work)
    if method in COMPACT:
        extra.update(backward_status=result.backward_status, selected_branch=result.selected_branch,
                     swap_status=result.swap_status, trace=result.trace, residual_route=result.residual_route,
                     backward_loss=result.backward_loss, forward_loss=result.forward_loss)
    else:
        extra.update(backward_status="not_requested", residual_route=result.route)
    if result.fit is None:
        return None, None, None, extra
    return result.fit.support, result.fit.loss, result.fit.coefficients, extra


def score(case, result, method):
    support, loss, coefficients, details = unpack(result, method)
    if support is None:
        return dict(available=False, **details)
    prediction = case.problem.dictionary[:, support] @ coefficients
    norm2 = float(case.clean @ case.clean)
    independent_loss, _, _ = independent_fit(case.problem, support)
    np.testing.assert_allclose(loss, independent_loss, rtol=1e-8, atol=1e-10)
    selected, truth = set(support), set(case.truth)
    return dict(available=True, selected=list(support), coefficients=coefficients.tolist(), observed_loss=loss,
        normalized_observed_loss=loss/norm2,
        clean_error=float(np.sum((prediction-case.clean)**2)/norm2),
        recall=len(selected & truth)/len(truth), precision=len(selected & truth)/len(selected) if selected else 0.,
        exact_support=selected == truth, **details)


def summarize(rows):
    result = dict(methods={}, comparisons={})
    for method in METHODS:
        available = [r["methods"][method] for r in rows if r["methods"][method]["available"]]
        result["methods"][method] = dict(available=len(available), total=len(rows),
            mean_clean_error=float(np.mean([r["clean_error"] for r in available])) if available else None,
            mean_recall=float(np.mean([r["recall"] for r in available])) if available else None,
            mean_precision=float(np.mean([r["precision"] for r in available])) if available else None,
            exact_support_count=sum(r["exact_support"] for r in available),
            optimum_count=sum(r["observed_optimum"] for r in available),
            median_cold_ms=float(np.median([r["cold_median_ms"] for r in available])) if available else None,
            median_compact_ms=float(np.median([r["compact_median_ms"] for r in available])) if available and method in COMPACT else None,
            median_fits=float(np.median([r["work"].get("fits",r["work"].get("least_squares")) for r in available])) if available else None)
    for method in ("ols", "v1", "forward_swap", "backward", "hybrid"):
        paired = [r for r in rows if r["methods"][method]["available"]]
        rng = np.random.default_rng(89001)
        differences = {}
        for metric in ("clean_error", "recall", "precision"):
            values = np.array([r["methods"]["v2"][metric]-r["methods"][method][metric] for r in paired])
            if not len(values):
                differences[metric] = None
                continue
            boot = np.mean(values[rng.integers(0, len(values), size=(2000, len(values)))], axis=1)
            direction = -1 if metric == "clean_error" else 1
            differences[metric] = dict(wins=int(np.sum(direction*values>1e-10)),
                ties=int(np.sum(np.abs(values)<=1e-10)), losses=int(np.sum(direction*values < -1e-10)),
                mean_difference=float(values.mean()), paired_seed_interval=np.quantile(boot,[.025,.975]).tolist())
        differences["median_paired_cold_ratio"] = float(np.median([
            r["methods"]["v2"]["cold_median_ms"]/r["methods"][method]["cold_median_ms"] for r in paired])) if paired else None
        if method in COMPACT:
            differences["median_paired_compact_ratio"] = float(np.median([
                r["methods"]["v2"]["compact_median_ms"]/r["methods"][method]["compact_median_ms"] for r in paired])) if paired else None
        result["comparisons"][method] = differences
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--freeze", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    frozen_path = HERE/"freeze.json"
    if args.freeze:
        with frozen_path.open("x", encoding="utf-8") as f:
            json.dump(dict(created_utc=datetime.now(timezone.utc).isoformat(),
                stage="after analytic development tests, before scoring the unchanged 140 archived cases",
                **fingerprints()), f, indent=2)
            f.write("\n")
        print("Frozen V2 policy and archived V1 input hash")
        return
    frozen = effective_freeze()
    for key, value in fingerprints().items():
        assert value == frozen[key], f"frozen {key} changed"
    if args.output is None:
        parser.error("--output is required")
    args.output.mkdir(parents=True, exist_ok=False)
    cases = load_cases()
    order = np.random.default_rng(88092)
    for method in METHODS:
        invoke(cases[0].problem, method)
    rows = []
    for index, case in enumerate(cases):
        p = case.problem
        preparation, projection = [], []
        for _ in range(5):
            start = time.perf_counter_ns()
            prepared = PreparedDictionary.prepare(p.dictionary)
            preparation.append((time.perf_counter_ns()-start)/1e6)
            start = time.perf_counter_ns()
            observation = prepared.project(p.observation, p.noise_bound)
            projection.append((time.perf_counter_ns()-start)/1e6)
        cold, compact, outputs = {m:[] for m in METHODS}, {m:[] for m in COMPACT}, {}
        for _ in range(5):
            for method in order.permutation(METHODS):
                start = time.perf_counter_ns()
                result = invoke(p, str(method))
                cold[method].append((time.perf_counter_ns()-start)/1e6)
                support = unpack(result, method)[0]
                if method in outputs:
                    assert outputs[method] == support, "nondeterministic support"
                outputs[method] = support
            for method in order.permutation(COMPACT):
                start = time.perf_counter_ns()
                result = query(prepared, observation, p.budget, str(method))
                compact[method].append((time.perf_counter_ns()-start)/1e6)
                assert result.fit is None if outputs[method] is None else result.fit.support == outputs[method]
        scores = {m:score(case, invoke(p,m),m) for m in METHODS}
        optimum = scores["oracle"]["normalized_observed_loss"]
        for method, row in scores.items():
            row.update(cold_timings_ms=cold[method], cold_median_ms=float(np.median(cold[method])))
            if method in COMPACT:
                row.update(compact_timings_ms=compact[method], compact_median_ms=float(np.median(compact[method])))
            if row["available"]:
                assert tuple(row["selected"]) == outputs[method]
                row["observed_optimum"] = abs(row["normalized_observed_loss"]-optimum) <= 1e-10
        assert scores["v2"]["observed_loss"] <= scores["forward"]["observed_loss"]+1e-10
        assert scores["forward"]["selected"] == scores["ols"]["selected"]
        rows.append(dict(name=case.name, family=case.family, seed=case.seed, truth=list(case.truth),
            methods=scores, preparation_ms=preparation, projection_ms=projection,
            dictionary_rank=prepared.rank, dictionary_condition=prepared.condition))
        if (index+1)%20 == 0:
            print(f"Scored {index+1}/{len(cases)}: {case.family}", flush=True)
    result = dict(created_utc=datetime.now(timezone.utc).isoformat(), freeze_sha256=sha(frozen_path),
        amendment_sha256=sha(HERE/"frame_binding_amendment.json") if (HERE/"frame_binding_amendment.json").exists() else None,
        environment=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
            platform=platform.platform(), blas_threads=1),
        summary=summarize(rows), families={family:summarize([r for r in rows if r["family"]==family])
            for family in dict.fromkeys(r["family"] for r in rows)}, rows=rows)
    (args.output/"results.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result["summary"]["methods"],indent=2))


if __name__ == "__main__":
    main()

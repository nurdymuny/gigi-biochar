"""Run actual source removals in isolated copies; exceptions do not count."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

HERE = Path(__file__).resolve().parent
MUTANTS = [
    ("remove_dependency_graph", "return edges, components", "return [], [(i,) for i in range(dictionary.shape[1])]",
     "test_hidden_difference_needs_joint_proposal"),
    ("drop_minor_svd_directions", "return u[:, :rank], s", "return u[:, :min(rank, 1)], s",
     "test_minor_directions_are_preserved"),
    ("remove_joint_refit", "np.linalg.lstsq(a, self.p.observation, rcond=RCOND)[0]", "a.T @ self.p.observation",
     "test_shared_components_are_jointly_fitted"),
    ("remove_greedy_safeguard", "return structural if solver.better(structural, baseline) else baseline", "return structural",
     "test_completed_baseline_cannot_be_displaced_by_worse_fit"),
    ("hide_unresolved_residual", '"unresolved_residual" if residual_norm > self.p.noise_bound + 1e-9 else "within_declared_noise_bound"',
     '"within_declared_noise_bound"', "test_unresolved_component_is_routed"),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    original = (HERE/"algorithm.py").read_bytes()
    source = original.decode("utf-8")
    records = []
    with tempfile.TemporaryDirectory(prefix="voracity-mutations-") as temporary:
        root = Path(temporary)
        package = root/"experiments"/"voracity_search"
        package.mkdir(parents=True)
        (package.parent/"__init__.py").write_text("", encoding="utf-8")
        for name in ("__init__.py", "algorithm.py", "fixtures.py", "reference.py", "test_search.py"):
            shutil.copyfile(HERE/name, package/name)
        for name, old, new, gate in [("baseline", "", "", ""), *MUTANTS, ("restored", "", "", "")]:
            if old and source.count(old) != 1:
                raise RuntimeError(f"mutation anchor is not unique: {name}")
            modified = source.replace(old, new) if old else source
            (package/"algorithm.py").write_text(modified, encoding="utf-8")
            # -B prevents writing but not reading caches; the copy starts clean.
            command = [sys.executable, "-B", "-m", "unittest", "experiments.voracity_search.test_search"+
                       (".SearchTests."+gate if gate else ""), "-v"]
            run = subprocess.run(command, cwd=root, text=True, encoding="utf-8", capture_output=True, timeout=60)
            output = run.stdout+run.stderr
            (args.output/(name+".txt")).write_text(output, encoding="utf-8")
            if old:
                passed = run.returncode == 1 and "Ran 1 test" in output and "FAILED (failures=1)" in output
            else:
                passed = run.returncode == 0 and "Ran 12 tests" in output and "\nOK" in output
            records.append(dict(name=name, gate=gate, expected_result_observed=passed,
                                exit_code=run.returncode, source_sha256=hashlib.sha256(modified.encode()).hexdigest()))
            if not passed:
                raise AssertionError(f"unexpected result for {name}:\n{output}")
    assert (HERE/"algorithm.py").read_bytes() == original
    receipt = dict(created_utc=datetime.now(timezone.utc).isoformat(), records=records,
                   original_untouched=True, mechanism_removals_caught=len(MUTANTS))
    (args.output/"summary.json").write_text(json.dumps(receipt, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()

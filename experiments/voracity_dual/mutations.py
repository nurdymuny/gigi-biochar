"""Executable source removals, each required to fail an assertion, not crash."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
MUTANTS = [
    ("disable_backward", "backward, status = solver.backward()",
     'backward, status = None, "disabled"', "test_dual_escapes_double_distractor_swap_trap", 2),
    ("omit_dual_normalization", "costs = coefficients**2/dual_norm2", "costs = coefficients**2",
     "test_dual_cost_matches_direct_deletions", 1),
    ("disable_swaps", "current = start", 'return start, "disabled"\n        current = start',
     "test_swaps_improve_the_hybrid", 1),
    ("bypass_condition_limit", "if p.condition > MAX_CONDITION:", "if False:",
     "test_condition_refusal_is_explicit", 1),
    ("bypass_rank_reason", "if p.rank < p.atoms:", "if False:",
     "test_rank_refusal_is_named_before_condition", 1),
    ("remove_forward_guard", "return candidate if self.better(candidate, forward) else forward", "return candidate",
     "test_forward_guard_when_backward_is_worse", 1),
    ("drop_perpendicular_energy", "float(residual @ residual)+self.observation.perpendicular_loss", "float(residual @ residual)",
     "test_perpendicular_energy_is_preserved", 1),
    ("bypass_dictionary_binding", "if observation.dictionary_key != prepared.key:", "if False:",
     "test_dictionary_binding_rejects_stale_projection", 1),
    ("allow_equal_loss_swaps", "trial.loss < current.loss-self.tolerance and self.better(trial, best)", "self.better(trial, best)",
     "test_swaps_reject_equal_loss_moves", 1),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    original = (HERE/"algorithm.py").read_bytes()
    source = original.decode("utf-8")
    records = []
    with tempfile.TemporaryDirectory(prefix="voracity-dual-mutations-") as temp:
        root = Path(temp)
        package = root/"experiments"/"voracity_dual"
        package.mkdir(parents=True)
        (package.parent/"__init__.py").write_text("", encoding="utf-8")
        v1 = package.parent/"voracity_search"
        v1.mkdir()
        for name in ("__init__.py", "algorithm.py", "reference.py"):
            shutil.copyfile(HERE.parent/"voracity_search"/name, v1/name)
        for name in ("__init__.py", "algorithm.py", "controls.py", "reference.py", "test_dual.py"):
            shutil.copyfile(HERE/name, package/name)
        for name, old, new, gate, count in [("baseline", "", "", "", 0), *MUTANTS, ("restored", "", "", "", 0)]:
            if old and source.count(old) != count:
                raise AssertionError(f"unexpected anchor count: {name}")
            modified = source.replace(old, new) if old else source
            (package/"algorithm.py").write_text(modified, encoding="utf-8")
            command = [sys.executable, "-B", "-m", "unittest", "experiments.voracity_dual.test_dual"+
                       (".DualTests."+gate if gate else ""), "-v"]
            run = subprocess.run(command, cwd=root, capture_output=True, text=True, encoding="utf-8", timeout=60)
            output = run.stdout+run.stderr
            (args.output/(name+".txt")).write_text(output, encoding="utf-8")
            caught = ((run.returncode == 1 and "Ran 1 test" in output and "FAILED (failures=1)" in output)
                      if old else (run.returncode == 0 and "Ran 14 tests" in output and "\nOK" in output))
            records.append(dict(name=name, gate=gate, source_sha256=hashlib.sha256(modified.encode()).hexdigest(),
                                expected_result_observed=caught, exit_code=run.returncode))
            if not caught:
                raise AssertionError(f"Unexpected removal outcome for {name}:\n{output}")
    assert (HERE/"algorithm.py").read_bytes() == original
    result = dict(created_utc=datetime.now(timezone.utc).isoformat(), removals_caught=len(MUTANTS),
        original_untouched=True, records=records,
        rank_control_scope="Named rank refusal is independently required; the condition guard still rejects that mutant's input.")
    (args.output/"summary.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(f"{len(MUTANTS)} removals caught; baseline/restored 14 tests pass; original source untouched.")


if __name__ == "__main__":
    main()

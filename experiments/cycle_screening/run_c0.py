"""Run the frozen synthetic protocol and actual source-removal mutants."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import unittest
import numpy
import scipy
from . import test_c0

ROOT=Path(__file__).resolve().parents[2]
MUTANTS=[
 ("shared_anchor_guard","if np.max(np.abs(P @ X - Z)) > tolerance:","if False:",
  "test_shared_state_alignment_and_refusal"),
 ("state_alignment","return Phase(P.T @ p.A @ P, P.T @ p.b, p.e @ P, p.dwell)","return p",
  "test_shared_state_alignment_and_refusal"),
 ("mass_ledger_guard","if not np.allclose(p.A.sum(axis=0), -p.e, atol=1e-12, rtol=0):","if False:",
  "test_mass_balance_refuses_unaccounted_loss"),
 ("real_clock","E = expm(G * p.dwell)","E = expm(G)",
  "test_finite_service_life_uses_physical_clock"),
 ("forcing","G[:n, :n], G[:n, n], G[n+1, :n] = p.A, p.b, p.e",
  "G[:n, :n], G[:n, n], G[n+1, :n] = p.A, 0, p.e","test_affine_order_includes_forcing"),
 ("routed_feed","return float(dynamic + geometric - boundary)","return float(geometric - boundary)",
  "test_routed_feed_term_and_clock"),
 ("tracer_conditioning",'if model["transport_cells"] != tracer_cells:',"if False:",
  "test_tracer_prevents_transport_becoming_binding_pools"),
 ("ambiguity_preservation",'counts = {candidates[name]["pools"] for name in accepted}',
  'accepted = sorted(accepted, key=lambda name: scores[name])[:1]\n    counts = {candidates[name]["pools"] for name in accepted}',
  "test_near_aliased_modes_remain_unresolved"),
 ("finite_settling","x = M @ x","x = x * max(abs(np.linalg.eigvals(M)))",
  "test_spectral_proxy_is_not_finite_settling"),
]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--output",type=Path,default=ROOT/"experiments/cycle_screening/results")
    ap.add_argument("--mutations",action="store_true")
    args=ap.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    stream=io.StringIO()
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(test_c0.C0)
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    log=stream.getvalue()
    (args.output/"c0.log").write_text(log,encoding="utf-8")
    print(log)
    report={"scope":"C0 synthetic fixed-model checks; no lab data or inferred chemical pool counts",
            "versions":{"python":platform.python_version(),"numpy":numpy.__version__,"scipy":scipy.__version__},
            "tests":result.testsRun,"passed":result.wasSuccessful(),"results":test_c0.RESULTS,
            "sha256":{str(p.relative_to(ROOT)).replace(os.sep,"/"):hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in [ROOT/"docs/check_cycle_screening.py",ROOT/"docs/CYCLE_SCREENING_SPEC.md",
                                *sorted((ROOT/"experiments/cycle_screening").glob("*.py")),
                                ROOT/"experiments/cycle_screening/PROTOCOL.md"]},"mutants":[]}
    if args.mutations and result.wasSuccessful():
        source=(ROOT/"experiments/cycle_screening/core.py").read_text(encoding="utf-8")
        for name,old,new,gate in MUTANTS:
            assert source.count(old)==1,(name,source.count(old))
            with tempfile.TemporaryDirectory(prefix="cycle-mutant-") as temp:
                target=Path(temp)
                shutil.copytree(ROOT/"experiments",target/"experiments",
                                ignore=shutil.ignore_patterns("__pycache__","results"))
                (target/"docs").mkdir()
                shutil.copy2(ROOT/"docs/check_cycle_screening.py",target/"docs/check_cycle_screening.py")
                changed=source.replace(old,new)
                compile(changed,"mutated_core.py","exec")
                (target/"experiments/cycle_screening/core.py").write_text(changed,encoding="utf-8")
                proc=subprocess.run([sys.executable,"-B","-m","unittest",
                    "experiments.cycle_screening.test_c0.C0."+gate,"-v"],
                    cwd=target,text=True,capture_output=True,timeout=90)
                output=proc.stdout+proc.stderr
                # Errors/import failures are not detected mutants. Require assertion failure.
                caught=proc.returncode!=0 and "FAIL: "+gate in output and "AssertionError" in output and "ERROR:" not in output
                (args.output/(name+".log")).write_text(output,encoding="utf-8")
                report["mutants"].append(dict(name=name,gate=gate,caught=caught,
                    original_sha256=hashlib.sha256(source.encode()).hexdigest(),
                    mutated_sha256=hashlib.sha256(changed.encode()).hexdigest()))
                print(name,"caught" if caught else "SURVIVED OR INVALID")
    report["passed"]=report["passed"] and all(m["caught"] for m in report["mutants"])
    (args.output/"results.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    return 0 if report["passed"] else 1

if __name__=="__main__":
    raise SystemExit(main())

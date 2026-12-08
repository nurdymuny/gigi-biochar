"""Owned live C1 run. Baseline and named gates share exactly the same tests."""
import argparse, hashlib, io, json, platform, sys, unittest
from pathlib import Path
import numpy, scipy
from experiments.cycle_screening import core, test_c0
from . import test_c1
from .backends import Engine, GigiMaps

ROOT=Path(__file__).resolve().parents[2]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--binary",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--gate",help="One exact C0.test_name or C1.test_name, for mutation testing")
    args=ap.parse_args()
    out=args.output.resolve(); out.mkdir(parents=True,exist_ok=False)
    pinned=json.loads((ROOT/"experiments/cycle_screening/results/results.json").read_text())
    if not args.gate:
        for name,digest in pinned["sha256"].items():
            assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,("C0 changed",name)
    test_c1.RESULTS.clear(); test_c0.RESULTS.clear()
    report={"passed":False,"scope":"live synthetic C1; no fitted rates or laboratory validation",
            "binary_sha256":hashlib.sha256(args.binary.read_bytes()).hexdigest(),
            "versions":{"python":platform.python_version(),"numpy":numpy.__version__,"scipy":scipy.__version__},
            "gate":args.gate,"suites":[],"source_sha256":{}}
    for folder in ("experiments/cycle_screening","experiments/cycle_screening_c1"):
        for p in sorted((ROOT/folder).glob("*.py")):
            report["source_sha256"][p.relative_to(ROOT).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    report["protocol_sha256"]=hashlib.sha256((ROOT/"experiments/cycle_screening_c1/PROTOCOL.md").read_bytes()).hexdigest()
    reference=core.phase_map
    try:
        with Engine(args.binary,out/"live") as engine:
            catalog=engine.call("/v1/physics")
            assert {r["path"] for r in catalog["endpoints"]}=={"/v1/physics/forced-response","/v1/physics/response-trace"}
            maps=GigiMaps(engine); test_c1.ENGINE=engine; test_c1.MAPS=maps
            for label,case in (("C0",test_c0.C0),("C1",test_c1.C1)):
                if args.gate and args.gate.split(".")[0]!=label: continue
                if args.gate:
                    name=args.gate.split(".",1)[1]
                    assert name.startswith("test_") and hasattr(case,name),args.gate
                    suite=unittest.TestSuite([case(name)])
                else: suite=unittest.defaultTestLoader.loadTestsFromTestCase(case)
                original=test_c0.core
                stream=io.StringIO()
                try:
                    if label=="C0": test_c0.core=test_c1.clone_core()
                    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
                finally: test_c0.core=original
                text=stream.getvalue()
                (out/(label+".log")).write_text(text,encoding="utf-8")
                print(text,flush=True)
                report["suites"].append(dict(name=label,tests_run=result.testsRun,
                    failures=len(result.failures),errors=len(result.errors),passed=result.wasSuccessful()))
            assert core.phase_map is reference,"SciPy oracle was replaced"
            report["http_calls"]=engine.calls; report["phase_map_cache_hits"]=maps.cache_hits
            report["c0_results"]=test_c0.RESULTS; report["c1_results"]=test_c1.RESULTS
            expected=1 if args.gate else 23
            report["passed"]=sum(r["tests_run"] for r in report["suites"])==expected and all(r["passed"] for r in report["suites"])
    finally:
        (out/"results.json").write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({"passed":report["passed"],"http_calls":report.get("http_calls"),"suites":report["suites"]}),flush=True)
    return 0 if report["passed"] else 1

if __name__=="__main__": raise SystemExit(main())

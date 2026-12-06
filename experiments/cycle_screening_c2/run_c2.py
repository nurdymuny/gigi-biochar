"""Run C2 against an owned live engine and independent SQLite/SciPy baseline."""
import argparse,hashlib,io,json,platform,unittest
from pathlib import Path
import numpy,scipy
from . import core,test_c2
from .backends import Http,Gigi,SQLite
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--binary",type=Path,required=True); ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--gate"); ap.add_argument("--backend",choices=("both","gigi","sqlite"),default="both")
    args=ap.parse_args(); out=args.output.resolve(); out.mkdir(parents=True,exist_ok=False)
    freeze=json.loads((HERE/"freeze.json").read_text(encoding="utf-8"))
    for name,digest in freeze["sha256"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    report=dict(passed=False,scope="retrospective real-data C2; simulated evidence events; no cycle certificate",
        binary_sha256=hashlib.sha256(args.binary.read_bytes()).hexdigest(),backend=args.backend,gate=args.gate,
        versions=dict(python=platform.python_version(),numpy=numpy.__version__,scipy=scipy.__version__),
        source_sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.glob("*.py"))},
        frozen_inputs=freeze["sha256"])
    test_c2.RESULTS.clear(); test_c2.RESULTS.update(decisions={},predictions={})
    try:
        with Http(args.binary,out/"live") as engine:
            stores={}
            if args.backend in ("both","gigi"): stores["gigi"]=Gigi(engine)
            if args.backend in ("both","sqlite"): stores["sqlite"]=SQLite(out/"sqlite.db")
            test_c2.STORES=stores
            try:
                for store in stores.values():
                    for kind,rows in core.load().items(): store.load(kind,rows)
                if args.gate:
                    assert args.gate.startswith("test_") and hasattr(test_c2.C2,args.gate)
                    suite=unittest.TestSuite([test_c2.C2(args.gate)])
                else: suite=unittest.defaultTestLoader.loadTestsFromTestCase(test_c2.C2)
                stream=io.StringIO()
                result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
                (out/"tests.log").write_text(stream.getvalue(),encoding="utf-8")
                print(stream.getvalue(),flush=True)
                report.update(tests_run=result.testsRun,failures=len(result.failures),errors=len(result.errors),
                              http_calls=engine.calls,results=test_c2.RESULTS)
                report["passed"]=result.wasSuccessful() and result.testsRun==(1 if args.gate else 12)
                report["decision_metrics"]={}
                for key,scenarios in test_c2.RESULTS["decisions"].items():
                    counts=dict(candidate_decisions=0,unsupported_satisfied=0,missed_eligible=0,
                                incorrect_status=0,incorrect_fields=0,stale_revision=0)
                    for item in scenarios.values():
                        actual,expected=item["actual"],item["expected"]
                        counts["stale_revision"]+=actual["revision"]!=expected["revision"]
                        for name,e in expected["evidence"].items():
                            a=actual["evidence"][name]; counts["candidate_decisions"]+=1
                            counts["unsupported_satisfied"]+=a["status"]=="satisfied" and e["status"]!="satisfied"
                            counts["missed_eligible"]+=e["status"]=="satisfied" and a["status"]!="satisfied"
                            counts["incorrect_status"]+=a["status"]!=e["status"]
                            counts["incorrect_fields"]+=a["fields"]!=e["fields"]
                    report["decision_metrics"][key]=counts
            finally:
                for store in stores.values(): store.close()
    finally:
        (out/"results.json").write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({k:report[k] for k in ("passed","tests_run","failures","errors","http_calls")}),flush=True)
    return 0 if report["passed"] else 1
if __name__=="__main__": raise SystemExit(main())

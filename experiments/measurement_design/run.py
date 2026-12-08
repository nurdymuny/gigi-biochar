"""Owned live design benchmark, with an independent NumPy/SciPy design oracle."""
import argparse,hashlib,io,json,platform,unittest
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
import numpy,scipy
from experiments.cycle_screening_c1.backends import Engine
from . import test_design
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent
class DesignEngine(Engine):
    def send(self,body,expected=200,path="/v1/design/next-measurement"):
        req=Request(self.url+path,data=None if body is None else json.dumps(body,allow_nan=False).encode(),
                    headers={"Content-Type":"application/json","X-API-Key":self.key})
        try:
            with urlopen(req,timeout=120) as r: status,data=r.status,json.load(r)
        except HTTPError as r: status,data=r.code,json.load(r)
        self.calls+=1
        self.receipts.write(json.dumps(dict(sequence=self.calls,path=path,request=body,status=status,response=data),allow_nan=False)+"\n")
        self.receipts.flush()
        assert status==expected,(path,status,data)
        assert data!={"status":"ok"},"No execution evidence"
        return data
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--binary",type=Path,required=True); ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--gate")
    ap.add_argument("--engine-source",type=Path)
    args=ap.parse_args(); out=args.output.resolve(); out.mkdir(parents=True,exist_ok=False)
    freeze=json.loads((HERE/"freeze.json").read_text())
    for name,digest in freeze["sha256"].items(): assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    geometry_freeze=json.loads((HERE/"geometry_freeze.json").read_text())
    for name,digest in geometry_freeze["sha256"].items(): assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    report=dict(passed=False,gate=args.gate,binary_sha256=hashlib.sha256(args.binary.read_bytes()).hexdigest(),
        engine_source_sha256=hashlib.sha256(args.engine_source.read_bytes()).hexdigest() if args.engine_source else None,
        versions=dict(python=platform.python_version(),numpy=numpy.__version__,scipy=scipy.__version__),
        source_sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob("*.py")},
        freeze=freeze,geometry_freeze=geometry_freeze,scope="planted finite-model design benchmark; no new biochar calibration or laboratory assay savings")
    test_design.RESULTS.clear()
    try:
        with DesignEngine(args.binary,out/"live") as engine:
            catalog=engine.send(None,path="/v1/design")
            assert catalog["endpoints"][0]["path"]=="/v1/design/next-measurement"
            test_design.ENGINE=engine
            if args.gate:
                assert args.gate.startswith("test_") and hasattr(test_design.Gates,args.gate)
                suite=unittest.TestSuite([test_design.Gates(args.gate)])
            else: suite=unittest.defaultTestLoader.loadTestsFromTestCase(test_design.Gates)
            stream=io.StringIO(); result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
            (out/"tests.log").write_text(stream.getvalue(),encoding="utf-8")
            print(stream.getvalue(),flush=True)
            report.update(tests_run=result.testsRun,failures=len(result.failures),errors=len(result.errors),
                          http_calls=engine.calls,results=test_design.RESULTS)
            report["passed"]=result.wasSuccessful() and result.testsRun==(1 if args.gate else 15)
    finally:
        (out/"results.json").write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({k:report[k] for k in ("passed","tests_run","failures","errors","http_calls")}),flush=True)
    return 0 if report["passed"] else 1
if __name__=="__main__": raise SystemExit(main())

"""Verify the published C2 record without starting an engine."""
import hashlib,json,re,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def sha(data): return hashlib.sha256(data).hexdigest()
def main():
    folder=HERE/"evidence"
    manifest=json.loads((folder/"manifest.json").read_text())
    assert sha((folder/"raw_runs.zip").read_bytes())==manifest["archive_sha256"]
    freeze=json.loads((HERE/"freeze.json").read_text())
    for name,digest in freeze["sha256"].items():
        assert sha((ROOT/name).read_bytes())==digest,name
    with zipfile.ZipFile(folder/"raw_runs.zip") as z:
        assert len(z.namelist())==len(set(z.namelist()))
        assert set(z.namelist())==set(manifest["members"])
        for name,digest in manifest["members"].items():
            assert sha(z.read(name))==digest,name
        def read(name): return json.loads(z.read(name))
        final=read("native_mutants/restored/results.json")
        assert final==json.loads((folder/"results.json").read_text())
        assert final["passed"] and (final["tests_run"],final["failures"],final["errors"])==(12,0,0)
        assert final["backend"]=="both" and final["http_calls"]==80
        calls=[json.loads(line) for line in z.read("native_mutants/restored/live/http_receipts.jsonl").splitlines()]
        assert len(calls)==80 and [r["sequence"] for r in calls]==list(range(1,81))
        for name,digest in final["source_sha256"].items():
            assert sha((ROOT/name).read_bytes())==digest,name
        for backend in ("gigi","sqlite"):
            m=final["decision_metrics"][backend]
            assert m["candidate_decisions"]==103
            assert all(value==0 for key,value in m.items() if key!="candidate_decisions")
        assert final["results"]["decisions"]["gigi"]==final["results"]["decisions"]["sqlite"]
        gp=final["results"]["predictions"]["gigi"]; sp=final["results"]["predictions"]["sqlite"]
        assert len(gp)==len(sp)==6
        for a,b in zip(gp,sp):
            assert a["material"]==b["material"] and a["model"]==b["model"]
            assert a["times_h"]==[8.,12.,24.,48.,72.]
            assert max(abs(x-y) for x,y in zip(a["predicted"],b["predicted"]))<1e-8
        for prefix,count in (("python_mutants",12),("native_mutants",3)):
            report=read(prefix+"/results.json")
            assert report["passed"] and len(report["mutants"])==count
            assert len({r["name"] for r in report["mutants"]})==count
            for m in report["mutants"]:
                assert m["caught"]
                r=read(prefix+"/"+m["name"]+"/results.json")
                assert (r["tests_run"],r["failures"],r["errors"])==(1,1,0) and not r["passed"]
                if prefix=="native_mutants": assert r["binary_sha256"]==m["binary_sha256"]
            if prefix=="native_mutants":
                assert report["source_restored"] and final["binary_sha256"]==report["restored_binary_sha256"]
                assert report["source_sha256"]==manifest["native_sudoku_working_bytes_sha256"]
        c0=read("c0_replay/results.json")
        assert c0["passed"] and c0["tests"]==12 and len(c0["mutants"])==9 and all(m["caught"] for m in c0["mutants"])
        c1=read("c1_replay/results.json")
        assert c1["passed"] and sum(s["tests_run"] for s in c1["suites"])==23
        for name,digest in c0["sha256"].items(): assert sha((ROOT/name).read_bytes())==digest,name
        log=z.read("engine/all-targets.log").decode()
        blocks=re.findall(r"test result: ok[.] (\d+) passed; (\d+) failed; (\d+) ignored;",log)
        totals=dict(passed=sum(int(x[0]) for x in blocks),failed=sum(int(x[1]) for x in blocks),
                    ignored=sum(int(x[2]) for x in blocks),targets=len(blocks))
        assert totals==manifest["rust_regression"] and totals["failed"]==0 and totals["targets"]>=200
        assert "test result: FAILED" not in log and "could not compile" not in log
    assert sha((ROOT/"benchmarks/package_benchmark/frozen_v2/manifest.json").read_bytes())==manifest["package_benchmark_manifest_sha256"]
    print("Verified C2: 12 paired tests; 103 candidate decisions/backend; 15 source mutants; unchanged C0/C1 replay and source hashes.")
if __name__=="__main__": main()

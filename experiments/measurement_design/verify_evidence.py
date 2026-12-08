"""Verify frozen inputs, raw HTTP receipts, compiled mutations and independent scores."""
import hashlib,json,re,zipfile
from pathlib import Path
from .reference import Reference
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    manifest=json.loads((HERE/"evidence_manifest.json").read_text())
    assert sha((HERE/"evidence.zip").read_bytes())==manifest["archive_sha256"]
    for filename in ["freeze.json","geometry_freeze.json"]:
        for name,digest in json.loads((HERE/filename).read_text())["sha256"].items():
            assert sha((ROOT/name).read_bytes())==digest,name
    for name,digest in manifest["source_sha256"].items():assert sha((ROOT/name).read_bytes())==digest,name
    with zipfile.ZipFile(HERE/"evidence.zip") as z:
        assert len(z.namelist())==len(set(z.namelist()))
        assert set(z.namelist())==set(manifest["members"])
        for name,digest in manifest["members"].items():assert sha(z.read(name))==digest,name
        def read(name):return json.loads(z.read(name))
        final=read("final/results.json")
        assert final==json.loads((HERE/"results/results.json").read_text())
        assert final["passed"] and (final["tests_run"],final["failures"],final["errors"])==(15,0,0)
        for name,digest in final["source_sha256"].items():assert sha((ROOT/name).read_bytes())==digest,name
        calls=[json.loads(s) for s in z.read("final/live/http_receipts.jsonl").splitlines()]
        assert len(calls)==final["http_calls"]==48
        assert [r["sequence"] for r in calls]==list(range(1,49))
        cases=json.loads((HERE/"cases.json").read_text()); scored=final["results"]["comparison"]
        assert len(scored)==len(cases)==14
        for case,row in zip(cases,scored):
            assert row["name"]==case["name"]
            ref=Reference(case["request"]);target=case.get("heldout_release_72h")
            plans=dict(gigi=ref.exhaustive(),exhaustive=ref.exhaustive(),geometry=ref.geometry(),
                       greedy=ref.greedy(),strong=ref.strong())
            expected={k:ref.metrics(p,target) for k,p in plans.items()}; expected["uniform"]=ref.uniform(target)
            for method,value in expected.items():
                for key,v in value.items():
                    if isinstance(v,(int,float)):
                        assert abs(row[method][key]-v)<1e-10,(row["name"],method,key)
                    else:assert row[method][key]==v
        m=read("mutations/results.json")
        assert m["passed"] and m["source_restored"] and m["restored_passed"] and len(m["mutants"])==10
        assert len({r["mutated_source_sha256"] for r in m["mutants"]})==10
        assert m["source_sha256"]==final["engine_source_sha256"]==manifest["native_planner_sha256"]
        assert sum(len(r["tests"]) for r in m["mutants"])==11
        for mutant in m["mutants"]:
            for t in mutant["tests"]:
                r=read("mutations/"+t["run"]+"/results.json")
                assert t["caught"] and not r["passed"] and (r["tests_run"],r["failures"],r["errors"])==(1,1,0)
                assert r["binary_sha256"]==mutant["binary_sha256"]
                receipts=[json.loads(s) for s in z.read("mutations/"+t["run"]+"/live/http_receipts.jsonl").splitlines()]
                assert all(c["status"]==200 and "error" not in c["response"] for c in receipts)
                log=z.read("mutations/"+t["run"]+"/tests.log").decode()
                assert "AssertionError" in log and "ERROR:" not in log
        restored=read("mutations/restored/results.json")
        assert restored["passed"] and restored["binary_sha256"]==m["restored_binary_sha256"]
        c0=read("c0/results.json"); assert c0["passed"] and c0["tests"]==12
        assert len(c0["mutants"])==9 and all(r["caught"] for r in c0["mutants"])
        for name,digest in c0["sha256"].items():assert sha((ROOT/name).read_bytes())==digest,name
        c1=read("c1/results.json");assert c1["passed"] and sum(r["tests_run"] for r in c1["suites"])==23
        c2=read("c2/results.json");assert c2["passed"] and c2["tests_run"]==12 and c2["backend"]=="both"
        assert c1["binary_sha256"]==c2["binary_sha256"]==final["binary_sha256"]
        for name,digest in c2["frozen_inputs"].items():assert sha((ROOT/name).read_bytes())==digest,name
        log=z.read("engine/all-targets.log").decode()
        blocks=re.findall(r"test result: ok[.] (\d+) passed; (\d+) failed; (\d+) ignored;",log)
        totals=dict(passed=sum(int(r[0]) for r in blocks),failed=sum(int(r[1]) for r in blocks),
                    ignored=sum(int(r[2]) for r in blocks),targets=len(blocks))
        assert totals==manifest["rust_regression"] and totals["targets"]>=200 and totals["failed"]==0
        assert "test result: FAILED" not in log and "could not compile" not in log
        assert read("math-review.json")["passed"]
    assert sha((ROOT/"benchmarks/package_benchmark/frozen_v2/manifest.json").read_bytes())==manifest["package_benchmark_manifest_sha256"]
    print("Verified: 14 paired designs; 15 live gates; 10 compiled removals/11 assertion failures; C0-C2 replay; frozen source hashes.")
if __name__=="__main__":main()

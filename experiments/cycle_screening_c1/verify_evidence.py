"""Verify recorded C1 evidence and source fingerprints without running an engine."""
import hashlib, json, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent

def digest(data):
    return hashlib.sha256(data).hexdigest()

def main():
    evidence = HERE / "evidence"
    manifest = json.loads((evidence / "manifest.json").read_text())
    archive = evidence / "raw_runs.zip"
    assert digest(archive.read_bytes()) == manifest["archive_sha256"]
    with zipfile.ZipFile(archive) as z:
        assert len(z.namelist()) == len(set(z.namelist()))
        assert set(z.namelist()) == set(manifest["members"])
        for name, expected in manifest["members"].items():
            assert not name.startswith("/") and ".." not in Path(name).parts
            assert digest(z.read(name)) == expected, name
        def read(name):
            return json.loads(z.read(name))
        final = read("final/results.json")
        initial = read("initial/results.json")
        restored = read("native_mutants/restored/results.json")
        assert initial["passed"] and sum(s["tests_run"] for s in initial["suites"]) == 21
        assert restored["passed"] and sum(s["tests_run"] for s in restored["suites"]) == 22
        assert final == json.loads((evidence / "results.json").read_text())
        assert final["passed"] and final["http_calls"] == 470
        assert [(s["name"], s["tests_run"], s["failures"], s["errors"]) for s in final["suites"]] == [
            ("C0", 12, 0, 0), ("C1", 11, 0, 0)]
        receipts = [json.loads(line) for line in z.read("final/live/http_receipts.jsonl").splitlines()]
        assert len(receipts) == final["http_calls"]
        assert [r["sequence"] for r in receipts] == list(range(1, 471))
        assert {r["path"] for r in receipts} == {
            "/v1/physics", "/v1/physics/forced-response", "/v1/physics/response-trace"}
        for name, expected in final["source_sha256"].items():
            assert digest((ROOT / name).read_bytes()) == expected, name
        for name, expected in json.loads((HERE / "freeze_v2.json").read_text())["sha256"].items():
            assert digest((ROOT / name).read_bytes()) == expected, name
        c0 = read("c0_replay/results.json")
        assert c0["passed"] and c0["tests"] == 12 and len(c0["mutants"]) == 9
        assert all(m["caught"] for m in c0["mutants"])
        for name, expected in c0["sha256"].items():
            assert digest((ROOT / name).read_bytes()) == expected, name
        for m in c0["mutants"]:
            log = z.read("c0_replay/" + m["name"] + ".log").decode()
            assert "Ran 1 test" in log and "FAILED (failures=1)" in log, m["name"]
        for prefix, count in (("workflow_final", 10), ("native_mutants", 7)):
            report = read(prefix + "/results.json")
            assert report["passed"] and len(report["mutants"]) == count
            assert len({m["name"] for m in report["mutants"]}) == count
            for mutant in report["mutants"]:
                assert mutant["caught"], mutant["name"]
                result = read(prefix + "/" + mutant["name"] + "/results.json")
                assert not result["passed"] and len(result["suites"]) == 1
                suite = result["suites"][0]
                assert (suite["tests_run"], suite["failures"], suite["errors"]) == (1, 1, 0)
                if prefix == "native_mutants":
                    assert result["binary_sha256"] == mutant["binary_sha256"]
                    assert mutant["binary_sha256"] != report["baseline_binary_sha256"]
            if prefix == "native_mutants":
                assert report["source_restored"] and report["restored_passed"]
                assert report["source_sha256"] == manifest["engine_response_working_bytes_sha256"]
                assert final["binary_sha256"] == report["restored_binary_sha256"]
        paired = final["c1_results"]["paired_faults"]
        assert len(paired["corrupt"]) == 7 and len(paired["valid"]) == 2
        assert all(r["gigi"]["refused"] and r["scipy"]["refused"] for r in paired["corrupt"])
        assert all(r["gigi_accepted"] and r["scipy_accepted"] for r in paired["valid"])
        cycles = final["c1_results"]["48_cycles"]
        assert max(cycles["max_abs_yield_error_mg"].values()) < 1e-9
        assert len(cycles["paired_noise_counts"]) == 2
        assert all(r == {"correct":128,"wrong":0,"unresolved":0} for r in cycles["paired_noise_counts"].values())
        native = final["c1_results"]["native_alias_and_transport"]
        assert native["near_alias"]["status"] == "unresolved"
        assert native["transport"]["pools"] == 0
        log = z.read("engine/all-targets.log").decode()
        blocks = re.findall(r"test result: ok[.] (\d+) passed; (\d+) failed; (\d+) ignored;", log)
        totals = dict(passed=sum(int(b[0]) for b in blocks),
                      failed=sum(int(b[1]) for b in blocks),
                      ignored=sum(int(b[2]) for b in blocks), targets=len(blocks))
        assert totals == manifest["rust_regression"] and totals["failed"] == 0 and totals["targets"] >= 200
        assert "test result: FAILED" not in log and "could not compile" not in log
    frozen = ROOT / "benchmarks/package_benchmark/frozen_v2/manifest.json"
    assert digest(frozen.read_bytes()) == manifest["unchanged_package_benchmark_manifest_sha256"]
    print("Verified: source fingerprints, 23 live checks, 470 HTTP receipts, 26 caught mutations, paired decisions and Rust regression.")

if __name__ == "__main__":
    main()

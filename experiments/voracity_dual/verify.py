"""Replay V2 and missing comparators; independently refit and check evidence."""
import json
from pathlib import Path
import numpy as np
from .run import HERE, METHODS, effective_freeze, fingerprints, invoke, score, sha, summarize
from .reference import backward, swaps
from .algorithm import solve
from ..voracity_search.verify import load_cases


def main():
    freeze=effective_freeze()
    for key,value in fingerprints().items():
        assert freeze[key]==value, f"changed frozen {key}"
    manifest=json.loads((HERE/"evidence_manifest.json").read_text(encoding="utf-8"))
    for name,expected in manifest["files"].items():
        assert sha(HERE/name)==expected,name
    data=json.loads((HERE/"evidence/frame-bound-140/results.json").read_text(encoding="utf-8"))
    assert data["freeze_sha256"]==sha(HERE/"freeze.json")
    rows={r["name"]:r for r in data["rows"]}
    assert len(rows)==140
    for case in load_cases():
        original=rows[case.name]["methods"]
        for method in METHODS:
            actual=score(case,invoke(case.problem,method),method)
            expected=original[method]
            assert actual["available"]==expected["available"]
            if actual["available"]:
                assert actual["selected"]==expected["selected"],(case.name,method)
                for field in ("observed_loss","clean_error","recall","precision"):
                    np.testing.assert_allclose(actual[field],expected[field],rtol=1e-8,atol=1e-10)
        reference_support,value,_=backward(case.problem)
        assert list(reference_support)==original["backward"]["selected"],case.name
        np.testing.assert_allclose(value[0],original["backward"]["observed_loss"],atol=1e-10)
        for start,method in (("forward","forward_swap"),("hybrid","v2")):
            support,value=swaps(case.problem,original[start]["selected"])
            assert list(support)==original[method]["selected"],(case.name,method)
            np.testing.assert_allclose(value[0],original[method]["observed_loss"],atol=1e-10)
        assert original["v2"]["observed_loss"] <= original["forward"]["observed_loss"]+1e-10
    recalculated=summarize(data["rows"])
    assert recalculated==data["summary"]
    assert recalculated["methods"]["v2"]["exact_support_count"]==140
    assert recalculated["methods"]["forward_swap"]["exact_support_count"]==138
    removals=HERE/"evidence/frame-bound-mutations"
    mutation=json.loads((removals/"summary.json").read_text(encoding="utf-8"))
    assert mutation["removals_caught"]==9
    assert mutation["original_untouched"]
    for record in mutation["records"]:
        assert record["expected_result_observed"]
        log=(removals/(record["name"]+".txt")).read_text(encoding="utf-8")
        if record["gate"]:
            assert "Ran 1 test" in log and "FAILED (failures=1)" in log and "ERROR:" not in log
        else:
            assert "Ran 14 tests" in log and "\nOK" in log
            assert record["source_sha256"]==sha(HERE/"algorithm.py")
    print("Verified 140 unchanged inputs, 1120 method outcomes, independent backward/swap policies, and 9 actual removal failures.")


if __name__=="__main__":
    main()

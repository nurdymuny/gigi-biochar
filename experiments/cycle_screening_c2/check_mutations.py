"""Actual Python source edits; run shared removals independently against both backends."""
import argparse,hashlib,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SHARED=[
 ("holdout","core.py",'r["time_h"] <= 6.0','True',"test_training_isolation"),
 ("signed_uptake","core.py","return float(q)","return max(0.,float(q))","test_signed_isotherms"),
 ("units","core.py","q=q/1000.","q=q","test_units"),
 ("study_scope","core.py",'if r["study"] != "wang_2021" or r["quantity"] != "uptake_2h":',"if False:","test_scope"),
 ("latest_revision","core.py","return max(revisions)","return min(revisions)","test_withdraw_restore"),
]
SQL=[
 ("sql_missing","backends.py","IS NULL THEN 'unmeasured'","IS NULL THEN 'failed'","test_missing"),
 ("sql_failure_precedence","backends.py","WHEN ({failures}) THEN 'failed' WHEN ({missing}) THEN 'unmeasured'",
  "WHEN ({missing}) THEN 'unmeasured' WHEN ({failures}) THEN 'failed'","test_failure_precedence")
]
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--binary",type=Path,required=True); ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args(); out=args.output.resolve(); out.mkdir(parents=True,exist_ok=False)
    report=dict(passed=False,scope="shared Python or SQL mutations, not Rust",mutants=[])
    cases=[(m,b) for m in SHARED for b in ("gigi","sqlite")]+[(m,"sqlite") for m in SQL]
    for (name,file,old,new,gate),backend in cases:
        label=name+"_"+backend
        with tempfile.TemporaryDirectory(prefix="c2-mutant-") as temp:
            root=Path(temp)
            for folder in ("cycle_screening","cycle_screening_c1","cycle_screening_c2"):
                shutil.copytree(ROOT/"experiments"/folder,root/"experiments"/folder,
                    ignore=shutil.ignore_patterns("__pycache__","evidence","results","engine_evidence"))
            (root/"data/processed").mkdir(parents=True)
            for name2 in ("wang_kinetics.json","isotherm_records.json","capture_records.json"):
                shutil.copy2(ROOT/"data/processed"/name2,root/"data/processed"/name2)
            source=root/"experiments/cycle_screening_c2"/file
            original=source.read_text(encoding="utf-8"); assert original.count(old)==1,(label,original.count(old))
            changed=original.replace(old,new); compile(changed,str(source),"exec")
            source.write_text(changed,encoding="utf-8")
            with (out/(label+".log")).open("w",encoding="utf-8") as log:
                p=subprocess.run([sys.executable,"-B","-m","experiments.cycle_screening_c2.run_c2",
                    "--binary",str(args.binary.resolve()),"--output",str(out/label),"--backend",backend,"--gate",gate],
                    cwd=root,env=dict(os.environ,PYTHONPATH=str(root)),stdout=log,stderr=subprocess.STDOUT,timeout=240)
            path=out/label/"results.json"; result=json.loads(path.read_text()) if path.exists() else {}
            caught=p.returncode==1 and (result.get("tests_run"),result.get("failures"),result.get("errors"))==(1,1,0)
            report["mutants"].append(dict(name=label,gate=gate,backend=backend,caught=caught,
                source_original_sha256=hashlib.sha256(original.encode()).hexdigest(),
                source_mutated_sha256=hashlib.sha256(changed.encode()).hexdigest()))
            (out/"results.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
            print(label,"CAUGHT" if caught else "SURVIVED OR INVALID",flush=True)
            assert caught,label
    report["passed"]=len(report["mutants"])==12 and all(m["caught"] for m in report["mutants"])
    (out/"results.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__": main()

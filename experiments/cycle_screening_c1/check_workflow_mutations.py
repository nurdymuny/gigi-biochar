"""Ten actual shared-workflow/adapter edits, each scored against a fresh live engine."""
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
MUTANTS=[
 ("long_request_carry","backends.py",'                x=np.asarray(r["samples"][-1]["state"])','                x=initial.copy()',"C1.test_chunked_adapter_carry"),
 ("batch_request_carry","backends.py",'        x=np.asarray(r["samples"][-1]["state"])\n        chunks.append','        x=np.zeros(len(phases[0].b))\n        chunks.append',"C1.test_direct_cycles_and_noise"),
 ("shared_anchor_guard","core.py","if np.max(np.abs(P @ X - Z)) > tolerance:","if False:","C0.test_shared_state_alignment_and_refusal"),
 ("state_alignment","core.py","return Phase(P.T @ p.A @ P, P.T @ p.b, p.e @ P, p.dwell)","return p","C0.test_shared_state_alignment_and_refusal"),
 ("real_clock_adapter","backends.py","q=core.Phase(p.A,feed,p.e,duration)","q=core.Phase(p.A,feed,p.e,1.)","C0.test_finite_service_life_uses_physical_clock"),
 ("forcing_adapter","backends.py","c,d=propagate(np.zeros(n),p.b)","c,d=propagate(np.zeros(n),np.zeros(n))","C0.test_affine_order_includes_forcing"),
 ("routed_feed","core.py","return float(dynamic + geometric - boundary)","return float(geometric - boundary)","C1.test_trace_real_time_and_routed_feed"),
 ("tracer_conditioning","core.py",'if model["transport_cells"] != tracer_cells:',"if False:","C1.test_aliased_and_transport_decisions"),
 ("ambiguity_preservation","core.py",'counts = {candidates[name]["pools"] for name in accepted}',
  'accepted = sorted(accepted, key=lambda name: scores[name])[:1]\n    counts = {candidates[name]["pools"] for name in accepted}',
  "C1.test_aliased_and_transport_decisions"),
 ("finite_settling","core.py","x = M @ x","x = x * max(abs(np.linalg.eigvals(M)))","C0.test_spectral_proxy_is_not_finite_settling"),
]
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--binary",type=Path,required=True); ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args(); out=args.output.resolve(); out.mkdir(parents=True,exist_ok=False)
    report={"passed":False,"mutants":[],"scope":"Python workflow/transport mutations, not native engine mutations"}
    for name,file,old,new,gate in MUTANTS:
        with tempfile.TemporaryDirectory(prefix="c1-workflow-mutant-") as temp:
            root=Path(temp).resolve()
            assert root.parent==Path(tempfile.gettempdir()).resolve()
            for folder in ("cycle_screening","cycle_screening_c1"):
                dest=root/"experiments"/folder; dest.mkdir(parents=True)
                for p in (ROOT/"experiments"/folder).glob("*.py"): shutil.copy2(p,dest/p.name)
            (root/"docs").mkdir()
            shutil.copy2(ROOT/"docs/check_cycle_screening.py",root/"docs/check_cycle_screening.py")
            (root/"experiments/cycle_screening/results").mkdir()
            shutil.copy2(ROOT/"experiments/cycle_screening/results/results.json",root/"experiments/cycle_screening/results/results.json")
            shutil.copy2(ROOT/"experiments/cycle_screening_c1/PROTOCOL.md",root/"experiments/cycle_screening_c1/PROTOCOL.md")
            source=root/"experiments"/("cycle_screening" if file=="core.py" else "cycle_screening_c1")/file
            original=source.read_text(encoding="utf-8"); assert original.count(old)==1,(name,original.count(old))
            mutated=original.replace(old,new); compile(mutated,str(source),"exec")
            source.write_text(mutated,encoding="utf-8")
            env=dict(os.environ,PYTHONPATH=str(root))
            with (out/(name+".log")).open("w",encoding="utf-8") as log:
                proc=subprocess.run([sys.executable,"-B","-m","experiments.cycle_screening_c1.run_c1",
                    "--binary",str(args.binary.resolve()),"--output",str(out/name),"--gate",gate],
                    cwd=root,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=300)
            path=out/name/"results.json"; receipt=json.loads(path.read_text()) if path.exists() else {}
            suites=receipt.get("suites",[])
            caught=proc.returncode==1 and len(suites)==1 and suites[0]["tests_run"]==1 and suites[0]["failures"]==1 and suites[0]["errors"]==0
            report["mutants"].append(dict(name=name,gate=gate,caught=caught,
                original_source_sha256=hashlib.sha256(original.encode()).hexdigest(),
                mutated_source_sha256=hashlib.sha256(mutated.encode()).hexdigest(),
                http_calls=receipt.get("http_calls")))
            (out/"results.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
            print(name,"CAUGHT" if caught else "SURVIVED OR INVALID",flush=True)
            if not caught: raise RuntimeError("Named assertion failure required: "+name)
    report["passed"]=len(report["mutants"])==10 and all(m["caught"] for m in report["mutants"])
    (out/"results.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__": main()

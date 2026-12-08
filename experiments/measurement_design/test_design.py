"""Live gates for the native planner; all named tests are reused for mutations."""
import copy,json,unittest
from pathlib import Path
import numpy as np
from .fixtures import xor
from .reference import Reference
ENGINE=None
RESULTS={}
HERE=Path(__file__).resolve().parent

class Gates(unittest.TestCase):
    def call(self,q): return ENGINE.send(q)
    def ids(self,r): return [e["id"] for e in r["recommended_batch"]]
    def test_joint_search(self):
        r=self.call(xor())
        self.assertEqual(self.ids(r),["x_calibration","y_response"])
        self.assertGreater(r["expected_model_information_bits"],.5)
    def test_model_not_nuisance(self):
        q=xor(); q["experiments"]=q["experiments"][:1]
        r=self.call(q); self.assertEqual(r["status"],"unresolved"); self.assertEqual(self.ids(r),[])
    def test_budget(self):
        q=xor(); q["experiments"][2]["cost"]=3
        q["experiments"][2]["likelihoods"]=[[1,0],[1,0],[0,1],[0,1]]
        r=self.call(q); self.assertEqual(self.ids(r),["x_calibration","y_response"])
        self.assertEqual(r["recommended_cost"],2)
    def test_availability(self):
        q=xor(); e=q["experiments"][2]; e["available"]=False; e["unavailable_reason"]="not available"
        e["likelihoods"]=[[1,0],[1,0],[0,1],[0,1]]
        r=self.call(q); self.assertEqual(self.ids(r),["x_calibration","y_response"])
    def test_posterior(self):
        q=xor(); q["observations"]=[dict(experiment_id="z_decoy",outcome="high")]
        r=self.call(q); ref=Reference(q)
        self.assertAlmostEqual(r["posterior_models"]["B"],.7,places=12)
        np.testing.assert_allclose([p["weight"] for p in r["posterior_particles"]],ref.weights,atol=1e-12)
        self.assertEqual(self.ids(r),list(ref.exhaustive()))
        self.assertEqual(r["spent_cost"],1)
        self.assertIn(dict(id="z_decoy",reason="already_observed",detail=None),r["excluded"])
    def test_floor(self):
        q=xor(); q["min_information_bits"]=.9
        r=self.call(q); self.assertEqual(r["status"],"unresolved"); self.assertEqual(self.ids(r),[])
        self.assertGreater(r["expected_model_information_bits"],.5)
    def test_surprise(self):
        q=xor(); q["min_predictive_probability"]=1e-6
        q["experiments"][2]["likelihoods"]=[[1e-9,1-1e-9],[1e-9,1-1e-9],[0,1],[0,1]]
        q["observations"]=[dict(experiment_id="z_decoy",outcome="low")]
        r=self.call(q); self.assertEqual(r["status"],"unsupported_observation"); self.assertEqual(self.ids(r),[])
        self.assertEqual(r["posterior_models"]["A"],.5)
    def test_missing(self):
        q=xor(); q["experiments"][1]["likelihoods"]=None
        r=self.call(q); self.assertEqual(self.ids(r),["z_decoy"])
        self.assertIn(dict(id="y_response",reason="predictive_evidence_unmeasured",detail=None),r["excluded"])
    def test_refusals(self):
        q=xor(); q["budegt"]=2
        self.assertIn("unknown field",ENGINE.send(q,expected=422)["error"])
        q=xor(); q["experiments"][0]["likelihoods"][0][0]=.5
        self.assertIn("summing to one",ENGINE.send(q,expected=422)["error"])
        q=xor(); q["observations"]=[dict(experiment_id="z_decoy",outcome="high")]*2
        self.assertIn("repeat",ENGINE.send(q,expected=422)["error"])
        q=xor(); e=copy.deepcopy(q["experiments"][2])
        q["experiments"]=[dict(e,id=f"e{i:02}") for i in range(24)]; q["budget"]=4; q["max_batch_size"]=4
        self.assertIn("search exceeds",ENGINE.send(q,expected=422)["error"])
    def test_no_budget(self):
        q=xor(); q["budget"]=0
        r=self.call(q); self.assertEqual(r["status"],"unresolved")
        self.assertEqual(r["reason"],"no supported affordable unobserved batch")
    def test_benchmark(self):
        results=[]
        cases=json.loads((HERE/"cases.json").read_text(encoding="utf-8")); self.assertEqual(len(cases),14)
        for case in cases:
            q=case["request"]; r=self.call(q); ref=Reference(q); oracle=ref.exhaustive()
            chosen=self.ids(r)
            self.assertEqual(chosen,list(oracle),case["name"])
            self.assertAlmostEqual(r["expected_model_information_bits"],ref.gain(oracle),places=10,msg=case["name"])
            self.assertLessEqual(ref.cost(chosen),ref.remaining)
            target=case.get("heldout_release_72h")
            gq=copy.deepcopy(q); gq["strategy"]="voracity"
            gr=self.call(gq); geometry=self.ids(gr)
            self.assertEqual(geometry,list(ref.geometry()),case["name"])
            self.assertAlmostEqual(gr["geometry"]["spread"],ref.spread(geometry),places=10,msg=case["name"])
            results.append(dict(name=case["name"],gigi=ref.metrics(chosen,target),
                geometry=ref.metrics(geometry,target),geometry_native=gr,
                greedy=ref.metrics(ref.greedy(),target),strong=ref.metrics(ref.strong(),target),
                exhaustive=ref.metrics(oracle,target),uniform=ref.uniform(target),
                native=r))
        RESULTS["comparison"]=results

    def test_geometry_joint(self):
        q=xor(); q["strategy"]="voracity"
        r=self.call(q)
        self.assertEqual(self.ids(r),["x_calibration","y_response"])
        self.assertAlmostEqual(r["geometry"]["spread"],.5*(1-2*np.sqrt(.095*.905)),places=12)
    def test_geometry_objective(self):
        q=xor(); q.update(strategy="voracity",budget=1,max_batch_size=1)
        a=copy.deepcopy(q["experiments"][0]); a.update(id="a_information",likelihoods=[[.8,.2],[.8,.2],[.2,.8],[.2,.8]])
        b=copy.deepcopy(a); b.update(id="b_geometry",outcomes=["ambiguous","A","B"],
            likelihoods=[[.76,.24,0],[.76,.24,0],[.76,0,.24],[.76,0,.24]])
        q["experiments"]=[a,b]
        r=self.call(q); self.assertEqual(self.ids(r),["b_geometry"])
        self.assertAlmostEqual(r["geometry"]["spread"],.12,places=12)
        self.assertAlmostEqual(r["expected_model_information_bits"],.24,places=12)
        q["strategy"]="exhaustive_information"
        self.assertEqual(self.ids(self.call(q)),["a_information"])
    def test_geometry_nuisance(self):
        q=xor(); q.update(strategy="voracity"); q["experiments"]=q["experiments"][:1]
        r=self.call(q); self.assertEqual(self.ids(r),[])
        self.assertAlmostEqual(r["geometry"]["spread"],0,places=12)
    def test_geometry_online(self):
        q=xor(); q.update(strategy="voracity",max_batch_size=1)
        q["experiments"][0]["likelihoods"]=[[1,0],[0,1],[1,0],[0,1]]
        q["experiments"][1].update(id="left",likelihoods=[[.95,.05],[.5,.5],[.05,.95],[.5,.5]])
        q["experiments"][2].update(id="right",likelihoods=[[.5,.5],[.95,.05],[.5,.5],[.05,.95]])
        records=[]
        for outcome,expected in [("low","left"),("high","right")]:
            q["observations"]=[dict(experiment_id="x_calibration",outcome=outcome)]
            r=self.call(q)
            self.assertEqual(self.ids(r),[expected])
            self.assertAlmostEqual(r["geometry"]["spread"],.5-np.sqrt(.95*.05),places=12)
            self.assertEqual(self.ids(r),list(Reference(q).geometry()))
            records.append(dict(outcome=outcome,response=r))
        RESULTS["online_branches"]=records

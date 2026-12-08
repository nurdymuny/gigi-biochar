"""Source-derived C2 oracles; named gates are identical in baseline and mutations."""
import copy, unittest
import numpy as np
from . import core
STORES={}
RESULTS={"decisions":{},"predictions":{}}
UPTAKE=[("q","ge",8.),("support","ge",1.)]
RELEASE=UPTAKE+[("release","le",.1)]

class C2(unittest.TestCase):
    def setUp(self):
        self.data=core.load()
        self.events=core.events(self.data)
        self.name=self._testMethodName.removeprefix("test_")
    def expected(self,stage="initial",release=False):
        out={}
        for r in self.data["wang"]:
            if r["time_h"]!=2.: continue
            key=r["material"]; q="satisfied" if r["q_mean_mg_g"]>=8 else "failed"
            support="satisfied"
            if key=="La-BC" and stage=="hidden": q="unmeasured"
            if key=="La-BC" and stage=="withdrawn": support="unmeasured"
            fields=dict(q=q,support=support)
            if release: fields["release"]="unmeasured"
            state="failed" if "failed" in fields.values() else ("unmeasured" if "unmeasured" in fields.values() else "satisfied")
            out[key]=dict(status=state,fields=fields)
        if stage=="scope":
            out["padilla_capacity"]=dict(status="unmeasured",fields=dict(q="unmeasured",support="satisfied"))
        states=[r["status"] for r in out.values()]
        verdict="sat" if "satisfied" in states else ("unknown" if "unmeasured" in states else "unsat")
        return dict(verdict=verdict,evidence=out)
    def check(self,key,store,expected,constraints=UPTAKE,revision=1):
        actual=store.decide(self.name,constraints)
        expected={**expected,"revision":revision}
        self.assertEqual(actual,expected)
        RESULTS["decisions"].setdefault(key,{})[self.name+"_"+str(revision)]=dict(actual=actual,expected=expected)
        return actual
    def stage(self,stage,release=False):
        for key,store in STORES.items():
            store.put(self.name,1,core.normalize(self.events[stage]))
            self.check(key,store,self.expected(stage,release),RELEASE if release else UPTAKE)
    def test_roundtrip(self):
        for key,store in STORES.items():
            for kind,rows in self.data.items():
                self.assertEqual(store.raw(kind),sorted(rows,key=lambda r:r["id"]))
    def test_predictions(self):
        for key,store in STORES.items():
            rows=store.raw("wang"); report=[]
            for material in sorted(set(r["material"] for r in rows)):
                series=[r for r in rows if r["material"]==material]
                model=core.fit(series)
                late=sorted([r for r in series if r["time_h"]>6.],key=lambda r:r["time_h"])
                times=[r["time_h"] for r in late]
                values=store.predict(model,times); reference=core.reference(model,times)
                np.testing.assert_allclose(values,reference,atol=1e-8,rtol=1e-9)
                truth=np.array([r["q_mean_mg_g"] for r in late])
                baseline=next(r["q_mean_mg_g"] for r in series if r["time_h"]==6.)
                error=values-truth
                report.append(dict(material=material,model=model,times_h=times,observed=truth.tolist(),
                    predicted=values.tolist(),carry_forward=baseline,
                    mae=float(np.mean(abs(error))),rmse=float(np.sqrt(np.mean(error**2))),
                    carry_forward_mae=float(np.mean(abs(baseline-truth))),
                    max_reference_difference=float(max(abs(values-reference)))))
            RESULTS["predictions"][key]=report
    def test_training_isolation(self):
        for key,store in STORES.items():
            rows=[r for r in store.raw("wang") if r["material"]=="Al-BC"]
            before=core.fit(rows); changed=copy.deepcopy(rows)
            for r in changed:
                if r["time_h"]>6.: r["q_mean_mg_g"]+=100.
            self.assertEqual(core.fit(changed),before)
            self.assertEqual(len(before["training_ids"]),7)
    def test_initial(self): self.stage("initial")
    def test_missing(self): self.stage("hidden")
    def test_units(self): self.stage("units")
    def test_scope(self): self.stage("scope")
    def test_reveal(self):
        for key,store in STORES.items():
            store.put(self.name,1,core.normalize(self.events["hidden"]))
            self.check(key,store,self.expected("hidden"))
            store.put(self.name,2,core.normalize(self.events["initial"]))
            self.check(key,store,self.expected(),revision=2)
    def test_withdraw_restore(self):
        for key,store in STORES.items():
            for revision,stage in enumerate(("initial","withdrawn","initial"),1):
                store.put(self.name,revision,core.normalize(self.events[stage]))
                self.check(key,store,self.expected(stage),revision=revision)
    def test_release_missing(self):
        self.stage("initial",release=True)
        if "gigi" in STORES:
            r=STORES["gigi"].last_native
            self.assertEqual(r["near_misses"],[])
            self.assertEqual(r["pareto_near_misses"],[])
            self.assertEqual(r["relaxations"],[])
    def test_failure_precedence(self):
        self.stage("initial",release=True)
        for key,store in STORES.items():
            actual=store.decide(self.name,RELEASE)
            self.assertEqual(actual["evidence"]["Mg-BC"]["status"],"failed")
            self.assertEqual(actual["evidence"]["La-BC"]["status"],"unmeasured")
    def test_signed_isotherms(self):
        groups={}
        for row in self.data["padilla"]:
            groups.setdefault(str(row["formulation_id"]),[]).append(row["sorbed_p_mg_g"])
        expected={k:dict(status="failed" if min(v)<0 else "satisfied",
                  fields=dict(q="failed" if min(v)<0 else "satisfied")) for k,v in groups.items()}
        for key,store in STORES.items():
            store.put(self.name,1,core.sign_rows(self.data))
            self.check(key,store,dict(verdict="sat" if any(min(v)>=0 for v in groups.values()) else "unsat",
                                     evidence=expected),[("q","ge",0.)])

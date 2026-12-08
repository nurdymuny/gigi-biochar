"""C1 paired gates. C0 tests are loaded unchanged by run_c1.py."""
import copy, importlib.util, sys, unittest
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from experiments.cycle_screening import core, test_c0
from .backends import Refusal, request, scipy_request, direct_cycles

ENGINE=None
MAPS=None
RESULTS={}

def clone_core():
    name="c1_frozen_core"
    spec=importlib.util.spec_from_file_location(name,Path(core.__file__))
    module=importlib.util.module_from_spec(spec); sys.modules[name]=module
    spec.loader.exec_module(module)
    module.phase_map=MAPS.phase_map
    return module

def valid(body):
    try: return ENGINE.forced(body)
    except Refusal as exc: raise AssertionError("Valid planted request was refused: "+str(exc)) from exc

def paired(body):
    actual=valid(body); reference=scipy_request(body); errors=[]
    assert len(actual["samples"])==len(reference["samples"])
    for a,b in zip(actual["samples"],reference["samples"]):
        assert a["time"]==b["time"]
        for key in ("state","output"):
            np.testing.assert_allclose(a[key],b[key],atol=1e-9,rtol=1e-9)
            errors.extend(abs(np.asarray(a[key])-b[key]).tolist())
        for key in ("initial_mg_p","input_mg_p","exported_mg_p","remaining_mg_p","balance_residual_mg_p"):
            np.testing.assert_allclose(a["ledger"][key],b["ledger"][key],atol=1e-9,rtol=1e-9)
            errors.append(abs(a["ledger"][key]-b["ledger"][key]))
    assert len(actual["phases"])==len(reference["phases"])
    for a,b in zip(actual["phases"],reference["phases"]):
        np.testing.assert_allclose(a["exported_mg_p"],b["exported_mg_p"],atol=1e-9,rtol=1e-9)
    return actual,reference,max(errors,default=0.)

def scalar(feed=1.,duration=1.):
    return core.Phase(np.array([[-1.]]),np.array([feed]),np.array([1.]),duration)

def microgram_request():
    req=request(test_c0.phases(1),[.2,.8])
    for s in req["states"]: s["mass_unit"]="ug_P"
    req["initial_state"]=(np.asarray(req["initial_state"])*1000).tolist()
    for p in req["phases"]:
        p["b"]=(np.asarray(p["b"])*1000).tolist()
        p["c"]=(np.asarray(p["c"])/1000).tolist()
    return req

def fault_requests():
    good=request(test_c0.phases(1),[.2,.8])
    cases={}
    r=copy.deepcopy(good); r["phases"][0]["a"][0][0]-=.1; cases["undeclared_loss"]=r
    r=copy.deepcopy(good); r["phases"][0]["a"][0][1]*=-1; cases["negative_transfer"]=r
    r=copy.deepcopy(good)
    for s in r["states"]: s["mass_unit"]="ug_P"
    cases["wrong_mass_unit_allocation"]=r
    r=copy.deepcopy(good); r["phases"][0]["b"][0][0]*=2; cases["wrong_input_allocation"]=r
    r=copy.deepcopy(good); r["observation_times"]=[0.,3.,3.,6.]; cases["duplicate_clock"]=r
    r=copy.deepcopy(good); r["initial_state"][0]=-.1; cases["negative_inventory"]=r
    r=request([scalar(0.)],[1.]); r["phases"][0]["a"][0][0]-=1e-11; cases["tiny_ledger_fault"]=r
    return cases

class C1(unittest.TestCase):
    def test_chunked_adapter_carry(self):
        p=core.Phase(np.array([[-.005]]),np.array([.005]),np.array([.005]),250.)
        M,c,h,d=MAPS.phase_map(p)
        reference=core.phase_map(p)
        for a,b in zip((M,c,h,d),reference):
            np.testing.assert_allclose(a,b,atol=1e-9,rtol=1e-9)
        self.assertAlmostEqual(c[0],1-np.exp(-1.25),places=10)
        self.assertAlmostEqual(M[0,0],np.exp(-1.25),places=10)
        RESULTS["long_chunk_carry"]={"duration_h":250.,"max_request_duration_h":100.,"terminal_state_mg":c[0]}

    def test_aliased_and_transport_decisions(self):
        n=np.arange(48,dtype=float)
        predictions=[]
        for rate in (.07,.07001):
            p=core.Phase(np.array([[-rate]]),np.array([rate]),np.array([rate]),47.)
            actual,_,_=paired(request([p],observations=n))
            predictions.append(np.array([s["state"][0] for s in actual["samples"]]))
        observed=1-np.exp(-.07*n)+np.random.default_rng(20261206).normal(0,.01,48)
        models={"one":test_c0.candidate(predictions[0],1),"two_effective":test_c0.candidate(predictions[1],2)}
        alias=core.screen_fixed_models(observed,models,.01,1)
        self.assertEqual(alias["status"],"unresolved")
        self.assertEqual(set(alias["compatible"]),set(models))
        A=np.array([[-1.,0],[1.,-2.]])
        p=core.Phase(A,np.zeros(2),np.array([0.,2.]),6.)
        actual,reference,err=paired(request([p],[1.,0.],np.linspace(0,6,48)))
        pred=np.array([s["output"][0] for s in actual["samples"]])
        truth=np.array([s["output"][0] for s in reference["samples"]])
        models={"transport_only":test_c0.candidate(pred,0,2),"wrong_transport_two_pools":test_c0.candidate(pred,2,1)}
        observed=truth+np.random.default_rng(20261206).normal(0,.01,48)
        answer=core.screen_fixed_models(observed,models,.01,2)
        self.assertEqual(answer["status"],"resolved_within_family")
        self.assertEqual(answer["pools"],0)
        self.assertEqual(core.screen_fixed_models(observed,models,.01,None)["status"],"unresolved")
        RESULTS["native_alias_and_transport"]={"near_alias":alias,"transport":answer,"transport_max_abs_error":err}

    def test_physical_clock(self):
        r,_,err=paired(request([scalar()],observations=[0.,.13,.4,1.]))
        np.testing.assert_allclose([s["state"][0] for s in r["samples"]],1-np.exp(-np.array([0.,.13,.4,1.])),atol=1e-10)
        RESULTS["physical_clock_max_abs_error"]=err

    def test_affine_forcing(self):
        a=scalar(1.,.001)
        b=core.Phase(np.array([[-2.]]),np.array([0.]),np.array([2.]),.001)
        ab,_,e1=paired(request([a,b]))
        ba,_,e2=paired(request([b,a]))
        delta=ab["samples"][-1]["state"][0]-ba["samples"][-1]["state"][0]
        self.assertAlmostEqual(delta/1e-6,-2.,delta=.004)
        RESULTS["affine_order"]={"difference_mg":delta,"max_abs_error":max(e1,e2)}

    def test_independent_export(self):
        r,_,err=paired(request([scalar(0.)],[1.],[0.,.4,1.]))
        self.assertAlmostEqual(r["ledger"]["exported_mg_p"],1-np.exp(-1),places=10)
        RESULTS["independent_export_max_abs_error"]=err

    def test_mass_units(self):
        r,_,err=paired(microgram_request())
        normal=valid(request(test_c0.phases(1),[.2,.8]))
        np.testing.assert_allclose(r["ledger"]["exported_mg_p"],normal["ledger"]["exported_mg_p"],atol=1e-9)
        RESULTS["converted_ug_request_max_abs_error"]=err

    def test_tiny_ledger_fault(self):
        req=fault_requests()["tiny_ledger_fault"]
        with self.assertRaisesRegex(Refusal,"ledger"): ENGINE.forced(req)
        with self.assertRaisesRegex(Refusal,"ledger"): scipy_request(req)

    def test_direct_cycles_and_noise(self):
        models={}; errors={}; chunks={}; references={}
        for model in (1,2):
            phases=test_c0.phases(model)
            try: observed,parts=direct_cycles(ENGINE,phases)
            except Refusal as exc: self.fail("Valid multi-phase run was refused: "+str(exc))
            scipy=core.yield_trace(phases)
            composed=clone_core().yield_trace(phases)
            np.testing.assert_allclose(observed,scipy,atol=1e-9,rtol=1e-9)
            np.testing.assert_allclose(observed,composed,atol=1e-9,rtol=1e-9)
            models[str(model)]=test_c0.candidate(observed,model)
            references[str(model)]=test_c0.candidate(scipy,model)
            errors[str(model)]=float(max(abs(observed-scipy))); chunks[str(model)]=parts
        counts={}
        for model in (1,2):
            correct=wrong=unresolved=0
            for seed in range(20261206,20261334):
                y=references[str(model)]["prediction"]+np.random.default_rng(seed).normal(0,.01,48)
                a=core.screen_fixed_models(y,models,.01,1)
                b=core.screen_fixed_models(y,references,.01,1)
                self.assertEqual((a["status"],a["compatible"],a["pools"]),(b["status"],b["compatible"],b["pools"]))
                if a["status"]=="unresolved": unresolved+=1
                elif a["pools"]==model: correct+=1
                else: wrong+=1
            self.assertEqual(wrong,0); self.assertGreaterEqual(correct,120)
            counts[str(model)]=dict(correct=correct,wrong=wrong,unresolved=unresolved)
        RESULTS["48_cycles"]={"max_abs_yield_error_mg":errors,"chunks":chunks,"paired_noise_counts":counts}

    def test_trace_product(self):
        trace=dict(name="ramp",source="planted-linear-C-and-Q",clock_origin="same",time_unit="s",
                   mass_unit="mg_P",times=[0.,1.],concentration=[0.,1.],flow=[0.,1.])
        req=dict(left=trace,right={**trace,"name":"other"},window_seconds=[0.,1.],max_gap_seconds=1.,interpolation="linear")
        r=ENGINE.trace(req)
        reference=quad(lambda t:t*t,0,1,epsabs=1e-12)[0]
        self.assertAlmostEqual(r["left"]["exported_mg_p"],reference,places=12)
        RESULTS["trace_product"]={"gigi_mg":r["left"]["exported_mg_p"],"scipy_mg":reference}

    def test_trace_real_time_and_routed_feed(self):
        def trace(name,times,c):
            return dict(name=name,source="planted",clock_origin="same",time_unit="s",mass_unit="mg_P",
                        times=times,concentration=c,flow=[1.]*len(times))
        left=trace("fast",[0.,1.,2.,6.],[0.,1.,0.,0.])
        right=trace("slow",[0.,3.,6.],[0.,1.,0.])
        r=ENGINE.trace(dict(left=left,right=right,window_seconds=[0.,6.],max_gap_seconds=4.,interpolation="linear"))
        for name,expected in (("left",1.),("right",3.)):
            self.assertAlmostEqual(r[name]["exported_mg_p"],expected,places=12)
            self.assertAlmostEqual(r[name]["mean_arrival_seconds"],expected,places=12)
        # Exact native export for a constant inventory, compared with the full routed identity.
        g,_,err=paired(request([scalar(1.,10.)],[1.],[0.,2.,10.]))
        expected=core.routed_export([0.,2.,10.],[1.,1.,1.],[1.,1.,1.],[1.,1.,1.])
        self.assertAlmostEqual(g["ledger"]["exported_mg_p"],expected,places=10)
        self.assertEqual(expected,10.)
        RESULTS["timing"]={"fast_export_mg":r["left"]["exported_mg_p"],"slow_export_mg":r["right"]["exported_mg_p"],
                           "constant_inventory_export_mg":expected,"max_abs_error":err}

    def test_paired_faults_and_valid_requests(self):
        rows=[]
        for name,req in fault_requests().items():
            decisions={}
            for backend,call in (("gigi",ENGINE.forced),("scipy",scipy_request)):
                try: call(req)
                except Refusal as exc:
                    self.assertTrue(str(exc).strip()); decisions[backend]={"refused":True,"reason":str(exc)}
                else: decisions[backend]={"refused":False}
            self.assertTrue(decisions["gigi"]["refused"],name)
            self.assertTrue(decisions["scipy"]["refused"],name)
            rows.append(dict(fault=name,**decisions))
        valid_rows=[]
        for name,req in (("mg_hour",request(test_c0.phases(1),[.2,.8])),("ug_hour",microgram_request())):
            _,_,err=paired(req); valid_rows.append(dict(name=name,gigi_accepted=True,scipy_accepted=True,max_abs_error=err))
        RESULTS["paired_faults"]={"corrupt":rows,"valid":valid_rows,"metric":"refusals and valid accepts on identical requests",
                                 "attribution":"SciPy includes an independent contract validator; not bare expm"}

"""Executable C0 gates. Predictions/precision/seeds declared in PROTOCOL.md."""
import unittest
import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq
from docs import check_cycle_screening as draft
from . import core

RESULTS = {}

def phases(model, dwell=3.):
    return [core.Phase(*draft.gen(model, draft.K_LOAD, draft.FEED), dwell),
            core.Phase(*draft.gen(model, draft.K_REC, 0.), dwell)]

def candidate(prediction, pools, cells=1):
    return dict(prediction=prediction, pools=pools, transport_cells=cells)

class C0(unittest.TestCase):
    def test_independent_exponential_and_cycle_ledger(self):
        table = []
        for m in (1, 2):
            load=phases(m)[0]
            self.assertAlmostEqual(float((-np.linalg.solve(load.A,load.b)).sum()),11.,places=10)
            self.assertAlmostEqual(core.certificate(phases(m,2000.))["exports"][1],11.,places=6)
            for dwell in (1., 3., 10., 30., 100.):
                p = phases(m, dwell)
                r, oracle = core.certificate(p), draft.cycle(m, dwell, dwell)
                self.assertAlmostEqual(r["exports"][1], oracle["yld"], places=8)
                self.assertLess(abs(r["ledger_residual"]), 1e-9)
                self.assertAlmostEqual(sum(r["exports"]), r["feed"], places=8)
                for q in p:
                    M,c,h,d = core.phase_map(q)
                    E = draft.phase_map(q.A, q.b, q.e, q.dwell)
                    n=len(q.b)
                    np.testing.assert_allclose(M,E[:n,:n],atol=1e-10,rtol=1e-9)
                    np.testing.assert_allclose(c,E[:n,n],atol=1e-10,rtol=1e-9)
                    np.testing.assert_allclose(h,E[n+1,:n],atol=1e-10,rtol=1e-9)
                    self.assertAlmostEqual(d,E[n+1,n],places=8)
                table.append(dict(model=m,dwell_h=dwell,yield_mg=r["exports"][1],
                                  capture=r["exports"][1]/r["feed"],mu=r["mu"]))
        RESULTS["table"]=table

    def test_mass_balance_refuses_unaccounted_loss(self):
        p = phases(1)[0]
        p.A[0,0] -= .1
        with self.assertRaisesRegex(ValueError, "ledger"):
            core.phase_map(p)

    def test_two_phase_shift_is_not_an_order_discovery(self):
        for m in (1,2):
            p=phases(m)
            a,b=core.certificate(p),core.certificate(p[::-1])
            self.assertAlmostEqual(a["mu"],b["mu"],places=11)
            self.assertAlmostEqual(a["exports"][1],b["exports"][0],places=10)
            self.assertGreater(np.linalg.norm(a["x0"]-b["x0"]),.1)

    def test_shared_state_alignment_and_refusal(self):
        p=phases(2); R=p[1]
        P=np.array([[1.,0,0],[0,0,1],[0,1,0]])
        swapped=core.Phase(P@R.A@P,P@R.b,R.e@P,R.dwell)
        true=core.certificate(p)["exports"][1]
        wrong=core.certificate([p[0],swapped])["exports"][1]
        self.assertAlmostEqual(true,1.7334753078,places=8)
        self.assertAlmostEqual(wrong,.9661878391,places=8)
        # Same single-condition impulse response: outlet alone cannot pin the link.
        for t in (.5,3.,30.):
            np.testing.assert_allclose(R.e@expm(R.A*t),swapped.e@expm(swapped.A*t)@P,atol=1e-12)
        X=np.array([[1.,0,0,1],[0,2,0,1],[0,0,3,1]])
        with self.assertRaisesRegex(ValueError,"missing"):
            core.predict_cycle([p[0],swapped])
        with self.assertRaisesRegex(ValueError,"conflicts"):
            core.predict_cycle([p[0],swapped],[np.eye(3),np.eye(3)],[X,X],[X,P@X])
        with self.assertRaisesRegex(ValueError,"identify"):
            core.align(swapped,P,np.ones((3,3)),np.ones((3,3)))
        fixed=core.predict_cycle([p[0],swapped],[np.eye(3),P],[X,X],[X,P@X])["exports"][1]
        self.assertAlmostEqual(fixed,true,places=11)
        RESULTS["shared_state"]={"unaligned_yield_mg":wrong,"aligned_yield_mg":fixed,
                                "missing_link":"unresolved","false_identity_link":"refused"}

    def test_finite_service_life_uses_physical_clock(self):
        rows=[]
        for m,lo,hi in ((1,6.8,6.9),(2,2.,2.05)):
            p=phases(m)[0]
            def at(t):
                q=core.Phase(p.A,p.b,p.e,t)
                M,c,h,d=core.phase_map(q)
                return float(p.e@c),float(p.b.sum()*t-d),float(c.sum())
            self.assertLess(at(1e-6)[0], .5)
            self.assertGreater(at(20.)[0], .5)
            t=brentq(lambda t:at(t)[0]-.5,1e-6,20.,xtol=1e-11)
            self.assertGreater(t,lo); self.assertLess(t,hi)
            _,retained,inventory=at(t)
            self.assertAlmostEqual(retained,inventory,places=9)
            rows.append(dict(model=m,time_half_h=t,retained_mg=retained))
        self.assertGreater(rows[0]["time_half_h"],3*rows[1]["time_half_h"])
        RESULTS["finite_filter"]=rows

    def test_routed_feed_term_and_clock(self):
        self.assertAlmostEqual(core.routed_export([0,2,10],[1,1,1],[1,1,1],[1,1,1]),10.)
        self.assertAlmostEqual(core.routed_export([0,1,2],[1,1,1],[1,1,1],[1,1,1]),2.)
        self.assertAlmostEqual(core.routed_export([0,1],[0,0],[3,1],[1,1]),2.)
        with self.assertRaisesRegex(ValueError,"clock"):
            core.routed_export([0,0],[1,1],[1,1],[1,1])
        RESULTS["constant_inventory_routed_export_mg"]=10.

    def test_affine_order_includes_forcing(self):
        # Scalar homogeneous generators commute, but affine maps do not.
        a=core.Phase(np.array([[-1.]]),np.array([1.]),np.array([1.]),.001)
        b=core.Phase(np.array([[-2.]]),np.array([0.]),np.array([2.]),.001)
        M,c,_,_=core.phase_map(a); N,d,_,_=core.phase_map(b)
        actual=float((N@c+d-M@d-c)[0])
        self.assertAlmostEqual(actual/1e-6,-2.,delta=.004)
        self.assertGreater(abs(actual),1e-6)
        RESULTS["affine_order_difference_mg"]=actual

    def test_spectral_proxy_is_not_finite_settling(self):
        M=expm(np.array([[-1.,0],[1.,-1.]]))
        self.assertEqual(int(np.ceil(np.log(.1)/np.log(max(abs(np.linalg.eigvals(M)))))),3)
        self.assertEqual(core.settle(M,np.array([1.,0.])),4)

    def test_feed_doubling_is_not_additivity(self):
        def g(x):
            transfer=x[0]*x[1]/sum(x)
            return np.array([-transfer,transfer])
        x,y=np.array([1.,0.]),np.array([0.,1.])
        np.testing.assert_allclose(g(2*(x+y)),2*g(x+y))
        self.assertAlmostEqual(float(sum(g(x+y))),0.)
        self.assertGreater(np.linalg.norm(g(x+y)-g(x)-g(y)),.5)

    def test_noise_one_pool_and_positive_two_pool(self):
        one,two=core.yield_trace(phases(1)),core.yield_trace(phases(2))
        models={"one":candidate(one,1),"two":candidate(two,2)}
        tallies={}
        for truth,pred,pools in (("one",one,1),("two",two,2)):
            counts={"correct":0,"unresolved":0,"wrong":0}
            for seed in range(20261206,20261206+128):
                observed=pred+np.random.default_rng(seed).normal(0,.01,len(pred))
                r=core.screen_fixed_models(observed,models,.01,1)
                if r["status"]=="unresolved": counts["unresolved"]+=1
                elif r["pools"]==pools: counts["correct"]+=1
                else: counts["wrong"]+=1
            self.assertEqual(counts["wrong"],0)
            self.assertGreaterEqual(counts["correct"],120)
            tallies[truth]=counts
        RESULTS["noise_trials"]={"sigma_mg":.01,"cycles":48,"replicates_per_truth":128,"counts":tallies}

    def test_near_aliased_modes_remain_unresolved(self):
        n=np.arange(48)
        a=1-np.exp(-.07*n)
        b=1-np.exp(-.07001*n)
        obs=a+np.random.default_rng(20261206).normal(0,.01,48)
        models={"one":candidate(a,1),"two_effective":candidate(b,2)}
        r=core.screen_fixed_models(obs,models,.01,1)
        self.assertEqual(r["status"],"unresolved")
        self.assertEqual(set(r["compatible"]),set(models))
        RESULTS["near_alias"]={"status":r["status"],"multipliers":[float(np.exp(-.07)),float(np.exp(-.07001))],
                               "max_prediction_gap_mg":float(max(abs(a-b)))}

    def test_tracer_prevents_transport_becoming_binding_pools(self):
        A=np.array([[-1.,0],[1.,-2.]])
        # Two observed decay modes; zero binding pools, all states are mobile.
        pred=np.array([np.array([0.,2.])@expm(A*t)@np.array([1.,0.]) for t in np.linspace(0,6,48)])
        self.assertEqual(np.linalg.matrix_rank(np.vstack(([0.,2.],np.array([0.,2.])@A))),2)
        models={"transport_only":candidate(pred,0,2),"wrong_transport_two_pools":candidate(pred,2,1)}
        obs=pred+np.random.default_rng(20261206).normal(0,.01,48)
        r=core.screen_fixed_models(obs,models,.01,2)
        self.assertEqual(r["status"],"resolved_within_family")
        self.assertEqual(r["pools"],0)
        self.assertEqual(r["compatible"],["transport_only"])
        self.assertEqual(core.screen_fixed_models(obs,models,.01,None)["status"],"unresolved")
        RESULTS["transport_only"]={"observable_modes":2,"binding_pools":r["pools"],
                                   "without_tracer":"unresolved"}

"""Declared planted cases; no reads of C2 scores or raw biochar outcomes."""
import copy,itertools,json
from scipy.special import ndtr
def base(name,particles,experiments,budget=2,batch=2):
    return dict(evidence_revision=name,state_definition="shared finite model/parameter state across experiments",
        cost_unit="assay",budget=budget,max_batch_size=batch,min_information_bits=1e-6,
        resolution_probability=.95,min_predictive_probability=1e-8,
        particles=particles,experiments=experiments,observations=[])
def experiment(name,table,cost=1,available=True):
    return dict(id=name,description=name,measurement_unit="category",cost=cost,available=available,
        unavailable_reason=None if available else "assay unavailable in declared laboratory",
        outcomes=["low","high"],likelihoods=table)
def binary(bits,error):
    return [[1-error,error] if bit==0 else [error,1-error] for bit in bits]
def xor(error=.05):
    particles=[dict(id=f"{m}{n}",model_id=m,weight=.25) for m in ("A","B") for n in (0,1)]
    return base("xor_"+str(error),particles,[
        experiment("x_calibration",binary([0,1,0,1],error)),
        experiment("y_response",binary([0,1,1,0],error)),
        experiment("z_decoy",binary([0,0,1,1],.3))])
def cases():
    result=[]
    for noise in (.01,.05,.15): result.append(dict(name=f"complementary_{noise}",request=xor(noise)))
    for noise in (.05,.15,.30):
        particles=[dict(id="A",model_id="A",weight=.5),dict(id="B",model_id="B",weight=.5)]
        request=base("simple_"+str(noise),particles,[
            experiment("a_good",binary([0,1],noise)),experiment("b_weak",binary([0,1],.35)),
            experiment("c_null",[[.5,.5],[.5,.5]]),experiment("d_null",[[.5,.5],[.5,.5]])])
        result.append(dict(name=f"separable_{noise}",request=request))
    request=xor(); request["evidence_revision"]="aliased"
    request["experiments"]=request["experiments"][:1]
    result.append(dict(name="aliased",request=request))
    request=xor(); request["evidence_revision"]="cost_and_feasibility"
    request["experiments"] += [experiment("costly",binary([0,0,1,1],0),cost=3),
                              experiment("unavailable",binary([0,0,1,1],0),available=False)]
    result.append(dict(name="cost_and_feasibility",request=request))
    for sigma,budget in itertools.product((.05,.15),(1,2,3)):
        states=[(m,inventory,rate) for m in ("one_rate","two_rate") for inventory in (.8,1.2)
                for rate in ((.08,.12) if m=="one_rate" else (.02,.04))]
        particles=[dict(id=f"s{i}",model_id=m,weight=1/8) for i,(m,_,_) in enumerate(states)]
        def release(state,t):
            m,inventory,rate=state
            import math
            return inventory*(1-math.exp(-rate*t)) if m=="one_rate" else inventory*(.2*(1-math.exp(-.8*t))+.8*(1-math.exp(-rate*t)))
        edges=[float("-inf"),.1,.3,.6,.9,1.1,float("inf")]
        experiments=[]
        for name,t in [("inventory",None),("release_0_25h",.25),("release_1h",1),("release_4h",4),("release_16h",16),("release_48h",48)]:
            means=[s[1] if t is None else release(s,t) for s in states]
            table=[[float(ndtr((b-mu)/sigma)-ndtr((a-mu)/sigma)) for a,b in zip(edges,edges[1:])] for mu in means]
            e=experiment(name,table); e["measurement_unit"]="mg_P"; e["outcomes"]=["(-inf,.1)","[.1,.3)","[.3,.6)","[.6,.9)","[.9,1.1)","[1.1,inf)"]
            e["description"]="starting inventory assay" if t is None else f"cumulative release after {t:g} h on an independently prepared unit"
            experiments.append(e)
        request=base(f"release_sigma{sigma}_budget{budget}",particles,experiments,budget,budget)
        result.append(dict(name=request["evidence_revision"],request=request,heldout_release_72h=[release(s,72) for s in states]))
    assert len(result)==14
    return result
if __name__=="__main__":
    from pathlib import Path
    p=Path(__file__).resolve().parent/"cases.json"
    assert not p.exists(),"Never silently replace a frozen case set"
    p.write_text(json.dumps(cases(),indent=2,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")

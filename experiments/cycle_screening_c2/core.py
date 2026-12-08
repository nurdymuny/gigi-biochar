"""C2 shared scientific/application rules; none of these are attributed to native GIGI."""
import copy, json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.linalg import expm
ROOT=Path(__file__).resolve().parents[2]
FILES={"wang":"data/processed/wang_kinetics.json","padilla":"data/processed/isotherm_records.json",
       "capacity":"data/processed/capture_records.json"}
def load():
    return {k:json.loads((ROOT/v).read_text(encoding="utf-8")) for k,v in FILES.items()}
def signed(q):
    return float(q)
def latest(revisions):
    return max(revisions)
def training(rows):
    return sorted([r for r in rows if r["time_h"] <= 6.0],key=lambda r:r["time_h"])
def fit(rows):
    train=training(rows); t=np.array([r["time_h"] for r in train]); y=np.array([signed(r["q_mean_mg_g"]) for r in train])
    starts=(.001,.01,.1,1.,10.)
    def residual(z): return z[0]*(-np.expm1(-z[1]*t))-y
    fits=[least_squares(residual,[np.clip(y[-1]/(-np.expm1(-k*t[-1])),-999,999),k],
             bounds=([-1000.,1e-5],[1000.,20.]),max_nfev=3000,ftol=1e-12,xtol=1e-12,gtol=1e-12) for k in starts]
    best=min(fits,key=lambda f:float(np.dot(f.fun,f.fun)))
    assert best.success, best.message
    a,k=map(float,best.x)
    return dict(amplitude=a,rate=k,training_ids=[r["id"] for r in train],
                training_sse=float(best.fun@best.fun),
                near_bound=abs(a)>999.9 or k<1.001e-5 or k>19.999)
def reference(model,times):
    a,k=model["amplitude"],model["rate"]
    A=np.array([[-k,0.],[k,0.]])
    values=np.array([np.sign(a)*(expm(A*t)@np.array([abs(a),0.]))[1] for t in times])
    np.testing.assert_allclose(values,a*(-np.expm1(-k*np.asarray(times))),atol=1e-9,rtol=1e-10)
    return values
def events(data):
    rows=[dict(id=r["material"],raw_q=r["q_mean_mg_g"],unit="mg/g",study="wang_2021",
               quantity="uptake_2h",support=1.,release=None,source_id=r["id"])
          for r in data["wang"] if r["time_h"]==2.]
    out={"initial":rows}
    hidden=copy.deepcopy(rows)
    next(r for r in hidden if r["id"]=="La-BC")["raw_q"]=None
    out["hidden"]=hidden
    withdrawn=copy.deepcopy(rows)
    next(r for r in withdrawn if r["id"]=="La-BC")["support"]=None
    out["withdrawn"]=withdrawn
    units=copy.deepcopy(rows)
    mg=next(r for r in units if r["id"]=="Mg-BC")
    mg["raw_q"]*=1000.; mg["unit"]="ug/g"
    out["units"]=units
    top=max((r for r in data["capacity"] if r["pmax_mg_p_per_g_biochar"] is not None),
            key=lambda r:r["pmax_mg_p_per_g_biochar"])
    out["scope"]=rows+[dict(id="padilla_capacity",raw_q=top["pmax_mg_p_per_g_biochar"],unit="mg/g",
                           study="padilla_2023",quantity="Qmax",support=1.,release=None,source_id=top["id"])]
    return out
def normalize(rows):
    result=[]
    for r in rows:
        q=r["raw_q"]
        if r["study"] != "wang_2021" or r["quantity"] != "uptake_2h":
            q=None
        if q is not None and r["unit"]=="ug/g":
            q=q/1000.
        if r["unit"] not in ("mg/g","ug/g"): q=None
        result.append(dict(id=r["id"],q=None if q is None else signed(q),
                           support=r["support"],release=r["release"]))
    return result
def sign_rows(data):
    groups={}
    for r in data["padilla"]:
        groups.setdefault(str(r["formulation_id"]),[]).append(signed(r["sorbed_p_mg_g"]))
    return [dict(id=k,q=min(v),support=1.,release=None) for k,v in sorted(groups.items())]
